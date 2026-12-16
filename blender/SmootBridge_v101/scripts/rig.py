# build MPFB-named armature for a Tripo cast mesh (faces +X, left=+Y), auto weights
import bpy,sys,time
import numpy as np
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; out=a[0]; name=a[1]
o=[x for x in bpy.data.objects if x.type=='MESH'][0]
n=len(o.data.vertices); co=np.zeros(n*3); o.data.vertices.foreach_get('co',co); co=co.reshape(-1,3)
H=co[:,2].max()
def sl(f,side,ymin=0.0):
    s=co[np.abs(co[:,2]-f*H)<0.006]
    s=s[s[:,1]*side>ymin]
    return s
def outer(f,side):
    # outermost cluster (arm) on a side
    s=sl(f,side); ys=np.sort(s[:,1]*side); g=np.where(np.diff(ys)>0.015)[0]
    lo=ys[g[-1]+1] if len(g) else ys[0]
    c=s[s[:,1]*side>=lo]; return Vector((c[:,0].mean(),c[:,1].mean(),f*H))
def legc(f,side):
    s=sl(f,side,0.0); return Vector((s[:,0].mean(),s[:,1].mean(),f*H))
J={}
for s,S in ((1,'L'),(-1,'R')):
    wr=outer(0.47,s); el=outer(0.61,s); hd=outer(0.42,s)
    top=sl(0.77,s); shy=np.abs(top[:,1]).max()-0.05*H/1.86
    sh=Vector((-0.01,shy*s,0.775*H))
    J['sh'+S]=sh; J['el'+S]=el; J['wr'+S]=wr; J['ht'+S]=hd
    
    J['kn'+S]=legc(0.28,s); J['kn'+S].x+=0.02
    J['hip'+S]=Vector((0.0,J['kn'+S].y*0.72,0.505*H))
    J['an'+S]=legc(0.05,s); J['an'+S].x-=0.02
    ft=co[(co[:,2]<0.04*H)&(co[:,1]*s>0)]; J['toe'+S]=Vector((ft[:,0].max()-0.03,J['an'+S].y,0.02*H))
for k,v in J.items(): print("J",k,tuple(round(x,3) for x in v))
arm=bpy.data.armatures.new(name+"_rig"); r=bpy.data.objects.new(name+"_rig",arm); bpy.context.scene.collection.objects.link(r)
bpy.context.view_layer.objects.active=r; bpy.ops.object.mode_set(mode='EDIT')
E=arm.edit_bones
def B(nm,h,t,par=None,conn=False):
    b=E.new(nm); b.head=h; b.tail=t; b.roll=0
    if par: b.parent=E[par]; b.use_connect=conn
    return b
z=lambda f:f*H
B("root",(0,0,z(.50)),(0,0,z(.56)))
B("spine01",(0,0,z(.56)),(0,0,z(.64)),"root",True)
B("spine03",(0,0,z(.64)),(0,0,z(.72)),"spine01",True)
B("spine05",(0,0,z(.72)),(-0.01,0,z(.825)),"spine03",True)
B("neck01",(-0.01,0,z(.825)),(0.0,0,z(.875)),"spine05",True)
B("head",(0.0,0,z(.875)),(0.0,0,z(1.0)),"neck01",True)
for S in 'LR':
    s=1 if S=='L' else -1
    sh,el,wr,ht=J['sh'+S],J['el'+S],J['wr'+S],J['ht'+S]
    B("clavicle."+S,(0,0.03*s,z(.80)),sh,"spine05")
    B("upperarm01."+S,sh,(sh+el)/2,"clavicle."+S,True); B("upperarm02."+S,(sh+el)/2,el,"upperarm01."+S,True)
    B("lowerarm01."+S,el,(el+wr)/2,"upperarm02."+S,True); B("lowerarm02."+S,(el+wr)/2,wr,"lowerarm01."+S,True)
    B("wrist."+S,wr,ht,"lowerarm02."+S,True)
    hp,kn,an,toe=J['hip'+S],J['kn'+S],J['an'+S],J['toe'+S]
    B("upperleg01."+S,hp,(hp+kn)/2,"root"); B("upperleg02."+S,(hp+kn)/2,kn,"upperleg01."+S,True)
    B("lowerleg01."+S,kn,(kn+an)/2,"upperleg02."+S,True); B("lowerleg02."+S,(kn+an)/2,an,"lowerleg01."+S,True)
    B("foot."+S,an,toe,"lowerleg02."+S,True)
bpy.ops.object.mode_set(mode='OBJECT')
for b in arm.bones: b.use_deform=True
t=time.time()
for vox in (0.011, 0.016, 0.022, 0.03):
    p=o.copy(); p.data=o.data.copy(); bpy.context.scene.collection.objects.link(p); p.name="proxy"
    p.vertex_groups.clear(); p.modifiers.clear()
    m=p.modifiers.new("vr",'REMESH'); m.mode='VOXEL'; m.voxel_size=vox*H/1.86
    bpy.ops.object.select_all(action='DESELECT'); p.select_set(True); bpy.context.view_layer.objects.active=p
    bpy.ops.object.modifier_apply(modifier="vr")
    # keep only the largest connected piece
    import bmesh
    bm=bmesh.new(); bm.from_mesh(p.data); bm.verts.ensure_lookup_table()
    seen=set(); parts=[]
    for v in bm.verts:
        if v.index in seen: continue
        st=[v]; comp=[]; seen.add(v.index)
        while st:
            x=st.pop(); comp.append(x)
            for e in x.link_edges:
                y=e.other_vert(x)
                if y.index not in seen: seen.add(y.index); st.append(y)
        parts.append(comp)
    parts.sort(key=len)
    for comp in parts[:-1]: bmesh.ops.delete(bm, geom=comp, context='VERTS')
    bm.to_mesh(p.data); bm.free()
    print("PROXY verts",len(p.data.vertices),"vox",vox,"parts",len(parts))
    r.select_set(True); bpy.context.view_layer.objects.active=r
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    un=sum(1 for v in p.data.vertices if not v.groups); print("proxy unweighted",un)
    if un < 0.01*len(p.data.vertices): break
    bpy.data.objects.remove(p)
for b in arm.bones: o.vertex_groups.new(name=b.name)
dt=o.modifiers.new("dt",'DATA_TRANSFER'); dt.object=p; dt.use_vert_data=True; dt.data_types_verts={'VGROUP_WEIGHTS'}
dt.vert_mapping='POLYINTERP_NEAREST'; dt.layers_vgroup_select_src='ALL'; dt.layers_vgroup_select_dst='NAME'
bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
bpy.ops.object.modifier_apply(modifier="dt")
bpy.data.objects.remove(p)
o.parent=r; am=o.modifiers.new("Armature",'ARMATURE'); am.object=r
print("WEIGHTS took",time.time()-t)
print("UNWEIGHTED",sum(1 for v in o.data.vertices if not v.groups))
bpy.ops.wm.save_as_mainfile(filepath=out)
