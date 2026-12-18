"""Face verification sheet for a rigged character (low-res EEVEE test stills only).
Usage: python3 tools/face_check.py NAME [OUTDIR] [--blend PATH] [--res 300] [--no-before] [--no-body]
Rows: BEFORE (raw Tripo, same lights) / AFTER front + 3/4 + body front + slow-walk frame |
      every expression preset (front, then 3/4) | 50 % in-betweens | visemes (front, then 3/4).
Uses tripo_rig.set_expression, so it works for MakeHuman heads (lib/mh_face.py) and the old Tripo face rig."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
sys.path.insert(0, os.path.join(ROOT, "02_Characters"))
import bpy
from mathutils import Vector
import tripo_rig as T
import mocap

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
name = args[0]
out = args[1] if len(args) > 1 and not args[1].startswith("--") else "/tmp/face_check"
blend = args[args.index("--blend") + 1] if "--blend" in args else os.path.join(ROOT, "02_Characters", "rigged", name + ".blend")
RES = int(args[args.index("--res") + 1]) if "--res" in args else 300
CLIPS = "/home/user/Muhammed/STUDIO/mocap/clips/"
os.makedirs(out, exist_ok=True)
tmp = os.path.join(out, "_face_" + name)
os.makedirs(tmp, exist_ok=True)
EXPR = ["neutral", "angry", "contempt", "sad", "smile", "fear", "determined", "blink",
        "look_L", "look_R", "look_up", "look_down"]
HALF = ["smile", "angry", "sad", "blink", "A", "O"]
VIS = ["rest", "A", "E", "I", "O", "U", "M", "F"]


def face_cam(F, view):
    hh = F["top"].z - F["chin"].z
    c = Vector((0, F["eye.L"].y, F["eye.L"].z * 0.6 + F["chin"].z * 0.4))
    off = {"f": Vector((0, -2.0, 0.03)), "34": Vector((-1.15, -1.65, 0.08))}[view]
    return c + off * hh, c


tiles = {}
if "--no-before" not in args:
    import tripo_pipeline as TP
    cfg = dict(TP.CHARACTERS[name])
    cfg.pop("mh_face", None)
    ctx = T.build_character(name, os.path.join(TP.TRIPO, name + ".glb"),
                            dict(cfg, sculpt=[], head_scale=1.0, leg_scale=1.0), None, stages=["body", "material"])
    ctx["mat"], _ = T.painted_material(ctx["obj"], ctx["img"])
    sc, cam = T.test_stage()
    for v in ("f", "34"):
        p, c = face_cam(ctx["F"], v)
        tiles["before_" + v] = T.shoot(sc, cam, f"{tmp}/before_{v}.png", p, c, 85, (RES, RES))

bpy.ops.wm.open_mainfile(filepath=blend)
rig = bpy.data.objects[name + "_rig"]
F = {k: (Vector(v) if hasattr(v, "__len__") and len(v) == 3 else v) for k, v in rig["face_lm"].to_dict().items()}
sc, cam = T.test_stage()
sc.render.fps = 24
table = __import__("mh_face").MH_EXPRESSIONS if rig.get("mh_face") else T.EXPRESSIONS


def shot(key, view):
    p, c = face_cam(F, view)
    bpy.context.view_layer.update()
    tiles[key + "_" + view] = T.shoot(sc, cam, f"{tmp}/{key}_{view}.png", p, c, 85, (RES, RES))


for e in EXPR + VIS:
    if e not in table and e not in T.EXPRESSIONS:
        continue
    T.set_expression(rig, e)
    for v in ("f", "34"):
        shot("x_" + e, v)
for e in HALF:
    T.set_expression(rig, None, **{k: 0.5 * x for k, x in table.get(e, {}).items()})
    shot("h_" + e, "f")
T.set_expression(rig, "neutral")
if "--no-body" not in args:
    H = max((rig.matrix_world @ v.co).z for v in bpy.data.objects[name].data.vertices)
    tiles["body"] = T.shoot(sc, cam, f"{tmp}/body.png", (0, -H * 2.0, H * 0.52), (0, 0, H * 0.5), 45, (RES, int(RES * 1.25)))
    src, _ = mocap.load_clip(CLIPS + "07_04-slow-walk_skeleton.glb")
    a = mocap.retarget(src, rig, start_frame=1, fps=24, src_range=(1.3, 1.6), in_place=True)
    rig.animation_data.action = a
    sc.frame_set(3)
    hp = rig.matrix_world @ rig.pose.bones["head"].head
    hh = F["top"].z - F["chin"].z
    tiles["walk"] = T.shoot(sc, cam, f"{tmp}/walk.png", (hp.x - 0.9, hp.y - 2.6, hp.z * 0.62), (hp.x, hp.y, hp.z * 0.55), 40,
                            (RES, int(RES * 1.25)))
    T.set_expression(rig, "smile")
    tiles["walk_face"] = T.shoot(sc, cam, f"{tmp}/walk_face.png", hp + Vector((-1.2, -1.9, 0.2)) * hh,
                                 hp + Vector((0, 0, 0.15 * hh)), 85, (RES, RES))

from PIL import Image, ImageDraw
rows = [[("before_f", "BEFORE"), ("before_34", "before 3/4"), ("x_neutral_f", "AFTER"), ("x_neutral_34", "after 3/4"),
         ("body", "body"), ("walk", "walk frame"), ("walk_face", "walk: head follows (smile)")],
        [("x_%s_f" % e, e) for e in EXPR], [("x_%s_34" % e, e + " 3/4") for e in EXPR],
        [("h_%s_f" % e, e + " 50%") for e in HALF],
        [("x_%s_f" % e, "viseme " + e) for e in VIS], [("x_%s_34" % e, "viseme %s 3/4" % e) for e in VIS]]
rows = [[(k, lab) for k, lab in r if k in tiles] for r in rows]
rows = [r for r in rows if r]
W = max(sum(Image.open(tiles[k]).width for k, _ in r) for r in rows)
Hs = [max(Image.open(tiles[k]).height for k, _ in r) for r in rows]
sheet = Image.new("RGB", (W, sum(Hs) + 30), (18, 18, 22))
d = ImageDraw.Draw(sheet)
d.text((8, 8), f"{name.upper()} - face check: MakeHuman animation head (EEVEE test stills, low res)", fill=(230, 230, 230))
y = 30
for r, h in zip(rows, Hs):
    x = 0
    for k, lab in r:
        im = Image.open(tiles[k]).convert("RGB")
        sheet.paste(im, (x, y))
        d.text((x + 5, y + 4), lab, fill=(255, 220, 120))
        x += im.width
    y += h
p = os.path.join(out, f"{name}_face_sheet.png")
sheet.save(p)
print("SHEET", p)
