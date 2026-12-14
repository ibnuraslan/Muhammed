"""Quick character check: builds one character and renders a portrait + full-body turnaround (test stills only).
Usage: python3 tools/char_sheet.py aldric OUTDIR"""
import os, sys, math, importlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
sys.path.insert(0, os.path.join(ROOT, "02_Characters"))
import bpy
from mathutils import Vector

name, out = sys.argv[1], sys.argv[2]
bpy.ops.wm.read_factory_settings(use_empty=True)
from look import toon
mod = importlib.import_module(name)
body, rig = mod.build()
if os.environ.get("PROBE"):
    print("VG", sorted(g.name for g in body.vertex_groups if "helper" in g.name or "eye" in g.name.lower())[:80])
    print("MODS", [(m.name, m.type, getattr(m, "vertex_group", None)) for m in body.modifiers])
    from bl_ext.user_default.mpfb.services.humanservice import HumanService as HS
    import inspect
    print("SIGCLO", inspect.signature(HS.add_mhclo_asset))
    print("RIG", rig.name if rig else None, len(rig.data.bones) if rig else 0)
    print("BONES", [bn.name for bn in rig.data.bones] if rig else None)
    sys.exit(0)
sc = bpy.context.scene
from style import setup_look
setup_look(sc, test=True)
sc.render.resolution_x, sc.render.resolution_y = 540, 960
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.06, 0.08, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.4
for rot, e, col in (((55, 0, 35), 3.0, (1, 0.8, 0.6)), ((60, 0, -140), 2.0, (0.5, 0.7, 1.0))):
    bpy.ops.object.light_add(type="SUN", rotation=[math.radians(a) for a in rot]); l = bpy.context.active_object
    l.data.energy = e; l.data.color = col
dg = bpy.context.evaluated_depsgraph_get()
be = body.evaluated_get(dg)
if os.environ.get("PROBE2"):
    for o in bpy.data.objects:
        if o.name.startswith("Aldric") and o.type == "MESH":
            oe = o.evaluated_get(dg)
            zs_ = [(oe.matrix_world @ v.co).z for v in oe.data.vertices]
            print("EVAL", o.name, "parent", o.parent.name if o.parent else None, "loc", tuple(round(x, 3) for x in o.matrix_world.translation), "z", round(min(zs_), 3), round(max(zs_), 3))
    r_ = bpy.data.objects.get("Aldric_rig")
    print("RIG", tuple(round(x, 3) for x in r_.matrix_world.translation), tuple(round(x, 3) for x in r_.scale), r_.data.pose_position)
    sys.exit(0)
zs = [ (be.matrix_world @ v.co).z for v in be.data.vertices ]
top = max(zs); print("HEIGHT_M", round(top - min(zs), 3))
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
os.makedirs(out, exist_ok=True)
shots = [("portrait", 85, (0.25, -1.2, top - 0.12), (0, 0, top - 0.14)),
         ("front", 35, (0, -4.6, top * 0.55), (0, 0, top * 0.5)),
         ("side", 35, (4.6, 0, top * 0.55), (0, 0, top * 0.5)),
         ("threequarter", 50, (-2.2, -3.0, top * 0.75), (0, 0, top * 0.55))]
for nm, lens, pos, look in shots:
    cam.data.lens = lens
    cam.location = pos
    d = Vector(look) - Vector(pos)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(out, f"{name}_{nm}.png")
    bpy.ops.render.render(write_still=True)
print("DONE")
