"""Motion check against the reference animation rules (REFERENCE_BATCH_02_MOTION_60FPS.md, AR-01/AR-13/AR-17).
Runs on a preview MP4 (any size or fps).

    pip install mediapipe opencv-python-headless   (plus apt libegl1 on a fresh container)
    python3 -I motion_check.py preview.mp4 [models_dir]

models_dir holds face_landmarker.task and pose_landmarker_full.task from storage.googleapis.com/mediapipe-models.
Reports:
  - longest stretch with no image motion (AR-13: <= 0.25 s; reference max 0.27 s, median 0.10 s)
  - median image motion (reference 1.0-2.7, median 1.9)
  - face on screen (>= 8% of frame width) and close-up (>= 25%) fractions (AR-17: >= 35% and >= 5%)
  - blinks per minute of face time and the longest face-on stretch with no blink (INFORMATIONAL ONLY, see note)
The face metrics are detector-based: confirm any blink finding on a 60 fps strip before acting on it."""
import sys, subprocess, json, numpy as np, cv2, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions

vid = sys.argv[1]
mdir = sys.argv[2] if len(sys.argv) > 2 else "models"
fps = eval(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                    "stream=r_frame_rate", "-of", "csv=p=0", vid]).decode().strip())
W, H = 720, 1280
face = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=mdir + "/face_landmarker.task"), num_faces=2,
    output_face_blendshapes=True, min_face_detection_confidence=0.3))
pose = vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=mdir + "/pose_landmarker_full.task"), num_poses=2,
    min_pose_detection_confidence=0.4))
p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", vid, "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                     stdout=subprocess.PIPE)
flows, fw, blink = [], [], []
prev = None
while True:
    b = p.stdout.read(W * H * 3)
    if len(b) < W * H * 3:
        break
    fr = np.frombuffer(b, np.uint8).reshape(H, W, 3)
    g = cv2.cvtColor(cv2.resize(fr, (180, 320)), cv2.COLOR_RGB2GRAY)
    if prev is not None:
        fl = cv2.calcOpticalFlowFarneback(prev, g, None, 0.5, 3, 15, 3, 5, 1.2, 0)
        flows.append(float(np.linalg.norm(fl, axis=2).mean()))
    prev = g
    best = (0.0, None)
    res = face.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(fr)))
    for k, lm in enumerate(res.face_landmarks):
        xs = [l.x for l in lm]; w = max(xs) - min(xs)
        if w > best[0]:
            bs = {c.category_name: c.score for c in res.face_blendshapes[k]}
            best = (w, (bs["eyeBlinkLeft"] + bs["eyeBlinkRight"]) / 2)
    if best[1] is None:  # small faces: crop the head found by pose and upscale
        small = np.ascontiguousarray(cv2.resize(fr, (360, 640)))
        for ps in pose.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=small)).pose_landmarks:
            if ps[0].visibility < 0.5:
                continue
            pts = np.array([[ps[k].x * W, ps[k].y * H] for k in (0, 2, 5, 7, 8)])
            s = max(np.ptp(pts[:, 0]), np.ptp(pts[:, 1]), 12) * 3.2
            cx, cy = pts[0]
            x0, y0 = int(max(0, cx - s / 2)), int(max(0, cy - s * 0.55))
            x1, y1 = int(min(W, cx + s / 2)), int(min(H, cy + s * 0.45))
            if x1 - x0 < 16 or y1 - y0 < 16:
                continue
            crop = cv2.resize(np.ascontiguousarray(fr[y0:y1, x0:x1]), (384, int(384 * (y1 - y0) / (x1 - x0))))
            r2 = face.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(crop)))
            for k, lm in enumerate(r2.face_landmarks):
                xs = [l.x for l in lm]; w = (max(xs) - min(xs)) * (x1 - x0) / W
                if w > best[0]:
                    bs = {c.category_name: c.score for c in r2.face_blendshapes[k]}
                    best = (w, (bs["eyeBlinkLeft"] + bs["eyeBlinkRight"]) / 2)
    fw.append(best[0]); blink.append(best[1])
flows = np.array(flows); fw = np.array(fw)
run = best_run = 0
for f in flows:
    run = run + 1 if f < 0.15 else 0
    best_run = max(best_run, run)
on = fw >= 0.08
# blinks: rising crossings of 0.5 while the face is on screen; longest on-screen stretch without one
nb, gap, worst = 0, 0, 0
for i in range(len(fw)):
    if on[i] and blink[i] is not None:
        gap += 1
        if blink[i] > 0.5 and (i == 0 or blink[i - 1] is None or blink[i - 1] <= 0.5):
            nb += 1; gap = 0
        worst = max(worst, gap)
    else:
        gap = 0
face_s = on.sum() / fps
out = {"video": vid, "fps": round(fps, 2), "dur_s": round(len(fw) / fps, 2),
       "longest_static_s": round(best_run / fps, 2), "median_motion": round(float(np.median(flows)), 2),
       "face_on_frac": round(float(on.mean()), 2), "closeup_frac": round(float((fw >= 0.25).mean()), 2),
       "blinks_per_min_face": round(nb / face_s * 60, 1) if face_s > 1 else None,
       "longest_face_on_without_blink_s": round(worst / fps, 2)}
out["PASS"] = {"AR-13 static<=0.25s": out["longest_static_s"] <= 0.25,
               "AR-17 face>=35%": out["face_on_frac"] >= 0.35, "AR-17 closeup>=5%": out["closeup_frac"] >= 0.05}
out["note"] = ("blink numbers are informational only (detector jitter on small CGI faces gives false hits both ways); "
               "verify AR-01..03 from the rig's eyelid keys and a 60 fps strip")
print(json.dumps(out, indent=1))
face.close(); pose.close()
