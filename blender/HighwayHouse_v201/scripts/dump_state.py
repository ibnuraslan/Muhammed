import bpy, sys, json
out=sys.argv[sys.argv.index('--')+1]
sc=bpy.context.scene; cam=sc.camera; r=bpy.data.objects['Main_Rig']
names=['Head','RightHand','LeftHand','Hips','RightFoot','LeftFoot']
objs=[o for o in ('Mug','Cheque','ChequeL','ChequeR','PackBox','hanging_picture_frame_02_PIV','HeroCar','GhostL') if o in bpy.data.objects]
D={}
for f in range(1, sc.frame_end+1, 2):
    sc.frame_set(f)
    v=[round(x,3) for x in cam.matrix_world.translation]+[round(x,3) for x in cam.matrix_world.to_euler()]+[round(cam.data.lens,2)]
    for n in names: v+= [round(x,3) for x in (r.matrix_world@r.pose.bones['mixamorig:'+n].head)]
    for o in objs:
        ob=bpy.data.objects[o]; v+= [round(x,3) for x in ob.matrix_world.translation]+[int(ob.hide_render)]
    D[f]=v
json.dump(D, open(out,'w'))
