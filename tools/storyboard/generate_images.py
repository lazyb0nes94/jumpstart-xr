#!/usr/bin/env python3
"""Generate storyboard images with Google's Nano Banana (Gemini API).

Reads prompts from docs/storyboard/prompts.json and writes one JPEG per entry
to docs/storyboard/img/<id>.jpg (JPEG keeps the repo small: ~200-300 KB vs
~1.8 MB for PNG), plus a <id>.json sidecar recording the model, the exact
prompt, the API interaction id, token usage and the actual cost (so every
image is reproducible and creditable).

Standard library only. The API key is read from the GEMINI_API_KEY environment
variable, or from the repo's git-ignored .env file. The key is never printed.

Usage:
    python3 tools/storyboard/generate_images.py --dry-run      # show what would run + cost
    python3 tools/storyboard/generate_images.py --only P01     # one image
    python3 tools/storyboard/generate_images.py                # all missing images
    python3 tools/storyboard/generate_images.py --only P01 --force   # regenerate
"""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import json
import mimetypes
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PROMPTS = REPO / "docs" / "storyboard" / "prompts.json"
OUT_DIR = REPO / "docs" / "storyboard" / "img"
ENDPOINT = "https://generativelanguage.googleapis.com/v1beta/interactions"
API_REVISION = "2026-05-20"

OUTPUT_MIME = "image/jpeg"
OUTPUT_EXT = ".jpg"

# Standard (non-batch) pricing in USD per 1M tokens, from
# https://aistudio.google.com/docs/pricing (checked 2026-12-08).
# Output is billed in two parts: image tokens, and text + thinking tokens.
RATES = {
    "gemini-nano-banana-3": {"input": 1.50, "text_thinking": 7.50, "image": 30.00},
    "gemini-nano-banana-2.1": {"input": 1.50, "text_thinking": 7.50, "image": 30.00},
}
IMAGE_TOKENS = {"1K": 1120, "2K": 1680, "4K": 3780}
# Used only for the up-front estimate: the TEST01 run on 2026-12-08 thought for
# 2,777 tokens with ~150 input tokens. Reference images add ~560 tokens each.
EST_THINKING_TOKENS = 3000
EST_TEXT_INPUT_TOKENS = 200
EST_TOKENS_PER_REF_IMAGE = 560


def estimate_cost(model: str, size: str, n_refs: int) -> float:
    r = RATES.get(model)
    if r is None or size not in IMAGE_TOKENS:
        return float("nan")
    input_tokens = EST_TEXT_INPUT_TOKENS + n_refs * EST_TOKENS_PER_REF_IMAGE
    return (input_tokens * r["input"]
            + EST_THINKING_TOKENS * r["text_thinking"]
            + IMAGE_TOKENS[size] * r["image"]) / 1e6


def actual_cost(model: str, usage: dict | None) -> float:
    """Cost of one call from the usage block the API returns."""
    r = RATES.get(model)
    if r is None or not usage:
        return float("nan")
    image_out = sum(m.get("tokens", 0) for m in usage.get("output_tokens_by_modality", [])
                    if m.get("modality") == "image")
    text_out = usage.get("total_output_tokens", 0) - image_out
    thinking = usage.get("total_thought_tokens", 0)
    return (usage.get("total_input_tokens", 0) * r["input"]
            + (text_out + thinking) * r["text_thinking"]
            + image_out * r["image"]) / 1e6


def load_api_key() -> str:
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if key:
        return key
    env_file = REPO / ".env"
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            name, sep, value = line.partition("=")
            if sep and name.strip() == "GEMINI_API_KEY":
                return value.strip().strip('"').strip("'")
    sys.exit("GEMINI_API_KEY not found in the environment or in .env")


def image_part(path: Path) -> dict:
    mime = mimetypes.guess_type(path.name)[0] or "image/png"
    data = base64.b64encode(path.read_bytes()).decode("ascii")
    return {"type": "image", "mime_type": mime, "data": data}


