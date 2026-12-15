#!/usr/bin/env python3
"""Build the storyboard board from the frame template and the beat data, then export a PDF.

    docs/storyboard/frame-template.drawio   hand-edited: "frame" layout, "board" title block, "symbols"
  + docs/storyboard/beats.toml              [meta] board-wide values + one [[beat]] per frame
  = docs/storyboard/storyboard.drawio       GENERATED: the board page + a README page
  → docs/storyboard/export/storyboard.pdf           the whole board on one vector page (via the
                                                     draw.io CLI), open decisions included

The board page:
- The "board" template page (title block) is copied once. Its cell with data slot=grid marks
  the top-left of the first frame row (col_gap / row_gap on it set the spacing).
- One row per phase (beat value `phase`, in order of first appearance), frames left to right,
  each row headed by the `phase_label` symbol.
- Each beat's open_decisions become a `decision_note` (joined to its frame by `decision_link`) on
  the layer "Open decisions", outside the board: above it for the first row, below it for the
  last row, to the nearer side for middle rows. Hide that layer to see the board without them.

How the frame template is read:
- The cell with data slot=frame is the frame's background; everything else becomes its child.
- Text like {{what_happens}} in any label is replaced with the beat's value. A list becomes
  "• item" lines. A token without a value in the beat stops the build.
- Cells with data fit=1 get the height their text needs. Fit cells that share a top edge form a
  row and all get the row's height; everything below a row moves with it. fit=width sizes a
  one-line label to its text instead.
- slot=fpv_image gets the beat's image (fitted, centred) plus its highlights. A beat without an
  image shows "No image yet" and its `shot` text (the planned first-person shot) instead.
- slot=minimap gets the minimap items, drawn with the prototypes on the "symbols" page
  (36 px per metre): the [minimap] scene items, then each named set in the beat's `minimap_use`
  list ([minimap.sets.<name>] in the beat data), then the beat's own [[beat.minimap]] items.
- Cells with data template_only=1 (and anything inside them) are left out.
- {{minimap_m}} is the minimap size from [minimap] size_m.

Every id in the text (LO1, S01, M09, F02, Q1, D3, T-A02, ...) must be followed by its name
("M09 Not prepared"): ids are for tools, names are for people. The build warns when one is not.

macOS only for the image step (uses `sips`). Standard library only otherwise.

Usage:
    python3 tools/storyboard/build_storyboard.py               # build + export the board as a PDF
    python3 tools/storyboard/build_storyboard.py --no-export   # build storyboard.drawio only
    python3 tools/storyboard/build_storyboard.py --beats X.toml --out /tmp/x/storyboard.drawio
"""
from __future__ import annotations

import argparse
import base64
import copy
import html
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
ASSET_LIST = REPO / "docs" / "asset-list.md"

SYMBOL_PX_PER_M = 36.0        # scale the symbols page is drawn at
FPV_MAX_WIDTH = 800           # embedded image width (keeps storyboard.drawio small)
FPV_JPEG_QUALITY = 75
NOTES_LAYER = "notes"         # id of the "Open decisions" layer on the board page
NOTE_GAP = 40                 # distance between the board and the notes outside it
TOKEN = re.compile(r"\{\{\s*([A-Za-z0-9_]+)\s*\}\}")
# Beat keys that are data, not {{tokens}} of the frame.
STRUCTURAL_KEYS = {"image", "highlights", "minimap", "minimap_use", "shot"}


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


def load_template(path: Path) -> dict[str, ET.Element]:
    """Page name -> <root>. 'frame' and 'symbols' are required, 'board' is optional."""
    tree = ET.parse(path)
    pages = {d.get("name"): d for d in tree.getroot().iter("diagram")}
    for name in ("frame", "symbols"):
        if name not in pages:
            raise BuildError(f"{path.name} needs a page named '{name}' (found: {', '.join(pages)})")
    return {name: diagram_root(d) for name, d in pages.items()}


def mxcell(el: ET.Element) -> ET.Element:
    """The mxCell of a cell element (an <object> wraps one)."""
    return el if el.tag == "mxCell" else el.find("mxCell")


def label_attr(el: ET.Element) -> str:
    return "value" if el.tag == "mxCell" else "label"


def is_edge(el: ET.Element) -> bool:
    return mxcell(el).get("edge") == "1"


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


