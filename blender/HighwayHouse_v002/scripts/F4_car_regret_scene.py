import bpy, numpy as np, math, sys
from mathutils import Vector, Matrix, Quaternion
argv=sys.argv[sys.argv.index('--')+1:]; RES=float(argv[0]); SAMP=int(argv[1]); OUT=argv[2]; MODE=argv[3] if len(argv)>3 else 'main'
sc=bpy.context.scene
leo=[o for o in bpy.data.objects if o.type=='MESH'][0]; leo.name='LEO'
me=leo.data; n=len(me.vertices); co=np.zeros(n*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
x,y,z=co[:,0],co[:,1],co[:,2]; ay=np.abs(y); s=np.sign(y)
def ss(a,b,v): t=np.clip((v-a)/(b-a),0,1); return t*t*(3-2*t)
zt=[0.975,1.005,1.035,1.065,1.095,1.125,1.155,1.185,1.215,1.245,1.275]; yt=[0.21,0.205,0.198,0.189,0.181,0.175,0.168,0.164,0.162,0.16,0.157]
thr=np.interp(z,zt,yt)
arm=np.where(z<1.27,(ay>thr).astype(float),ss(0.14,0.2,ay)*ss(1.6,1.5,z)); arm=np.where(z<0.68,0,arm)
up=ss(1.08,1.26,z); hand=1-ss(0.93,0.98,z); fore=1-up-hand; fore=np.clip(fore,0,1)
head=ss(1.56,1.62,z); leg=(1-ss(0.92,1.02,z)); shin=1-ss(0.48,0.56,z); thigh=leg-shin
spine=ss(1.15,1.25,z)-head; hips=1-head-spine-leg; hips=np.clip(hips,0,1)
body=1-arm
W={}
for side,lab in [(1,'L'),(-1,'R')]:
    m=(s==side)
    W['upper_'+lab]=arm*up*m; W['fore_'+lab]=arm*fore*m; W['hand_'+lab]=arm*hand*m
    W['thigh_'+lab]=body*thigh*m; W['shin_'+lab]=body*shin*m
W['head']=body*head; W['spine']=body*spine; W['hips']=body*hips
arm_d=bpy.data.armatures.new('rig'); rig=bpy.data.objects.new('rig',arm_d); sc.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig; bpy.ops.object.mode_set(mode='EDIT')
eb=arm_d.edit_bones
def B(nm,h,t,par=None):
    b=eb.new(nm); b.head=h; b.tail=t
    if par: b.parent=eb[par]
    return b
B('hips',(0,0,1.0),(0,0,1.22)); B('spine',(0,0,1.22),(0,0,1.56),'hips'); B('head',(0,0,1.56),(0,0,1.85),'spine')
for sd,lab in [(1,'L'),(-1,'R')]:
    B('upper_'+lab,(-0.05,0.2*sd,1.47),(-0.05,0.23*sd,1.16),'spine'); B('fore_'+lab,(-0.05,0.23*sd,1.16),(0.01,0.27*sd,0.955),'upper_'+lab)
    B('hand_'+lab,(0.01,0.27*sd,0.955),(0.02,0.28*sd,0.74),'fore_'+lab)
    B('thigh_'+lab,(0,0.1*sd,0.97),(0,0.1*sd,0.52),'hips'); B('shin_'+lab,(0,0.1*sd,0.52),(0,0.1*sd,0.08),'thigh_'+lab)
bpy.ops.object.mode_set(mode='OBJECT')
for nm,w in W.items():
    vg=leo.vertex_groups.new(name=nm); q=np.round(w*20)/20
    for val in np.unique(q):
        if val<=0: continue
        idx=np.nonzero(q==val)[0].tolist(); vg.add(idx,float(val),'REPLACE')
mod=leo.modifiers.new('arm','ARMATURE'); mod.object=rig; leo.parent=rig
# pose
P={}
def aim(nm,d):
    pb=rig.pose.bones[nm]; b=pb.bone
    if b.parent:
        par=rig.pose.bones[b.parent.name]
        h=par.matrix @ b.parent.matrix_local.inverted() @ b.head_local
    else: h=b.head_local
    rest=b.matrix_local.to_3x3(); rd=(b.tail_local-b.head_local).normalized()
    q=rd.rotation_difference(Vector(d).normalized())
    M=(q.to_matrix()@rest).to_4x4(); M.translation=h; pb.matrix=M; bpy.context.view_layer.update()
aim('hips',(-0.12,0,1)); aim('spine',(-0.02,0,1)); aim('head',(0.75,-0.12,1))
for sd,lab in [(1,'L'),(-1,'R')]:
    aim('thigh_'+lab,(1,0.05*sd,0.12)); aim('shin_'+lab,(0.3,0,-1))
    aim('upper_'+lab,(0.55,0.1*sd,-1)); aim('fore_'+lab,(0.85,-0.3*sd,0.95)); aim('hand_'+lab,(0.8,-0.2*sd,0.8))
# place rig: hip joint onto seat
SEAT=Vector((-0.35,0.38,0.0))
th=rig.pose.bones['thigh_L'].head
rig.location=(SEAT.x, SEAT.y, 0.70-0.97+0.0)
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get(); ev=leo.evaluated_get(dg); em=ev.to_mesh()
pc=np.zeros(len(em.vertices)*3); em.vertices.foreach_get('co',pc); pc=pc.reshape(-1,3)
mw=np.array(leo.matrix_world); pc=pc@mw[:3,:3].T+mw[:3,3]; ev.to_mesh_clear()
hL=pc[W['hand_L']>0.6]; hR=pc[W['hand_R']>0.6]
cL=hL.mean(0); cR=hR.mean(0); hd=np.array(rig.matrix_world@rig.pose.bones['head'].tail)
headc=np.array(rig.matrix_world@ rig.pose.bones['head'].head)*0.5+hd*0.5
print('cL',cL,'cR',cR,'head',headc)
c=(cL+cR)/2; w=(cL-cR); w/=np.linalg.norm(w)
camd=np.array([0.88,1.42,1.3])-c; camd/=np.linalg.norm(camd); nrm=headc-c; nrm/=np.linalg.norm(nrm); nrm=camd.copy(); nrm-=w*np.dot(nrm,w); nrm/=np.linalg.norm(nrm); u=np.cross(nrm,w)
# move card a bit toward fingers' middle along u, compute half width from hand inner surfaces
def inner(hv,sign):
    r=hv-c; du=r@u; dn=r@nrm; dw=r@w
    sel=(np.abs(dn)<0.012)&(np.abs(du)<0.05)
    return (dw[sel]*sign).min() if sel.any() else None
iL=inner(hL,1); iR=inner(hR,-1); print('inner',iL,iR)
H=0.125; hw=min(iL,iR)+0.012  # edge 12mm into grip
# shift card along normal so no hand vert penetrates the card slab
def pen(off):
    cc=c+nrm*off; cnt=0
    for hv in (hL,hR):
        r=hv-cc; cnt+=int(((np.abs(r@nrm)<0.004)&(np.abs(r@w)<hw)&(np.abs(r@u)<H/2)).sum())
    return cnt
best=min(np.arange(-0.03,0.031,0.002),key=lambda o:(pen(o),abs(o)))
print('pen at 0',pen(0),'best',best,pen(best),'hw',hw)
c=c+nrm*best
R=Matrix(((w[0],u[0],nrm[0]),(w[1],u[1],nrm[1]),(w[2],u[2],nrm[2])))
bpy.ops.mesh.primitive_cube_add(size=1); env=bpy.context.object; env.name='envelope'
env.scale=(2*hw,H,0.003); env.matrix_world=Matrix.Translation(Vector(c))@R.to_4x4()@Matrix.Diagonal((2*hw,H,0.003,1))
em_=bpy.data.materials.new('env'); em_.diffuse_color=(1,1,1,1); em_.use_nodes=True; bs=em_.node_tree.nodes['Principled BSDF']
bs.inputs['Base Color'].default_value=(0.95,0.93,0.88,1); bs.inputs['Roughness'].default_value=0.45; env.data.materials.append(em_)
# red seal on the side away from Leo (faces camera side)
bpy.ops.mesh.primitive_cylinder_add(radius=0.022,depth=0.004); seal=bpy.context.object
seal.matrix_world=Matrix.Translation(Vector(c+nrm*0.003-u*0.004))@R.to_4x4()
sm=bpy.data.materials.new('seal'); sm.use_nodes=True; b2=sm.node_tree.nodes['Principled BSDF']; b2.inputs['Base Color'].default_value=(0.75,0.02,0.02,1); b2.inputs['Roughness'].default_value=0.25; seal.data.materials.append(sm)
FL=bpy.data.materials.new('flap'); FL.use_nodes=True; FL.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0.72,0.68,0.6,1)
for sgn in (1,-1):
    a=c+w*sgn*hw*0.98+u*H*0.48; b=c-u*0.012
    mid=(a+b)/2+nrm*0.0018; d=b-a; L=np.linalg.norm(d); dd=d/L; pp=np.cross(nrm,dd)
    Rf=Matrix(((dd[0],pp[0],nrm[0]),(dd[1],pp[1],nrm[1]),(dd[2],pp[2],nrm[2])))
    bpy.ops.mesh.primitive_cube_add(size=1); fo=bpy.context.object; fo.matrix_world=Matrix.Translation(Vector(mid))@Rf.to_4x4()@Matrix.Diagonal((L,0.0025,0.0006,1)); fo.data.materials.append(FL)
