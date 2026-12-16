"""blender -b CHAR_dec.blend --python build_rig.py -- charname out.blend
Rotates the Tripo mesh to face -Y, builds a hand-made armature and skins it with heat weights."""
import bpy, sys, math, os
sys.path.insert(0, os.path.dirname(__file__))
from joints import J
from mathutils import Vector
a=sys.argv[sys.argv.index("--")+1:]
name,out=a[0],a[1]
j=J[name]
me=[x for x in bpy.data.objects if x.type=='MESH'][0]
me.name=name+"_body"
from mathutils import Matrix
me.data.transform(me.matrix_world); me.matrix_world=Matrix.Identity(4)
me.data.transform(Matrix.Rotation(math.radians(-90),4,'Z'))
arm=bpy.data.armatures.new(name+"_rig"); ao=bpy.data.objects.new(name+"_rig",arm)
bpy.context.scene.collection.objects.link(ao)
bpy.context.view_layer.objects.active=ao; bpy.ops.object.mode_set(mode='EDIT')
eb=arm.edit_bones
def B(n,h,t,parent=None,deform=True,conn=False,roll=0):
    b=eb.new(n); b.head=Vector(h); b.tail=Vector(t); b.use_deform=deform; b.roll=roll
    if parent: b.parent=eb[parent]; b.use_connect=conn
    return b
V=lambda k,s=1:(j[k][0]*s,j[k][1],j[k][2])
B("root",(0,0,0),(0,0.3,0),deform=False)
B("pelvis",V("pelvis"),V("spine"),"root")
B("spine",V("spine"),V("chest"),"pelvis",conn=True)
B("chest",V("chest"),V("neck"),"spine",conn=True)
B("neck",V("neck"),V("head"),"chest",conn=True)
B("head",V("head"),V("headtop"),"neck",conn=True)
for s,sx in (("L",1),("R",-1)):
    B("clav."+s,V("clav",sx),V("shoulder",sx),"chest")
    B("upperarm."+s,V("shoulder",sx),V("elbow",sx),"clav."+s,conn=True)
    B("forearm."+s,V("elbow",sx),V("wrist",sx),"upperarm."+s,conn=True)
    B("hand."+s,V("wrist",sx),V("handtip",sx),"forearm."+s,conn=True)
    B("thigh."+s,V("hip",sx),V("knee",sx),"pelvis")
    B("shin."+s,V("knee",sx),V("ankle",sx),"thigh."+s,conn=True)
    B("foot."+s,V("ankle",sx),V("toe",sx),"shin."+s,conn=True)
    B("toe."+s,V("toe",sx),V("toetip",sx),"foot."+s,conn=True)
    # IK controls
    an=Vector(V("ankle",sx)); B("foot_ik."+s,an,an+Vector((0,-0.12,0)),"root",deform=False)
    kn=Vector(V("knee",sx)); B("knee_pole."+s,kn+Vector((0,-0.5,0)),kn+Vector((0,-0.6,0)),"root",deform=False)
    wr=Vector(V("wrist",sx)); B("hand_ik."+s,wr,wr+Vector((0,0,-0.1)),"root",deform=False)
    el=Vector(V("elbow",sx)); B("elbow_pole."+s,el+Vector((0.15*sx,0.4,0)),el+Vector((0.15*sx,0.5,0)),"root",deform=False)
# consistent rolls
bpy.ops.armature.select_all(action='SELECT'); bpy.ops.armature.calculate_roll(type='GLOBAL_NEG_Y')
bpy.ops.object.mode_set(mode='POSE')
pb=ao.pose.bones
for s in "LR":
    c=pb["shin."+s].constraints.new('IK'); c.name="IK"; c.target=ao; c.subtarget="foot_ik."+s; c.pole_target=ao; c.pole_subtarget="knee_pole."+s; c.chain_count=2; c.pole_angle=math.radians(-90); c.influence=0
    c=pb["foot."+s].constraints.new('COPY_ROTATION'); c.name="FootRot"; c.target=ao; c.subtarget="foot_ik."+s; c.influence=0
    c=pb["forearm."+s].constraints.new('IK'); c.name="IK"; c.target=ao; c.subtarget="hand_ik."+s; c.pole_target=ao; c.pole_subtarget="elbow_pole."+s; c.chain_count=2; c.pole_angle=math.radians(-90); c.influence=0
    c=pb["hand."+s].constraints.new('COPY_ROTATION'); c.name="HandRot"; c.target=ao; c.subtarget="hand_ik."+s; c.influence=0
for p in pb: p.rotation_mode='XYZ'
bpy.ops.object.mode_set(mode='OBJECT')
# heat weights on a voxel proxy, transferred to the real mesh
px=me.copy(); px.data=me.data.copy(); bpy.context.scene.collection.objects.link(px); px.name="proxy"
r=px.modifiers.new("vr",'REMESH'); r.mode='VOXEL'; r.voxel_size=float(os.environ.get("VOX","0.008"))
bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active=px; px.select_set(True)
bpy.ops.object.modifier_apply(modifier="vr")
print("proxy verts",len(px.data.vertices))
bpy.ops.object.select_all(action='DESELECT'); px.select_set(True); ao.select_set(True); bpy.context.view_layer.objects.active=ao
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
print("proxy groups",len(px.vertex_groups), "unweighted", sum(1 for v in px.data.vertices if not v.groups))
for vg in px.vertex_groups: me.vertex_groups.new(name=vg.name)
dt=me.modifiers.new("dt",'DATA_TRANSFER'); dt.object=px; dt.use_vert_data=True; dt.data_types_verts={'VGROUP_WEIGHTS'}; dt.vert_mapping='POLYINTERP_NEAREST'
dt.layers_vgroup_select_src='ALL'; dt.layers_vgroup_select_dst='NAME'
bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active=me; me.select_set(True)
bpy.ops.object.modifier_apply(modifier="dt")
bpy.data.objects.remove(px)
me.parent=ao; m=me.modifiers.new("Armature",'ARMATURE'); m.object=ao
bpy.ops.object.vertex_group_normalize_all(lock_active=False)
print("unweighted real", sum(1 for v in me.data.vertices if not v.groups))
bpy.ops.wm.save_as_mainfile(filepath=out)
print("RIG_SAVED",out)