def move(el: ET.Element, dx: float, dy: float) -> None:
    x, y, w, h = geo_box(el)
    set_box(el, x + dx, y + dy, w, h)


def style_get(el: ET.Element, key: str, default: str | None = None) -> str | None:
    """A style value; the last one wins when a key repeats, as in draw.io."""
    found = default
    for part in (mxcell(el).get("style") or "").split(";"):
        k, _, v = part.partition("=")
        if k == key:
            found = v
    return found


def style_set(el: ET.Element, key: str, value: str) -> None:
    cell = mxcell(el)
    parts = [p for p in (cell.get("style") or "").split(";") if p and p.partition("=")[0] != key]
    parts.append(f"{key}={value}")
    cell.set("style", ";".join(parts) + ";")


def page_cells(root: ET.Element) -> tuple[list[ET.Element], set[str]]:
    """Deep copies of a page's cells without the root cell and layers, plus the layer ids."""
    layers = {c.get("id") for c in root if mxcell(c).get("parent") == "0"}
    cells = [copy.deepcopy(c) for c in root
             if c.get("id") != "0" and c.get("id") not in layers]
    return drop_template_only(cells), layers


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


# ----------------------------------------------------------------------------- text size
# Helvetica advance widths (per 1000 em) for the characters the labels mostly use.
_HELV = dict(zip(
    " !\"#$%&'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~",
    [278, 278, 355, 556, 556, 889, 667, 191, 333, 333, 389, 584, 278, 333, 278, 278,
     556, 556, 556, 556, 556, 556, 556, 556, 556, 556, 278, 278, 584, 584, 584, 556, 1015,
     667, 667, 722, 722, 667, 611, 778, 722, 278, 500, 667, 556, 833, 722, 778, 667, 778, 722, 667,
     611, 722, 667, 944, 667, 667, 611, 278, 278, 278, 469, 556, 333,
     556, 556, 500, 556, 556, 278, 556, 556, 222, 222, 500, 222, 833, 556, 556, 556, 556, 333, 500,
     278, 556, 500, 722, 500, 500, 500, 334, 260, 334, 584]))
_HELV.update({"•": 350, "·": 278, "–": 556, "—": 1000, "“": 333, "”": 333, "‘": 222, "’": 222,
              "…": 1000, "×": 584, "−": 584, "~": 584})
BOLD_FACTOR = 1.08            # Helvetica Bold is a little wider
LINE_HEIGHT = 1.2             # draw.io's line height for HTML labels


def char_em(ch: str) -> float:
    w = _HELV.get(ch)
    if w is None:
        w = 1250 if ord(ch) >= 0x1F000 else 1000 if ord(ch) >= 0x2190 else 600
    return w / 1000


def label_runs(text: str) -> list[list[tuple[str, bool, float | None]]]:
    """An HTML label as lines of (text, bold, font size or None) runs."""
    text = re.sub(r"<br\s*/?>|</div>|</p>|</li>", "\n", text, flags=re.I)
    lines: list[list[tuple[str, bool, float | None]]] = [[]]
    bold = 0
    sizes: list[tuple[str, float]] = []   # (tag, px) from inline font-size styles
    for part in re.split(r"(<[^>]+>)", text):
        if part.startswith("<"):
            tag = re.match(r"</?\s*(\w+)", part)
            name = tag.group(1).lower() if tag else ""
            if part.startswith("</"):
                if name in ("b", "strong"):
                    bold = max(0, bold - 1)
                elif sizes and sizes[-1][0] == name:
                    sizes.pop()
            elif name in ("b", "strong"):
                bold += 1
            else:
                m = re.search(r"font-size:\s*([\d.]+)px", part)
                if m:
                    sizes.append((name, float(m.group(1))))
            continue
        for i, piece in enumerate(html.unescape(part).split("\n")):
            if i:
                lines.append([])
            if piece:
                lines[-1].append((piece, bold > 0, sizes[-1][1] if sizes else None))
    while len(lines) > 1 and not lines[-1]:
        lines.pop()
    return lines


