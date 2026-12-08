#!/usr/bin/env python3
"""Build the storyboard from the frame template and the beat data, then export PNGs.

    docs/storyboard/frame-template.drawio   hand-edited: the "frame" layout + the "symbols" page
  + docs/storyboard/beats.toml              one [[beat]] per frame
  = docs/storyboard/storyboard.drawio       GENERATED: a README page + one page per beat
  → docs/storyboard/export/<id>.png         one image per beat (via the draw.io CLI)

How the template is read:
- Text like {{what_happens}} in any label is replaced with the beat's value. A list becomes
  "• item" lines. A token without a value in the beat stops the build.
- The cell with data slot=fpv_image gets the beat's image (fitted, centred) plus its highlights.
- The cell with data slot=minimap gets the minimap items, drawn with the prototypes on the
  "symbols" page (data symbol=<name>), which are drawn at 36 px per metre.
- Cells with data template_only=1 (and anything inside them) are left out.

macOS only for the image step (uses `sips`). Standard library only otherwise.

Usage:
    python3 tools/storyboard/build_storyboard.py              # build + export every beat
    python3 tools/storyboard/build_storyboard.py --only T-A01 # export only these beats
    python3 tools/storyboard/build_storyboard.py --no-export  # build storyboard.drawio only
"""
from __future__ import annotations

import argparse
import base64
import copy
import math
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
import urllib.parse
import zlib
import xml.etree.ElementTree as ET
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SB = REPO / "docs" / "storyboard"
TEMPLATE = SB / "frame-template.drawio"
BEATS = SB / "beats.toml"
OUT = SB / "storyboard.drawio"
EXPORT_DIR = SB / "export"

SYMBOL_PX_PER_M = 36.0        # scale the symbols page is drawn at
FPV_MAX_WIDTH = 1024          # embedded image width (keeps storyboard.drawio small)
FPV_JPEG_QUALITY = 80
TOKEN = re.compile(r"\{\{\s*([A-Za-z0-9_]+)\s*\}\}")
# Beat keys that are data, not {{tokens}}.
STRUCTURAL_KEYS = {"image", "highlights", "minimap"}


class BuildError(Exception):
    pass


# ----------------------------------------------------------------------------- template I/O
def diagram_root(diagram: ET.Element) -> ET.Element:
    """The <root> of a page, decoding draw.io's compressed form if needed."""
    model = diagram.find("mxGraphModel")
    if model is None:
        raw = (diagram.text or "").strip()
        if not raw:
            raise BuildError(f"page '{diagram.get('name')}' is empty")
        xml = urllib.parse.unquote(zlib.decompress(base64.b64decode(raw), -15).decode("utf-8"))
        model = ET.fromstring(xml)
    root = model.find("root")
    if root is None:
        raise BuildError(f"page '{diagram.get('name')}' has no <root>")
    return root


def load_template(path: Path) -> tuple[ET.Element, ET.Element, ET.Element]:
    """Returns (frame <diagram>, frame <root>, symbols <root>)."""
    tree = ET.parse(path)
    pages = {d.get("name"): d for d in tree.getroot().iter("diagram")}
    for name in ("frame", "symbols"):
        if name not in pages:
            raise BuildError(f"{path.name} needs a page named '{name}' (found: {', '.join(pages)})")
    return pages["frame"], diagram_root(pages["frame"]), diagram_root(pages["symbols"])


def mxcell(el: ET.Element) -> ET.Element:
    """The mxCell of a cell element (an <object> wraps one)."""
    return el if el.tag == "mxCell" else el.find("mxCell")


def label_attr(el: ET.Element) -> str:
    return "value" if el.tag == "mxCell" else "label"


def geometry(el: ET.Element) -> ET.Element:
    geo = mxcell(el).find("mxGeometry")
    if geo is None:
        raise BuildError(f"cell {el.get('id')} has no geometry")
    return geo


def geo_box(el: ET.Element) -> tuple[float, float, float, float]:
    g = geometry(el)
    return tuple(float(g.get(k, 0)) for k in ("x", "y", "width", "height"))  # type: ignore[return-value]


