"""Render one shot:  python3 FILM_003_THE_SHADOW_MARKET/06_Animatic/render_shot.py 010 [--still]
Frames -> 06_Animatic/renders/<id>/0001.png ...  (static scenes render once and are copied)."""
import os, sys, time, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "01_Preproduction"))
import bpy
from common import reset, HERE, FPS
from shotlist_v2 import SHOTS
import shots

OUT = os.path.join(HERE, "renders")
STEP = int(os.environ.get("ANIMATIC_STEP", "2"))


def frames_for(s):
    return max(1, round(s["seconds"] * FPS))


def main(sid, still=False):
    spec = {s["id"]: s for s in SHOTS}[sid]
    F = frames_for(spec)
    sc = reset()
    shots._BAKED.clear()
    shots.SHOT_FN[sid](F)
    sc.frame_start, sc.frame_end = 1, F
    for pre in filter(None, os.environ.get("ANIMATIC_HIDE", "").split(",")):   # debug: hide objects by prefix
        for o in bpy.data.objects:
            if o.name.startswith(pre):
                o.hide_render = True
    t = time.time()
    if still:
        os.makedirs(os.path.join(OUT, "stills"), exist_ok=True)
        sc.frame_set(max(1, int(F * float(os.environ.get("STILL_AT", "0.6")))))
        sc.render.filepath = os.path.join(OUT, "stills", sid + ".png")
        bpy.ops.render.render(write_still=True)
        print("STILL", sid, round(time.time() - t, 1))
        return
    d = os.path.join(OUT, sid + "_tmp")
    shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    animated = len(bpy.data.actions) > 0
    if not animated:
        sc.frame_set(1)
        sc.render.filepath = os.path.join(d, "0001.png")
        bpy.ops.render.render(write_still=True)
        for f in range(2, F + 1):
            shutil.copy(os.path.join(d, "0001.png"), os.path.join(d, "%04d.png" % f))
    else:
        # CPU budget: unique drawing every 2nd frame (6 fps drawings, 12 fps timeline), held on the next frame
        sc.frame_step = STEP
        sc.render.filepath = os.path.join(d, "")
        sc.render.use_file_extension = True
        bpy.ops.render.render(animation=True)
        last = None
        for f in range(1, F + 1):
            p = os.path.join(d, "%04d.png" % f)
            if os.path.exists(p):
                last = p
            else:
                shutil.copy(last, p)
    final = os.path.join(OUT, sid)
    shutil.rmtree(final, ignore_errors=True)
    os.rename(d, final)
    print("DONE", sid, F, "frames", "animated" if animated else "static", round(time.time() - t, 1), "s")


if __name__ == "__main__":
    main(sys.argv[1], "--still" in sys.argv)
