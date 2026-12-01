"""GoatOwner v010 zero-error render check on the EXACT delivered file.
blender --factory-startup -b GoatOwner_v010_60fps.blend --python 04_render_check.py -- <outdir> <frames,comma,separated>
Reports libraries, unpacked/missing images, sound packing, drivers, scene settings, then renders the test frames at
full resolution and prints the wall time of each, and whether a frame is black/empty."""
import bpy, sys, time, os
a = sys.argv[sys.argv.index("--") + 1:]
OUTD, FR = a[0], [int(x) for x in a[1].split(",")]
sc = bpy.context.scene
print("CHK libraries", len(bpy.data.libraries))
print("CHK unpacked images", [i.name for i in bpy.data.images if i.source == 'FILE' and not i.packed_file])
print("CHK missing images", [i.name for i in bpy.data.images if i.source == 'FILE' and i.has_data is False and not i.packed_file])
print("CHK sounds packed", [(s.name, bool(s.packed_file)) for s in bpy.data.sounds])
drv = sum(len(o.animation_data.drivers) for o in bpy.data.objects if o.animation_data)
print("CHK drivers", drv, "texts", len(bpy.data.texts))
seq = sc.sequence_editor
strips = (seq.strips if hasattr(seq, "strips") else seq.sequences) if seq else []
print("CHK camera", sc.camera.name if sc.camera else None, "res", sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage,
      "fps", sc.render.fps, sc.render.fps_base, "range", sc.frame_start, sc.frame_end, "out", sc.render.filepath, sc.render.image_settings.file_format,
      "VO", [(s.name, s.frame_start) for s in strips])
print("CHK cycles samples", sc.cycles.samples, "adaptive", sc.cycles.use_adaptive_sampling, sc.cycles.adaptive_threshold, "denoise", sc.cycles.denoiser,
      "view", sc.view_settings.view_transform, sc.view_settings.look)
sc.cycles.device = 'CPU'
for f in FR:
    sc.frame_set(f); sc.render.filepath = os.path.join(OUTD, "check_%04d.png" % f)
    t = time.time(); bpy.ops.render.render(write_still=True); dt = time.time() - t
    im = bpy.data.images.load(sc.render.filepath); px = list(im.pixels[::4 * 997])
    mean = sum(px) / max(1, len(px))
    print("CHK frame %d time %.1f s mean %.3f" % (f, dt, mean))
print("CHK_DONE")
