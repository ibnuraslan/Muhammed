"""Verification sheet for a rigged Tripo character (low-res EEVEE test stills only).
Usage: python3 tools/tripo_rig_check.py NAME [OUTDIR] [--blend PATH] [--only face,hands,body,before] [--fs 240]
Rows: before/after face | front body, slow-walk mid-stride (front+side), sit (side), hands (relaxed/fist/point)
      | expressions (neutral, angry, sad, smile, blink, A, O, M).
--only renders a subset (tiles of the other sections are taken from earlier runs in OUTDIR/_NAME if present).
Characters with a cloth cage (tripo_rig.setup_cloth) are simulated with a pre-roll before the walk/sit stills."""
import os, sys, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
sys.path.insert(0, os.path.join(ROOT, "02_Characters"))
import bpy
from mathutils import Vector
import tripo_rig as T
import mocap

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
name = args[0]
out = args[1] if len(args) > 1 and not args[1].startswith("--") else "/tmp/claude-0/s/815176734357/scratchpad/charpipe2/sheets"
blend = args[args.index("--blend") + 1] if "--blend" in args else os.path.join(ROOT, "02_Characters", "rigged", name + ".blend")
only = set(args[args.index("--only") + 1].split(",")) if "--only" in args else {"before", "face", "hands", "body"}
EXPRS = args[args.index("--exprs") + 1].split(",") if "--exprs" in args else ["neutral", "angry", "sad", "smile", "blink", "A", "O", "M"]
os.makedirs(out, exist_ok=True)
tmp = os.path.join(out, "_" + name)
os.makedirs(tmp, exist_ok=True)
CLIPS = "/home/user/Muhammed/STUDIO/mocap/clips/"
FS = int(args[args.index("--fs") + 1]) if "--fs" in args else 240        # face tile
BW, BH = 320, 400                          # body tile


def lm(rig):
    F = {k: (Vector(v) if hasattr(v, "__len__") and len(v) == 3 else v) for k, v in rig["face_lm"].to_dict().items()}
    return F


def tile_face(sc, cam, F, path, side=False, res=FS, z_extra=0.0):
    hh = F["top"].z - F["chin"].z
    c = Vector((0, F["eye.L"].y, (F["eye.L"].z + F["chin"].z) / 2 + z_extra))
    p = c + (Vector((-1.4 * hh, -2.0 * hh, 0.1 * hh)) if side else Vector((0, -2.5 * hh, 0.05 * hh)))
    return T.shoot(sc, cam, path, p, c, 85, (res, res))


tiles = {}
# ------------------------------------------------------------------ BEFORE: raw Tripo through the same material
if "before" in only:
    import tripo_pipeline as TP
    cfg = TP.CHARACTERS[name]
    ctx = T.build_character(name, os.path.join(TP.TRIPO, name + ".glb"),
                            dict(cfg, sculpt=[], head_scale=1.0, leg_scale=1.0, height=cfg.get("height")),
                            None, stages=["body", "material"])
    Fb = ctx["F"]
    ctx["mat"], _ = T.painted_material(ctx["obj"], ctx["img"])
    sc, cam = T.test_stage()
    tiles["before"] = tile_face(sc, cam, Fb, f"{tmp}/before.png")
    tiles["before34"] = tile_face(sc, cam, Fb, f"{tmp}/before34.png", side=True)
    H0 = ctx["L"]["H"]
    tiles["before_body"] = T.shoot(sc, cam, f"{tmp}/before_body.png", (0, -H0 * 2.0, H0 * 0.52), (0, 0, H0 * 0.5), 45, (BW, BH))

# ------------------------------------------------------------------ AFTER
bpy.ops.wm.open_mainfile(filepath=blend)
rig = bpy.data.objects[name + "_rig"]
F = lm(rig)
H = max(v.co.z for v in bpy.data.objects[name].data.vertices)
sc, cam = T.test_stage()
sc.render.fps = 24
T.set_expression(rig, "neutral")
if "face" in only:
    tiles["after"] = tile_face(sc, cam, F, f"{tmp}/after.png")
    tiles["after34"] = tile_face(sc, cam, F, f"{tmp}/after34.png", side=True)
    for e in EXPRS:
        T.set_expression(rig, e)
        bpy.context.view_layer.update()
        tiles["x_" + e] = tile_face(sc, cam, F, f"{tmp}/x_{e}.png")
    T.set_expression(rig, "neutral")
