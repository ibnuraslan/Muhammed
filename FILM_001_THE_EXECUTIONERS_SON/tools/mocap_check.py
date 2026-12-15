"""Mocap retarget check: builds Aldric (rest pose), retargets CMU clip(s) and renders fast Workbench frames
from a side and a front-3/4 camera (both follow the hips), plus one EEVEE frame in the painted look.
Usage:
  python3 tools/mocap_check.py CLIP [CLIP2 ...] [--out DIR] [--every 12] [--seconds 4] [--from SEC]
                                    [--eevee FRAME|0] [--bare] [--in-place] [--overlap 12]
CLIP: path to a GLB or a substring of a file in STUDIO/mocap/clips (e.g. slow-walk, pick-up).
Several clips are chained with mocap.blend(). Output: OUT/<name>/ frames + OUT/<name>_sheet.png"""
import os, sys, math, glob, argparse
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
sys.path.insert(0, os.path.join(ROOT, "02_Characters"))
import bpy
from mathutils import Vector

CLIPS = "/home/user/Muhammed/STUDIO/mocap/clips"
ap = argparse.ArgumentParser()
ap.add_argument("clips", nargs="+")
ap.add_argument("--out", default="/tmp/claude-0/s/815176734357/scratchpad/mocap")
ap.add_argument("--every", type=int, default=12)
ap.add_argument("--seconds", type=float, default=4.0)
ap.add_argument("--from", dest="t0", type=float, default=0.0)
ap.add_argument("--eevee", type=int, default=-1, help="frame for the EEVEE still (-1 = middle, 0 = none)")
ap.add_argument("--bare", action="store_true", help="bare MPFB body, no costume (fast)")
ap.add_argument("--in-place", action="store_true")
ap.add_argument("--overlap", type=int, default=12)
ap.add_argument("--tag", default="")
ap.add_argument("--nolock", action="store_true")
ap.add_argument("--res", default="320x480")
ap.add_argument("--zoom", type=float, default=1.0, help=">1 moves the cameras closer")
ap.add_argument("--frames", default="", help="explicit comma list of frames instead of --every")
args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])


def find_clip(c):
    if os.path.exists(c):
        return c
    m = sorted(glob.glob(os.path.join(CLIPS, f"*{c}*.glb")))
    if not m:
        sys.exit(f"no clip matching {c}")
    return m[0]


bpy.ops.wm.read_factory_settings(use_empty=True)
os.environ["ALDRIC_REST"] = "1"
import mocap
from look import toon  # noqa: F401  (registers the look before the character)
if args.bare:
    import aldric
    from mpfb_tools import build_human
    body, rig = build_human("Aldric", aldric.MACRO, aldric.FACE)
else:
    import aldric
    body, rig = aldric.build()
sc = bpy.context.scene
sc.render.fps = 24

specs = []
for c in args.clips:                     # "pick-up@0.5-4" = seconds 0.5..4 of that clip
    nm, _, rg = c.partition("@")
    specs.append((find_clip(nm), tuple(float(x) for x in rg.split("-")) if rg else None))
paths = [p for p, _ in specs]
name = "+".join(mocap._clean_name(p).split("-", 1)[-1] for p in paths) + args.tag
name = name.replace("conversation-explain-with-hand-gestures-2-subjec", "conversation")
fps = 24
acts = []
for p, crng in specs:
    src, _ = mocap.load_clip(p)
    rng = crng or ((args.t0, args.t0 + args.seconds + 0.5) if len(paths) == 1 else None)
    a = mocap.retarget(src, rig, start_frame=1, fps=fps, in_place=args.in_place, src_range=rng,
                       foot_lock=not args.nolock)
    acts.append(a)
    print("RETARGET", a.name, mocap.clip_range(a), "scale", round(a["mocap_scale"], 3))
act = acts[0]
f_at = mocap.clip_range(act)[1]
for b in acts[1:]:
    at = mocap.clip_range(act)[1] - args.overlap
    act = mocap.blend(rig, act, b, at_frame=at, overlap=args.overlap)
rig.animation_data.action = act
f0, f1 = mocap.clip_range(act)
if len(paths) == 1:
    f1 = min(f1, f0 + int(args.seconds * fps))
print("RANGE", f0, f1)
print("FEET", mocap.foot_report(rig, (f0, f1)))

# ---- stage: floor grid (0.5 m) so foot sliding is visible, two following cameras
out = os.path.join(args.out, name)
os.makedirs(out, exist_ok=True)
for f in glob.glob(os.path.join(out, "*.png")):
    os.remove(f)
