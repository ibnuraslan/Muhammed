"""Courtyard check: build the environment, apply the studio look, render the three test cameras.
Usage: python3 tools/env_check.py OUTDIR [scale_percent] [samples]"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
sys.path.insert(0, os.path.join(ROOT, "03_Environments"))
import bpy  # noqa: E402

out = sys.argv[1]
pct = int(sys.argv[2]) if len(sys.argv) > 2 else 100
samples = int(sys.argv[3]) if len(sys.argv) > 3 else 16
only = os.environ.get("CAMS")
bpy.ops.wm.read_factory_settings(use_empty=True)
import courtyard  # noqa: E402
from style import setup_look  # noqa: E402

sc = bpy.context.scene
t0 = time.time()
res = courtyard.build(sc)
print("BUILD_S", round(time.time() - t0, 1), "objects", len(bpy.data.objects))
setup_look(sc, test=True)
if os.environ.get("NOINK"):
    sc.render.use_freestyle = False
if os.environ.get("NORT"):
    sc.eevee.use_raytracing = False
sc.render.resolution_x, sc.render.resolution_y = 540, 960   # 9:16 reel
sc.render.resolution_percentage = pct
sc.render.image_settings.file_format = "PNG"
sc.eevee.taa_render_samples = samples
sc.frame_set(1)
os.makedirs(out, exist_ok=True)
if not only:
    # one process per camera: EEVEE on CPU keeps growing in memory between renders
    import subprocess
    for name in res["cams"]:
        subprocess.run([sys.executable, os.path.abspath(__file__)] + sys.argv[1:], env=dict(os.environ, CAMS=name))
    print("DONE")
    sys.exit(0)
for name, cam in res["cams"].items():
    if only and name not in only.split(","):
        continue
    sc.camera = cam
    sc.render.filepath = os.path.join(out, f"{name}.png")
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print("RENDERED", name, round(time.time() - t, 1), "s")
print("DONE")
