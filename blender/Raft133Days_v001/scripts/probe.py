import bpy
from mathutils import Vector
sc=bpy.context.scene; OB=bpy.data.objects
rig=OB["Sailor"]; resc=OB["Rescuer"]
def pp(r,s):
    pb=r.pose.bones; return r.matrix_world@((pb["finger1-3."+s].tail+pb["finger2-3."+s].tail)/2)
def ik(r,s): return r.matrix_world@r.pose.bones["IK_hand."+s].head
def wr(r,s): return r.matrix_world@r.pose.bones["wrist."+s].head
for f in (1405,2044,2144,3200,3300):
    sc.frame_set(f)
    print("F",f,"L wrist",[round(x,2) for x in wr(rig,"L")],"L IK",[round(x,2) for x in ik(rig,"L")],"R wrist",[round(x,2) for x in wr(rig,"R")],"R IK",[round(x,2) for x in ik(rig,"R")])
    print("  can",[round(x,2) for x in OB["WaterCan"].matrix_world.translation],"gull",[round(x,2) for x in OB["Gull"].matrix_world.translation], "resc R wrist",[round(x,2) for x in wr(resc,"R")],"resc IK",[round(x,2) for x in ik(resc,"R")], "shoulderL", [round(x,2) for x in rig.matrix_world@rig.pose.bones["upperarm01.L"].head])
