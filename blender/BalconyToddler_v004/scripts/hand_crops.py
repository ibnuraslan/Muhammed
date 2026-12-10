"""Close-up crops of every hand contact (director rule: look at every one).
blender -b film.blend --python hand_crops.py -- scan.json out_dir [samples=12]
Contact runs = consecutive frames where a hand has a fingertip within 8 mm of a surface. For the first, middle
and last frame of every run, a temporary camera 0.42 m from the hand, on the line from the film camera to the
hand (the viewer's side), renders a 480x480 close-up; the frame, character, hand and min tip distance are burned in."""
import bpy, sys, json, os
from collections import defaultdict
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]; recs = json.load(open(A[0])); OUT = A[1]; SPP = int(A[2]) if len(A) > 2 else 12
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene; film = sc.camera; r = sc.render
by = defaultdict(dict)
for x in recs:
    k = (x["char"], x["finger"][-1]); by[k][x["f"]] = min(by[k].get(x["f"], 99), x["d_mm"])
jobs = []
for (ch, s), d in by.items():
    fs = sorted(d); runs = []
    for f in fs:
        if runs and f - runs[-1][-1] <= 3: runs[-1].append(f)
        else: runs.append([f])
    for run in runs:
        picks = sorted({run[0], run[len(run) // 2], run[-1]})
        for f in picks: jobs.append((f, ch, s, d[f], run[0], run[-1]))
print("[crops] runs", sum(1 for _ in jobs) // 1, "renders")
cd = bpy.data.cameras.new("CROP"); cam = bpy.data.objects.new("CROP", cd); sc.collection.objects.link(cam)
cd.lens = 50; cd.clip_start = 0.01; cd.dof.use_dof = False
r.resolution_x = r.resolution_y = 480; r.resolution_percentage = 100
sc.cycles.samples = SPP; sc.cycles.use_adaptive_sampling = True; r.image_settings.file_format = 'JPEG'
r.use_stamp = True; r.use_stamp_note = True; r.stamp_font_size = 14
for k in ("date", "time", "render_time", "camera", "lens", "scene", "filename", "memory", "hostname", "marker", "sequencer_strip", "frame_range"):
    if hasattr(r, "use_stamp_" + k): setattr(r, "use_stamp_" + k, False)
r.use_stamp_frame = True
for f, ch, s, dmm, a, b in sorted(jobs):
    sc.frame_set(f); rig = bpy.data.objects[ch]; W = rig.matrix_world
    H = (W @ rig.pose.bones["wrist." + s].head).lerp(W @ rig.pose.bones["finger3-2." + s].head, 0.6)
    sc.camera = film; C = film.matrix_world.translation
    v = (C - H); v = v.normalized() if v.length > 1e-4 else Vector((0, -1, 0))
    cam.location = H + v * 0.42
    cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = (-v).to_track_quat('-Z', 'Y')
    sc.camera = cam
    r.stamp_note_text = "%s %s  run %d-%d  min tip %.1f mm" % (ch, s, a, b, dmm)
    r.filepath = os.path.join(OUT, "c_%04d_%s_%s.jpg" % (f, ch, s)); bpy.ops.render.render(write_still=True)
sc.camera = film
print("[crops] done", len(jobs))
