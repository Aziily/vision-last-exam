"""Build the editable staple instrument. Use blender -b --factory-startup."""

import argparse
import array
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / ".tmp" / "blender"
BOARD_Z = 124


def arguments():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    return parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])


def material(name, rgba, rough=0.42, metallic=0.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgba, 1)
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (*rgba, 1)
    shader.inputs["Roughness"].default_value = rough
    shader.inputs["Metallic"].default_value = metallic
    return mat


def timber(name, uv_scale, grain, tint):
    mat = material(name, tint, 0.64)
    tree = mat.node_tree
    nodes = tree.nodes
    shader = nodes["Principled BSDF"]
    tex = nodes.new("ShaderNodeTexCoord")
    mapping = nodes.new("ShaderNodeMapping")
    mapping.inputs["Rotation"].default_value[2] = grain
    mapping.inputs["Scale"].default_value = uv_scale
    tree.links.new(tex.outputs["Generated"], mapping.inputs["Vector"])
    for i, channel in enumerate(["diff", "rough", "nor_gl"]):
        node = nodes.new("ShaderNodeTexImage")
        path = ROOT / "public" / "materials" / f"{name}_{channel}_1k.jpg"
        node.image = bpy.data.images.load(str(path), check_existing=True)
        node.projection = "BOX"
        node.projection_blend = 0.17
        tree.links.new(mapping.outputs["Vector"], node.inputs["Vector"])
        node.location = (-630, 250 - i * 270)
        if channel == "diff":
            mix = nodes.new("ShaderNodeMixRGB")
            mix.blend_type = "MULTIPLY"
            mix.inputs[0].default_value = 1.0
            mix.inputs[2].default_value = (*tint, 1)
            tree.links.new(node.outputs["Color"], mix.inputs[1])
            tree.links.new(mix.outputs[0], shader.inputs["Base Color"])
        else:
            node.image.colorspace_settings.name = "Non-Color"
            if channel == "rough":
                tree.links.new(node.outputs["Color"], shader.inputs["Roughness"])
            else:
                normal = nodes.new("ShaderNodeNormalMap")
                normal.inputs["Strength"].default_value = 0.32
                tree.links.new(node.outputs["Color"], normal.inputs["Color"])
                tree.links.new(normal.outputs[0], shader.inputs["Normal"])
    mapping.location = (-910, 130)
    tex.location = (-1130, 150)
    return mat


def move(obj, collection):
    for group in list(obj.users_collection):
        group.objects.unlink(obj)
    collection.objects.link(obj)


def board(group, label, center, dimensions, mat, bevel):
    bpy.ops.mesh.primitive_cube_add(size=1, location=Vector(center) * 0.001)
    obj = bpy.context.object
    obj.name = label
    move(obj, group)
    obj.dimensions = Vector(dimensions) * 0.001
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    edge = obj.modifiers.new("Rounded edges", "BEVEL")
    edge.width = bevel * 0.001
    edge.segments = 4
    obj.modifiers.new("Face weighting", "WEIGHTED_NORMAL")
    obj.data.materials.append(mat)
    return obj


def make_box(group):
    maple = timber("white_maple_veneer", (0.64, 0.34, 0.32), math.pi / 2, (0.91, 0.74, 0.54))
    walnut = timber("walnut_veneer", (0.36, 0.16, 0.12), math.pi / 2, (0.91, 0.76, 0.68))
    table = timber("wood_table", (2.4, 1.9, 0.6), 0, (0.56, 0.47, 0.4))
    board(group, "Workbench", (0, 0, -18), (2200, 1800, 36), table, 3)
    board(group, "Backing plate", (0, 3 - BOARD_Z, 4), (317, 139, 6), walnut, 0.75)
    board(group, "Soundboard", (0, 4.5 - BOARD_Z, 97.8), (304, 128, 4), maple, 0.75)
    board(group, "Front bridge", (0, -46.5 - BOARD_Z, 103.9), (285, 17, 8.2), maple, 0.55)
    for sign in [-1, 1]:
        board(
            group, f"Rear bridge {sign}", (sign * 78, 10.6 - BOARD_Z, 105.35), (118, 58, 11.3), walnut, 0.76
        )
        board(group, f"Side {sign}", (sign * 147.5, 4.5 - BOARD_Z, 51.45), (8, 111, 88.9), maple, 1)
        board(group, f"Wall {sign}", (0, 4.5 - BOARD_Z + sign * 59.5, 51.45), (303, 8, 88.9), maple, 0.93)
    board(group, "Cavity floor", (0, 4.5 - BOARD_Z, 9), (294, 122, 4), maple, 0.5)


