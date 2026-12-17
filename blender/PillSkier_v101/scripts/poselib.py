# Joint rotations in armature REST space: {bone: [(axis, deg), ...]}. X=lateral (flex fwd/back), Y=front-back (abduct), Z=twist/yaw
import math
from mathutils import Quaternion, Vector
AX={'X':Vector((1,0,0)),'Y':Vector((0,1,0)),'Z':Vector((0,0,1))}
def q_for(pb, rots):
    q=Quaternion()
    for ax,deg in rots: q=Quaternion(AX[ax],math.radians(deg))@q
    R=pb.bone.matrix_local.to_quaternion()
    return R.inverted()@q@R
def apply(arm, pose, frame=None):
    for pb in arm.pose.bones:
        pb.rotation_mode='QUATERNION'
        if pb.name in pose:
            pb.rotation_quaternion=q_for(pb,pose[pb.name])
        elif pb.name!='root':
            pb.rotation_quaternion=Quaternion()
        if frame is not None and pb.name!='root': pb.keyframe_insert('rotation_quaternion',frame=frame)
# facing -Y. Positive X-rot raises a down-pointing limb backward? (rot about +X takes -Z toward +Y = backward)
def stride(ph):  # ph in [0,1): diagonal stride / skating phase
    s=math.sin(2*math.pi*ph); 
    return {
     'pelvis':[('X',14),('Z',6*s)], 'spine':[('X',8)], 'chest':[('X',6),('Z',-8*s)], 'neck':[('X',-12)], 'head':[('X',-8)],
     'thigh.L':[('X',-30*s-8)], 'shin.L':[('X',18+14*max(s,0))], 'foot.L':[('X',-6)],
     'thigh.R':[('X',30*s-8)], 'shin.R':[('X',18+14*max(-s,0))], 'foot.R':[('X',-6)],
     'uarm.L':[('Y',-12),('X',22*s-14)], 'farm.L':[('X',-25-10*max(s,0))], 'hand.L':[('X',-10)],
     'uarm.R':[('Y',12),('X',-22*s-14)], 'farm.R':[('X',-25-10*max(-s,0))], 'hand.R':[('X',-10)],
    }
TUCK={'pelvis':[('X',40)],'spine':[('X',12)],'chest':[('X',6)],'neck':[('X',-35)],'head':[('X',-18)],
 'thigh.L':[('X',-55)],'shin.L':[('X',75)],'foot.L':[('X',-20)],'thigh.R':[('X',-55)],'shin.R':[('X',75)],'foot.R':[('X',-20)],
 'uarm.L':[('Y',-10),('X',-50)],'farm.L':[('X',-60)],'uarm.R':[('Y',10),('X',-50)],'farm.R':[('X',-60)]}
POSES={'stride0':stride(0.25),'stride1':stride(0.75),'tuck':TUCK}
def lower_arms(p, deg):  # for wide A-pose rigs: rotate arms down to the sides
    p=dict(p); p['uarm.L']=[('Y',deg)]+p.get('uarm.L',[]); p['uarm.R']=[('Y',-deg)]+p.get('uarm.R',[]); return p
POSES['r_stride0']=lower_arms(stride(0.25),30)