def text_metrics(el: ET.Element, width: float | None) -> tuple[float, float]:
    """(height in px of the text wrapped to `width` px, widest unwrapped line in px)."""
    fs = float(style_get(el, "fontSize", "12"))
    all_bold = int(style_get(el, "fontStyle", "0") or 0) & 1
    height, widest = 0.0, 0.0
    for runs in label_runs(el.get(label_attr(el), "")):
        x = line_w = 0.0
        line_fs = max([size or fs for _, _, size in runs] or [fs])
        n_lines = 1
        for text, bold, size in runs:
            k = (size or fs) * (BOLD_FACTOR if bold or all_bold else 1.0)
            for word in re.split(r"( )", text):
                if not word:
                    continue
                w = sum(char_em(c) for c in word) * k
                line_w += w
                if word == " ":
                    x += w
                elif width and x > 0 and x + w > width:
                    n_lines += 1
                    x = w
                else:
                    x += w
        height += n_lines * line_fs * LINE_HEIGHT
        widest = max(widest, line_w)
    return height, widest


def padding(el: ET.Element) -> tuple[float, float]:
    """Horizontal and vertical padding draw.io puts around a label."""
    sp = float(style_get(el, "spacing", "2"))
    h = sp * 2 + float(style_get(el, "spacingLeft", "0")) + float(style_get(el, "spacingRight", "0"))
    v = sp * 2 + float(style_get(el, "spacingTop", "0")) + float(style_get(el, "spacingBottom", "0"))
    return h, v


def fit_height(el: ET.Element) -> float:
    _, _, w, _ = geo_box(el)
    pad_h, pad_v = padding(el)
    text_h, _ = text_metrics(el, w - pad_h - 4)
    return math.ceil(text_h + pad_v + 8)


def fit_width(el: ET.Element) -> float:
    _, widest = text_metrics(el, None)
    return math.ceil(widest + padding(el)[0] + 6)


def apply_fit(cells: list[ET.Element], layers: set[str]) -> None:
    """Size the fit=1 / fit=width cells and move everything below a grown or shrunk row."""
    top = [c for c in cells if not is_edge(c) and mxcell(c).get("parent") in layers]
    orig = {id(c): geo_box(c) for c in top}
    fit_rows: list[list[ET.Element]] = []
    for c in sorted((c for c in cells if c.get("fit")), key=lambda c: geo_box(c)[1]):
        mode = c.attrib.pop("fit")
        x, y, w, h = geo_box(c)
        if mode == "width":
            set_box(c, x, y, fit_width(c), h)
            continue
        c.set("_need", str(max(float(c.attrib.pop("min_height", 0)), fit_height(c))))
        if fit_rows and abs(geo_box(fit_rows[-1][0])[1] - y) <= 3:
            fit_rows[-1].append(c)
        else:
            fit_rows.append([c])
    deltas = []   # (row top, old row bottom, change), in template coordinates
    for row in fit_rows:
        y0 = geo_box(row[0])[1]
        old = max(geo_box(c)[3] for c in row)
        new = max(float(c.attrib.pop("_need")) for c in row)
        for c in row:
            x, y, w, _ = geo_box(c)
            set_box(c, x, y, w, new)
        deltas.append((y0, y0 + old, new - old))
    rows_cells = {id(c) for row in fit_rows for c in row}
    for c in top:
        x, y, w, h = orig[id(c)]
        shift = sum(d for _, bottom, d in deltas if y >= bottom - 1)
        grow = 0.0 if id(c) in rows_cells else \
            sum(d for t, bottom, d in deltas if t > y + 1 and bottom <= y + h + 1)
        if shift or grow:
            _, _, cw, ch = geo_box(c)
            set_box(c, x, y + shift, cw, ch + grow)


# ----------------------------------------------------------------------------- symbols
class Symbol:
    def __init__(self, el: ET.Element):
        self.el = el
        self.name = el.get("symbol")
        self.anchor = el.get("anchor", "center")
        self.default_label = el.get("default_label", "")
        self.is_edge = is_edge(el)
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
    return {el.get("symbol"): Symbol(el) for el in root.iter("object") if el.get("symbol")}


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


def fill_tokens(text: str, values: dict, used: set[str], where: str) -> str:
    def sub(m: re.Match) -> str:
        key = m.group(1)
        if key not in values or key in STRUCTURAL_KEYS:
            raise BuildError(f"{where}: the template uses {{{{{key}}}}} but there is no '{key}' value")
        used.add(key)
        return fmt(values[key])
    return TOKEN.sub(sub, text)


