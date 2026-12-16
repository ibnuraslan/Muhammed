"""Master build for C26 MosquitoPrinter_v101.
blender -b --factory-startup --python build.py -- OUT.blend [nocast]"""
import sys, os, bpy, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_base import *
from build_props import *
from build_void import *
from build_anim import *
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = argv[0] if argv else os.path.join(os.path.dirname(__file__), "..", "MosquitoPrinter_v101_60fps.blend")
t = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
scene_settings(); world(); grade(); lab(); key_light(); clean_bench()
microscope(); specimen(); printer()
bite_island(); tube_island(); animate_tube_island(); field_island()
print_setup(); flash_setup()
cam = camera()
if "nocast" not in argv:
    try:
        import build_cast
        build_cast.cast()
        import cast_look
        cast_look.apply()
    except ImportError as e:
        print("NO CAST YET", e)
# ---- retime the whole build (old script timeline, frames 1-2928) onto the client VO
VO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "briefs", "batch3", "vo", "C26_VO.mp3"))
ANCH = [(1, 0.0), (343, 5.68), (589, 9.86), (955, 13.70), (1585, 20.52), (2071, 26.16), (2437, 31.20), (2928, 37.30)]
AN = [(o, 1 + t * 60) for o, t in ANCH]
def warp(x):
    if x <= AN[0][0]: return AN[0][1] + (x - AN[0][0])
    for (a0, b0), (a1, b1) in zip(AN, AN[1:]):
        if x <= a1: return b0 + (x - a0) * (b1 - b0) / (a1 - a0)
    return AN[-1][1] + (x - AN[-1][0])
nk = 0
for act in bpy.data.actions:
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for cb in getattr(strip, "channelbags", []):
                for fc in cb.fcurves:
                    for kp in fc.keyframe_points:
                        kp.co.x = warp(kp.co.x); kp.handle_left.x = warp(kp.handle_left.x); kp.handle_right.x = warp(kp.handle_right.x); nk += 1
                    fc.update()
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, round(AN[-1][1])
se = sc.sequence_editor or sc.sequence_editor_create()
strips = se.strips if hasattr(se, "strips") else se.sequences
strips.new_sound("VO", VO, channel=1, frame_start=1)
print("RETIMED keys", nk, "end", sc.frame_end)
for o in bpy.data.objects:
    if o.type == 'LIGHT':
        o.visible_camera = False
bpy.context.scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out))
print("BUILD_DONE", out, "%.0fs" % (time.time() - t))
