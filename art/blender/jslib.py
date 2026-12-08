"""Shared helpers for the procedural asset scripts (Blender 4.5 LTS, run headless).

Usage from a build script (any working directory):
    blender -b --factory-startup --python art/blender/build_battery.py

Conventions:
- Units are metres, at real-world scale.
- Each asset has one root empty at its origin. Interactive parts are separate child objects
  with their pivots where Unity needs them, and snap points are empties named Socket_*.
- The model is exported once, as FBX, straight into the Unity project
  (unity/Assets/Art/Models/<Asset>/). There is no second copy outside Unity. Unity imports
  FBX natively; glTF would need an extra package. Import settings for that folder are set by
  unity/Assets/Editor/ArtModelImportDefaults.cs.
- Preview renders and the triangle report go to art/previews/<asset>/, outside Unity, so the
  PNGs are not imported as textures.
"""
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

# ---------------------------------------------------------------- output locations

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
UNITY_MODELS = os.path.join(REPO_ROOT, "unity", "Assets", "Art", "Models")
PREVIEWS = os.path.join(REPO_ROOT, "art", "previews")


def output_dirs(asset, args):
    """(model_dir, preview_dir) for an asset; --out and --previews override them."""
    model_dir = os.path.abspath(args.get("out", os.path.join(UNITY_MODELS, asset)))
    preview_dir = os.path.abspath(args.get("previews", os.path.join(PREVIEWS, asset.lower())))
    os.makedirs(model_dir, exist_ok=True)
    os.makedirs(preview_dir, exist_ok=True)
    return model_dir, preview_dir


# ---------------------------------------------------------------- arguments / scene

def script_args():
    """Arguments after '--' on the Blender command line, as a dict of --key value."""
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = {}
    key = None
    for a in argv:
        if a.startswith("--"):
            key = a[2:]
            out[key] = True
        elif key:
            out[key] = a
            key = None
    return out


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.unit_settings.system = "METRIC"
    s.unit_settings.scale_length = 1.0


# ---------------------------------------------------------------- materials

def mat(name, rgb, metallic=0.0, roughness=0.5):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    m.diffuse_color = (*rgb, 1.0)  # viewport colour
    return m


# ---------------------------------------------------------------- primitives

def _link(obj):
    bpy.context.scene.collection.objects.link(obj)
    return obj


def _set_mat(obj, material):
    if material is not None:
        obj.data.materials.clear()
        obj.data.materials.append(material)


def box(name, size, loc=(0, 0, 0), material=None, bevel=0.0, segments=2):
    """Axis-aligned box. size = (x, y, z) full extents, loc = centre."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    bm.to_mesh(me)
    bm.free()
    obj = _link(bpy.data.objects.new(name, me))
    obj.location = loc
    _set_mat(obj, material)
    if bevel > 0:
        add_bevel(obj, bevel, segments)
    return obj


def cylinder(name, r_bottom, r_top, depth, loc=(0, 0, 0), rot=(0, 0, 0),
             verts=16, material=None, bevel=0.0, segments=1):
    """Cylinder or cone along local Z, centred on loc."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=verts,
                          radius1=r_bottom, radius2=r_top, depth=depth)
    bm.to_mesh(me)
    bm.free()
    obj = _link(bpy.data.objects.new(name, me))
    obj.location = loc
    obj.rotation_euler = rot
    _set_mat(obj, material)
    if bevel > 0:
        add_bevel(obj, bevel, segments)
    return obj


