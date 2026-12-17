"""Corridors check: build ENV-03 (public corridor + concealed service passage), apply the studio look (test
mode), render every camera at 960x540 in its own subprocess, then one 3x2 contact sheet per mood.

Usage: python3 tools/env_check_corridors.py OUTDIR [samples]
Env:   MOODS=day,night (default both)  CAMS=CAM_A,CAM_B  render only these (in this process)
       NOINK=1  NOPROXY=1  RES=960x540  SMOKE=1 (scene-10 smoke layers)
       OPEN=1 open the hidden door halfway (default closed: the leak shows around it)
"""
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
sys.path.insert(0, os.path.join(ROOT, "03_Environments"))
sys.path.insert(0, os.path.join(ROOT, "tools"))

CAM_ORDER = ["CAM_Pub_Wide_24", "CAM_Pub_Low_18", "CAM_Pub_Side_35", "CAM_Pub_Doors_85", "CAM_Svc_Wide_21",
             "CAM_Svc_Lantern_35"]


def main():
    out = sys.argv[1]
    samples = int(sys.argv[2]) if len(sys.argv) > 2 else 16
    only = os.environ.get("CAMS")
    if not only:
        from env_check_study import contact_sheet
        for mood in os.environ.get("MOODS", "day,night").split(","):
            od = os.path.join(out, mood)
            os.makedirs(od, exist_ok=True)
            for name in CAM_ORDER:
                t = time.time()
                subprocess.run([sys.executable, os.path.abspath(__file__), od] + sys.argv[2:],
                               env=dict(os.environ, CAMS=name, MOOD=mood))
                print("CAM", mood, name, round(time.time() - t, 1), "s", flush=True)
            print("SHEET", contact_sheet(od, CAM_ORDER, name=f"contact_sheet_{mood}.png",
                                         title=f"ENV-03 Corridors ({mood}): public corridor + service passage"))
        return
    os.makedirs(out, exist_ok=True)
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import corridors
    from style import setup_look
    sc = bpy.context.scene
    t0 = time.time()
    res = corridors.build(sc, mood=os.environ.get("MOOD", "day"), proxies=not os.environ.get("NOPROXY"),
                          atmos=not os.environ.get("NOATMOS"), smoke=bool(os.environ.get("SMOKE")))
    if os.environ.get("OPEN"):
        corridors.set_open(res["hinges"], hidden=0.5)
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
