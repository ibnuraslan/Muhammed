"""Final 540x960 / 30 fps render (every 2nd frame of the 60 fps film), Cycles CPU, resumable.
blender -b HighwayHouse_v001_60fps.blend --python render540.py -- OUT_DIR [samples=32]
Existing frames are skipped (overwrite off + placeholders), so a restart continues where it stopped."""
import bpy, sys
a = sys.argv[sys.argv.index("--") + 1:]
out = a[0].rstrip("/"); spp = int(a[1]) if len(a) > 1 else 32
sc = bpy.context.scene; r = sc.render; cy = sc.cycles
r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 960, 100
cy.samples = spp; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.05
cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"
cy.device = "CPU"
r.use_persistent_data = True
r.use_overwrite = False; r.use_placeholder = True
r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"
sc.frame_step = 2
r.filepath = out + "/f_"
bpy.ops.render.render(animation=True)
print("RENDER540_DONE")
