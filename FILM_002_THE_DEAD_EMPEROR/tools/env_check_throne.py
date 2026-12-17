"""Throne room check: build ENV-01, apply the studio look (test mode), render every camera at 960x540
in its own subprocess (EEVEE on CPU keeps growing in memory between renders), then a contact sheet.

Usage: python3 tools/env_check_throne.py OUTDIR [samples]   (every camera in CAM_ORDER, 2 per row)
Env:   CAMS=CAM_A,CAM_B  render only these (in this process; used by the per-camera subprocesses)
       ONLY=CAM_A,CAM_B  (parent) re-render just these, the sheet still uses every existing png
       NOINK=1 (no Freestyle)  NOPROXY=1 (hide stand-ins)  RES=960x540
"""
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
sys.path.insert(0, os.path.join(ROOT, "03_Environments"))

CAM_ORDER = ["CAM_Doors_24", "CAM_Throne_35", "CAM_Kneel_50", "CAM_Side_85",
             "CAM_Low_21", "CAM_OTS_Throne_40", "CAM_Gallery_24", "CAM_Reverse_28"]


def contact_sheet(out):
    from PIL import Image, ImageDraw
    ims = [(n, os.path.join(out, f"{n}.png")) for n in CAM_ORDER]
    ims = [(n, Image.open(p).convert("RGB")) for n, p in ims if os.path.exists(p)]
    if not ims:
        return None
    w, h = ims[0][1].size
    pad, lab = 8, 22
    rows = (len(ims) + 1) // 2
    sheet = Image.new("RGB", (2 * w + 3 * pad, rows * (h + lab + pad) + pad), (18, 18, 20))
    d = ImageDraw.Draw(sheet)
    for i, (n, im) in enumerate(ims):
        cx, cy = i % 2, i // 2
        x = pad + cx * (w + pad)
        y = pad + cy * (h + lab + pad)
        d.text((x + 4, y + 4), n, fill=(230, 220, 200))
        sheet.paste(im, (x, y + lab))
    p = os.path.join(out, "contact_sheet.png")
    sheet.save(p)
    return p


def main():
    out = sys.argv[1]
    samples = int(sys.argv[2]) if len(sys.argv) > 2 else 16
    only = os.environ.get("CAMS")
    os.makedirs(out, exist_ok=True)
    if not only:
        for name in [c for c in os.environ.get("ONLY", ",".join(CAM_ORDER)).split(",") if c]:
            t = time.time()
            subprocess.run([sys.executable, os.path.abspath(__file__)] + sys.argv[1:], env=dict(os.environ, CAMS=name))
            print("CAM", name, round(time.time() - t, 1), "s", flush=True)
        print("SHEET", contact_sheet(out))
        return
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import throne_room
    from style import setup_look
    sc = bpy.context.scene
    t0 = time.time()
    res = throne_room.build(sc, proxies=not os.environ.get("NOPROXY"), atmos=not os.environ.get("NOATMOS"))
    print("BUILD_S", round(time.time() - t0, 1), "objects", len(bpy.data.objects), flush=True)
    setup_look(sc, test=True)
    if os.environ.get("NOINK"):
        sc.render.use_freestyle = False
    rx, ry = (int(v) for v in os.environ.get("RES", "960x540").split("x"))
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.eevee.taa_render_samples = samples
    sc.frame_set(1)
    for name, cam in res["cams"].items():
        if name not in only.split(","):
            continue
        sc.camera = cam
        sc.render.filepath = os.path.join(out, f"{name}.png")
        t = time.time()
        bpy.ops.render.render(write_still=True)
        print("RENDERED", name, round(time.time() - t, 1), "s", flush=True)


if __name__ == "__main__":
    main()