def fill_all(cells: list[ET.Element], values: dict, used: set[str], where: str) -> None:
    for c in cells:
        attr = label_attr(c)
        if c.get(attr):
            c.set(attr, fill_tokens(c.get(attr), values, used, where))


# ----------------------------------------------------------------------------- id check
ID = re.compile(r"(?<![\w-])(LO\d+|S\d{2}|M\d{2}|F\d{2}|Q\d+|D\d+|T-[A-Z]\d{2}"
                r"|AST(?:3D|ANIM|VFX|SFX|VO|UI|MUS)-\d{3})(?![\w-])")
ASSET_ROW = re.compile(r"^\|\s*(AST[A-Z0-9]+-\d{3})\s*\|\s*([^|]+?)\s*\|", re.M)


def load_assets(path: Path) -> dict[str, str]:
    """Asset id -> name, from the tables in docs/asset-list.md."""
    return dict(ASSET_ROW.findall(path.read_text(encoding="utf-8"))) if path.exists() else {}


ASSETS: dict[str, str] = {}


def bare_ids(text: str) -> list[str]:
    """Ids in a text that are not followed by a name (a space and a letter)."""
    plain = html.unescape(re.sub(r"<[^>]+>", "", text))
    return [m.group(1) for m in ID.finditer(plain)
            if not re.match(r" +[^\W\d_]", plain[m.end():])]


def asset_problems(text: str) -> list[str]:
    """Asset ids that are not in the asset list, or not followed by the list's name."""
    plain = html.unescape(re.sub(r"<[^>]+>", "", text))
    out = []
    for m in ID.finditer(plain):
        aid = m.group(1)
        if not aid.startswith("AST"):
            continue
        if aid not in ASSETS:
            out.append(f"{aid} is not in {ASSET_LIST.relative_to(REPO)}")
        elif not plain[m.end():].lstrip(" ").startswith(ASSETS[aid]):
            out.append(f"{aid} should be followed by its name '{ASSETS[aid]}'")
    return out


def check_ids(values: dict, where: str) -> None:
    for key, value in values.items():
        if key == "id" or key in STRUCTURAL_KEYS:
            continue
        for text in value if isinstance(value, list) else [value]:
            if isinstance(text, str):
                for i in bare_ids(text):
                    print(f"  warning: {where} '{key}': {i} has no name after it", file=sys.stderr)
                for problem in asset_problems(text):
                    print(f"  warning: {where} '{key}': {problem}", file=sys.stderr)


# ----------------------------------------------------------------------------- images
_image_cache: dict[Path, tuple[str, int, int]] = {}


def embed_image(path: Path, tmp: Path) -> tuple[str, int, int]:
    """(base64 JPEG, width, height) for an image, resized to FPV_MAX_WIDTH with sips."""
    if path in _image_cache:
        return _image_cache[path]
    if not path.exists():
        raise BuildError(f"image not found: {path}")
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


def fpv_cells(slot: ET.Element, beat: dict, symbols: dict[str, Symbol], base: Path,
              tmp: Path) -> list[ET.Element]:
    """Image fitted into the slot, plus highlight outlines, callouts and arrows."""
    sx, sy, sw, sh = geo_box(slot)
    parent = mxcell(slot).get("parent", "1")
    image = beat.get("image")
    if not image:
        shot = beat.get("shot")
        slot.set("label", "<b>No image yet</b>" + (f"<br><br><i>Planned shot:</i> {shot}" if shot else ""))
        style_set(slot, "whiteSpace", "wrap")
        style_set(slot, "html", "1")
        style_set(slot, "spacing", "24")
        return []
    slot.set("label", "")
    data, iw, ih = embed_image((base / image).resolve(), tmp)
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
            # Sized to its text, and kept inside the image.
            set_box(callout, 0, 0, proto.w, proto.h)
            cw = min(fit_width(callout), w - 8)
            set_box(callout, 0, 0, cw, proto.h)
            ch = max(proto.h, fit_height(callout))
            cx = x + hl.get("callout_x", hl["x"] + hl["w"] + 0.05) * w
            cy = y + hl.get("callout_y", hl["y"]) * h
            set_box(callout, min(max(cx, x + 4), x + w - cw - 4), min(max(cy, y + 4), y + h - ch - 4), cw, ch)
            mxcell(callout).set("parent", parent)
            cells.append(callout)
            if "fpv_arrow" in symbols:
                cells.append(link(symbols["fpv_arrow"], callout, outline, parent))
    return cells