def make_tine(group, index, wire, table, events, steel):
    curve = bpy.data.curves.new(f"Tine {index + 1:02d}", "CURVE")
    curve.dimensions = "3D"
    curve.resolution_u = 1
    # A swept rectangular wire, using the same two section dimensions as the beam.
    section = bpy.data.curves.new(f"Section {index + 1:02d}", "CURVE")
    section.dimensions = "2D"
    rectangle = section.splines.new("POLY")
    rectangle.points.add(3)
    rectangle.use_cyclic_u = True
    a, b = 0.0005 * wire["width"], 0.0005 * wire["thickness"]
    for p, (x, y) in zip(rectangle.points, [(-a, -b), (a, -b), (a, b), (-a, b)], strict=True):
        p.co = (x, y, 0, 1)
    shape_obj = bpy.data.objects.new(section.name, section)
    bpy.data.collections["05   Steel sections"].objects.link(shape_obj)
    shape_obj.hide_render = True
    shape_obj.hide_set(True)
    curve.twist_mode = "MINIMUM"
    curve.bevel_mode = "OBJECT"
    curve.bevel_object = shape_obj
    curve.use_fill_caps = True
    profile = curve.splines.new("POLY")
    profile.points.add(3)
    forward = 0
    height = 0
    profile.points[0].co = (0, 0, 0, 1)
    legs = [(wire["shank"], 90), (wire["span"], wire["crownAngle"]), (wire["tip"], wire["tipAngle"])]
    for point, (length, angle) in zip(list(profile.points)[1:], legs, strict=True):
        height += length * math.sin(math.radians(angle))
        forward += length * math.cos(math.radians(angle))
        point.co = (0, -0.001 * forward, 0.001 * height, 1)
    obj = bpy.data.objects.new(curve.name, curve)
    group.objects.link(obj)
    obj.location = (0.001 * wire["x"], -0.001 * (BOARD_Z + wire["z"]), 0.001 * wire["y"])
    obj.rotation_euler.z = wire["yaw"]
    obj.data.materials.append(steel)
    obj["slot"] = index
    for k in ["compliance", "thickness", "width", "young", "density"]:
        obj[k] = float(wire[k])
    obj["frequencies_hz"] = table["frequencies"]
    obj["stiffness_n_per_mm"] = table["stiffness"]
    # A modal shape key leaves the four control points accessible in Edit Mode.
    obj.shape_key_add(name="Basis")
    key = obj.shape_key_add(name="Bend (mm)")
    key.slider_min = -3
    key.slider_max = 3
    for point, delta in zip(key.data, table["shape"][::6], strict=True):
        point.co.y -= delta["z"] * 0.001
        point.co.z += delta["y"] * 0.001
    values = [row[index] for row in events["offsets"]]
    for frame, v in enumerate(values):
        if any(abs(x) > 0.0001 for x in values[max(frame - 1, 0) : frame + 2]):
            key.value = v
            key.keyframe_insert(data_path="value", frame=events["frames"][frame])
    if curve.shape_keys.animation_data:
        set_linear(curve.shape_keys.animation_data.action)


def micro_detail(mat, scale, distance, strength):
    tree = mat.node_tree
    shader = tree.nodes["Principled BSDF"]
    noise = tree.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = 3
    noise.location = (-630, -225)
    bump = tree.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = strength
    bump.inputs["Distance"].default_value = distance
    bump.location = (-310, -250)
    tree.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    tree.links.new(bump.outputs["Normal"], shader.inputs["Normal"])


def hand_surface(obj):
    # The glTF vertex colors and nail relief are shared with the WebGL rig.
    mat = obj.active_material
    tree = mat.node_tree
    if "_NAIL" in obj.data.attributes:
        nail = tree.nodes.new("ShaderNodeAttribute")
        nail.attribute_name = "_NAIL"
        nail.location = (-550, 280)
        inv = tree.nodes.new("ShaderNodeMath")
        inv.operation = "MULTIPLY_ADD"
        inv.inputs[1].default_value = -0.31
        inv.inputs[2].default_value = 0.59
        inv.location = (-280, 280)
        tree.links.new(nail.outputs["Fac"], inv.inputs[0])
        tree.links.new(inv.outputs[0], tree.nodes["Principled BSDF"].inputs["Roughness"])
    micro_detail(mat, 227, 0.000085, 0.38)


def set_linear(action):
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    for point in curve.keyframe_points:
                        point.interpolation = "LINEAR"


def make_sleeves(group, knots):
    frames = len(knots)
    verts = array.array("f")
    count = 54 * 12
    with (CACHE / "sleeves.bin").open("rb") as handle:
        verts.fromfile(handle, frames * count * 3 * 2)
    cloth = material("Charcoal cotton", (0.028, 0.038, 0.062), 0.94)
    shader = cloth.node_tree.nodes["Principled BSDF"]
    shader.inputs["Sheen Weight"].default_value = 0.12
    micro_detail(cloth, 275, 0.00038, 0.54)

    def positions(f, side):
        offset = (f * 2 + side) * count * 3
        return verts[offset : offset + count * 3]

    for side in range(2):
        faces = []
        for i in range(53):
            for j in range(12):
                a = i * 12 + j
                b = i * 12 + (j + 1) % 12
                faces.append((a, b, b + 12, a + 12))
        mesh = bpy.data.meshes.new("Knit sleeve")
        pts = positions(0, side)
        mesh.from_pydata([pts[i : i + 3] for i in range(0, len(pts), 3)], [], faces)
        mesh.update()
        for poly in mesh.polygons:
            poly.use_smooth = True
        obj = bpy.data.objects.new(["Left cuff", "Right cuff"][side], mesh)
        group.objects.link(obj)
        obj.data.materials.append(cloth)
        sub = obj.modifiers.new("Cloth smoothing", "SUBSURF")
        sub.levels = 1
        sub.render_levels = 1
        obj.shape_key_add(name="Rest")
        keys = mesh.shape_keys
        keys.use_relative = False
        for f in range(1, frames):
            key = obj.shape_key_add(name=f"Pose {f:03d}", from_mix=False)
            key.data.foreach_set("co", positions(f, side))
        for i, frame in enumerate(knots):
            keys.eval_time = 10 * i
            keys.keyframe_insert(data_path="eval_time", frame=frame)
        set_linear(keys.animation_data.action)