np.save('/tmp/claude-0/s/706480053010/scratchpad/f4/card.npy',np.concatenate([c,w,u,nrm]))
# ---------- materials helper
def mat(nm,col,rough=0.4,metal=0.0,coat=0.0):
    m=bpy.data.materials.new(nm); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if coat: b.inputs['Coat Weight'].default_value=coat
    return m
def box(nm,loc,size,m,rot=(0,0,0),bev=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot); o=bpy.context.object; o.name=nm; o.scale=size
    if bev: bv=o.modifiers.new('b','BEVEL'); bv.width=bev; bv.segments=3
    o.data.materials.append(m); return o
def fabric(nm,c1,c2):
    m=bpy.data.materials.new(nm); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']
    tc=t.nodes.new('ShaderNodeTexCoord'); br=t.nodes.new('ShaderNodeTexWave'); br.inputs['Scale'].default_value=18; br.inputs['Distortion'].default_value=0.5
    t.links.new(tc.outputs['Object'],br.inputs['Vector'])
    mx=t.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[6].default_value=(*c1,1); mx.inputs[7].default_value=(*c2,1)
    t.links.new(br.outputs['Fac'],mx.inputs[0]); t.links.new(mx.outputs[2],b.inputs['Base Color'])
    bm=t.nodes.new('ShaderNodeBump'); bm.inputs['Strength'].default_value=0.35; t.links.new(br.outputs['Fac'],bm.inputs['Height']); t.links.new(bm.outputs[0],b.inputs['Normal'])
    nz=t.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=400; bm2=t.nodes.new('ShaderNodeBump'); bm2.inputs['Strength'].default_value=0.15
    t.links.new(nz.outputs['Fac'],bm2.inputs['Height']); t.links.new(bm.outputs[0],bm2.inputs['Normal']); t.links.new(bm2.outputs[0],b.inputs['Normal'])
    b.inputs['Roughness'].default_value=0.75; b.inputs['Sheen Weight'].default_value=0.4
    return m
