"""blender -b X.blend --python testcam.py -- OUTPREFIX W H SPP  name:x,y,z:tx,ty,tz:lens[:fstop] ..."""
import bpy,sys,time
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]
out,W,H,spp=a[0],int(a[1]),int(a[2]),int(a[3])
sc=bpy.context.scene
try: bpy.context.view_layer.layer_collection.children['LIB'].exclude=True
except Exception: pass
cam=bpy.data.cameras.new('tc'); co=bpy.data.objects.new('tc',cam); sc.collection.objects.link(co); sc.camera=co
sc.render.resolution_x=W; sc.render.resolution_y=H; sc.cycles.samples=spp; sc.cycles.use_denoising=True
sc.render.use_motion_blur=False
for spec in a[4:]:
    p=spec.split(':'); nm=p[0]; loc=Vector(map(float,p[1].split(','))); tg=Vector(map(float,p[2].split(','))); cam.lens=float(p[3])
    if len(p)>4: cam.dof.use_dof=True; cam.dof.aperture_fstop=float(p[4]); cam.dof.focus_distance=(tg-loc).length
    else: cam.dof.use_dof=False
    if len(p)>5: sc.frame_set(int(p[5]))
    co.location=loc; co.rotation_euler=(tg-loc).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=f'{out}_{nm}.png'; t=time.time(); bpy.ops.render.render(write_still=True); print('TC',nm,'%.1fs'%(time.time()-t))