def light(group, name, position, color, power, size):
    data = bpy.data.lights.new(name, "AREA")
    data.shape = "DISK"
    data.size = size
    data.energy = power
    data.color = color
    obj = bpy.data.objects.new(name, data)
    group.objects.link(obj)
    obj.location = position
    obj.rotation_euler = (Vector((0, -0.15, 0.1)) - obj.location).to_track_quat("-Z", "Y").to_euler()


def setup_camera(scene, group):
    camera = bpy.data.cameras.new("Overhead 40mm")
    obj = bpy.data.objects.new("Player camera", camera)
    group.objects.link(obj)
    obj.location = (0.008, -0.502, 0.338)
    obj.rotation_euler = (Vector((0, -0.184, 0.06)) - obj.location).to_track_quat("-Z", "Y").to_euler()
    camera.lens = 40
    camera.clip_start = 0.004
    camera.dof.use_dof = True
    camera.dof.focus_distance = (0.025**2 + 0.299**2 + 0.231**2) ** 0.5
    camera.dof.aperture_fstop = 15
    scene.camera = obj
    light(group, "Window", (-0.34, -0.34, 0.62), (1, 0.905, 0.80), 5.6, 0.235)
    light(group, "Fill", (0.45, -0.27, 0.33), (0.75, 0.86, 1), 1.8, 0.36)
    light(group, "Top light", (0.115, 0.31, 0.48), (1, 0.875, 0.68), 2.4, 0.225)
    scene.world = bpy.data.worlds.new("Warm studio")
    scene.world.color = (0.17, 0.19, 0.24)


def main():
    config = arguments()
    events = json.loads((CACHE / "events.json").read_text())
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.length_unit = "MILLIMETERS"
    scene.render.fps = events["fps"]
    scene.frame_start = 0
    scene.frame_end = events["frameCount"] - 1
    box = bpy.data.collections.new("01   Wooden resonator")
    steel = bpy.data.collections.new("02   Editable wires")
    performance = bpy.data.collections.new("03   Performance")
    photography = bpy.data.collections.new("04   Camera and lights")
    sections = bpy.data.collections.new("05   Steel sections")
    for group in [box, steel, performance, photography, sections]:
        scene.collection.children.link(group)
    make_box(box)
    mat = material("Zinc plated wire", (0.44, 0.49, 0.53), 0.25, 0.84)
    for i, (w, table) in enumerate(zip(events["geometry"], events["installed"], strict=True)):
        make_tine(steel, i, w, table, events, mat)
    bpy.ops.import_scene.gltf(filepath=str(CACHE / "hands.glb"))
    for obj in list(scene.collection.objects):
        move(obj, performance)
        if obj.type == "ARMATURE":
            obj.show_in_front = False
            obj.data.display_type = "STICK"
        if obj.type == "MESH":
            for m in obj.data.materials:
                node = m.node_tree.nodes["Principled BSDF"]
                node.inputs["Subsurface Weight"].default_value = 0.22
                node.inputs["Subsurface Scale"].default_value = 0.0016
                node.inputs["Roughness"].default_value = 0.61
            hand_surface(obj)
    make_sleeves(performance, events["frames"])
    setup_camera(scene, photography)
    scene.sequence_editor_create().strips.new_sound(
        "Physical rendering", str(CACHE / "performance.wav"), 1, 0
    )
    for i, n in enumerate(events["strokes"]):
        if not n["impact"]:
            continue
        frame = round((events["lead"] + n["at"] + n["impact"]["time"]) * events["fps"])
        scene.timeline_markers.new(f"{i + 1:02d}  {'LR'[n['hand']]}  tine {n['slot'] + 1}", frame=frame)
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 48
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.use_sequencer = False
    scene.render.use_motion_blur = True
    scene.render.motion_blur_shutter = 0.28
    scene.audio_volume = 1
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = "//render/frame_"
    scene.frame_set(81)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.overlay.show_overlays = False
                area.spaces.active.region_3d.view_perspective = "CAMERA"
                area.spaces.active.shading.color_type = "MATERIAL"
                area.spaces.active.clip_start = 0.002
    bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(config.output.resolve()), compress=True)


if __name__ == "__main__":
    main()
