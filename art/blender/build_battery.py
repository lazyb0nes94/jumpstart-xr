"""Procedural 12 V car battery (roughly an L3/H6 size: 278 x 175 x 190 mm).

Run:
    blender -b --factory-startup --python art/blender/build_battery.py

Hierarchy (pivots in brackets):
    Battery                 root empty [bottom centre]
      Battery_Body          case, lid, label, "12V", +/- symbols, cell caps
      Terminal_Pos          red collar + lead post [base of post]   -> swap/tint for F01 corrosion
      Terminal_Neg          black collar + lead post [base of post]
      Socket_Pos/Socket_Neg empties where a clamp's jaw snaps on
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jslib as js  # noqa: E402

args = js.script_args()
MODEL_DIR, PREVIEW_DIR = js.output_dirs("Battery", args)
NAME = "Battery"

js.reset_scene()

# Materials: few and flat, so each one is a single Unity material.
M_CASE = js.mat("Battery_Case", (0.045, 0.047, 0.055), roughness=0.55)
M_LID = js.mat("Battery_Lid", (0.085, 0.088, 0.1), roughness=0.5)
M_LABEL = js.mat("Battery_Label", (0.04, 0.16, 0.5), roughness=0.4)
M_PRINT = js.mat("Print_White", (0.9, 0.9, 0.88), roughness=0.4)
M_LEAD = js.mat("Lead_Metal", (0.56, 0.57, 0.6), metallic=1.0, roughness=0.42)
M_RED = js.mat("Plastic_Red", (0.62, 0.03, 0.03), roughness=0.45)
M_BLACK = js.mat("Plastic_Black", (0.018, 0.018, 0.02), roughness=0.5)

L, D, H_BODY = 0.278, 0.175, 0.175
LID_H = 0.013
TOP = H_BODY + LID_H                     # 0.188

# ---------------------------------------------------------------- body
parts = [
    js.box("Case", (L, D, H_BODY), (0, 0, H_BODY / 2), M_CASE, bevel=0.004, segments=2),
    js.box("Lid", (L + 0.003, D + 0.003, LID_H), (0, 0, H_BODY + LID_H / 2), M_LID, bevel=0.003, segments=2),
    # Raised strip along the back of the lid (where real lids hide the vent channel).
    js.box("VentStrip", (L - 0.05, 0.03, 0.004), (0, 0.05, TOP + 0.002), M_LID, bevel=0.0015, segments=1),
    # Front label panel.
    js.box("Label", (0.19, 0.0012, 0.085), (0, -D / 2 - 0.0006, 0.105), M_LABEL),
]
# Six cell caps: a 12 V lead-acid battery is six 2.1 V cells in series.
for i in range(6):
    x = -0.1 + i * 0.04
    parts.append(js.cylinder(f"Cap{i}", 0.0085, 0.0085, 0.003, (x, 0.05, TOP + 0.0055),
                             verts=12, material=M_LID))

# "12V" on the label (S05: both batteries must be labelled 12 V).
parts.append(js.flat_text("Text12V", "12V", 0.05, (0, -D / 2 - 0.0013, 0.105),
                          (math.radians(90), 0, 0), M_PRINT, extrude=0.0003))

# + and - symbols, raised on the lid next to each terminal (symbol as well as colour).
TX, TY = 0.105, -0.05          # terminal positions: x = +/-TX, y = TY (front side)
SYM_Y = TY + 0.035
SYM, BAR, RAISE = 0.024, 0.0055, 0.0012
parts += [
    js.box("PlusH", (SYM, BAR, RAISE), (TX, SYM_Y, TOP + RAISE / 2), M_PRINT),
    js.box("PlusV", (BAR, SYM, RAISE), (TX, SYM_Y, TOP + RAISE / 2), M_PRINT),
    js.box("Minus", (SYM, BAR, RAISE), (-TX, SYM_Y, TOP + RAISE / 2), M_PRINT),
]
body = js.join(parts, "Battery_Body")
js.finish(body)


# ---------------------------------------------------------------- terminals
def terminal(name, x, collar_mat, r_bottom, r_top):
    """Tapered SAE-style post on a coloured collar. The + post is slightly thicker, as in reality."""
    collar = js.cylinder(name + "_Collar", 0.0145, 0.013, 0.005, (x, TY, TOP + 0.0025),
                         verts=20, material=collar_mat, bevel=0.0008)
    post = js.cylinder(name + "_Post", r_bottom, r_top, 0.019, (x, TY, TOP + 0.005 + 0.0095),
                       verts=16, material=M_LEAD, bevel=0.0008)
    obj = js.join([collar, post], name)
    js.finish(obj, 50)
    js.set_origin(obj, (x, TY, TOP))
    return obj


t_pos = terminal("Terminal_Pos", TX, M_RED, 0.0090, 0.0083)
t_neg = terminal("Terminal_Neg", -TX, M_BLACK, 0.0081, 0.0074)

# ---------------------------------------------------------------- hierarchy
root = js.empty(NAME, (0, 0, 0), size=0.05)
for o in (body, t_pos, t_neg):
    js.parent_keep(o, root)
js.empty("Socket_Pos", (TX, TY, TOP + 0.015), parent=t_pos)
js.empty("Socket_Neg", (-TX, TY, TOP + 0.015), parent=t_neg)

# ---------------------------------------------------------------- output
js.export(root, MODEL_DIR, NAME)
js.write_report(root, PREVIEW_DIR, NAME, {"budget_triangles": 2000})
js.setup_studio()
js.render_views(js.hierarchy(root), PREVIEW_DIR, NAME, [("front", 35, 28), ("top", 160, 55)])
print("DONE", MODEL_DIR, PREVIEW_DIR)