def set_box(el: ET.Element, x: float, y: float, w: float, h: float) -> None:
    g = geometry(el)
    for k, v in (("x", x), ("y", y), ("width", w), ("height", h)):
        g.set(k, f"{v:.2f}".rstrip("0").rstrip("."))


def style_get(el: ET.Element, key: str) -> str | None:
    for part in (mxcell(el).get("style") or "").split(";"):
        k, _, v = part.partition("=")
        if k == key:
            return v
    return None


def style_set(el: ET.Element, key: str, value: str) -> None:
    cell = mxcell(el)
    parts = [p for p in (cell.get("style") or "").split(";") if p and p.partition("=")[0] != key]
    parts.append(f"{key}={value}")
    cell.set("style", ";".join(parts) + ";")


# ----------------------------------------------------------------------------- symbols
class Symbol:
    def __init__(self, el: ET.Element):
        self.el = el
        self.name = el.get("symbol")
        self.anchor = el.get("anchor", "center")
        self.default_label = el.get("default_label", "")
        self.is_edge = mxcell(el).get("edge") == "1"
        if not self.is_edge:
            _, _, self.w, self.h = geo_box(el)

    def clone(self, label: str | None = None) -> ET.Element:
        el = copy.deepcopy(self.el)
        for k in ("id", "symbol", "anchor", "default_label"):   # clones get fresh ids
            el.attrib.pop(k, None)
        text = self.default_label if label is None else label
        el.set("label", TOKEN.sub(lambda m: text if m.group(1) == "label" else m.group(0), el.get("label", "")))
        return el


def load_symbols(root: ET.Element) -> dict[str, Symbol]:
    syms = {}
    for el in root.iter("object"):
        if el.get("symbol"):
            syms[el.get("symbol")] = Symbol(el)
    return syms


def need(symbols: dict[str, Symbol], name: str, where: str) -> Symbol:
    if name not in symbols:
        raise BuildError(f"{where}: no symbol '{name}' on the symbols page "
                         f"(have: {', '.join(sorted(symbols))})")
    return symbols[name]


# ----------------------------------------------------------------------------- text tokens
def fmt(value) -> str:
    if isinstance(value, list):
        return "<br>".join(f"• {v}" for v in value)
    return str(value)


def fill_tokens(text: str, beat: dict, used: set[str]) -> str:
    def sub(m: re.Match) -> str:
        key = m.group(1)
        if key not in beat or key in STRUCTURAL_KEYS:
            raise BuildError(f"beat {beat.get('id', '?')}: the template uses {{{{{key}}}}} but the beat has no '{key}'")
        used.add(key)
        return fmt(beat[key])
    return TOKEN.sub(sub, text)


# ----------------------------------------------------------------------------- images
_image_cache: dict[Path, tuple[str, int, int]] = {}


def embed_image(path: Path, tmp: Path) -> tuple[str, int, int]:
    """(base64 JPEG, width, height) for an image, resized to FPV_MAX_WIDTH with sips."""
    if path in _image_cache:
        return _image_cache[path]
    if not path.exists():
        raise BuildError(f"image not found: {path.relative_to(REPO)}")
    out = tmp / f"{len(_image_cache)}.jpg"
    subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", str(FPV_JPEG_QUALITY),
                    "--resampleWidth", str(FPV_MAX_WIDTH), str(path), "--out", str(out)],
                   check=True, capture_output=True)
    info = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", str(out)],
                          check=True, capture_output=True, text=True).stdout
    w = int(re.search(r"pixelWidth: (\d+)", info).group(1))
    h = int(re.search(r"pixelHeight: (\d+)", info).group(1))
    _image_cache[path] = (base64.b64encode(out.read_bytes()).decode("ascii"), w, h)
    return _image_cache[path]


