import bpy, numpy as np, math, sys
from mathutils import Vector, Matrix
argv=sys.argv[sys.argv.index('--')+1:]; RES=float(argv[0]); SPP=int(argv[1]); OUT=argv[2]
bpy.ops.wm.open_mainfile(filepath='/tmp/claude-0/s/358581630675/scratchpad/chars.blend')
for o in list(bpy.data.objects):
    if o.type!='MESH': bpy.data.objects.remove(o)
sc=bpy.context.scene
def ss(e0,e1,x): t=np.clip((x-e0)/(e1-e0),0,1); return t*t*(3-2*t)
def rig(name, side, splits, zgap_top, z_el, z_wr, z_sh, height, d1,d2,d3, xaxis_fore=None, xaxis_hand=None):
    o=bpy.data.objects[name]
    me=o.data; co=np.array([v.co for v in me.vertices]); 
    # mesh is in object space; bake object transform
    mw=np.array(o.matrix_world); co=co@mw[:3,:3].T+mw[:3,3]
    co[:,0]-=co[:,0].mean()*0+ (1.0 if 'benny' in name else 0.0)
    for v,c in zip(me.vertices,co): v.co=c
    o.matrix_world=Matrix()
    zs=np.array(sorted(splits)); sp=np.interp(co[:,2],zs,[splits[k] for k in sorted(splits)])
    sy=side*co[:,1]
    inarm=(sy>sp)&(co[:,2]<zgap_top)&(co[:,2]>0.30)
    top=splits[max(splits)]
    shoulder=(co[:,2]>=zgap_top)&(co[:,2]<0.84)
    wsh=ss(top-0.035,top+0.015,sy)*(1-ss(0.76,0.83,co[:,2]))
    warm=np.where(inarm,1.0,np.where(shoulder,wsh,0.0))
    ed=np.zeros(len(me.edges)*2,dtype=np.int64); me.edges.foreach_get('vertices',ed); ed=ed.reshape(-1,2)
    for it in range(4):
        acc=np.zeros(len(co)); cnt=np.zeros(len(co))
        np.add.at(acc,ed[:,0],warm[ed[:,1]]); np.add.at(acc,ed[:,1],warm[ed[:,0]]); np.add.at(cnt,ed[:,0],1); np.add.at(cnt,ed[:,1],1)
        avg=acc/np.maximum(cnt,1)
        warm=np.where(np.abs(avg-warm)>0.5,np.round(avg),warm)
    z=co[:,2]
    wh=ss(z_wr+0.015,z_wr-0.015,z); wf=ss(z_el+0.02,z_el-0.02,z)-wh; wu=1-wf-wh
    def cen(zc,tol=0.012):
        m=inarm&(np.abs(z-zc)<tol); return Vector(co[m].mean(0))
    E=cen(z_el); W=cen(z_wr); Hd=cen(z_wr-0.06)
    S=cen(zgap_top-0.02); S=Vector((S.x, S.y, z_sh))
    arm=bpy.data.armatures.new(name+'_arm'); ao=bpy.data.objects.new(name+'_rig',arm); sc.collection.objects.link(ao)
    bpy.context.view_layer.objects.active=ao; bpy.ops.object.mode_set(mode='EDIT')
    def mk(n,h,t,par=None):
        b=arm.edit_bones.new(n); b.head=h; b.tail=t; b.align_roll(Vector((1,0,0)))
        if par: b.parent=par; b.use_connect=False
        return b
    root=mk('root',Vector((0,0,0.5)),Vector((0,0,0.7)))
    u=mk('upper',S,E,root); f=mk('fore',E,W,u); h=mk('hand',W,W+(Hd-W).normalized()*0.09,f)
    bpy.ops.object.mode_set(mode='OBJECT')
    vg={n:o.vertex_groups.new(name=n) for n in ['root','upper','fore','hand']}
    for i in range(len(co)):
        a=warm[i]
        if a<1: vg['root'].add([i],1-a,'REPLACE')
        if a>0:
            for n,w in (('upper',wu[i]),('fore',wf[i]),('hand',wh[i])):
                if w*a>0: vg[n].add([i],float(w*a),'REPLACE')
    o.parent=ao; md=o.modifiers.new('arm','ARMATURE'); md.object=ao
    s=height/0.981; ao.scale=(s,s,s)
    # pose: FK by directions in character space
    bpy.context.view_layer.update()
    pb=ao.pose.bones
    L1=(E-S).length; L2=(W-E).length; L3=0.09
    def frame(head,d,xax):
        y=Vector(d).normalized(); x=Vector(xax); x=(x-y*x.dot(y)).normalized(); zz=x.cross(y)
        m=Matrix((x,y,zz)).transposed().to_4x4(); m.translation=head; return m
    e=S+Vector(d1).normalized()*L1; w=e+Vector(d2).normalized()*L2
    xu=Vector((0,-side,0))
    pb['upper'].matrix=frame(S,d1,xu); bpy.context.view_layer.update()
    pb['fore'].matrix=frame(e,d2,xaxis_fore or xu); bpy.context.view_layer.update()
    pb['hand'].matrix=frame(w,d3,xaxis_hand or xu); bpy.context.view_layer.update()
    return ao,o