def link(sym: Symbol, src: ET.Element, dst: ET.Element, parent: str) -> ET.Element:
    """An edge clone joining two cells (ids resolved later by assign_ids / resolve_pairs)."""
    edge = sym.clone("")
    cell = mxcell(edge)
    cell.set("parent", parent)
    edge.set("_pair", f"{id(src)}:{id(dst)}")
    for p in list(geometry(edge)):
        geometry(edge).remove(p)
    return edge


# ----------------------------------------------------------------------------- minimap
LABEL_POS = {   # minimap item label_pos -> draw.io label placement
    "right": {"labelPosition": "right", "verticalLabelPosition": "middle", "align": "left", "verticalAlign": "middle"},
    "left": {"labelPosition": "left", "verticalLabelPosition": "middle", "align": "right", "verticalAlign": "middle"},
    "top": {"labelPosition": "center", "verticalLabelPosition": "top", "align": "center", "verticalAlign": "bottom"},
    "bottom": {"labelPosition": "center", "verticalLabelPosition": "bottom", "align": "center", "verticalAlign": "top"},
}


def minimap_items(beat: dict, scene: list[dict], sets: dict[str, list[dict]]) -> list[dict]:
    """Scene items, then the named sets the beat uses (in order), then the beat's own items."""
    items = list(scene)
    for name in beat.get("minimap_use", []):
        if name not in sets:
            raise BuildError(f"beat {beat['id']}: minimap_use names an unknown set '{name}' "
                             f"(have: {', '.join(sorted(sets))})")
        items += sets[name]
    return items + beat.get("minimap", [])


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
        if "label_pos" in it:
            if it["label_pos"] not in LABEL_POS:
                raise BuildError(f"beat {beat_id} minimap item {n}: label_pos must be one of "
                                 f"{', '.join(LABEL_POS)}")
            for key, value in LABEL_POS[it["label_pos"]].items():
                style_set(el, key, value)
        if k != 1:
            fs = style_get(el, "fontSize")
            style_set(el, "fontSize", f"{max(7.0, float(fs or 11) * k):.1f}")
        mxcell(el).set("parent", parent)
        cells.append(el)
    return cells


# ----------------------------------------------------------------------------- frames
def resolve_pairs(cells: list[ET.Element], known: list[ET.Element]) -> None:
    by_py_id = {id(c): c for c in known}
    for c in cells:
        pair = c.attrib.pop("_pair", None)
        if pair:
            src, dst = (by_py_id[int(p)] for p in pair.split(":"))
            mxcell(c).set("source", src.get("id"))
            mxcell(c).set("target", dst.get("id"))


def assign_ids(cells: list[ET.Element], prefix: str) -> None:
    """Prefix every id (and the references to it) so each frame has its own ids."""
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
    resolve_pairs(cells, cells)


class Frame:
    def __init__(self, beat: dict, cells: list[ET.Element], bg: ET.Element, used: set[str]):
        self.beat, self.cells, self.bg, self.used = beat, cells, bg, used

    @property
    def size(self) -> tuple[float, float]:
        return geo_box(self.bg)[2:]

    def place(self, x: float, y: float, layer: str) -> None:
        _, _, w, h = geo_box(self.bg)
        set_box(self.bg, x, y, w, h)
        mxcell(self.bg).set("parent", layer)


