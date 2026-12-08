"""Procedural jump-lead clamp (heavy-duty "alligator" type, about 23 cm long).

Run:
    blender -b --factory-startup --python art/blender/build_clamp.py -- --color red   # and --color black

Hierarchy (pivots in brackets):
    Clamp_Red / Clamp_Black  root empty [hinge pin]
      Lever_Upper            copper jaw + plastic handle + cable boot [hinge pin]
        CableAttach          empty where the cable mesh/rope starts
      Lever_Lower            copper jaw + plastic handle [hinge pin]
      Pin                    hinge pin [hinge pin]
      Socket_Jaw             empty between the jaw tips: the point that snaps onto a terminal

To open the jaws in Unity, rotate Lever_Upper and Lever_Lower in opposite directions about
the pin axis (Blender Y). The levers are separate objects, so no rig or bones are needed.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jslib as js  # noqa: E402

args = js.script_args()
COLOR = args.get("color", "red").lower()
MODEL_DIR, PREVIEW_DIR = js.output_dirs("Clamp", args)  # both colours share one folder
NAME = "Clamp_" + COLOR.capitalize()
OPEN_DEG = float(args.get("open_preview_deg", 14))

js.reset_scene()

M_COPPER = js.mat("Clamp_Copper", (0.72, 0.42, 0.22), metallic=1.0, roughness=0.35)
M_STEEL = js.mat("Steel", (0.62, 0.63, 0.65), metallic=1.0, roughness=0.3)
M_PLASTIC = (js.mat("Plastic_Red", (0.62, 0.03, 0.03), roughness=0.45) if COLOR == "red"
             else js.mat("Plastic_Black", (0.018, 0.018, 0.02), roughness=0.5))

TIP_X, PIVOT_X, HANDLE_END = -0.088, 0.0, 0.118


def jaw_width(x):
    """The jaw narrows towards the tip: 16 mm at the tip, 28 mm from just before the pivot."""
    t = min(max((x - TIP_X) / (-0.01 - TIP_X), 0.0), 1.0)
    return 0.016 + t * 0.012


def lever(name, sign, teeth_offset, with_boot):
    """One half of the clamp. sign=+1 builds the upper lever, -1 mirrors it downwards."""
    def p(points):
        return [(x, sign * z) for x, z in points] if sign > 0 else [(x, -z) for x, z in reversed(points)]

    parts = []
    # Copper lever: jaw at the front, continues under the handle as the stamped arm.
    metal = js.prism_xz(name + "_Metal", p([(TIP_X, 0.0012), (0.03, 0.007), (0.03, 0.019), (-0.012, 0.0185), (TIP_X, 0.0078)]),
                        0.028, M_COPPER, width_at=jaw_width)
    js.add_bevel(metal, 0.0012, 2)
    parts.append(metal)

    # Teeth along the jaw's inner edge, offset between the two levers so they interlock.
    for i in range(6):
        x = TIP_X + 0.006 + teeth_offset + i * 0.0095
        z = 0.0012 + (x - TIP_X) / (0.03 - TIP_X) * (0.007 - 0.0012)
        tooth = js.prism_xz(f"{name}_Tooth{i}",
                            p([(x - 0.003, z + 0.0004), (x, z - 0.0017), (x + 0.003, z + 0.0004)]),
                            jaw_width(x) * 0.92, M_COPPER)
        parts.append(tooth)

    # Hinge ears: a disc each side of the pin. The lower lever's ears sit outside the upper's.
    ear_y = 0.0149 if sign > 0 else 0.0168
    for side in (-1, 1):
        parts.append(js.cylinder(f"{name}_Ear{side}", 0.0085, 0.0085, 0.0018, (PIVOT_X, side * ear_y, 0),
                                 (math.radians(90), 0, 0), verts=14, material=M_COPPER))

    # Plastic handle sleeve.
    handle = js.prism_xz(name + "_Handle", p([(0.010, 0.006), (HANDLE_END, 0.026), (HANDLE_END, 0.042), (0.010, 0.022)]),
                         0.031, M_PLASTIC)
    js.add_bevel(handle, 0.0045, 3, angle_deg=30)
    parts.append(handle)

    if with_boot:
        boot = js.cylinder(name + "_Boot", 0.0088, 0.0062, 0.03, (HANDLE_END + 0.012, 0, sign * 0.0335),
                           (0, math.radians(90), 0), verts=12, material=M_PLASTIC, bevel=0.001)
        parts.append(boot)

    obj = js.join(parts, name)
    js.finish(obj, 40)
    js.set_origin(obj, (PIVOT_X, 0, 0))
    return obj


upper = lever("Lever_Upper", +1, 0.0, with_boot=True)
lower = lever("Lever_Lower", -1, 0.00475, with_boot=False)

pin_parts = [js.cylinder("PinShaft", 0.0024, 0.0024, 0.038, (0, 0, 0), (math.radians(90), 0, 0), verts=10, material=M_STEEL)]
for side in (-1, 1):
    pin_parts.append(js.cylinder(f"PinHead{side}", 0.0036, 0.0036, 0.0016, (0, side * 0.0193, 0),
                                 (math.radians(90), 0, 0), verts=10, material=M_STEEL, bevel=0.0005))
pin = js.join(pin_parts, "Pin")
js.finish(pin, 50)
js.set_origin(pin, (0, 0, 0))

root = js.empty(NAME, (0, 0, 0), size=0.03)
for o in (upper, lower, pin):
    js.parent_keep(o, root)
js.empty("Socket_Jaw", (TIP_X + 0.02, 0, 0), parent=root)
js.empty("CableAttach", (HANDLE_END + 0.027, 0, 0.0335), parent=upper)

js.export(root, MODEL_DIR, NAME)
js.write_report(root, PREVIEW_DIR, NAME, {"budget_triangles": 1500})

js.setup_studio()
objs = js.hierarchy(root)
js.render_views(objs, PREVIEW_DIR, NAME, [("side", 0, 4), ("persp", 35, 32)])
# Preview of the opening motion (not exported): squeeze the handles, the jaws open.
upper.rotation_euler.y = math.radians(OPEN_DEG / 2)
lower.rotation_euler.y = -math.radians(OPEN_DEG / 2)
js.render_views(objs, PREVIEW_DIR, NAME, [("open", 25, 12)])
print("DONE", MODEL_DIR, PREVIEW_DIR)
