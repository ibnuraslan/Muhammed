import bpy, sys, time
a=sys.argv[sys.argv.index("--")+1:]; outdir=a[0]; frames=[int(x) for x in a[1].split(",")]; spp=int(a[2])
sc=bpy.context.scene; r=sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080,1920,100
if spp>0: sc.cycles.samples=spp
for f in frames:
    sc.frame_set(f); r.filepath="%s/full_%04d.png"%(outdir,f); t=time.time(); bpy.ops.render.render(write_still=True); print("FULLTIME",f,round(time.time()-t,1))
