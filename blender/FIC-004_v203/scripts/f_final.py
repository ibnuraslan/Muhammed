# ---- stage 5: render settings (final 1080x1920 60 fps), VO strip if present, save
import speedfix; speedfix.apply()
r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 60; sc.frame_start = 1; sc.frame_end = FEND
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = 96; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 6; sc.cycles.transparent_max_bounces = 16
sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
r.use_persistent_data = True
r.use_motion_blur = True; r.motion_blur_shutter = 0.5; r.motion_blur_position = 'START'
for o in bpy.data.objects:
    if o.type == 'MESH':
        try: o.cycles.use_deform_motion = False
        except Exception: pass
r.use_simplify = True; r.simplify_subdivision_render = 2; sc.cycles.texture_limit_render = '2048'
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy' if 'AgX - Punchy' in [l for l in ('AgX - Punchy',)] else 'None'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception: sc.view_settings.look = 'None'
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'
r.filepath = '//render/FIC-004_####.png'
if not sc.sequence_editor: sc.sequence_editor_create()
vo_path = os.path.join(HERE, '..', 'FIC-004_v203_VO.mp3')
if os.path.exists(vo_path):
    try: sc.sequence_editor.strips.new_sound('VO', vo_path, 1, 1)
    except Exception: sc.sequence_editor.sequences.new_sound('VO', vo_path, 1, 1)
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('FILM_SAVED', OUT)