RED=mat('carred',(0.75,0.03,0.02),0.25,0,1.0); INT=fabric('int',(0.10,0.40,0.46),(0.05,0.3,0.36)); DASH=mat('dash',(0.1,0.3,0.35),0.5)
ROOF=mat('liner',(0.08,0.5,0.6),0.5); CHROME=mat('chrome',(0.9,0.9,0.9),0.15,1.0); TIRE=mat('tire',(0.04,0.04,0.045),0.6)
CARD=mat('cardb',(0.72,0.48,0.25),0.7); TAPE=mat('tape',(0.85,0.7,0.4),0.3)
# car (forward +X, driver side +Y)
box('floor',(-0.1,0,0.33),(3.8,1.7,0.08),RED,bev=0.02)
box('side_R',(-0.1,-0.83,0.65),(3.8,0.06,0.6),RED,bev=0.02)
box('hood',(1.25,0,0.7),(1.1,1.7,0.6),RED,bev=0.08)
box('trunk',(-1.75,0,0.7),(0.5,1.7,0.6),RED,bev=0.06)
box('side_L_rear',(-1.15,0.83,0.65),(1.1,0.06,0.6),RED,bev=0.02)
box('dash',(0.66,0,0.98),(0.36,1.62,0.26),DASH,bev=0.08)
box('dashtop',(0.74,0,1.12),(0.5,1.6,0.06),DASH,rot=(0,math.radians(-12),0),bev=0.025)
bpy.ops.mesh.primitive_cylinder_add(radius=0.13,depth=0.14,location=(0.5,0.38,1.12),rotation=(0,math.radians(90),0)); bin_=bpy.context.object; bin_.scale=(1,1.3,0.7); bin_.data.materials.append(DASH)
GAUGE=mat('gauge',(0.95,0.95,0.92),0.3); NEED=mat('needle',(0.9,0.1,0.02),0.3)
for gy in (0.44,0.32):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.045,depth=0.01,location=(0.43,gy,1.12),rotation=(0,math.radians(80),0)); g=bpy.context.object; g.data.materials.append(GAUGE)
    em=g.data.materials[0]
    box('needle',(0.424,gy,1.13),(0.004,0.004,0.04),NEED,rot=(math.radians(35),math.radians(-10),0))