bpy.ops.mesh.primitive_plane_add(size=40)
floor = bpy.context.active_object
fm = bpy.data.materials.new("floor"); fm.diffuse_color = (0.35, 0.33, 0.3, 1); floor.data.materials.append(fm)
lm = bpy.data.materials.new("grid"); lm.diffuse_color = (0.08, 0.08, 0.1, 1)
for i in range(-40, 41):
    for horiz in (0, 1):
        bpy.ops.mesh.primitive_cube_add(size=1)
        c = bpy.context.active_object
        c.scale = (20 * 2, 0.008, 0.002) if horiz else (0.008, 20 * 2, 0.002)
        c.location = (0, i * 0.5, 0.001) if horiz else (i * 0.5, 0, 0.001)
        c.data.materials.append(lm)

sh = sc.display.shading
sc.render.engine = "BLENDER_WORKBENCH"
sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_shadows = True; sh.show_cavity = True
sc.display.shading.show_object_outline = True
for m in bpy.data.materials:            # workbench uses viewport colours: take them from the toon base
    if m.name.startswith("Aldric_") or m.name.startswith("skin") or "Skin" in m.name:
        try:
            for nd in m.node_tree.nodes:
                if nd.type == "RGB":
                    m.diffuse_color = (*nd.outputs[0].default_value[:3], 1); break
        except Exception:
            pass
sc.render.resolution_x, sc.render.resolution_y = map(int, args.res.split("x"))
sc.render.film_transparent = False
w = bpy.data.worlds.new("w"); sc.world = w
w.color = (0.55, 0.6, 0.65)

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 35
pelvis = rig.pose.bones["root"]


def hips_world():
    return rig.matrix_world @ pelvis.tail


views = {"side": Vector((4.2, 0, 0)) / args.zoom, "front": Vector((-1.8, -3.8, 0)) / args.zoom}
frames = [int(x) for x in args.frames.split(",")] if args.frames else list(range(f0, f1 + 1, args.every))
for v, off in views.items():
    for f in frames:
        sc.frame_set(f)
        h = hips_world()
        look = Vector((h.x, h.y, 0.95 + 0.3 * (args.zoom - 1)))
        cam.location = look + off + Vector((0, 0, 0.1))
        cam.rotation_euler = (look - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(out, f"{v}_{f:04d}.png")
        bpy.ops.render.render(write_still=True)

# ---- contact sheet
from PIL import Image, ImageDraw
rows = []
for v in views:
    ims = [Image.open(os.path.join(out, f"{v}_{f:04d}.png")).convert("RGB") for f in frames]
    rows.append(ims)
W, H = rows[0][0].size
NC = min(len(frames), 10)                # wrap long clips: blocks of 10 frames, each block = side + front rows
nb = (len(frames) + NC - 1) // NC
sheet = Image.new("RGB", (W * NC, H * len(rows) * nb), (0, 0, 0))
d = ImageDraw.Draw(sheet)
for r, ims in enumerate(rows):
    for c, im in enumerate(ims):
        blk, col = divmod(c, NC)
        y = (blk * len(rows) + r) * H
        sheet.paste(im, (col * W, y))
        d.text((col * W + 6, y + 4), f"f{frames[c]}", fill=(255, 255, 0))
sheet.save(os.path.join(args.out, f"{name}_sheet.png"))
print("SHEET", os.path.join(args.out, f"{name}_sheet.png"))

# ---- one EEVEE frame in the painted look
if args.eevee != 0:
    from style import setup_look
    fe = (f0 + f1) // 2 if args.eevee < 0 else args.eevee
    floor.hide_render = True
    for o in bpy.data.objects:
        if o.name.startswith("Cube"):
            o.hide_render = True
    setup_look(sc, test=True)
    sc.render.resolution_x, sc.render.resolution_y = 540, 960
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.06, 0.08, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.4
    for rot, e, col in (((55, 0, 35), 3.0, (1, 0.8, 0.6)), ((60, 0, -140), 2.0, (0.5, 0.7, 1.0))):
        bpy.ops.object.light_add(type="SUN", rotation=[math.radians(a) for a in rot]); l = bpy.context.active_object
        l.data.energy = e; l.data.color = col
    sc.frame_set(fe)
    h = hips_world()
    look = Vector((h.x, h.y, 1.0))
    cam.data.lens = 40
    cam.location = look + Vector((-2.2, -3.6, 0.15))
    cam.rotation_euler = (look - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(args.out, f"{name}_eevee_f{fe:04d}.png")
    bpy.ops.render.render(write_still=True)
    print("EEVEE", sc.render.filepath)
print("DONE")
