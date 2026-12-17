"""Per-frame (60 fps timeline) tracking of one reference video.
python3 -I track.py video.mp4 out.npz models_dir
Decodes with ffmpeg -vf fps=60 (source is 29.97, so frames repeat; 'newsrc' marks real new frames),
runs MediaPipe face (blendshapes + head matrix) and pose on every 60-fps frame, plus camera flow."""
import sys, subprocess, numpy as np, cv2, mediapipe as mp, json
from mediapipe.tasks.python import vision, BaseOptions

vid, out, mdir = sys.argv[1:4]
W, H = 360, 640  # analysis size (source 720x1280)
face = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=mdir + "/face_landmarker.task"),
    running_mode=vision.RunningMode.IMAGE, num_faces=3, output_face_blendshapes=True,
    output_facial_transformation_matrixes=True, min_face_detection_confidence=0.3))
pose = vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=mdir + "/pose_landmarker_full.task"),
    running_mode=vision.RunningMode.IMAGE, num_poses=2, min_pose_detection_confidence=0.4))
# face analysis at full 720 width for small faces
p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", vid, "-vf", "fps=60,scale=720:1280", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                     stdout=subprocess.PIPE)
BS = None
rows = []
prev_small = None
prev_gray = None
i = 0
while True:
    buf = p.stdout.read(720 * 1280 * 3)
    if len(buf) < 720 * 1280 * 3:
        break
    fr = np.frombuffer(buf, np.uint8).reshape(1280, 720, 3)
    small = cv2.resize(fr, (W, H), interpolation=cv2.INTER_AREA)
    gray = cv2.cvtColor(small, cv2.COLOR_RGB2GRAY)
    r = {"i": i}
    if prev_small is not None:
        r["diff"] = float(np.abs(small.astype(np.int16) - prev_small).mean())
    else:
        r["diff"] = 99.0
    newsrc = r["diff"] > 0.05
    r["new"] = bool(newsrc)
    if prev_gray is not None and newsrc:
        g0 = cv2.resize(prev_gray, (180, 320)); g1 = cv2.resize(gray, (180, 320))
        fl = cv2.calcOpticalFlowFarneback(g0, g1, None, 0.5, 3, 15, 3, 5, 1.2, 0)
        mag = np.linalg.norm(fl, axis=2)
        r["cam"] = [float(np.median(fl[..., 0])), float(np.median(fl[..., 1]))]  # px @180w per source frame
        r["flowmag"] = float(mag.mean())
        r["flowp90"] = float(np.percentile(mag, 90))
    img = mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(fr))
    if newsrc or i == 0:
        fres = face.detect(img)
        faces = []
        for k, lm in enumerate(fres.face_landmarks):
            xs = np.array([l.x for l in lm]); ys = np.array([l.y for l in lm])
            bs = {b.category_name: round(b.score, 3) for b in fres.face_blendshapes[k]}
            M = np.array(fres.facial_transformation_matrixes[k])
            R = M[:3, :3]
            yaw = float(np.degrees(np.arctan2(R[0, 2], R[2, 2])))
            pitch = float(np.degrees(np.arcsin(-np.clip(R[1, 2], -1, 1))))
            roll = float(np.degrees(np.arctan2(R[1, 0], R[1, 1])))
            # iris position relative to eye corners (gaze proxy), right eye 33/133 iris 468, left 362/263 iris 473
            def g(a, b, c):
                return float((xs[c] - xs[a]) / max(1e-6, xs[b] - xs[a]))
            gaze = (g(33, 133, 468) + g(362, 263, 473)) / 2 if len(xs) > 473 else None
            faces.append({"box": [float(xs.min()), float(ys.min()), float(xs.max()), float(ys.max())],
                          "bs": bs, "yaw": yaw, "pitch": pitch, "roll": roll, "gaze": gaze,
                          "c": [float(xs.mean()), float(ys.mean())]})
        r["faces"] = faces
        pres = pose.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(small)))
        ps = []
        for lm in pres.pose_landmarks:
            ps.append([[round(l.x, 4), round(l.y, 4), round(l.z, 4), round(l.visibility, 3)] for l in lm])
        r["poses"] = ps
    else:
        r["dup"] = True
    rows.append(r)
    prev_small = small.astype(np.int16)
    prev_gray = gray
    i += 1
json.dump(rows, open(out, "w"))
print(vid, i, "frames@60", sum(1 for r in rows if r["new"]), "new source frames")