SCR=mat('screen',(0.02,0.15,0.2),0.08); box('screen',(0.5,0.0,1.1),(0.02,0.26,0.15),SCR,rot=(0,math.radians(-15),0),bev=0.005)
for vy in (0.62,-0.62,0.12,-0.12):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.045,minor_radius=0.008,location=(0.49,vy,1.02),rotation=(0,math.radians(80),0)); bpy.context.object.data.materials.append(CHROME)
box('console',(0.1,0,0.5),(0.7,0.22,0.3),DASH,bev=0.04)
bpy.ops.mesh.primitive_cylinder_add(radius=0.012,depth=0.16,location=(0.25,0,0.72)); bpy.context.object.data.materials.append(CHROME)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.03,location=(0.25,0,0.81)); bpy.context.object.data.materials.append(TIRE)
GLASS=bpy.data.materials.new('glass'); GLASS.use_nodes=True; gb=GLASS.node_tree.nodes['Principled BSDF']; gb.inputs['Base Color'].default_value=(0.85,0.95,1,1); gb.inputs['Transmission Weight'].default_value=1.0; gb.inputs['Roughness'].default_value=0.0; gb.inputs['IOR'].default_value=1.2
bpy.ops.mesh.primitive_plane_add(size=1,location=(0.88,0,1.37),rotation=(0,math.radians(-52),0)); ws=bpy.context.object; ws.scale=(0.6,1.55,1); ws.data.materials.append(GLASS)
bpy.ops.mesh.primitive_plane_add(size=1,location=(-0.45,-0.83,1.28),rotation=(math.radians(90),0,0)); pw=bpy.context.object; pw.scale=(1.9,0.58,1); pw.data.materials.append(GLASS)
box('rvm',(0.62,0.0,1.5),(0.03,0.24,0.07),TIRE,bev=0.01); box('rvmglass',(0.605,0.0,1.5),(0.005,0.22,0.055),CHROME)
box('sill',(-0.05,0.82,0.62),(1.2,0.08,0.06),TIRE,bev=0.01)
box('roof',(-0.55,0,1.62),(2.0,1.66,0.07),RED,bev=0.03); box('liner',(-0.55,0,1.575),(1.96,1.6,0.02),ROOF)
for yy in (0.8,-0.8):
    box('Apil',(0.65,yy,1.32),(0.05,0.05,0.7),RED,rot=(0,math.radians(-38),0))
    box('Bpil',(-0.62,yy,1.3),(0.1,0.06,0.62),RED); box('Cpil',(-1.5,yy,1.3),(0.1,0.06,0.62),RED,rot=(0,math.radians(20),0))
# open driver door, hinged at x=0.55
door=box('door',(0,0,0),(1.15,0.06,0.62),RED,bev=0.02); door.location=(-0.575,0,0.65)
bpy.ops.object.empty_add(location=(0.55,0.83,0)); hinge=bpy.context.object; door.parent=hinge; door.location=(-0.575,0,0.65); hinge.rotation_euler=(0,0,math.radians(-75))
box('doorpanel',(-0.575,-0.035,0.65),(1.1,0.01,0.5),INT).parent=hinge; bpy.data.objects['doorpanel'].location=(-0.575,-0.035,0.65)
# seats
for yy in (0.38,-0.38):
    box('cush',(-0.35,yy,0.52),(0.55,0.5,0.16),INT,bev=0.05)
    box('back',(-0.68,yy,0.95),(0.14,0.5,0.75),INT,rot=(0,math.radians(-12),0),bev=0.05)
    box('headrest',(-0.79,yy,1.47),(0.1,0.28,0.18),INT,rot=(0,math.radians(-12),0),bev=0.04)
    for py in (-0.08,0.08): 
        bpy.ops.mesh.primitive_cylinder_add(radius=0.008,depth=0.12,location=(-0.76,yy+py,1.36)); bpy.context.object.data.materials.append(CHROME)