def build_request(entry: dict, defaults: dict) -> dict:
    prompt = "\n\n".join(p for p in (defaults.get("style_prefix", ""), entry["prompt"]) if p)
    parts = [image_part(REPO / ref) for ref in entry.get("refs", [])]
    parts.append({"type": "text", "text": prompt})
    return {
        "model": entry.get("model", defaults["model"]),
        "input": parts,
        "response_format": {
            "type": "image",
            "mime_type": OUTPUT_MIME,
            "aspect_ratio": entry.get("aspect_ratio", defaults["aspect_ratio"]),
            "image_size": entry.get("image_size", defaults["image_size"]),
        },
    }


def call_api(body: dict, key: str) -> dict:
    req = urllib.request.Request(
        ENDPOINT,
        data=json.dumps(body).encode("utf-8"),
        method="POST",
        headers={
            "x-goog-api-key": key,
            "Content-Type": "application/json",
            "Api-Revision": API_REVISION,
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=300) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as err:
        detail = err.read().decode("utf-8", "replace")[:2000]
        raise RuntimeError(f"HTTP {err.code}: {detail}") from None


def extract_image(response: dict) -> bytes:
    for step in response.get("steps", []):
        if step.get("type") != "model_output":
            continue
        for item in step.get("content", []):
            if item.get("type") == "image" and item.get("data"):
                return base64.b64decode(item["data"])
    raise RuntimeError("No image in the response: " + json.dumps(response)[:1500])


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", nargs="+", metavar="ID", help="generate only these ids")
    ap.add_argument("--force", action="store_true", help="regenerate even if the image exists")
    ap.add_argument("--dry-run", action="store_true", help="show the plan and cost, call nothing")
    args = ap.parse_args()

    spec = json.loads(PROMPTS.read_text(encoding="utf-8"))
    defaults, entries = spec["defaults"], spec["images"]
    if args.only:
        wanted = set(args.only)
        entries = [e for e in entries if e["id"] in wanted]
        missing = wanted - {e["id"] for e in entries}
        if missing:
            sys.exit(f"Unknown ids: {', '.join(sorted(missing))}")

    todo = [e for e in entries if args.force or not (OUT_DIR / f"{e['id']}{OUTPUT_EXT}").exists()]
    total = sum(estimate_cost(e.get("model", defaults["model"]),
                              e.get("image_size", defaults["image_size"]),
                              len(e.get("refs", [])))
                for e in todo)
    print(f"{len(todo)} image(s) to generate, {len(entries) - len(todo)} already exist. "
          f"Estimated cost: ${total:.2f} (includes ~{EST_THINKING_TOKENS} thinking tokens per image)")

    if args.dry_run:
        for e in todo:
            body = build_request(e, defaults)
            refs = e.get("refs", [])
            print(f"- {e['id']}: {body['model']} {body['response_format']['aspect_ratio']} "
                  f"{body['response_format']['image_size']}, {len(refs)} reference image(s)")
        return

    key = load_api_key()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    spent = 0.0
    for e in todo:
        body = build_request(e, defaults)
        print(f"- {e['id']} ...", end=" ", flush=True)
        try:
            response = call_api(body, key)
            image = extract_image(response)
        except RuntimeError as err:
            print(f"FAILED\n  {err}")
            continue
        (OUT_DIR / f"{e['id']}{OUTPUT_EXT}").write_bytes(image)
        cost = actual_cost(body["model"], response.get("usage"))
        spent += cost
        sidecar = {
            "id": e["id"],
            "model": body["model"],
            "response_format": body["response_format"],
            "prompt": body["input"][-1]["text"],
            "refs": e.get("refs", []),
            "interaction_id": response.get("id"),
            "usage": response.get("usage"),
            "cost_usd": round(cost, 4),
            "generated": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        }
        (OUT_DIR / f"{e['id']}.json").write_text(json.dumps(sidecar, indent=2) + "\n", encoding="utf-8")
        print(f"ok ({len(image) // 1024} KB, ${cost:.3f})")
    print(f"Actual cost of this run: ${spent:.3f}")


if __name__ == "__main__":
    main()
