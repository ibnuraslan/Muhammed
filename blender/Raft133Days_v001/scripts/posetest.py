import bpy, sys, math, os
from mathutils import Vector, Matrix
P="/home/user/Muhammed/blender/pipeline/"
exec(open(P+"anim_lib.py").read()); exec(open(P+"hand_poses.py").read())
DECK=0.34
def ground_z(x,y): return 0.0
sc=bpy.context.scene
rig=bpy.data.objects["Sailor"]; R=make_human_ctrl(rig); add_hand_limits(rig); H=Human(R)
print("ROOTHEAD",H.root_head, "ANKLE",H.ankle, "HEAD", R.BN["head"].head_local, "WRIST", R.BN["wrist.L"].head_local, "SHO", R.BN["upperarm01.L"].head_local)
for b in ["lowerleg01.L","upperleg01.L","lowerarm01.L"]:
    pb=R.PB[b]; print(b, pb.use_ik_limit_x, pb.ik_min_x, pb.ik_max_x)
rig.parent=bpy.data.objects["Raft"]
f=1
# seiza: pelvis ~0.42 above deck (raft-local z=DECK+...)
def seiza(f, x=0, y=0.25, yaw=0, lean=8, h=0.44):
    H.key_root(f, Vector((x, y, DECK+h)), yaw=yaw, flex=lean*0.5)
    H.key_spine(f, flex=lean, head=(10,0))
    for s,sx in (("L",1),("R",-1)):
        # knee forward ~0.42 in front of hip, on deck; ankle behind under butt
        H.key_foot(s, f, Vector((x+0.11*sx, y+0.12)), yaw, lift=DECK+0.03-H.ankle[s].z+0.0, pitch=-75)
        pb=R.PB["Pole_knee."+s]; n="Pole_knee."+s
        pole=Vector((x+0.12*sx, y-1.0, DECK+0.1))
        pb.location=R.rest(n).to_3x3().inverted()@(pole-R.BN[n].head_local); pb.keyframe_insert("location",frame=f)
seiza(1)
for s in "LR": apply_pose(rig,s,"relaxed",1)
# hands in front of chest
sx=1
H.key_hand("L",1,Vector((0.08,-0.12,DECK+0.85)),Vector((-0.6,-0.6,0.2)),Vector((0.3,-0.2,-1)),pole=Vector((0.6,0.6,DECK+0.5)))
H.key_hand("R",1,Vector((-0.08,-0.12,DECK+0.85)),Vector((0.6,-0.6,0.2)),Vector((-0.3,-0.2,-1)),pole=Vector((-0.6,0.6,DECK+0.5)))
cam=bpy.data.cameras.new("Cam"); co=bpy.data.objects.new("Cam",cam); sc.collection.objects.link(co); sc.camera=co; cam.lens=35
sun=bpy.data.lights.new("Sun","SUN"); sun.energy=4; so=bpy.data.objects.new("Sun",sun); sc.collection.objects.link(so); so.rotation_euler=(0.8,0,2.5)
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Punchy'
sc.cycles.samples=12; sc.render.resolution_x=270; sc.render.resolution_y=480; sc.frame_set(1)
for i,(loc,tgt) in enumerate([((1.2,-2.4,1.2),(0,0.2,0.8)),((2.6,0.2,0.9),(0,0.2,0.7)),((0.2,-0.9,1.25),(0,0.1,1.15))]):
    co.location=loc; co.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath="//pt_%d.png"%i; bpy.ops.render.render(write_still=True)