def fpv_cells(slot: ET.Element, beat: dict, symbols: dict[str, Symbol], tmp: Path) -> list[ET.Element]:
    """Image fitted into the slot, plus highlight outlines, callouts and arrows."""
    sx, sy, sw, sh = geo_box(slot)
    parent = mxcell(slot).get("parent", "1")
    image = beat.get("image")
    if not image:
        slot.set("label", "No image yet")
        return []
    slot.set("label", "")
    data, iw, ih = embed_image((SB / image).resolve(), tmp)
    scale = min(sw / iw, sh / ih)
    w, h = iw * scale, ih * scale
    x, y = sx + (sw - w) / 2, sy + (sh - h) / 2

    cells = []
    img = ET.Element("mxCell", {"value": "", "vertex": "1", "parent": parent,
                                "style": f"shape=image;imageAspect=0;aspect=fixed;verticalLabelPosition=bottom;"
                                         f"html=1;image=data:image/jpeg,{data};"})
    ET.SubElement(img, "mxGeometry", {"as": "geometry"})
    set_box(img, x, y, w, h)
    cells.append(img)

    for n, hl in enumerate(beat.get("highlights", []), 1):
        where = f"beat {beat['id']} highlight {n}"
        outline = need(symbols, "fpv_highlight", where).clone()
        set_box(outline, x + hl["x"] * w, y + hl["y"] * h, hl["w"] * w, hl["h"] * h)
        mxcell(outline).set("parent", parent)
        cells.append(outline)
        if "label" in hl:
            proto = need(symbols, "fpv_callout", where)
            callout = proto.clone(hl["label"])
            set_box(callout, x + hl.get("callout_x", hl["x"] + hl["w"] + 0.05) * w,
                    y + hl.get("callout_y", hl["y"]) * h, proto.w, proto.h)
            mxcell(callout).set("parent", parent)
            cells.append(callout)
            if "fpv_arrow" in symbols:
                arrow = symbols["fpv_arrow"].clone("")
                cell = mxcell(arrow)
                cell.set("parent", parent)
                cell.set("source", "@callout")   # resolved to real ids in assign_ids()
                cell.set("target", "@outline")
                arrow.set("_pair", f"{id(callout)}:{id(outline)}")
                for p in list(geometry(arrow)):
                    geometry(arrow).remove(p)
                cells.append(arrow)
    return cells


# ----------------------------------------------------------------------------- minimap
def minimap_cells(slot: ET.Element, items: list[dict], size_m: float,
                  symbols: dict[str, Symbol], beat_id: str) -> list[ET.Element]:
    sx, sy, sw, sh = geo_box(slot)
    parent = mxcell(slot).get("parent", "1")
    ppm = min(sw, sh) / size_m
    ox, oy = sx + (sw - ppm * size_m) / 2, sy + (sh - ppm * size_m) / 2
    k = ppm / SYMBOL_PX_PER_M
    cells = []
    for n, it in enumerate(items, 1):
        sym = need(symbols, it["symbol"], f"beat {beat_id} minimap item {n}")
        el = sym.clone(it.get("label"))
        w, h = sym.w * k, sym.h * k
        ax, ay = ox + it["x"] * ppm, oy + it["y"] * ppm
        rot = float(it.get("rot", 0))
        if sym.anchor == "bottom":
            t = math.radians(rot)
            cx, cy = ax + h / 2 * math.sin(t), ay - h / 2 * math.cos(t)
        else:
            cx, cy = ax, ay
        set_box(el, cx - w / 2, cy - h / 2, w, h)
        if rot:
            style_set(el, "rotation", f"{rot:g}")
        if k != 1:
            fs = style_get(el, "fontSize")
            style_set(el, "fontSize", f"{max(7.0, float(fs or 11) * k):.1f}")
        mxcell(el).set("parent", parent)
        cells.append(el)
    return cells


# ----------------------------------------------------------------------------- pages
def assign_ids(cells: list[ET.Element], prefix: str) -> None:
    """Prefix every id (and the references to it) so each page has its own ids."""
    by_py_id = {id(c): c for c in cells}
    mapping, counter = {}, 0
    for c in cells:
        old = c.get("id")
        counter += 1
        new = f"{prefix}{old}" if old else f"{prefix}n{counter}"
        if old:
            mapping[old] = new
        c.set("id", new)
        if c.tag == "object":
            mxcell(c).attrib.pop("id", None)
    for c in cells:
        cell = mxcell(c)
        for ref in ("parent", "source", "target"):
            if cell.get(ref) in mapping:
                cell.set(ref, mapping[cell.get(ref)])
        pair = c.attrib.pop("_pair", None)
        if pair:
            src, dst = (by_py_id[int(p)] for p in pair.split(":"))
            cell.set("source", src.get("id"))
            cell.set("target", dst.get("id"))


