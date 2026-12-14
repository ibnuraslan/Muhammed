"""Props test stills: builds every prop from 04_Props/props.py, lays them out as a prop sheet and renders
 (a) props_sheet.png        - all props, 960x540
 (b) axe_closeup.png        - extreme close-up of the axe blade with a raking light, 960x540
 (c) props_small.png        - the hand props (axe, hoods, rope, crown, torch, bell) closer, 960x540
Usage: python3 tools/props_check.py OUTDIR [sheet|closeup|small ...]"""
import os, sys, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
sys.path.insert(0, os.path.join(ROOT, "04_Props"))
out = sys.argv[1]
which = sys.argv[2:] or ["sheet", "closeup", "small", "wear"]
os.makedirs(out, exist_ok=True)
views = [v for v in which if v in ("sheet", "closeup", "small", "wear")]
if len(views) > 1:
    # one process per view (RAM on this shared machine is tight)
    import subprocess
    for v in views:
        extra = ["only_axe"] if v == "closeup" else []
        subprocess.run([sys.executable, os.path.abspath(__file__), out] + extra + [v], check=False)
    sys.exit(0)
if which == ["closeup"]:
    which = ["only_axe", "closeup"]
import bpy
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
import props
from look import toon, flat
from style import setup_look

setup_look(sc, test=True)
sc.render.resolution_x, sc.render.resolution_y = 960, 540
sc.render.resolution_percentage = 100
try:
    sc.eevee.taa_render_samples = 24
except Exception:
    pass
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.035, 0.045, 0.06, 1)
bg.inputs[1].default_value = 0.6


def sun(rot, e, col, name):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, "SUN"))
    sc.collection.objects.link(l)
    l.rotation_euler = [math.radians(a) for a in rot]
    l.data.energy = e
    l.data.color = col
    l.data.angle = math.radians(2)
    return l


def look_at(cam, pos, tgt):
    cam.location = pos
    cam.rotation_euler = (Vector(tgt) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()


cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
ground_mat = toon("Check_Ground", (0.045, 0.05, 0.06), (0.012, 0.015, 0.025), paint=0.2)
bpy.ops.mesh.primitive_plane_add(size=14)
ground = bpy.context.active_object
ground.data.materials.append(ground_mat)

built = {}


def place(o, loc, rz=0.0, rx=0.0, ry=0.0):
    o.location = loc
    o.rotation_euler = (math.radians(rx), math.radians(ry), math.radians(rz))
    return o


def build_all():
    P = props
    # back: big set pieces
    built["platform"] = place(P.make_platform(), (-0.2, 3.4, 0))
    built["block"] = place(P.make_block(), (0.0, 3.4, P.PLATFORM_H), rz=10)
    built["barrier"] = place(P.make_barrier(), (-3.6, 3.0, 0), rz=8)
    built["banner"] = place(P.make_banner((0.14, 0.03, 0.04), "cross"), (2.9, 4.6, 3.2))
    built["banner2"] = place(P.make_banner((0.03, 0.05, 0.10), "crown"), (4.0, 4.7, 3.2))
    built["spear"] = place(P.make_spear(), (2.0, 2.6, 0), ry=-4)
    built["spear2"] = place(P.make_spear(), (2.3, 2.8, 0), ry=3, rz=40)
    built["bell"] = place(P.make_bell(), (-2.2, 4.8, 2.5))
    # front: hand props on a low display shelf
    built["axe"] = place(P.make_axe(), (-1.0, 0.05, 0.02), rz=-8, ry=-10)
    built["hood"] = place(P.make_hood(), (-0.45, 0.0, 0.09), rz=-10)
    built["hood_held"] = place(P.make_hood_held(), (0.02, 0.0, 0.53), rz=15)
    built["rope"] = place(P.make_rope_restraints(), (0.40, -0.05, 0.045), rz=-15)
    built["crown"] = place(P.make_crown(), (0.74, 0.0, 0.0), rz=20)
    built["torch"] = place(P.make_torch(), (1.12, 0.25, 0.55))
    # a backing board for the torch to hang on
    bpy.ops.mesh.primitive_cube_add(size=1, location=(1.12, 0.27, 0.5))
    wall = bpy.context.active_object
    wall.scale = (0.4, 0.02, 1.0)
    wall.data.materials.append(ground_mat)
    built["wall"] = wall


def light_rig():
    sun((52, 0, 38), 3.2, (1.0, 0.82, 0.62), "key")
    sun((62, 0, -140), 1.6, (0.5, 0.65, 1.0), "fill")
    sun((100, 0, 175), 2.5, (0.85, 0.9, 1.0), "rim")


if "only_axe" in which:
    built["axe"] = props.make_axe()
else:
    build_all()

if "sheet" in which:
    lr = light_rig()
    cam.data.lens = 28
    look_at(cam, (0.3, -4.6, 2.9), (0.3, 1.9, 0.85))
    sc.render.filepath = os.path.join(out, "props_sheet.png")
    bpy.ops.render.render(write_still=True)

if "small" in which:
    if "sheet" not in which:
        light_rig()
    cam.data.lens = 36
    look_at(cam, (0.06, -2.9, 1.15), (0.06, 0.0, 0.42))
    sc.render.filepath = os.path.join(out, "props_small.png")
    bpy.ops.render.render(write_still=True)

if "wear" in which:
    light_rig()
    h = built["hood"]
    h.location = (-0.62, 3.05, props.PLATFORM_H + 0.09)
    h.rotation_euler = (0, 0, math.radians(-30))
    cam.data.lens = 50
    look_at(cam, (0.35, 1.45, 1.45), (-0.2, 3.35, 0.55))
    sc.render.filepath = os.path.join(out, "block_hood_wear.png")
    bpy.ops.render.render(write_still=True)

if "closeup" in which:
    for o in list(sc.objects):
        if o.type == "LIGHT":
            bpy.data.objects.remove(o)
    ax = built["axe"]
    ax.location = (0, 0, 0.0)
    ax.rotation_euler = (0, 0, 0)
    for k, o in built.items():
        if k != "axe":
            o.location.z -= 50
    ground.location.z = -0.5
    bpy.context.view_layer.update()
    head = bpy.data.objects["Axe_head"].matrix_world.translation
    # raking light: grazes across the blade face from the upper right, warm torch-like; cool sky fill
    sun((8, -78, 0), 4.0, (1.0, 0.78, 0.55), "rake")  # nearly parallel to the blade face
    sun((60, 0, -150), 1.3, (0.45, 0.6, 1.0), "fill")
    sun((115, 0, 20), 2.0, (0.75, 0.85, 1.0), "rim")
    k = sun((0, 0, 0), 1.6, (0.85, 0.92, 1.0), "kicker")   # mirror-angle kicker so the wet steel catches a highlight
    # aimed to mirror off the honed bevel (tilted ~10 deg toward the edge), so the face stays dark
    k.rotation_euler = Vector((0.52, -0.84, -0.14)).to_track_quat("Z", "Y").to_euler()
    k.data.angle = math.radians(5)
    k.data.diffuse_factor = 0.0      # highlight only: the painted steel picks it up through its glossy layer
    k.data.volume_factor = 0.0
    sc.render.resolution_x, sc.render.resolution_y = 540, 960     # vertical reel
    cam.data.lens = 100
    tgt = head + Vector((0.105, 0, -0.10))
    look_at(cam, tgt + Vector((-0.2, -1.17, 0.18)), tgt)
    cam.data.dof.use_dof = False
    sc.render.filepath = os.path.join(out, "axe_closeup.png")
    bpy.ops.render.render(write_still=True)
print("DONE")
