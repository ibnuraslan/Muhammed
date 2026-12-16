# prep a Tripo cast GLB: decimate, scale to height, face -Y, apply; save blend; ortho renders front+side
import bpy, sys, mathutils, math, time
a=sys.argv[sys.argv.index('--')+1:]
src, out, height, name = a[0], a[1], float(a[2]), a[3]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
o=[o for o in bpy.data.objects if o.type=='MESH'][0]
o.name=name; o.data.name=name+'_mesh'
for x in list(bpy.data.objects):
    if x!=o: bpy.data.objects.remove(x)
t=time.time()
n=len(o.data.vertices)
m=o.modifiers.new('dec','DECIMATE'); m.ratio=min(1.0,180000/n)
bpy.context.view_layer.objects.active=o; o.select_set(True)
bpy.ops.object.modifier_apply(modifier='dec')
print('decimated',n,'->',len(o.data.vertices),'%.0fs'%(time.time()-t))
# orient: arms span the longer horizontal axis -> make that X; face -Y (decided after looking at renders; arg5 = extra z rot deg)
rz=float(a[4]) if len(a)>4 else 0.0
bb=[mathutils.Vector(c) for c in o.bound_box]
h=max(v.z for v in bb)-min(v.z for v in bb)
s=height/h
o.scale=(s,s,s); o.rotation_euler=(0,0,math.radians(rz))
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
bb=[mathutils.Vector(c) for c in o.bound_box]
cx=(max(v.x for v in bb)+min(v.x for v in bb))/2; cy=(max(v.y for v in bb)+min(v.y for v in bb))/2; z0=min(v.z for v in bb)
for v in o.data.vertices: v.co-=mathutils.Vector((cx,cy,z0))
bpy.ops.object.shade_smooth()
bb=[mathutils.Vector(c) for c in o.bound_box]
print('bounds',[round(min(v[i] for v in bb),3) for i in range(3)],[round(max(v[i] for v in bb),3) for i in range(3)])
bpy.ops.wm.save_as_mainfile(filepath=out)