def drop_template_only(cells: list[ET.Element]) -> list[ET.Element]:
    dropped = {c.get("id") for c in cells if c.get("template_only") in ("1", "true", "yes")}
    changed = True
    while changed:   # also drop anything inside a dropped group or container
        changed = False
        for c in cells:
            if c.get("id") not in dropped and mxcell(c).get("parent") in dropped:
                dropped.add(c.get("id"))
                changed = True
    return [c for c in cells if c.get("id") not in dropped]


def build_beat_page(frame_root: ET.Element, beat: dict, scene: list[dict], size_m: float,
                    symbols: dict[str, Symbol], tmp: Path) -> ET.Element:
    cells = drop_template_only([copy.deepcopy(c) for c in frame_root])
    used: set[str] = set()
    out: list[ET.Element] = []
    slots_seen = set()
    for c in cells:
        attr = label_attr(c)
        if c.get(attr):
            c.set(attr, fill_tokens(c.get(attr), beat, used))
        out.append(c)
        slot = c.get("slot")
        if slot:
            slots_seen.add(slot)
            c.attrib.pop("slot")
        if slot == "fpv_image":
            out.extend(fpv_cells(c, beat, symbols, tmp))
        elif slot == "minimap":
            out.extend(minimap_cells(c, scene + beat.get("minimap", []), size_m, symbols, beat["id"]))
    for slot in ("fpv_image", "minimap"):
        if slot not in slots_seen:
            print(f"  warning: the template has no slot={slot} cell", file=sys.stderr)
    unused = set(beat) - used - STRUCTURAL_KEYS - {"id"}
    if unused:
        print(f"  note: beat {beat['id']} has values the template does not show: {', '.join(sorted(unused))}",
              file=sys.stderr)
    # Cells 0 and 1 (the root and default layer) keep their ids; everything else gets a page prefix.
    keep = [c for c in out if c.get("id") in ("0", "1")]
    rest = [c for c in out if c.get("id") not in ("0", "1")]
    assign_ids(rest, f"{beat['id']}-")
    root = ET.Element("root")
    root.extend(keep + rest)
    return root


def readme_root(beats: list[dict], storyboard: str) -> ET.Element:
    root = ET.Element("root")
    ET.SubElement(root, "mxCell", {"id": "0"})
    ET.SubElement(root, "mxCell", {"id": "1", "parent": "0"})
    rows = "".join(f"<br>• <b>{b['id']}</b> · {b['title']}" for b in beats)
    text = (f"<font style='font-size:28px'><b>{storyboard}</b></font><br><br>"
            "<b>GENERATED FILE · do not edit.</b> Changes made here are lost on the next build.<br><br>"
            "• Layout and look: edit <i>docs/storyboard/frame-template.drawio</i><br>"
            "• Frame content: edit <i>docs/storyboard/beats.toml</i><br>"
            "• Rebuild + export PNGs: <i>python3 tools/storyboard/build_storyboard.py</i><br><br>"
            f"<b>Frames ({len(beats)})</b>{rows}")
    cell = ET.SubElement(root, "mxCell", {
        "id": "readme", "value": text, "vertex": "1", "parent": "1",
        "style": "rounded=1;arcSize=2;whiteSpace=wrap;html=1;align=left;verticalAlign=top;spacing=20;"
                 "fillColor=#FEF3C7;strokeColor=#D97706;fontFamily=Helvetica;fontSize=14;"})
    ET.SubElement(cell, "mxGeometry", {"x": "0", "y": "0", "width": "900",
                                       "height": str(320 + 22 * len(beats)), "as": "geometry"})
    return root


