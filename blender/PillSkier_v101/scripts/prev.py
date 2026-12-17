# preview renderer: 540x960, every STEP-th frame, persistent data; args OUT STEP START END [samples]
import bpy, sys, time
a=sys.argv[sys.argv.index("--")+1:]
out,step,fs,fe=a[0],int(a[1]),int(a[2]),int(a[3]); spp=int(a[4]) if len(a)>4 else 6
sc=bpy.context.scene; r=sc.render
r.resolution_x,r.resolution_y,r.resolution_percentage=540,960,100
sc.cycles.samples=spp; sc.cycles.use_denoising=True; sc.cycles.denoiser='OPENIMAGEDENOISE'
sc.cycles.max_bounces=3; sc.cycles.diffuse_bounces=1; sc.cycles.glossy_bounces=1
r.use_persistent_data=True; r.use_simplify=True; r.simplify_subdivision_render=0
r.image_settings.file_format='JPEG'; r.image_settings.quality=88
r.use_stamp=False
import os
for f in range(fs,fe+1,step):
    p=f"{out}/f_{f:04d}.jpg"
    if os.path.exists(p): continue
    t=time.time(); sc.frame_set(f); r.filepath=p; bpy.ops.render.render(write_still=True); print("PF",f,round(time.time()-t,1),flush=True)