def build_frame(frame_root: ET.Element, beat: dict, scene: list[dict], sets: dict[str, list[dict]],
                size_m: float, symbols: dict[str, Symbol], base: Path, tmp: Path) -> Frame:
    cells, layers = page_cells(frame_root)
    used: set[str] = set()
    fill_all(cells, beat, used, f"beat {beat['id']}")
    apply_fit(cells, layers)
    bg = next((c for c in cells if c.get("slot") == "frame"), None)
    if bg is None:
        raise BuildError("the frame page needs a background cell with data slot=frame")
    out: list[ET.Element] = []
    for c in cells:
        out.append(c)
        slot = c.attrib.pop("slot", None)
        if slot == "fpv_image":
            out.extend(fpv_cells(c, beat, symbols, base, tmp))
        elif slot == "minimap":
            out.extend(minimap_cells(c, minimap_items(beat, scene, sets), size_m, symbols, beat["id"]))
    # Everything on the frame page becomes a child of the background, in coordinates relative to it.
    bx, by, _, _ = geo_box(bg)
    for c in out:
        if c is bg or mxcell(c).get("parent") not in layers:
            continue
        mxcell(c).set("parent", bg.get("id"))
        if not is_edge(c):
            move(c, -bx, -by)
    out.remove(bg)
    out.insert(0, bg)
    assign_ids(out, f"{beat['id']}-")
    return Frame(beat, out, bg, used)


# ----------------------------------------------------------------------------- board
def bbox(boxes: list[tuple[float, float, float, float]]) -> tuple[float, float, float, float]:
    return (min(b[0] for b in boxes), min(b[1] for b in boxes),
            max(b[0] + b[2] for b in boxes), max(b[1] + b[3] for b in boxes))


def decision_notes(frames_by_row: list[list[Frame]], row_tops: list[float], row_gap: float,
                   board_box: tuple[float, float, float, float],
                   symbols: dict[str, Symbol]) -> list[ET.Element]:
    """Open-decision notes outside the board, each joined to its frame. A middle-row note's
    connector runs through the gap above its row, so it never crosses other frames."""
    left, top, right, bottom = board_box
    side_y = {"left": top, "right": top}
    cells = []
    last = len(frames_by_row) - 1
    for r, row in enumerate(frames_by_row):
        for i, fr in enumerate(row):
            if not fr.beat.get("open_decisions"):
                continue
            where = f"beat {fr.beat['id']} open decisions"
            sym = need(symbols, "decision_note", where)
            note = sym.clone()
            note.set("label", fill_tokens(note.get("label", ""), fr.beat, fr.used, where))
            mxcell(note).set("parent", NOTES_LAYER)
            set_box(note, 0, 0, sym.w, sym.h)
            h = max(sym.h, fit_height(note))
            fx, fy, fw, fh = geo_box(fr.bg)
            route = []
            if r == 0:
                x, y = fx, top - NOTE_GAP - h
            elif r == last:
                x, y = fx, bottom + NOTE_GAP
            else:
                side = "left" if i < len(row) / 2 else "right"
                x = left - NOTE_GAP - sym.w if side == "left" else right + NOTE_GAP
                y = max(fy, side_y[side])
                side_y[side] = y + h + 16
                lane_x = left - NOTE_GAP / 2 if side == "left" else right + NOTE_GAP / 2
                lane_y = row_tops[r] - row_gap / 2
                route = [(lane_x, y + h / 2), (lane_x, lane_y), (fx + fw / 2, lane_y)]
            set_box(note, x, y, sym.w, h)
            note.set("id", f"note-{fr.beat['id']}")
            cells.append(note)
            if "decision_link" in symbols:
                edge = link(symbols["decision_link"], note, fr.bg, NOTES_LAYER)
                edge.set("id", f"link-{fr.beat['id']}")
                if route:
                    pts = ET.SubElement(geometry(edge), "Array", {"as": "points"})
                    for px, py in route:
                        ET.SubElement(pts, "mxPoint", {"x": f"{px:g}", "y": f"{py:g}"})
                cells.append(edge)
    return cells


