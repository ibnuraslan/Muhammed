"""BalconyToddler v004 farm render settings (PRODUCTION_RULES 'fast to render'), then purge.
blender -b in.blend --python 05_render_settings.py -- out.blend"""
import bpy, sys
OUT = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene; r = sc.render; cy = sc.cycles
r.engine = 'CYCLES'; cy.device = 'CPU'
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps, r.fps_base = 60, 1.0
cy.samples = 36; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.05   # 48 measured 145 s worst on 4 cores; 36 = same look, under 120 s
cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transmission_bounces = 6
cy.transparent_max_bounces = 12; cy.volume_bounces = 0
cy.caustics_reflective = False; cy.caustics_refractive = False
r.use_persistent_data = True
r.use_simplify = True; r.simplify_subdivision_render = 2; cy.texture_limit_render = '2048'
r.use_motion_blur = False
r.image_settings.file_format = 'PNG'
r.use_stamp = False
r.use_sequencer = False; r.use_compositing = False
# hidden helper objects never render (LegsProxy is a v003 audit proxy)
for o in bpy.data.objects:
    if o.hide_render and o.type == 'MESH' and not o.users_collection[0].name == 'SET':
        pass
for _ in range(3): bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
print("[render] samples", cy.samples, "thr", cy.adaptive_threshold, "bounces", cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces, cy.transparent_max_bounces,
      "camera", sc.camera.name, "cams", [o.name for o in bpy.data.objects if o.type == 'CAMERA'], "markers", len(sc.timeline_markers),
      "frames", sc.frame_start, sc.frame_end, "VO strips", [s.name for s in sc.sequence_editor.strips_all] if sc.sequence_editor else None)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print("[render] saved", OUT)
