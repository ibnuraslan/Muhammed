"""01: import the Tripo bust, trim to the left ear region, merge UV-seam splits, decimate far areas,
subdivide the lobe for macro detail, round the piercing channel and flatten its openings.
blender -b --python 01_prep_bust.py -- bust.glb out.blend"""
import bpy, bmesh, sys, math
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=a[0], merge_vertices=True)
o=[o for o in bpy.data.objects if o.type=='MESH'][0]; o.name='Head'; me=o.data; me.name='Head'
Lc=Vector((0.2448,-0.0725,0.5105))           # lateral opening of the piercing (measured)
A=Vector((0.978,0.021,0.208)).normalized()   # post axis, medial -> lateral
T=0.030; O=Lc-A*T                            # medial opening
bm=bmesh.new(); bm.from_mesh(me)
bmesh.ops.delete(bm,geom=[v for v in bm.verts if (v.co-Lc).length>0.26 or v.co.x<0.0],context='VERTS')
bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-6)
print('trim',len(bm.verts))
bm.to_mesh(me); bm.free()
# decimate far region
bpy.context.view_layer.objects.active=o; o.select_set(True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT')
for v in me.vertices: v.select=(v.co-Lc).length>0.085
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='VERT')
bpy.ops.mesh.decimate(ratio=0.3)
bpy.ops.object.mode_set(mode='OBJECT')
print('after decimate',len(me.vertices))
bm=bmesh.new(); bm.from_mesh(me)
Lm=(Lc+O)/2
def inreg(co,r): return (co-Lm).length<r and co.z<0.556
uv=bm.loops.layers.uv.active
for it,(r,sm) in enumerate(((0.036,0.6),(0.033,0.3))):
    ed=[e for e in bm.edges if inreg(e.verts[0].co,r) and inreg(e.verts[1].co,r)]
    bmesh.ops.subdivide_edges(bm,edges=ed,cuts=1,use_grid_fill=True,smooth=sm,use_smooth_even=True)
    print('subdiv',it,len(bm.verts))
bm.normal_update()
# piercing channel: round it to the post and flatten both openings perpendicular to the post axis
def frame(co):
    q=co-O; h=q.dot(A); rv=q-A*h; return h,rv,rv.length
RCH=0.0019
cand=[]
for v in bm.verts:
    if (v.co-Lm).length>0.05: continue
    h,rv,rho=frame(v.co)
    if rho<0.03: cand.append(v)
# 1) channel walls -> clean cylinder; 2) flatten the faces around both openings
surf=[]
for v in cand:
    h,rv,rho=frame(v.co); nd=v.normal.dot(A)
    if -0.002<h<T+0.002 and rho<0.012 and abs(nd)<0.55 and (rv.normalized().dot(v.normal)<-0.2 if rho>1e-6 else True):
        v.co=O+A*min(T,max(0.0,h))+(rv.normalized() if rho>1e-6 else Vector((0,0,1)))*RCH; continue
    w=1.0 if rho<0.012 else max(0.0,1-(rho-0.012)/0.012); w=w*w*(3-2*w)
    if h<T*0.5 and nd<-0.2: v.co=v.co-A*(h*w); surf.append((v,0))
    elif h>T*0.5 and nd>0.2: v.co=v.co-A*((h-T)*w); surf.append((v,1))
# 3) per-side, per-angle hole radius -> remap so each opening is a round hole of radius RCH
U=A.cross(Vector((0,0,1))).normalized(); V=A.cross(U)
def ang(rv): return (math.degrees(math.atan2(rv.dot(V),rv.dot(U)))+360)%360
for side in (0,1):
    rh=[0.012]*36
    for v,sd in surf:
        if sd!=side: continue
        h,rv,rho=frame(v.co)
        if rho<0.012: b=int(ang(rv)//10); rh[b]=min(rh[b],rho)
    rh=[max(RCH,min(x,0.0075)) for x in rh]
    for v,sd in surf:
        if sd!=side: continue
        h,rv,rho=frame(v.co)
        if rho>=0.012 or rho<1e-7: continue
        f=ang(rv)/10.0; b=int(f)%36; t=f-int(f); R0=rh[b]*(1-t)+rh[(b+1)%36]*t
        nr=RCH+max(0.0,(rho-R0))/(0.012-R0)*(0.012-RCH) if rho>R0 else RCH
        v.co=O+A*(0.0 if side==0 else T)+rv.normalized()*nr
bm.normal_update()
bm.to_mesh(me); bm.free()
me.shade_smooth() if hasattr(me,'shade_smooth') else None
for p in me.polygons: p.use_smooth=True
o['Lc']=Lc[:]; o['A']=A[:]; o['O']=O[:]; o['T']=T
bpy.ops.wm.save_as_mainfile(filepath=a[1],compress=True)
print('PREP_DONE',len(me.vertices),len(me.polygons))
