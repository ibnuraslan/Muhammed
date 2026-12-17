"""Render a Tripo GLB: raw textures and studio painted look, front / 3-4 / side / face close-up.
Usage: python3 tools/tripo_check.py MODEL.glb OUTDIR [height_m]"""
import os, sys, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
import bpy
from mathutils import Vector
glb, out = sys.argv[1], sys.argv[2]
target_h = float(sys.argv[3]) if len(sys.argv) > 3 else None
yaw = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0   # degrees to turn the model so it faces -Y
os.makedirs(out, exist_ok=True)

def scene(painted):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=glb)
    objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    h = hi.z - lo.z
    s = (target_h / h) if target_h else 1.0
    root = bpy.data.objects.new("root", None); bpy.context.scene.collection.objects.link(root)
    for o in objs:
        if o.parent is None: o.parent = root
    root.scale = (s, s, s); root.location = (-(lo.x + hi.x) / 2 * s, -(lo.y + hi.y) / 2 * s, -lo.z * s)
    root.rotation_euler = (0, 0, math.radians(yaw))
    bpy.context.view_layer.update()
    H = h * s
    sc = bpy.context.scene
    if painted:
        from style import setup_look
        from look import toon
        setup_look(sc, test=True)
        # route each material's base colour texture into the painted ramp: multiply texture by toon light bands
        for m in bpy.data.materials:
            if not m.use_nodes: continue
            nt = m.node_tree
            tex = next((n for n in nt.nodes if n.bl_idname == "ShaderNodeTexImage"), None)
            out_n = next((n for n in nt.nodes if n.bl_idname == "ShaderNodeOutputMaterial"), None)
            if not tex or not out_n: continue
            d = nt.nodes.new("ShaderNodeBsdfDiffuse"); s2r = nt.nodes.new("ShaderNodeShaderToRGB")
            nt.links.new(d.outputs[0], s2r.inputs[0])
            bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(s2r.outputs[0], bw.inputs[0])
            ramp = nt.nodes.new("ShaderNodeValToRGB"); cr = ramp.color_ramp; cr.interpolation = "EASE"
            cr.elements[0].position = 0.08; cr.elements[0].color = (0.30, 0.24, 0.30, 1)
            cr.elements[1].position = 0.22; cr.elements[1].color = (1, 1, 1, 1)
            e = cr.elements.new(0.85); e.color = (1.12, 1.08, 1.0, 1)
            nt.links.new(bw.outputs[0], ramp.inputs[0])
            mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs["Factor"].default_value = 1
            nt.links.new(tex.outputs["Color"], mul.inputs["A"]); nt.links.new(ramp.outputs["Color"], mul.inputs["B"])
            em = nt.nodes.new("ShaderNodeEmission"); nt.links.new(mul.outputs["Result"], em.inputs["Color"])
            nt.links.new(em.outputs[0], out_n.inputs["Surface"])
    else:
        sc.render.engine = "BLENDER_EEVEE"
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.06, 0.065, 0.075, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    for rot, e, col in (((50, 0, 35), 3.2, (1, 0.86, 0.7)), ((65, 0, -145), 2.4, (0.55, 0.72, 1.0)), ((80, 0, 180), 1.2, (1, 1, 1))):
        bpy.ops.object.light_add(type="SUN", rotation=[math.radians(a) for a in rot]); l = bpy.context.active_object
        l.data.energy = e; l.data.color = col
    sc.render.resolution_x, sc.render.resolution_y = 540, 960
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
    return sc, cam, H

MODES = [m == "painted" for m in os.environ.get("MODES", "raw,painted").split(",")]
SHOTS = os.environ.get("SHOTS", "front,threequarter,side,face").split(",")
for painted in MODES:
    sc, cam, H = scene(painted)
    tag = "painted" if painted else "raw"
    for nm, lens, pos, look in (("front", 35, (0, -H * 2.4, H * 0.55), (0, 0, H * 0.5)),
                                ("threequarter", 50, (-H * 1.3, -H * 2.2, H * 0.7), (0, 0, H * 0.52)),
                                ("side", 35, (H * 2.4, 0, H * 0.55), (0, 0, H * 0.5)),
                                ("face", 85, (0.18 * H, -0.62 * H, 0.92 * H), (0, 0, 0.92 * H))):
        if nm not in SHOTS: continue
        cam.data.lens = lens; cam.location = pos
        cam.rotation_euler = (Vector(look) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(out, f"{tag}_{nm}.png")
        bpy.ops.render.render(write_still=True)
print("HEIGHT", round(H, 3), "DONE")
