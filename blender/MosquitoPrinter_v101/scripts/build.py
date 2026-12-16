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
    except ImportError as e:
        print("NO CAST YET", e)
for o in bpy.data.objects:
    if o.type == 'LIGHT':
        o.visible_camera = False
bpy.context.scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out))
print("BUILD_DONE", out, "%.0fs" % (time.time() - t))