def build_board(pages: dict[str, ET.Element], frames: list[Frame], meta: dict,
                symbols: dict[str, Symbol]) -> tuple[ET.Element, tuple[float, float, float, float]]:
    root = ET.Element("root")
    ET.SubElement(root, "mxCell", {"id": "0"})
    ET.SubElement(root, "mxCell", {"id": "1", "value": "Storyboard", "parent": "0"})
    main: list[ET.Element] = []
    gx = gy = 0.0
    col_gap, row_gap = 40.0, 60.0
    if "board" in pages:
        cells, layers = page_cells(pages["board"])
        fill_all(cells, meta, set(), "board page")
        apply_fit(cells, layers)
        for c in cells:
            if mxcell(c).get("parent") in layers:
                mxcell(c).set("parent", "1")
        grid = next((c for c in cells if c.get("slot") == "grid"), None)
        if grid is not None:
            gx, gy, _, _ = geo_box(grid)
            col_gap = float(grid.get("col_gap", col_gap))
            row_gap = float(grid.get("row_gap", row_gap))
            cells.remove(grid)
        main.extend(cells)
        assign_ids(main, "board-")

    rows: dict[str, list[Frame]] = {}
    for fr in frames:
        rows.setdefault(str(fr.beat.get("phase", "")), []).append(fr)
    label_sym = symbols.get("phase_label")
    y = gy
    row_tops = []
    for n, (phase, row) in enumerate(rows.items()):
        row_tops.append(y)
        if label_sym and phase:
            lab = label_sym.clone(phase)
            set_box(lab, gx, y, label_sym.w, label_sym.h)
            mxcell(lab).set("parent", "1")
            lab.set("id", f"phase-{n + 1}")
            main.append(lab)
            y += label_sym.h + 6
        x = gx
        for fr in row:
            fr.place(x, y, "1")
            x += fr.size[0] + col_gap
        y += max(fr.size[1] for fr in row) + row_gap
    for fr in frames:
        main.extend(fr.cells)

    tops = [c for c in main if mxcell(c).get("parent") == "1" and not is_edge(c)]
    board_box = bbox([geo_box(c) for c in tops])
    notes = decision_notes(list(rows.values()), row_tops, row_gap, board_box, symbols)
    resolve_pairs(notes, notes + [fr.bg for fr in frames])
    root.extend(main)
    if notes:
        ET.SubElement(root, "mxCell", {"id": NOTES_LAYER, "value": "Open decisions", "parent": "0"})
        root.extend(notes)
    all_box = bbox([geo_box(c) for c in tops + [n for n in notes if not is_edge(n)]])
    return root, all_box


def readme_root(beats: list[dict], storyboard: str, beats_path: Path) -> ET.Element:
    root = ET.Element("root")
    ET.SubElement(root, "mxCell", {"id": "0"})
    ET.SubElement(root, "mxCell", {"id": "1", "parent": "0"})
    rows = "".join(f"<br>• <b>{b['id']}</b> · {b['title']}" for b in beats)
    text = (f"<font style='font-size:28px'><b>{storyboard}</b></font><br><br>"
            "<b>GENERATED FILE · do not edit.</b> Changes made here are lost on the next build.<br><br>"
            "• Layout and look: edit <i>docs/storyboard/frame-template.drawio</i><br>"
            f"• Frame content: edit <i>{beats_path.name}</i><br>"
            "• Rebuild + export the PDF: <i>python3 tools/storyboard/build_storyboard.py</i><br>"
            "• Open decisions are on the layer <i>Open decisions</i> (View → Layers): hide it to see "
            "the board without them.<br><br>"
            f"<b>Frames ({len(beats)})</b>{rows}")
    cell = ET.SubElement(root, "mxCell", {
        "id": "readme", "value": text, "vertex": "1", "parent": "1",
        "style": "rounded=1;arcSize=2;whiteSpace=wrap;html=1;align=left;verticalAlign=top;spacing=20;"
                 "fillColor=#FEF3C7;strokeColor=#D97706;fontFamily=Helvetica;fontSize=14;"})
    ET.SubElement(cell, "mxGeometry", {"x": "0", "y": "0", "width": "900",
                                       "height": str(340 + 22 * len(beats)), "as": "geometry"})
    return root


def diagram(name: str, root: ET.Element, page_w: float, page_h: float) -> ET.Element:
    d = ET.Element("diagram", {"id": re.sub(r"\W+", "-", name), "name": name})
    model = ET.SubElement(d, "mxGraphModel", {"grid": "1", "gridSize": "10", "guides": "1", "page": "1",
                                              "pageWidth": str(math.ceil(page_w)),
                                              "pageHeight": str(math.ceil(page_h)),
                                              "math": "0", "shadow": "0"})
    model.append(root)
    return d


def write_drawio(path: Path, diagrams: list[ET.Element]) -> None:
    mxfile = ET.Element("mxfile", {"host": "build_storyboard.py", "type": "device"})
    mxfile.extend(diagrams)
    ET.indent(mxfile, space="  ")
    path.write_text(ET.tostring(mxfile, encoding="unicode") + "\n", encoding="utf-8")


