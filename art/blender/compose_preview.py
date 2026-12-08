"""Fit check: load the exported FBX files and put the red clamp on the battery's + post.

Run (after build_battery.py and build_clamp.py for both colours):
    blender -b --factory-startup --python art/blender/compose_preview.py

Reads the models from unity/Assets/Art/Models (override with --models) and writes the renders
to art/previews/fitcheck (override with --out).

This only renders a preview. It checks that the scales match, that Socket_Jaw lands on
Socket_Pos, and that the jaw opening fits around the post.
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jslib as js  # noqa: E402

args = js.script_args()
MODELS = os.path.abspath(args.get("models", js.UNITY_MODELS))
OUT = os.path.abspath(args.get("out", os.path.join(js.PREVIEWS, "fitcheck")))
OPEN_DEG = float(args.get("open_deg", 14))

js.reset_scene()


def load(path):
    """Import one FBX; returns its objects by name, without Blender's .001 suffixes."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=path)
    return {o.name.split(".")[0]: o for o in set(bpy.data.objects) - before}


bat = load(os.path.join(MODELS, "Battery", "Battery.fbx"))
red = load(os.path.join(MODELS, "Clamp", "Clamp_Red.fbx"))
blk = load(os.path.join(MODELS, "Clamp", "Clamp_Black.fbx"))
bpy.context.view_layer.update()


def open_jaws(parts, deg):
    """Rotate the levers about the pin (the root's Y axis through its origin)."""
    root = parts[[n for n in parts if n.startswith("Clamp_")][0]]
    pivot = root.matrix_world.translation
    axis = root.matrix_world.to_3x3() @ Vector((0, 1, 0))
    for name, sign in (("Lever_Upper", 1), ("Lever_Lower", -1)):
        lever = parts[name]
        rot = Matrix.Translation(pivot) @ Matrix.Rotation(math.radians(sign * deg / 2), 4, axis) @ Matrix.Translation(-pivot)
        lever.matrix_world = rot @ lever.matrix_world
    return root


# Red clamp: jaws open just enough for the post, turned so they close horizontally around it,
# handles tilted up and pointing away from the battery.
red_root = open_jaws(red, OPEN_DEG)
red_root.rotation_euler = (math.radians(90), math.radians(-12), 0)
bpy.context.view_layer.update()
offset = bat["Socket_Pos"].matrix_world.translation - red["Socket_Jaw"].matrix_world.translation
red_root.location = red_root.location + offset

# Black clamp: lying on the ground in front of the battery.
blk_root = blk[[n for n in blk if n.startswith("Clamp_")][0]]
blk_root.rotation_euler = (math.radians(90), 0, math.radians(200))
blk_root.location = (-0.06, -0.19, 0.0205)

bpy.ops.mesh.primitive_plane_add(size=3, location=(0, 0, 0))
ground = bpy.context.active_object
ground.data.materials.append(js.mat("Ground", (0.32, 0.33, 0.35), roughness=0.8))

bpy.context.view_layer.update()
gap = (bat["Socket_Pos"].matrix_world.translation - red["Socket_Jaw"].matrix_world.translation).length
print("SOCKET_GAP_M", round(gap, 6))

js.setup_studio()
subjects = [o for o in bpy.data.objects if o.type == "MESH" and o is not ground]
os.makedirs(OUT, exist_ok=True)
js.render_views(subjects, OUT, "FitCheck", [("overview", 30, 30)])
# Close-up of the + terminal.
post = [o for o in subjects if o.name.startswith("Terminal_Pos")]
jaws = [red["Lever_Upper"], red["Lever_Lower"]]
js.render_views(post + jaws, OUT, "FitCheck", [("terminal", 20, 35)])
print("DONE", OUT)
