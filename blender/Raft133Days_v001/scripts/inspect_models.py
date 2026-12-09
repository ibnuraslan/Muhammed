import bpy, sys, glob, os
for f in sorted(glob.glob("models/*.glb")):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=f)
    obs=bpy.data.objects
    import mathutils
    mn=[1e9]*3; mx=[-1e9]*3
    bpy.context.view_layer.update()
    for o in obs:
        if o.type=='MESH':
            for c in o.bound_box:
                w=o.matrix_world@mathutils.Vector(c)
                for i in range(3): mn[i]=min(mn[i],w[i]); mx[i]=max(mx[i],w[i])
    print("FILE",os.path.basename(f),"objs",len(obs),"meshes",sum(o.type=='MESH' for o in obs),"arm",[o.name for o in obs if o.type=='ARMATURE'],
      "acts",[(a.name,tuple(map(int,a.frame_range))) for a in bpy.data.actions],"bbox",[round(a,2) for a in mn],[round(a,2) for a in mx],
      "mats",len(bpy.data.materials),"imgs",[ (i.name,i.size[:]) for i in bpy.data.images][:6], "shapekeys",[o.name for o in obs if o.type=='MESH' and o.data.shape_keys])