box('rearseat',(-1.25,0,0.52),(0.5,1.5,0.16),INT,bev=0.05); box('rearback',(-1.52,0,0.92),(0.14,1.5,0.7),INT,rot=(0,math.radians(-10),0),bev=0.05)
# boxes on back seat
import random; random.seed(3)
for i,(bx,by,bz,sz) in enumerate([(-1.25,-0.35,0.78,0.36),(-1.25,0.2,0.75,0.32),(-1.22,-0.3,1.12,0.3),(-1.25,0.25,1.06,0.28),(-1.2,0.32,1.37,0.27),(-1.25,-0.05,1.36,0.26)]):
    b=box('box%d'%i,(bx,by,bz),(sz,sz*1.1,sz*0.95),CARD,rot=(0,0,math.radians(random.uniform(-8,8))),bev=0.005)
    box('tape%d'%i,(bx,by,bz+sz*0.475),(sz*1.01,0.05,0.004),TAPE,rot=(0,0,b.rotation_euler.z))
# steering wheel
bpy.ops.mesh.primitive_torus_add(major_radius=0.17,minor_radius=0.018,location=(0.36,0.38,1.08),rotation=(0,math.radians(-60),0)); sw=bpy.context.object; sw.data.materials.append(TIRE)
SWC=Vector((0.36,0.38,1.08)); ax=Vector((math.cos(math.radians(-60)+math.pi/2)*0,0,0))
bpy.ops.mesh.primitive_cylinder_add(radius=0.045,depth=0.05,location=SWC,rotation=(0,math.radians(-60),0)); hub=bpy.context.object; hub.data.materials.append(TIRE)
bpy.ops.mesh.primitive_cylinder_add(radius=0.014,depth=0.006,location=SWC+Vector((-0.022,0,0.013)),rotation=(0,math.radians(-60),0)); bpy.context.object.data.materials.append(CHROME)
for ang in (0,120,240):
    bpy.ops.mesh.primitive_cube_add(size=1,location=SWC); sp=bpy.context.object; sp.scale=(0.012,0.03,0.16)
    sp.rotation_euler=(math.radians(ang),math.radians(-60),0); sp.rotation_mode='XYZ'
    sp.matrix_world=Matrix.Translation(SWC)@Matrix.Rotation(math.radians(-60),4,'Y')@Matrix.Rotation(math.radians(ang),4,'Z')@Matrix.Translation((0,0.08,0))@Matrix.Diagonal((0.03,0.16,0.014,1))
    sp.data.materials.append(TIRE)
bpy.ops.mesh.primitive_cylinder_add(radius=0.03,depth=0.3,location=(0.5,0.38,1.0),rotation=(0,math.radians(-60+90+0),0)); bpy.context.object.data.materials.append(TIRE)
for wx in (0.95,-1.35):
    for wy in (0.85,-0.85):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.3,depth=0.22,location=(wx,wy,0.3),rotation=(math.radians(90),0,0)); bpy.context.object.data.materials.append(TIRE)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.17,depth=0.23,location=(wx,wy,0.3),rotation=(math.radians(90),0,0)); bpy.context.object.data.materials.append(CHROME)

