"""CarWontStop v001 stage B: world scroll + traffic + sparks (02a), the passengers (02b), the ONE camera (02c), VO.
blender -b a.blend --python 02_animate.py -- <out.blend> [vo.mp3] [parts=abc]"""
import bpy, bmesh, sys, math, random, json, os
from mathutils import Vector, Matrix, Quaternion, Euler
PIPE = "/home/user/Muhammed/blender/pipeline"
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(HERE + "/timing.py").read())
exec(open(PIPE + "/anim_lib.py").read())
exec(open(PIPE + "/hand_poses.py").read())
exec(open(HERE + "/lib_anim.py").read())
args = sys.argv[sys.argv.index("--") + 1:]
OUT = args[0]; VO = args[1] if len(args) > 1 and args[1].endswith(".mp3") else None
PARTS = next((a_[6:] for a_ in args if a_.startswith("parts=")), "abc")
LOG = []
def log(*a_):
    s_ = " ".join(str(x) for x in a_); LOG.append(s_); print("LOG", s_)
O = bpy.data.objects
sc = bpy.context.scene
Y_INT, Y_SIGN, Y_BILL = sc["Y_INT"], sc["Y_SIGN"], sc["Y_BILL"]
if "a" in PARTS: exec(open(HERE + "/02a_world.py").read())
if "b" in PARTS: exec(open(HERE + "/02b_people.py").read())
if "c" in PARTS: exec(open(HERE + "/02c_camera.py").read())
if VO:
    if not sc.sequence_editor: sc.sequence_editor_create()
    se = sc.sequence_editor; strips = se.strips if hasattr(se, "strips") else se.sequences
    snd = strips.new_sound("VO", VO, 1, 1)
sc.frame_start, sc.frame_end = 1, FRAME_END
open(OUT + ".log", "w").write("\n".join(LOG))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT)
