import bpy, sys, os, time
a=sys.argv[sys.argv.index('--')+1:]; out=a[0]; frames=[int(x) for x in a[1].split(',')]; w=int(a[2]) if len(a)>2 else 270; spp=int(a[3]) if len(a)>3 else 8
os.makedirs(out, exist_ok=True)
sc=bpy.context.scene; r=sc.render
r.resolution_x, r.resolution_y = w, int(w*16/9); sc.cycles.samples=spp; sc.cycles.use_adaptive_sampling=False
sc.cycles.max_bounces=4; sc.cycles.diffuse_bounces=2; sc.cycles.glossy_bounces=2; sc.cycles.transparent_max_bounces=8
r.use_motion_blur = len(a)>4 and a[4]=='mb'
r.use_persistent_data=True; r.image_settings.file_format='JPEG'; r.image_settings.quality=90
for n in sc.compositing_node_group.nodes:
    if n.name.startswith('DIL_'): n.inputs['Size'].default_value = 2
    if n.name.startswith('BLR_') or n.name.startswith('MBL_'): n.inputs['Size'].default_value = (1,1)
for f in frames:
    t=time.time(); sc.frame_set(f); r.filepath=f'{out}/t_{f:04d}.jpg'; bpy.ops.render.render(write_still=True); print('FRAME',f,round(time.time()-t,1))
