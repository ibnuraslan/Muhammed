"""Render one slice of the C32 1080x1920 / 60 fps final. Cycles CPU, resumable (existing frames skipped).
blender -b HighwayHouse_v001_60fps.blend --python render_slice.py -- K [N=10] [OUT=//frames] [samples=48]"""
import bpy, sys, os
a = sys.argv[sys.argv.index("--") + 1:]
K = int(a[0]); N = int(a[1]) if len(a) > 1 else 10
out = a[2] if len(a) > 2 else bpy.path.abspath("//frames")
spp = int(a[3]) if len(a) > 3 else 48
sc = bpy.context.scene; r = sc.render; cy = sc.cycles
F0, F1 = 1, 2543
per = -(-(F1 - F0 + 1) // N)
s0 = F0 + (K - 1) * per; s1 = min(F1, s0 + per - 1)
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps, r.fps_base = 60, 1.0
cy.device = "CPU"; cy.samples = spp; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.05
cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"
r.use_persistent_data = True; r.use_overwrite = False; r.use_placeholder = True
r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"
sc.frame_start, sc.frame_end, sc.frame_step = s0, s1, 1
os.makedirs(out, exist_ok=True)
r.filepath = out.rstrip("/") + "/f_"
print("SLICE", K, "of", N, "frames", s0, s1, "->", out)
bpy.ops.render.render(animation=True)
print("SLICE_DONE", K, s0, s1)