# Leo raises LEFT arm (+Y side) palm out (bone +X = palm normal for left arm -> world forward)
leo_rig,leo=rig('leo_hartley',+1,{0.33:0.105,0.40:0.105,0.46:0.105,0.49:0.108,0.52:0.107,0.55:0.10,0.58:0.095,0.61:0.088,0.64:0.086,0.67:0.084},0.67,0.62,0.47,0.79,1.88,
   (0.55,0.3,-0.78),(0.93,0.05,0.36),(0.45,0.0,0.9),xaxis_fore=(0.7,-0.7,0),xaxis_hand=(1,0,0.12))
# Benny right arm (-Y), offering forward, palm medial
ben_rig,ben=rig('benny_walsh_suit',-1,{0.33:0.148,0.40:0.148,0.43:0.142,0.46:0.152,0.49:0.151,0.52:0.146,0.55:0.136,0.58:0.128},0.59,0.60,0.46,0.78,1.75,
   (0.62,-0.12,-0.78),(0.97,0.0,-0.05),(0.97,0.0,-0.2))
# envelope on Benny hand
bpy.ops.mesh.primitive_cube_add(size=1); env=bpy.context.object; env.name='envelope'; env.scale=(0.22,0.006,0.115)
bpy.ops.object.transform_apply(scale=True)
mw=bpy.data.materials.new('env'); mw.use_nodes=True; p=mw.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(0.92,0.92,0.9,1); p.inputs['Roughness'].default_value=0.4
env.data.materials.append(mw)
bpy.ops.mesh.primitive_cylinder_add(radius=0.018,depth=0.004); seal=bpy.context.object; seal.rotation_euler=(math.pi/2,0,0)
ms=bpy.data.materials.new('seal'); ms.use_nodes=True; p=ms.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(0.8,0.02,0.02,1); p.inputs['Roughness'].default_value=0.25
seal.data.materials.append(ms)
import json
# place characters in world: Benny left facing Leo, Leo in doorway facing Benny
ben_rig.location=(-0.42,-0.05,0); ben_rig.rotation_euler=(0,0,math.radians(-25))
leo_rig.location=(0.62,0.86,0.12); leo_rig.rotation_euler=(0,0,math.radians(200))
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get(); eb=ben.evaluated_get(dg); em=eb.to_mesh()
gi=ben.vertex_groups['hand'].index
hv=np.array([eb.matrix_world@em.vertices[v.index].co for v in ben.data.vertices if any(g.group==gi and g.weight>0.9 for g in v.groups)])
eb.to_mesh_clear()
cc=hv.mean(0); U,Sv,Vt=np.linalg.svd(hv-cc); ax=Vt[0]; nrm=Vt[2]
tip=hv[np.argmax((hv-cc)@ax)]; 
if (tip-cc)@np.array(ben_rig.matrix_world.to_3x3()@ben_rig.pose.bones['hand'].y_axis)<0: ax=-ax
if nrm[2]<0: nrm=-nrm
EO=json.loads(argv[3]) if len(argv)>3 else [0.0,0.0]
top=((hv-cc)@nrm).max()
c=Vector(cc+nrm*(top+0.004+EO[1])+ax*EO[0])
X=Vector(ax); Yn=Vector(nrm); Z=X.cross(Yn)
env.matrix_world=Matrix.Translation(c)@Matrix((X,Yn,Z)).transposed().to_4x4()
print('HAND',cc,nrm,Sv)
seal.parent=env; seal.matrix_parent_inverse=Matrix(); seal.location=(0,0.0035,0)
# ---------- environment ----------
def mat(n,c,r=0.5,spec=0.5):
    m=bpy.data.materials.new(n); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value=(*c,1); p.inputs['Roughness'].default_value=r; return m
def box(n,loc,size,m,rot=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=n; o.scale=size; o.rotation_euler.z=rot
    o.data.materials.append(m); return o
def srgb(h): h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]; return tuple(x/12.92 if x<=0.04045 else ((x+0.055)/1.055)**2.4 for x in c)
white=mat('wall',srgb('F4F1EA'),0.6); roofm=mat('roof',srgb('4F6F86'),0.35); red=mat('door',srgb('C8161D'),0.3)
interior=mat('int',srgb('B5703A'),0.7); glass=mat('glass',srgb('2FA9D6'),0.2); gp=glass.node_tree.nodes['Principled BSDF']; gp.inputs['Emission Color'].default_value=(*srgb('5CC4EA'),1); gp.inputs['Emission Strength'].default_value=0.6; trim=mat('trim',srgb('8A9AA8'),0.5)
yard=mat('yard',srgb('C9B48C'),0.8); grass=mat('grass',srgb('3FA535'),0.7)
# house: front wall at y=1.0 facing -Y; door centred at x=0.62
H=box('house',(3.1,3.5,3.0),(6.8,5.0,6.0),white)
cut=box('doorcut',(0.62,1.0,1.05),(1.1,1.6,2.1),white)
b=H.modifiers.new('b','BOOLEAN'); b.object=cut; b.operation='DIFFERENCE'; cut.hide_render=True; cut.hide_viewport=True
box('doorback',(0.62,1.78,1.05),(1.1,0.05,2.1),interior)
box('doorleaf',(0.92,1.45,1.05),(1.0,0.05,2.05),red,rot=math.radians(120))
box('doorframe_top',(0.62,0.98,2.15),(1.3,0.08,0.12),red)
for x in (0.02,1.22): box('jamb',(x,0.98,1.05),(0.1,0.08,2.2),red)
box('step',(0.62,0.8,0.06),(1.5,0.5,0.12),trim)
for x,zz in ((2.2,1.4),(3.9,1.4),(0.62,4.4),(2.2,4.4),(3.9,4.4)):
    box('win',(x,0.955,zz),(1.0,0.02,1.1),glass); box('wf',(x,0.985,zz),(1.15,0.03,1.25),trim)
