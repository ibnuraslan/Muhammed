import bpy, sys
sys.path.insert(0,"/home/user/Muhammed/blender/MimePolice_v101/scripts")
import clib
from mathutils import Vector
c=bpy.data.objects["S02"]; sc=bpy.context.scene
fcs={(fc.data_path,fc.array_index):fc for fc in clib.fcurves_of(c.animation_data.action)}
# new end positions (camera over the road, clear of the south kerb trees), re-aimed at the same targets
CX=30.0
tg={308:(CX-10,2.2,0.5), 374:(CX-24,2.2,0.5)}
for fr,(t) in tg.items():
    pass
for k in fcs[("location",1)].keyframe_points:
    if k.co.x > 250: k.co.y = -2.3; k.handle_left.y = -2.3; k.handle_right.y = -2.3
for fc in fcs.values(): fc.update()
# re-aim rotation keys toward the same targets from the new positions
lk=sorted(fcs[("location",0)].keyframe_points, key=lambda k:k.co.x)
for k in lk:
    f=k.co.x
    if f <= 250: continue
    sc.frame_set(int(round(f)))
    t=Vector(tg[min(tg, key=lambda x:abs(x-f))])
    e=(t-c.matrix_world.translation).to_track_quat('-Z','Y').to_euler()
    for i in range(3):
        for kp in fcs[("rotation_euler",i)].keyframe_points:
            if abs(kp.co.x-f)<0.6: kp.co.y=e[i]; kp.handle_left.y=e[i]; kp.handle_right.y=e[i]
for fc in fcs.values(): fc.update()
print("S02 keys", [(round(k.co.x),round(k.co.y,2)) for k in fcs[("location",1)].keyframe_points])
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath.replace("film_vo2","film_vo3"), compress=True)
