"""Prince's study check: build ENV-02, apply the studio look (test mode), render every camera at 960x540 in its
own subprocess (EEVEE on CPU keeps growing in memory between renders), then a 3x2 contact sheet.

Usage: python3 tools/env_check_study.py OUTDIR [samples]
Env:   CAMS=CAM_A,CAM_B  render only these (in this process; used by the per-camera subprocesses)
       NOINK=1 (no Freestyle)  NOPROXY=1 (hide stand-ins)  RES=960x540
       OPEN=0 keep the wardrobe and its secret panel closed (default: both open, the passage revealed)
"""
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
sys.path.insert(0, os.path.join(ROOT, "03_Environments"))

CAM_ORDER = ["CAM_Wide_24", "CAM_Reverse_28", "CAM_Map_50", "CAM_Insert_85", "CAM_Low_21", "CAM_Passage_24"]


def contact_sheet(out, order, name="contact_sheet.png", cols=3, title=None):
    from PIL import Image, ImageDraw
    ims = [(n, os.path.join(out, f"{n}.png")) for n in order]
    ims = [(n, Image.open(p).convert("RGB")) for n, p in ims if os.path.exists(p)]
    if not ims:
        return None
    w, h = ims[0][1].size
    pad, lab = 8, 22
    rows = (len(ims) + cols - 1) // cols
    top = lab if title else 0
    sheet = Image.new("RGB", (cols * w + (cols + 1) * pad, top + rows * (h + lab) + (rows + 1) * pad), (18, 18, 20))
    d = ImageDraw.Draw(sheet)
    if title:
        d.text((pad + 4, 6), title, fill=(240, 230, 210))
    for i, (n, im) in enumerate(ims):
        cx, cy = i % cols, i // cols
        x = pad + cx * (w + pad)
        y = top + pad + cy * (h + lab + pad)
        d.text((x + 4, y + 4), n, fill=(230, 220, 200))
        sheet.paste(im, (x, y + lab))
    p = os.path.join(out, name)
    sheet.save(p)
    return p


def main():
    out = sys.argv[1]
    samples = int(sys.argv[2]) if len(sys.argv) > 2 else 16
    only = os.environ.get("CAMS")
    os.makedirs(out, exist_ok=True)
    if not only:
        for name in CAM_ORDER:
            t = time.time()
            subprocess.run([sys.executable, os.path.abspath(__file__)] + sys.argv[1:], env=dict(os.environ, CAMS=name))
            print("CAM", name, round(time.time() - t, 1), "s", flush=True)
        print("SHEET", contact_sheet(out, CAM_ORDER, title="ENV-02 Prince's study (night)"))
        return
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import study
    from style import setup_look
    sc = bpy.context.scene
    t0 = time.time()
    res = study.build(sc, proxies=not os.environ.get("NOPROXY"), atmos=not os.environ.get("NOATMOS"))
    if os.environ.get("OPEN", "1") != "0":
        study.set_open(res["hinges"], door=0.0, wardrobe=1.0, secret=0.85)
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
