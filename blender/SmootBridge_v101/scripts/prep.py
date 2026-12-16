# import Tripo GLB, scale to height, decimate to ~180k, face -Y, feet at z=0, save .blend
import bpy,sys,math
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]
src,out,H=a[0],a[1],float(a[2]); name=a[3]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
o=[x for x in bpy.data.objects if x.type=='MESH'][0]
o.name=name+".body"; o.data.name=name+"_body"
for x in bpy.data.objects:
    if x!=o and x.type!='MESH': bpy.data.objects.remove(x)
o.parent=None
bpy.context.view_layer.objects.active=o; o.select_set(True)
d=o.modifiers.new("dec",'DECIMATE'); d.ratio=180000/len(o.data.vertices)
bpy.ops.object.modifier_apply(modifier="dec")
s=H/o.dimensions.z; o.scale=(s,s,s)
bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
print("VERTS",len(o.data.vertices),"DIMS",o.dimensions[:])
bpy.ops.wm.save_as_mainfile(filepath=out)
