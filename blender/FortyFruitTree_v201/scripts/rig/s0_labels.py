"""Heuristic part labels (no Tripo parts export): texture colour + geometry. Writes labels npy (per welded vertex) + debug.
args: model.glb out_prefix"""
import bpy, sys, bmesh, numpy as np, time
a = sys.argv[sys.argv.index('--') + 1:]
T=time.time()
def log(*x): print('[s0 %.0fs]'%(time.time()-T),*x,flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=a[0])
hi=[o for o in bpy.data.objects if o.type=='MESH'][0]
hi.data.transform(hi.matrix_world); hi.matrix_world.identity()
bm=bmesh.new(); bm.from_mesh(hi.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6); bm.to_mesh(hi.data); bm.free()
me=hi.data; n=len(me.vertices); log('verts',n)
co=np.empty(n*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
img=[i for i in bpy.data.images if 'basecolor' in i.name][0]
W,Hh=img.size; px=np.empty(W*Hh*4,np.float32); img.pixels.foreach_get(px); px=px.reshape(Hh,W,4)
uv=np.empty(len(me.loops)*2,np.float32); me.uv_layers.active.data.foreach_get('uv',uv); uv=uv.reshape(-1,2)
lv=np.empty(len(me.loops),np.int64); me.loops.foreach_get('vertex_index',lv)
ix=np.clip((uv[:,0]%1)*W,0,W-1).astype(int); iy=np.clip((uv[:,1]%1)*Hh,0,Hh-1).astype(int)
lc=px[iy,ix,:3]
col=np.zeros((n,3)); cnt=np.zeros(n); np.add.at(col,lv,lc); np.add.at(cnt,lv,1); col/=np.maximum(cnt,1)[:,None]
np.save(a[1]+'_col.npy',col.astype(np.float32)); np.save(a[1]+'_co.npy',co.astype(np.float32))
log('colours done')
