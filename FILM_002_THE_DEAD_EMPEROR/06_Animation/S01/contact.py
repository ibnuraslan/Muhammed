"""Contact sheet of S01_anim.blend: one still per shot (mid-frame unless given), via the marker cameras.
  python3 06_Animation/S01/contact.py OUT_DIR [--res 480x270] [--part i/n] [--at 0.5] [--shots 01,02]
  python3 06_Animation/S01/contact.py OUT_DIR --sheet  -> OUT_DIR/sheet.png"""
import os, sys, importlib.util
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.normpath(os.path.join(HERE, "..", ".."))
out = args[0]
os.makedirs(out, exist_ok=True)
spec = importlib.util.spec_from_file_location("timeline", os.path.join(FILM, "07_Shots", "S01", "timeline.py"))
tl = importlib.util.module_from_spec(spec); spec.loader.exec_module(tl)
TL = tl.build()
def opt(k, d):
    return args[args.index(k) + 1] if k in args else d
if "--sheet" in args:
    from PIL import Image, ImageDraw
    fs = sorted(f for f in os.listdir(out) if f.startswith("S") and f.endswith(".png"))
    ims = [Image.open(os.path.join(out, f)).convert("RGB") for f in fs]
    W, H = ims[0].size
    cols = int(opt("--cols", "6"))
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (W * cols, H * rows), (20, 20, 20))
    d = ImageDraw.Draw(sheet)
    for i, (im, f) in enumerate(zip(ims, fs)):
        x, y = (i % cols) * W, (i // cols) * H
        sheet.paste(im, (x, y))
        d.rectangle((x, y, x + 120, y + 14), fill=(0, 0, 0))
        d.text((x + 3, y + 2), f[:-4], fill=(255, 230, 0))
    sheet.save(os.path.join(out, opt("--name", "sheet.png")))
    sys.exit(0)
import bpy
res = tuple(int(x) for x in opt("--res", "480x270").split("x"))
at = float(opt("--at", "0.5"))
part = opt("--part", "1/1")
pi, pn = (int(x) for x in part.split("/"))
shots = opt("--shots", "")
sel = [s for s in TL if (not shots or s["id"] in shots.split(","))]
sel = sel[pi - 1::pn]
bpy.ops.wm.open_mainfile(filepath=opt("--blend", os.path.join(HERE, "S01_anim.blend")))
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = res
sc.render.use_stamp = False
for s in sel:
    for a in [float(x) for x in str(at).split(",")]:
        f = int(round(s["start"] + a * (s["end"] - s["start"])))
        sc.frame_set(f)
        sc.camera = bpy.data.objects["SH" + s["id"]]
        sc.render.filepath = os.path.join(out, f"S{s['id']}_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
        print("STILL", s["id"], f, flush=True)
