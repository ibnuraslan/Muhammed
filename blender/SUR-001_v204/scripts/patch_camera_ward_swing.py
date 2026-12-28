# v13: ward S16->S17 swing passed through OLDER's head (f3612-3624). Lift the baked camera path over him,
# keeping the same focus point (re-aim + refocus), with a cos^2 bump peaking at f3619.
import bpy, math
from mathutils import Vector as V
cam=bpy.data.objects['FilmCam']; a=cam.animation_data.action
fcs=[fc for l in a.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
g=lambda p,i:[fc for fc in fcs if fc.data_path==p and fc.array_index==i][0]
L=[g('location',i) for i in range(3)]; Q=[g('rotation_quaternion',i) for i in range(4)]; FD=g('dof.focus_distance',0) if False else [fc for fc in fcs if fc.data_path.endswith('focus_distance')][0]
C,H,P=3619,34,0.70
n=len(L[0].keyframe_points); cnt=0
for k in range(n):
    x=L[0].keyframe_points[k].co.x
    if abs(x-C)>=H: continue
    w=math.cos(0.5*math.pi*(x-C)/H)**2*P
    loc=V([L[i].keyframe_points[k].co.y for i in range(3)])
    from mathutils import Quaternion
    q=Quaternion([Q[i].keyframe_points[k].co.y for i in range(4)])
    fwd=q@V((0,0,-1)); fdist=FD.keyframe_points[k].co.y
    focus=loc+fwd*fdist
    nl=loc+V((0,0,w)); d=focus-nl
    nq=d.to_track_quat('-Z','Y')
    for i in range(3): L[i].keyframe_points[k].co.y=nl[i]
    if nq.dot(q)<0: nq.negate()
    for i in range(4): Q[i].keyframe_points[k].co.y=nq[i]
    FD.keyframe_points[k].co.y=d.length; cnt+=1
for fc in L+Q+[FD]: fc.update()
print('patched',cnt)
bpy.ops.wm.save_as_mainfile(filepath='' + __import__('sys').argv[-1] + '',compress=True)
