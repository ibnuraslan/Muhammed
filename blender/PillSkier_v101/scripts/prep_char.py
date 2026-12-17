# prep_char.py -- GLB OUT.blend HEIGHT TARGET_VERTS
import bpy, sys, math, os
from mathutils import Vector
a=sys.argv[sys.argv.index("--")+1:]
src,out,H,TV=a[0],a[1],float(a[2]),int(a[3])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
ms=[o for o in bpy.context.scene.objects if o.type=='MESH']
for o in bpy.context.scene.objects: o.select_set(o.type=='MESH')
bpy.context.view_layer.objects.active=ms[0]
if len(ms)>1: bpy.ops.object.join()
o=bpy.context.view_layer.objects.active
bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM')
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
for e in [x for x in bpy.context.scene.objects if x!=o]: bpy.data.objects.remove(e)
nv=len(o.data.vertices)
if nv>TV:
    m=o.modifiers.new("dec",'DECIMATE'); m.ratio=TV/nv
    bpy.ops.object.modifier_apply(modifier=m.name)
zs=[v.co.z for v in o.data.vertices]; s=H/(max(zs)-min(zs))
o.scale=(s,s,s); bpy.ops.object.transform_apply(scale=True)
xs=[v.co.x for v in o.data.vertices]; ys=[v.co.y for v in o.data.vertices]; zs=[v.co.z for v in o.data.vertices]
cx,cy=(max(xs)+min(xs))/2,(max(ys)+min(ys))/2
for v in o.data.vertices: v.co.x-=cx; v.co.y-=cy; v.co.z-=min(zs)
o.name=os.path.basename(out).split('.')[0] if False else "BODY"
print("PREP",len(o.data.vertices),"x",round(min(xs)-cx,2),round(max(xs)-cx,2),"y",round(min(ys)-cy,2),round(max(ys)-cy,2))
bpy.ops.wm.save_as_mainfile(filepath=out)
