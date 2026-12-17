import bpy, sys, bmesh, time, numpy as np
a=sys.argv[sys.argv.index('--')+1:]; glb,out=a[0],a[1]; ratio=float(a[2])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
for o in list(bpy.data.objects):
    if o.type=='MESH' and not o.parent: bpy.data.objects.remove(o)   # stray Icosphere
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; arm.name='Leo_Rig'
hi=[o for o in bpy.data.objects if o.type=='MESH'][0]; hi.name='Leo_HI'
bm=bmesh.new(); bm.from_mesh(hi.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.to_mesh(hi.data); bm.free()

try: hi.data.attributes.remove(hi.data.attributes['custom_normal'])
except Exception as e: print('cn',e)
for p in hi.data.polygons: pass
hi.data.shade_smooth()
lo=hi.copy(); lo.data=hi.data.copy(); lo.name='Leo_Body'; bpy.context.scene.collection.objects.link(lo)
# protect group: face/head front + hands get finer density
n=len(lo.data.vertices); co=np.empty(n*3); lo.data.vertices.foreach_get('co',co); co=co.reshape(-1,3)
w=np.zeros(n)
face=(co[:,2]>0.85)&(co[:,0]>0.0)          # head front
hand=(co[:,2]<0.52)&(np.abs(co[:,1])>0.11)&(co[:,2]>0.38)
w[face]=1.0; w[hand]=0.7
g=lo.vertex_groups.new(name='dec_protect')
for val in (1.0,0.7):
    idx=np.nonzero(w==val)[0].tolist()
    if idx: g.add(idx,val,'REPLACE')
m=lo.modifiers.new('Dec','DECIMATE'); m.ratio=ratio; pass
lo.modifiers.move(len(lo.modifiers)-1,0)
bpy.context.view_layer.objects.active=lo
t=time.time(); bpy.ops.object.modifier_apply(modifier='Dec'); print('dec',time.time()-t)
lo.vertex_groups.remove(lo.vertex_groups['dec_protect'])
n=len(lo.data.vertices); co=np.empty(n*3); lo.data.vertices.foreach_get('co',co); co=co.reshape(-1,3)
print('LOWVERTS',n,'faces',len(lo.data.polygons),'face-region verts',((co[:,2]>0.85)&(co[:,0]>0)).sum(),'hand verts',((co[:,2]<0.52)&(np.abs(co[:,1])>0.11)&(co[:,2]>0.38)).sum())
hi.hide_render=True
bpy.ops.wm.save_as_mainfile(filepath=out)