box('band',(3.1,0.97,3.05),(6.9,0.06,0.15),trim)
# roof (gable along x)
bpy.ops.mesh.primitive_cube_add(size=1); r=bpy.context.object; r.name='roof'
import bmesh
me=r.data; bm=bmesh.new(); 
v=[bm.verts.new(p) for p in [(-0.6,0.6,6.0),(6.8,0.6,6.0),(6.8,6.4,6.0),(-0.6,6.4,6.0),(-0.6,3.5,7.6),(6.8,3.5,7.6)]]
for f in [(0,1,5,4),(2,3,4,5),(0,4,3),(1,2,5),(0,3,2,1)]: bm.faces.new([v[i] for i in f])
bm.to_mesh(me); bm.free(); me.materials.clear(); me.materials.append(roofm)
# tile ridges for texture
for i in range(12):
    yy=0.6+i*0.24; zz=6.0+(yy-0.6)/2.9*1.6
    box('tile',(3.1,yy,zz+0.03),(7.9,0.05,0.05),roofm).rotation_euler.x=-math.atan(1.6/2.9)
# ground
bpy.ops.mesh.primitive_plane_add(size=200); g=bpy.context.object; g.data.materials.append(grass)
box('yard',(1.5,-1.0,0.005),(7,5,0.01),yard)
# rice paddies: bright green strips left/right behind house plus far fields
pad=mat('paddy',srgb('6CCB2E'),0.35); pad2=mat('paddy2',srgb('43B02A'),0.35); water=mat('water',srgb('2FB5E0'),0.05)
for i in range(16):
    y0=-1.0+i*3.2; z0=i*0.55
    box('pd',(-9,y0,z0/2),(16,3.2,z0+0.02),pad if i%2 else pad2)
    box('wt',(-9,y0-1.55,z0+0.02),(16,0.12,0.06),water)
hill=mat('hill',srgb('1E8F6E'),0.8)
for x,y,sz in ((-25,60,18),(5,70,22),(35,58,16)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=sz,location=(x,y,-sz*0.35)); h_=bpy.context.object; h_.scale.z=0.6; h_.data.materials.append(hill); bpy.ops.object.shade_smooth()
# world sky
w=bpy.data.worlds.new('sky'); sc.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes['Background']
tc=nt.nodes.new('ShaderNodeTexCoord'); sep=nt.nodes.new('ShaderNodeSeparateXYZ'); ramp=nt.nodes.new('ShaderNodeValToRGB')
nt.links.new(tc.outputs['Generated'],sep.inputs[0]); nt.links.new(sep.outputs['Z'],ramp.inputs[0])
ramp.color_ramp.elements[0].position=0.5; ramp.color_ramp.elements[0].color=(*srgb('6CCBF0'),1)
ramp.color_ramp.elements[1].position=0.75; ramp.color_ramp.elements[1].color=(*srgb('1FA6E2'),1)
nt.links.new(ramp.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=1.4
bpy.ops.object.light_add(type='SUN'); sun=bpy.context.object; sun.data.energy=6.0; sun.data.color=(1,0.93,0.82); sun.data.angle=math.radians(2)
sun.rotation_euler=(math.radians(50),0,math.radians(-35))
# camera
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam
cam.data.lens=26; cam.location=(-0.6,-2.75,0.85)
tgt=Vector((0.25,0.5,1.45)); cam.rotation_euler=(tgt-cam.location).to_track_quat('-Z','Y').to_euler()
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=SPP; sc.cycles.use_denoising=True; sc.cycles.denoiser='OPENIMAGEDENOISE'
sc.render.resolution_x=int(1080*RES); sc.render.resolution_y=int(1920*RES); sc.render.resolution_percentage=100
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Punchy'
sc.render.threads_mode='AUTO'; sc.cycles.max_bounces=6
sc.render.filepath=OUT; bpy.ops.render.render(write_still=True)
if len(argv)>4: bpy.ops.wm.save_as_mainfile(filepath=argv[4])
