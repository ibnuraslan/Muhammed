import bpy
sc=bpy.context.scene
car=bpy.data.objects['CarRig']
car.location=(137.0,-40.0,0.0); car.keyframe_insert('location',frame=1315)
for fc in car.animation_data.action.fcurves if hasattr(car.animation_data.action,'fcurves') else []:
    for k in fc.keyframe_points: k.interpolation='LINEAR'
cam=sc.camera; aim=[c.target for c in cam.constraints if c.type=='TRACK_TO'][0]
def bump(f,a=588,p=633,b=672):
    if f<=a or f>=b: return 0.0
    t=(f-a)/(p-a) if f<=p else (b-f)/(b-p)
    return t*t*(3-2*t)
for f in range(589,672):
    w=bump(f)
    if w==0: continue
    sc.frame_set(f)
    cl=cam.location.copy(); al=aim.location.copy()
    cam.location=(cl.x+0.42*w, cl.y-0.05*w, cl.z); cam.keyframe_insert('location',frame=f)
    aim.location=(al.x+0.20*w, al.y, al.z); aim.keyframe_insert('location',frame=f)
bpy.ops.wm.save_mainfile()
print('PATCHED')
