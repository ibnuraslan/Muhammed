import bpy, sys, os
from mathutils import Vector as V
sc=bpy.context.scene; OB=bpy.data.objects
out='/home/user/work/test/hands'; os.makedirs(out, exist_ok=True)
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 400, 400, 100
sc.cycles.samples=6; sc.render.use_motion_blur=False
cd=bpy.data.cameras.new('HC'); cam=OB.new('HC',cd); sc.collection.objects.link(cam); sc.camera=cam; cd.lens=50; cd.dof.use_dof=False
J=[(1,'Older_Rig','RightHand',(0.5,-0.6,0.2)),(226,'Older_Rig','RightHand',(0.6,-0.4,0.1)),(280,'Older_Rig','RightHand',(0.5,-0.5,0.0)),(10,'Older_Rig','LeftHand',(0.5,0.3,0.3)),
   (112,'Main_Rig','RightHand',(-0.5,-0.6,0.2)),(487,'Main_Rig','LeftHand',(-0.5,-0.7,0.1)),(487,'Main_Rig','RightHand',(-0.6,-0.5,0.1)),(1720,'Main_Rig','RightHand',(0.7,-0.3,0.1)),(1720,'Main_Rig','LeftHand',(0.7,0.3,0.1)),
   (1240,'Woman_Rig','RightHand',(0.6,-0.3,0.1)),(1290,'Woman_Rig','LeftHand',(0.6,0.3,0.1)),(1505,'Woman_Rig','LeftHand',(0.6,0.0,0.1)),(1600,'Woman_Rig','RightHand',(0.6,-0.3,0.0))]
for f,rn,bn,off in J:
    sc.frame_set(f); rig=OB[rn]; p=rig.matrix_world@rig.pose.bones['mixamorig:'+bn].tail
    cam.location=p+V(off); cam.rotation_euler=(p-cam.location).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=f'{out}/{f:04d}_{rn[:4]}_{bn}.jpg'; sc.render.image_settings.file_format='JPEG'; bpy.ops.render.render(write_still=True)
