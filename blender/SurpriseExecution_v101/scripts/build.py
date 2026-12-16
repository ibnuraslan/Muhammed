"""Build C24 SurpriseExecution v101.
blender -b --factory-startup --python build.py -- OUT.blend [test]
"""
import bpy, sys, os, math, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene as S
importlib.reload(S)
from mathutils import Vector

R = math.radians
a = sys.argv[sys.argv.index("--") + 1:]
OUT = a[0]
SCR = S.SCR
JUDGE_BLEND = os.environ.get("JUDGE_BLEND", SCR + "/harold_pickett_rig.blend")
JUDGE_NAME = os.environ.get("JUDGE_NAME", "harold_pickett")

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.name = "C24"
S.setup_render(sc)
S.world_gradient(sc)
if not os.environ.get("NOCOMP"): S.compositor_grade(sc)

def coll(name):
    c = bpy.data.collections.new(name); sc.collection.children.link(c); return c

C_COURT, C_CELL, C_CAST, C_FX, C_LIGHT = (coll(n) for n in ("Courtroom", "Cell", "Cast", "Calendar", "Lights"))

gavel = S.build_courtroom(C_COURT)
cell = S.build_cell(C_CELL)
cards = S.build_cards(C_FX)

# ---------------- cast
leo, leo_body = S.append_char(SCR + "/leo_hartley_rig.blend", "leo_hartley_rig", "leo_hartley_body", C_CAST)
# guard = Frank Doyle (client cast change, Dec 16 2026); sweater recoloured to a navy guard uniform
benny, benny_body = S.append_char(SCR + "/frank_doyle_rig.blend", "frank_doyle_rig", "frank_doyle_body", C_CAST)
S.recolor_clothes(benny_body, "#2A4C8C", 'frank', hue=(0.22, 0.50))
guard2, guard2_body = S.append_char(SCR + "/benny_walsh_suit_rig.blend", "benny_walsh_suit_rig", "benny_walsh_suit_body", C_CAST)
judge, judge_body = S.append_char(JUDGE_BLEND, JUDGE_NAME + "_rig", JUDGE_NAME + "_body", C_CAST)
S.recolor_clothes(leo_body, "#FF8C1A", 'leo')
if JUDGE_NAME == "harold_pickett":
    S.recolor_clothes(judge_body, "#1A1A22", 'harold')
for b in (leo_body, benny_body, judge_body, guard2_body):
    S.skin_spec(b)

# ---------------- lights
def area(name, loc, rot, size, power, color="#FFFFFF", coll=C_LIGHT, shape='RECTANGLE', size_y=None):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = power; l.color = S.hexc(color)[:3]; l.shape = shape
    l.size = size; l.size_y = size_y or size
    o = bpy.data.objects.new(name, l); coll.objects.link(o); o.location = loc; o.rotation_euler = [R(x) for x in rot]
    return o

def aim(o, target):
    d = Vector(target) - o.location; o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

# courtroom: warm key on the judge, warm key on Leo, cool rims
L1 = area("court_key_judge", (-1.6, 1.0, 2.9), (0, 0, 0), 1.6, 420, "#FFE7CF"); aim(L1, (0, 3.3, 1.7))
L2 = area("court_key_leo", (-1.2, 1.4, 2.4), (0, 0, 0), 1.4, 300, "#FFE7CF"); aim(L2, (0, -0.55, 1.6))
L3 = area("court_rim", (1.8, -2.2, 2.6), (0, 0, 0), 1.0, 110, "#BFEFFF"); aim(L3, (0, -0.4, 1.6))
L4 = area("court_fill", (0.0, -2.5, 2.4), (0, 0, 0), 3.0, 300, "#FFF4EA"); aim(L4, (0, 2.0, 1.4))
L5 = area("court_top", (0, 2.8, 3.9), (0, 0, 0), 2.5, 240, "#FFF2E0"); aim(L5, (0, 2.8, 0))
# cell: ceiling practical bounce, key on Leo, window sun
C1 = area("cell_ceiling", (13.8, 0.0, 2.92), (180, 0, 0), 2.2, 900, "#FFF4E6")
C2 = area("cell_key", (13.0, -1.6, 2.4), (0, 0, 0), 1.2, 320, "#FFE5CC"); aim(C2, (14.6, 0.4, 1.0))
C3 = area("cell_fill", (13.8, -3.6, 1.6), (0, 0, 0), 3.0, 520, "#D6F1FF"); aim(C3, (13.8, 0.8, 1.2))
C4 = area("cell_rim", (15.2, 1.7, 2.6), (0, 0, 0), 0.8, 160, "#9FE8FF"); aim(C4, (14.4, 0.2, 1.2))
C7 = area("corridor_top", (10.7, 0.2, 2.9), (180, 0, 0), 1.5, 900, "#FFF1DC")
C8 = area("door_key", (12.9, 0.2, 2.3), (0, 0, 0), 1.0, 350, "#FFE7CF"); aim(C8, (11.5, 0.2, 1.5))
C6 = area("card_glow", (13.9, 1.75, 2.0), (0, 0, 0), 0.9, 70, "#FFC27A"); aim(C6, (14.7, 0.9, 1.6))
C5 = area("outside_fill", (7.0, -1.5, 3.0), (0, 0, 0), 4.0, 900, "#D6F1FF"); aim(C5, (9.6, 0.0, 1.5))
sun = bpy.data.lights.new("window_sun", 'SUN'); sun.energy = 4.0; sun.color = S.hexc("#FFE9C8")[:3]; sun.angle = R(3)
so = bpy.data.objects.new("window_sun", sun); C_LIGHT.objects.link(so); so.rotation_euler = (R(55), 0, R(160))
# sun only shines inside the cell through the window: keep it but limit to lighting (no exterior walls to hit)

# ---------------- camera
cam_d = bpy.data.cameras.new("CAM"); cam_d.lens = 35; cam_d.sensor_fit = 'VERTICAL'; cam_d.sensor_height = 36
cam_d.clip_start = 0.05; cam_d.clip_end = 100
cam = bpy.data.objects.new("CAM", cam_d); sc.collection.objects.link(cam); sc.camera = cam
tgt = bpy.data.objects.new("CAM_TARGET", None); sc.collection.objects.link(tgt)
tc = cam.constraints.new('TRACK_TO'); tc.target = tgt; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'

sc.frame_start = 1; sc.frame_end = 3337   # 55.6 s at 60 fps: VO 0-54.06 s + logo tail

import anim
importlib.reload(anim)
anim.animate(sc, dict(leo=leo, leo_body=leo_body, benny=benny, benny_body=benny_body, guard2=guard2, guard2_body=guard2_body, judge=judge, gavel=gavel, cell=cell, cards=cards,
                      cam=cam, tgt=tgt, sun=so, lights=dict(L1=L1, L2=L2, C1=C1, C2=C2)))

# pack and save
for im in bpy.data.images:
    try:
        if not im.packed_file and im.source == 'FILE':
            im.pack()
    except Exception as e:
        print("pack fail", im.name, e)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("BUILD_SAVED", OUT)