if "body" in only:
    tiles["body"] = T.shoot(sc, cam, f"{tmp}/body.png", (0, -H * 2.0, H * 0.52), (0, 0, H * 0.5), 45, (BW, BH))
# hands (rest pose, arms as modelled) - close-up of the left hand
if "hands" in only:
    wr = rig.matrix_world @ rig.data.bones["wrist.L"].head_local
    tip = rig.matrix_world @ rig.data.bones["finger3-3.L"].tail_local
    hc = (wr + tip) / 2
    hl = (tip - wr).length
    for pose in ("relaxed", "fist", "point"):
        T.hand_pose(rig, pose, ("L",))
        bpy.context.view_layer.update()
        tiles["h_" + pose] = T.shoot(sc, cam, f"{tmp}/h_{pose}.png", hc + Vector((1.5 * hl, -5.0 * hl, 0.8 * hl)), hc, 50, (FS, FS))
    for pb in rig.pose.bones:
        pb.rotation_quaternion = (1, 0, 0, 0)
# mocap (cloth: pre-roll so the sim settles; frames are stepped in order)
if "body" in only:
    has_cloth = T.cloth_cage(bpy.data.objects[name]) is not None
    for key, clip, t, views in (("walk", "07_04-slow-walk_skeleton.glb", 1.3, ("front", "side")),
                                ("sit", "13_01-sit-on-high-stool-stand-up_skeleton.glb", 6.0, ("side", "front"))):
        pre = (2.5 if key == "sit" else 1.2) if has_cloth else 0.0
        src, _ = mocap.load_clip(CLIPS + clip)
        a = mocap.retarget(src, rig, start_frame=1, fps=24, src_range=(t - pre, t + 0.3), in_place=True)
        rig.animation_data.action = a
        f_end = 3 + int(round(pre * 24))
        if has_cloth:
            T.cloth_reset(bpy.data.objects[name], 1, f_end + 2)
            for f in range(1, f_end + 1):
                sc.frame_set(f)
        sc.frame_set(f_end)
        for v in views:
            hp = rig.matrix_world @ rig.pose.bones["root"].tail
            off = {"front": (-0.9, -2.9, 1.0), "side": (3.0, -0.5, 0.95)}[v]
            tiles[f"{key}_{v}"] = T.shoot(sc, cam, f"{tmp}/{key}_{v}.png", (hp.x + off[0] * H / 1.8, hp.y + off[1] * H / 1.8, off[2] * H / 1.8),
                                          (hp.x, hp.y, 0.85 * H / 1.8), 40, (BW, BH))

# ------------------------------------------------------------------ sheet
from PIL import Image, ImageDraw
rows = [
    [("before", "BEFORE"), ("before34", "before 3/4"), ("after", "AFTER"), ("after34", "after 3/4"),
     ("h_relaxed", "hand relaxed"), ("h_fist", "hand fist"), ("h_point", "hand point")],
    [("before_body", "before"), ("body", "after"), ("walk_front", "walk"), ("walk_side", "walk side"),
     ("sit_side", "sit side"), ("sit_front", "sit front")],
    [("x_" + e, e) for e in EXPRS],
]
for r in rows:
    for k, _ in r:
        if k not in tiles and os.path.exists(f"{tmp}/{k}.png"):
            tiles[k] = f"{tmp}/{k}.png"
rows = [[(k, lab) for k, lab in r if k in tiles] for r in rows]
rows = [r for r in rows if r]
W = max(sum(Image.open(tiles[k]).width for k, _ in r) for r in rows)
Hs = [max(Image.open(tiles[k]).height for k, _ in r) for r in rows]
sheet = Image.new("RGB", (W, sum(Hs) + 30), (18, 18, 22))
d = ImageDraw.Draw(sheet)
d.text((8, 8), f"{name.upper()}  - Tripo -> restyle / rig / face rig check (EEVEE test, low res)", fill=(230, 230, 230))
y = 30
for r, h in zip(rows, Hs):
    x = 0
    for k, lab in r:
        im = Image.open(tiles[k]).convert("RGB")
        sheet.paste(im, (x, y))
        d.text((x + 5, y + 4), lab, fill=(255, 220, 120))
        x += im.width
    y += h
p = os.path.join(out, f"{name}_rig_sheet.png")
sheet.save(p)
print("SHEET", p)
