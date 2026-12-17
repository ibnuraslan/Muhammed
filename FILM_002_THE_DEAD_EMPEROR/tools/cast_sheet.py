"""Cast sheet: true-scale line-up of all rigged characters (one low-res EEVEE still) + per-character face tiles
taken from the rig check sheets (tools/tripo_rig_check.py must have been run first).
Usage: python3 tools/cast_sheet.py OUT.png [SHEETDIR]"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
import bpy
from mathutils import Vector
import tripo_rig as T

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
out = args[0]
sheets = args[1] if len(args) > 1 else "/tmp/claude-0/s/815176734357/scratchpad/charpipe2/sheets"
NAMES = ["aldric", "kaelen", "adrian", "erwin", "seraphine", "tomas", "guard"]
RIGGED = os.path.join(ROOT, "02_Characters", "rigged")

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
x = 0.0
xs = {}
for n in NAMES:
    path = os.path.join(RIGGED, n + ".blend")
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.objects = [o for o in src.objects]
    rig = None
    for o in dst.objects:
        if o is None:
            continue
        sc.collection.objects.link(o)
        if o.type == "ARMATURE":
            rig = o
    w = 0.9 if n != "aldric" else 1.1
    rig.location.x = x
    xs[n] = x
    x += w
bpy.context.view_layer.update()
sc_, cam = T.test_stage()
cx = (x - 0.9) / 2
T.shoot(sc, cam, out + "_lineup.png", (cx, -14.0, 1.15), (cx, 0, 1.0), 50, (1600, 560))

from PIL import Image, ImageDraw
line = Image.open(out + "_lineup.png").convert("RGB")
cols = []
for n in NAMES:
    d = os.path.join(sheets, "_" + n)
    cols.append([Image.open(os.path.join(d, k + ".png")).convert("RGB").resize((228, 228))
                 for k in ("after", "after34", "x_angry", "x_smile") if os.path.exists(os.path.join(d, k + ".png"))])
W = max(line.width, 228 * len(NAMES))
rows = max(len(c) for c in cols)
S = Image.new("RGB", (W, 30 + line.height + rows * 228 + 20), (18, 18, 22))
dr = ImageDraw.Draw(S)
dr.text((8, 8), "THE DEAD EMPEROR - cast v3 (true-scale line-up, Aldric 213 cm; faces: neutral, 3/4, angry, smile) - EEVEE test stills",
        fill=(230, 230, 230))
S.paste(line, ((W - line.width) // 2, 30))
y0 = 30 + line.height
for i, (n, c) in enumerate(zip(NAMES, cols)):
    for j, im in enumerate(c):
        S.paste(im, (i * 228, y0 + j * 228))
    dr.text((i * 228 + 6, y0 + 4), n.upper(), fill=(255, 220, 120))
S.save(out)
print("CAST", out)
