import bpy, json, sys
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
sc=bpy.context.scene; ch=bpy.data.objects['Chair7']; fr=bpy.data.objects.get('Father_Rig') or bpy.data.objects['Father_rig']
bodies=[o for o in bpy.data.objects if o.parent==fr and o.type=='MESH' and not o.hide_render]
res={}
for f in range(2158, 2392, 6):
    sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get()
    ce=ch.evaluated_get(dg); cm=ce.to_mesh()
    bvh=BVHTree.FromPolygons([ch.matrix_world@v.co for v in cm.vertices],[p.vertices[:] for p in cm.polygons]); ce.to_mesh_clear()
    n=0
    for b in bodies:
        if b.hide_get() : pass
        be=b.evaluated_get(dg); bm=be.to_mesh()
        for v in bm.vertices[::3]:
            p=b.matrix_world@v.co
            loc,nor,i,d=bvh.find_nearest(p)
            if loc is not None and d<0.03 and (p-loc).dot(nor)<-0.005: n+=1
        be.to_mesh_clear()
    hips=fr.matrix_world@(fr.pose.bones.get('mixamorig:Hips') or fr.pose.bones['hips']).head
    res[f]=n
print('SEATCHK', json.dumps({k:v for k,v in res.items() if v}), 'frames', len(res), 'hips', [round(x,3) for x in hips])