# environment
GR=mat('grass',(0.12,0.5,0.08),0.8); ASP=mat('asph',(0.16,0.17,0.19),0.6); CON=mat('conc',(0.75,0.75,0.72),0.6); LINE=mat('line',(0.95,0.95,0.9),0.5)
WH=mat('white',(0.92,0.92,0.9),0.5); RRF=mat('roofc',(0.55,0.08,0.05),0.5); TR=mat('tree',(0.05,0.38,0.06),0.7); WIN=mat('win',(0.1,0.45,0.6),0.1)
bpy.ops.mesh.primitive_plane_add(size=400,location=(0,0,0)); bpy.context.object.data.materials.append(GR)
box('road',(0,3.5,0.01),(400,5,0.02),ASP)
# elevated highway behind (-Y)
box('emb',(0,-34,2.5),(400,14,5),CON); box('hw',(0,-34,5.05),(400,13,0.1),ASP)
for k in range(-40,40): box('ln',(k*5,-34,5.11),(2.5,0.15,0.01),LINE)
box('barrier',(0,-27.2,5.5),(400,0.3,0.9),CON)
# farmhouse
HX,HY=-5,-22
box('house',(HX,HY,2.2),(7,6,4.4),WH); 
bpy.ops.mesh.primitive_cone_add(vertices=4,radius1=5.6,depth=2.6,location=(HX,HY,5.7),rotation=(0,0,math.radians(45))); r=bpy.context.object; r.scale=(1.0,0.85,1); r.data.materials.append(RRF)
for wx in (HX-1.8,HX+1.8): box('w',(wx,HY+3.05,2.6),(1.1,0.1,1.2),WIN)
box('dr',(HX,HY+3.05,1.1),(1.1,0.1,2.1),RRF)
for tx,ty,tr in [(-24,-18,2.5),(-11,-25,2.2),(-30,-26,3),(6,-22,2.5),(14,-26,3),(-14,-16,1.8)]:
    bpy.ops.mesh.primitive_uv_sphere_add(radius=tr,location=(tx,ty,tr*1.2)); bpy.context.object.data.materials.append(TR); bpy.ops.object.shade_smooth()
# world + sun
wd=bpy.data.worlds.new('sky'); sc.world=wd; wd.use_nodes=True; nt=wd.node_tree; bg=nt.nodes['Background']
tc=nt.nodes.new('ShaderNodeTexCoord'); sep=nt.nodes.new('ShaderNodeSeparateXYZ'); ramp=nt.nodes.new('ShaderNodeValToRGB')
nt.links.new(tc.outputs['Generated'],sep.inputs[0]); nt.links.new(sep.outputs['Z'],ramp.inputs[0])
ramp.color_ramp.elements[0].position=0.5; ramp.color_ramp.elements[0].color=(0.1,0.6,0.95,1)
ramp.color_ramp.elements[1].position=0.8; ramp.color_ramp.elements[1].color=(0.0,0.25,0.9,1)
nt.links.new(ramp.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=1.0
sd=bpy.data.lights.new('sun','SUN'); sd.energy=7.5; sd.color=(1.0,0.62,0.32); sd.angle=math.radians(1.5)
so=bpy.data.objects.new('sun',sd); sc.collection.objects.link(so)
so.rotation_euler=Vector((-1.0,-0.55,-0.32)).to_track_quat('-Z','Y').to_euler()  # light travels from +X+Y (front-left) toward -X-Y
# warm bounce fill on face
ar=bpy.data.lights.new('fill','AREA'); ar.energy=90; ar.size=1.0; ar.color=(1.0,0.75,0.55)
ao=bpy.data.objects.new('fill',ar); sc.collection.objects.link(ao); ao.location=(1.0,1.6,1.4)
ao.rotation_euler=(Vector((-0.2,0.4,1.4))-ao.location).to_track_quat('-Z','Y').to_euler()
# camera
cd=bpy.data.cameras.new('cam'); cd.lens=30; cam=bpy.data.objects.new('cam',cd); sc.collection.objects.link(cam); sc.camera=cam
cd.dof.use_dof=True; cd.dof.aperture_fstop=4.0
if MODE=='hands':
    cd.lens=110; tgt=Vector(c); cam.location=Vector((0.88,1.42,1.3)); cd.dof.use_dof=False
else:
    cd.lens=36; cam.location=(0.88,1.42,1.3); tgt=Vector((-0.08,0.3,1.08))
cam.rotation_euler=(tgt-cam.location).to_track_quat('-Z','Y').to_euler()
cd.dof.focus_distance=(Vector(c)-cam.location).length
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=SAMP; sc.cycles.use_denoising=True; sc.cycles.denoiser='OPENIMAGEDENOISE'
sc.render.threads_mode='AUTO'
sc.render.resolution_x=1080; sc.render.resolution_y=1920; sc.render.resolution_percentage=int(RES)
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Punchy'
sc.cycles.max_bounces=6
sc.render.filepath=OUT; bpy.ops.render.render(write_still=True)