# ----------------------------------------------------------------------------- export
def drawio_cli() -> str:
    for cand in (shutil.which("drawio"), "/Applications/draw.io.app/Contents/MacOS/draw.io"):
        if cand and Path(cand).exists():
            return cand
    raise BuildError("draw.io CLI not found (brew install --cask drawio)")


def export_pdf(src: Path, page_index: int, out: Path) -> None:
    """One page of a .drawio file as a PDF cropped to the diagram. page_index is 1-based."""
    cmd = [drawio_cli(), "-x", "-f", "pdf", "--crop", "-b", "10", "-p", str(page_index), "-o", str(out), str(src)]
    res = subprocess.run(cmd, capture_output=True, text=True)
    noise = ("rendezvous", "shared_memory", "Failed to", "GPU", "gpu_", "task_policy_set")
    errors = [l for l in (res.stderr + res.stdout).splitlines()
              if l.strip() and not any(n in l for n in noise) and "->" not in l]
    if res.returncode != 0 or not out.exists():
        raise BuildError(f"PDF export of page {page_index} failed:\n" + "\n".join(errors))
    print(f"exported {out}")


# ----------------------------------------------------------------------------- main
def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--no-export", action="store_true", help="build storyboard.drawio, export nothing")
    ap.add_argument("--beats", type=Path, default=BEATS, help="beat data (default: docs/storyboard/beats.toml)")
    ap.add_argument("--out", type=Path, default=OUT, help="output .drawio (the PDF goes next to it, in export/)")
    args = ap.parse_args()

    beats_path, out = args.beats.resolve(), args.out.resolve()
    data = tomllib.loads(beats_path.read_text(encoding="utf-8"))
    meta = data.get("meta", {})
    mm = data.get("minimap", {})
    size_m, scene, sets = float(mm.get("size_m", 12)), mm.get("scene", []), mm.get("sets", {})
    # [meta] values are defaults for every beat (a beat can override them).
    beats = [{**meta, "minimap_m": f"{size_m:g}", **b} for b in data.get("beat", [])]
    if not beats:
        raise BuildError(f"{beats_path.name} has no [[beat]] entries")
    for b in beats:
        for k in ("id", "title"):
            if k not in b:
                raise BuildError(f"a beat is missing '{k}'")
    ids = [b["id"] for b in beats]
    if len(set(ids)) != len(ids):
        raise BuildError(f"duplicate beat ids in {beats_path.name}")
    storyboard = meta.get("storyboard", "Storyboard")
    board_values = {**meta, "frame_count": len(beats)}
    ASSETS.update(load_assets(ASSET_LIST))
    check_ids(meta, "[meta]")
    for b in beats:
        check_ids({k: v for k, v in b.items() if k not in meta or v != meta[k]}, f"beat {b['id']}")

    pages = load_template(TEMPLATE)
    symbols = load_symbols(pages["symbols"])
    with tempfile.TemporaryDirectory() as tmp:
        frames = [build_frame(pages["frame"], b, scene, sets, size_m, symbols, beats_path.parent, Path(tmp))
                  for b in beats]
        board, (x0, y0, x1, y1) = build_board(pages, frames, board_values, symbols)
    for fr in frames:
        unused = set(fr.beat) - fr.used - STRUCTURAL_KEYS - set(meta) - {"id", "minimap_m"}
        if unused:
            print(f"  note: beat {fr.beat['id']} has values the template does not show: "
                  f"{', '.join(sorted(unused))}", file=sys.stderr)
    write_drawio(out, [diagram("Storyboard", board, x1 - x0 + 40, y1 - y0 + 40),
                       diagram("README", readme_root(beats, storyboard, beats_path), 1000, 600)])
    print(f"built {out}: board with {len(beats)} frame(s)")

    if args.no_export:
        return
    export_dir = out.parent / "export"
    export_dir.mkdir(parents=True, exist_ok=True)
    # One vector PDF of the whole board (page 1), open-decision notes included. Unlike PNG it has no
    # size limit, and text stays sharp at any zoom.
    export_pdf(out, 1, export_dir / f"{out.stem}.pdf")

if __name__ == "__main__":
    try:
        main()
    except BuildError as err:
        sys.exit(f"build failed: {err}")
