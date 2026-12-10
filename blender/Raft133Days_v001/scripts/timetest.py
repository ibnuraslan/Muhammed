import bpy, time, sys
sc=bpy.context.scene; r=sc.render
r.resolution_x, r.resolution_y = 270, 480; sc.cycles.samples=4; sc.cycles.use_denoising=True; r.use_simplify=True; r.simplify_subdivision_render=0
r.filepath="//tt.jpg"; r.image_settings.file_format='JPEG'
def T(tag):
    for f in (300, 900):
        sc.frame_set(f); t=time.time(); bpy.ops.render.render(write_still=True); print("TT",tag,f,round(time.time()-t,1))
T("base")
r.use_motion_blur=False; T("nomb")
bpy.data.objects["Sea"].modifiers["Ocean"].resolution=9; T("ocean9")
r.use_persistent_data=False; T("nopersist")