def diagram(name: str, root: ET.Element, page_w: str, page_h: str) -> ET.Element:
    d = ET.Element("diagram", {"id": re.sub(r"\W+", "-", name), "name": name})
    model = ET.SubElement(d, "mxGraphModel", {"grid": "1", "gridSize": "10", "guides": "1", "page": "1",
                                              "pageWidth": page_w, "pageHeight": page_h,
                                              "math": "0", "shadow": "0"})
    model.append(root)
    return d


# ----------------------------------------------------------------------------- export
def drawio_cli() -> str:
    for cand in (shutil.which("drawio"), "/Applications/draw.io.app/Contents/MacOS/draw.io"):
        if cand and Path(cand).exists():
            return cand
    raise BuildError("draw.io CLI not found (brew install --cask drawio)")


def export_png(page_index: int, out: Path) -> None:
    """page_index is 1-based, as the draw.io CLI expects."""
    res = subprocess.run([drawio_cli(), "-x", "-f", "png", "-s", "1", "-b", "10", "-p", str(page_index),
                          "-o", str(out), str(OUT)], capture_output=True, text=True)
    noise = ("rendezvous", "shared_memory", "Failed to", "GPU", "gpu_")
    errors = [l for l in (res.stderr + res.stdout).splitlines()
              if l.strip() and not any(n in l for n in noise) and "->" not in l]
    if res.returncode != 0 or not out.exists():
        raise BuildError(f"export of page {page_index} failed:\n" + "\n".join(errors))


# ----------------------------------------------------------------------------- main
def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", nargs="+", metavar="ID", help="export only these beats (all are still built)")
    ap.add_argument("--no-export", action="store_true", help="build storyboard.drawio, export nothing")
    args = ap.parse_args()

    data = tomllib.loads(BEATS.read_text(encoding="utf-8"))
    meta = data.get("meta", {})
    # [meta] values are defaults for every beat (a beat can override them).
    beats = [{**meta, **b} for b in data.get("beat", [])]
    if not beats:
        raise BuildError("beats.toml has no [[beat]] entries")
    ids = [b["id"] for b in beats]
    if len(set(ids)) != len(ids):
        raise BuildError("duplicate beat ids in beats.toml")
    storyboard = meta.get("storyboard", "Storyboard")
    mm = data.get("minimap", {})
    size_m, scene = float(mm.get("size_m", 12)), mm.get("scene", [])

    frame_diagram, frame_root, symbols_root = load_template(TEMPLATE)
    symbols = load_symbols(symbols_root)
    fm = frame_diagram.find("mxGraphModel")
    page_w = fm.get("pageWidth", "1600") if fm is not None else "1600"
    page_h = fm.get("pageHeight", "1060") if fm is not None else "1060"

    mxfile = ET.Element("mxfile", {"host": "build_storyboard.py", "type": "device"})
    mxfile.append(diagram("README", readme_root(beats, storyboard), "1000", "600"))
    with tempfile.TemporaryDirectory() as tmp:
        for b in beats:
            for k in ("id", "title"):
                if k not in b:
                    raise BuildError(f"a beat is missing '{k}'")
            mxfile.append(diagram(f"{b['id']} {b['title']}",
                                  build_beat_page(frame_root, b, scene, size_m, symbols, Path(tmp)),
                                  page_w, page_h))
    ET.indent(mxfile, space="  ")
    OUT.write_text(ET.tostring(mxfile, encoding="unicode") + "\n", encoding="utf-8")
    print(f"built {OUT.relative_to(REPO)}: README + {len(beats)} frame(s)")

    if args.no_export:
        return
    wanted = set(args.only or ids)
    unknown = wanted - set(ids)
    if unknown:
        raise BuildError(f"unknown beat ids: {', '.join(sorted(unknown))}")
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    for i, b in enumerate(beats):
        if b["id"] in wanted:
            out = EXPORT_DIR / f"{b['id']}.png"
            export_png(i + 2, out)   # page 1 is the README
            print(f"exported {out.relative_to(REPO)}")


if __name__ == "__main__":
    try:
        main()
    except BuildError as err:
        sys.exit(f"build failed: {err}")