def prism_xz(name, profile, width, material=None, width_at=None, y_offset=0.0):
    """Extrude a closed side profile (list of (x, z), counter-clockwise) along Y.

    width_at(x) -> full width at that x, for tapering; defaults to a constant width.
    """
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    front, back = [], []
    for x, z in profile:
        w = (width_at(x) if width_at else width) / 2
        front.append(bm.verts.new((x, y_offset - w, z)))
        back.append(bm.verts.new((x, y_offset + w, z)))
    n = len(profile)
    bm.faces.new(front)
    bm.faces.new(list(reversed(back)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((front[i], back[i], back[j], front[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    obj = _link(bpy.data.objects.new(name, me))
    _set_mat(obj, material)
    return obj


def flat_text(name, body, size, loc, rot, material, extrude=0.0004, resolution=2):
    """Text converted to a low-resolution mesh (keeps triangle counts small)."""
    cu = bpy.data.curves.new(name, type="FONT")
    cu.body = body
    cu.size = size
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.extrude = extrude
    cu.resolution_u = resolution
    obj = _link(bpy.data.objects.new(name, cu))
    obj.location = loc
    obj.rotation_euler = rot
    obj.data.materials.append(material)
    to_mesh(obj)
    return obj


def empty(name, loc=(0, 0, 0), parent=None, size=0.01):
    obj = _link(bpy.data.objects.new(name, None))
    obj.empty_display_type = "PLAIN_AXES"
    obj.empty_display_size = size
    obj.location = loc
    if parent:
        parent_keep(obj, parent)
    return obj


# ---------------------------------------------------------------- modifiers / topology

def add_bevel(obj, width, segments=2, angle_deg=40):
    m = obj.modifiers.new("Bevel", "BEVEL")
    m.width = width
    m.segments = segments
    m.limit_method = "ANGLE"
    m.angle_limit = math.radians(angle_deg)
    m.miter_outer = "MITER_ARC"
    return m


def _activate(obj):
    for o in bpy.context.selected_objects:
        o.select_set(False)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj


def to_mesh(obj):
    _activate(obj)
    bpy.ops.object.convert(target="MESH")
    return bpy.context.view_layer.objects.active


def apply_all(obj):
    _activate(obj)
    for m in list(obj.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)


def join(objs, name):
    """Apply modifiers and transforms, then merge objects into one mesh."""
    for o in objs:
        apply_all(o)
    for o in bpy.context.selected_objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active
    obj.name = name
    obj.data.name = name
    return obj


def smooth_by_angle(obj, angle_deg=35):
    _activate(obj)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(angle_deg))


def set_origin(obj, point):
    """Move the object's origin (pivot) to a world-space point without moving the mesh."""
    point = Vector(point)
    offset = point - obj.matrix_world.translation
    obj.data.transform(Matrix.Translation(-offset))
    obj.location = obj.location + offset


def parent_keep(child, parent):
    # matrix_world is only refreshed on a depsgraph update; without this a parent that was
    # just moved (e.g. by set_origin) gives a stale inverse and the child lands in the wrong place.
    bpy.context.view_layer.update()
    child.parent = parent
    child.matrix_parent_inverse = parent.matrix_world.inverted()


def finish(obj, angle_deg=35):
    apply_all(obj)
    smooth_by_angle(obj, angle_deg)
    return obj


# ---------------------------------------------------------------- stats / export / preview

def hierarchy(root):
    return [root] + list(root.children_recursive)


def triangle_count(objs):
    dg = bpy.context.evaluated_depsgraph_get()
    total = 0
    per = {}
    for o in objs:
        if o.type != "MESH":
            continue
        me = o.evaluated_get(dg).to_mesh()
        me.calc_loop_triangles()
        per[o.name] = len(me.loop_triangles)
        total += per[o.name]
        o.evaluated_get(dg).to_mesh_clear()
    return total, per


def bounds(objs):
    pts = []
    for o in objs:
        if o.type == "MESH":
            pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


def export(root, out_dir, basename):
    os.makedirs(out_dir, exist_ok=True)
    objs = hierarchy(root)
    for o in bpy.context.selected_objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = root
    fbx = os.path.join(out_dir, basename + ".fbx")
    bpy.ops.export_scene.fbx(
        filepath=fbx, use_selection=True, object_types={"EMPTY", "MESH"},
        apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL",
        axis_forward="-Z", axis_up="Y", bake_space_transform=False,  # baking breaks child empties; tick "Bake Axis Conversion" in Unity instead
        mesh_smooth_type="FACE", add_leaf_bones=False, use_custom_props=False)
    return fbx


def write_report(root, out_dir, basename, extra=None):
    objs = hierarchy(root)
    tris, per = triangle_count(objs)
    lo, hi = bounds(objs)
    report = {
        "asset": basename,
        "triangles": tris,
        "triangles_per_object": per,
        "size_m": [round(hi.x - lo.x, 4), round(hi.y - lo.y, 4), round(hi.z - lo.z, 4)],
        "objects": [o.name for o in objs],
        "materials": sorted({s.material.name for o in objs if o.type == "MESH"
                             for s in o.material_slots if s.material}),
    }
    if extra:
        report.update(extra)
    with open(os.path.join(out_dir, basename + "_report.json"), "w") as f:
        json.dump(report, f, indent=2)
    print("REPORT", json.dumps(report))
    return report


def _look_at(cam, target):
    direction = Vector(target) - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def setup_studio():
    s = bpy.context.scene
    world = bpy.data.worlds.new("Studio")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.5, 0.52, 0.56, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.35
    s.world = world
    key = bpy.data.lights.new("Key", "AREA")
    key.energy = 45
    key.size = 1.2
    k = _link(bpy.data.objects.new("Key", key))
    k.location = (0.6, -0.8, 1.0)
    _look_at(k, (0, 0, 0.05))
    rim = bpy.data.lights.new("Rim", "AREA")
    rim.energy = 25
    rim.size = 1.0
    r = _link(bpy.data.objects.new("Rim", rim))
    r.location = (-0.7, 0.7, 0.6)
    _look_at(r, (0, 0, 0.05))


def render_views(objs, out_dir, basename, views, res=(900, 600)):
    """Render preview PNGs. views = list of (suffix, azimuth_deg, elevation_deg)."""
    s = bpy.context.scene
    lo, hi = bounds(objs)
    centre = (lo + hi) / 2
    radius = max((hi - lo).length / 2, 0.01)
    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_data.lens = 70
    cam = _link(bpy.data.objects.new("PreviewCam", cam_data))
    s.camera = cam
    s.render.resolution_x, s.render.resolution_y = res
    s.render.film_transparent = False
    try:
        s.render.engine = "BLENDER_EEVEE_NEXT"
    except TypeError:
        s.render.engine = "BLENDER_EEVEE"
    s.view_settings.view_transform = "Standard"
    dist = radius * cam_data.lens / 12 * 1.05  # 12 mm = half the sensor height at 3:2
    paths = []
    for suffix, az, el in views:
        a, e = math.radians(az), math.radians(el)
        cam.location = centre + Vector((math.cos(e) * math.sin(a), -math.cos(e) * math.cos(a), math.sin(e))) * dist
        _look_at(cam, centre)
        path = os.path.join(out_dir, f"{basename}_{suffix}.png")
        s.render.filepath = path
        bpy.ops.render.render(write_still=True)
        paths.append(path)
    bpy.data.objects.remove(cam)
    return paths
