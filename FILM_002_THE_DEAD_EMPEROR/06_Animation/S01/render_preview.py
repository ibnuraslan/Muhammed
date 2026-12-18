"""Low-quality preview render of S01_anim.blend: EEVEE, 960x540, PNG frames with a burnt-in label.
  python3 06_Animation/S01/render_preview.py OUT_DIR START END [--samples 2] [--no-atmos]
Then encode with ffmpeg (see report)."""
import bpy, os, sys, time
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
HERE = os.path.dirname(os.path.abspath(__file__))
out, f0, f1 = args[0], int(args[1]), int(args[2])
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "S01_anim.blend"))
sc = bpy.context.scene
r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 960, 540, 100
sc.eevee.taa_render_samples = int(args[args.index("--samples") + 1]) if "--samples" in args else 2
r.use_stamp = True
for a in dir(r):
    if a.startswith("use_stamp_") and a not in ("use_stamp_labels",):
        try:
            setattr(r, a, False)
        except Exception:
            pass
r.use_stamp_marker = True
r.use_stamp_frame = True
r.use_stamp_note = True
r.use_stamp_labels = True
r.stamp_note_text = "TEMP VOICE (placeholder TTS)  |  S01 preview v1"
r.stamp_font_size = 13
r.image_settings.file_format = "JPEG"
r.image_settings.quality = 90
if "--no-atmos" in args:
    for o in bpy.data.collections["THRONE_Atmos"].all_objects:
        if "Daylight" not in o.name and "Fire" not in o.name:
            o.hide_render = True
os.makedirs(out, exist_ok=True)
r.use_stamp_marker = False
r.use_stamp_frame = False
marks = sorted((m.frame, m.name) for m in sc.timeline_markers)


def label(scene, *_):
    sid = [n for fr, n in marks if fr <= scene.frame_current]
    scene.render.stamp_note_text = (f"SHOT {sid[-1] if sid else '--'}   FRAME {scene.frame_current:04d}"
                                    f"   |   TEMP VOICE (placeholder TTS)   |   S01 preview v1")


bpy.app.handlers.frame_change_pre.append(label)
bpy.app.handlers.render_pre.append(label)
sc.frame_start, sc.frame_end = f0, f1
r.filepath = os.path.join(out, "f")
r.use_overwrite = False
r.use_placeholder = True
t0 = time.time()
bpy.ops.render.render(animation=True)
print(f"DONE {f0}-{f1} {time.time() - t0:.1f}s", flush=True)
