"""Second face pass: crop each pose-detected head (from track.py json), upscale, run FaceLandmarker.
python3 -I face2.py video.mp4 track.json out.json models_dir"""
import sys, subprocess, numpy as np, cv2, mediapipe as mp, json
from mediapipe.tasks.python import vision, BaseOptions
vid, tj, out, mdir = sys.argv[1:5]
R = json.load(open(tj))
face = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=mdir + "/face_landmarker.task"),
    running_mode=vision.RunningMode.IMAGE, num_faces=1, output_face_blendshapes=True,
    output_facial_transformation_matrixes=True, min_face_detection_confidence=0.3))
p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", vid, "-vf", "fps=60,scale=720:1280", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                     stdout=subprocess.PIPE)
res = {}
i = 0
while True:
    buf = p.stdout.read(720 * 1280 * 3)
    if len(buf) < 720 * 1280 * 3 or i >= len(R):
        break
    r = R[i]
    if r.get("poses"):
        fr = np.frombuffer(buf, np.uint8).reshape(1280, 720, 3)
        fl = []
        for ps in r["poses"]:
            pts = np.array([ps[k][:2] for k in (0, 2, 5, 7, 8)])  # nose, eyes, ears
            vis = np.array([ps[k][3] for k in (0, 2, 5, 7, 8)])
            if vis[0] < 0.5:
                continue
            cx, cy = pts[0] * [720, 1280]
            span = max(np.ptp(pts[:, 0]) * 720, np.ptp(pts[:, 1]) * 1280, 12)
            s = span * 3.2
            x0, y0 = int(max(0, cx - s / 2)), int(max(0, cy - s * 0.55))
            x1, y1 = int(min(720, cx + s / 2)), int(min(1280, cy + s * 0.45))
            if x1 - x0 < 16 or y1 - y0 < 16:
                continue
            crop = cv2.resize(np.ascontiguousarray(fr[y0:y1, x0:x1]), (384, int(384 * (y1 - y0) / (x1 - x0))),
                              interpolation=cv2.INTER_CUBIC)
            fres = face.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(crop)))
            if not fres.face_landmarks:
                continue
            lm = fres.face_landmarks[0]
            xs = np.array([l.x for l in lm]); ys = np.array([l.y for l in lm])
            bs = {b.category_name: round(b.score, 3) for b in fres.face_blendshapes[0]}
            Rm = np.array(fres.facial_transformation_matrixes[0])[:3, :3]
            yaw = float(np.degrees(np.arctan2(Rm[0, 2], Rm[2, 2])))
            pitch = float(np.degrees(np.arcsin(-np.clip(Rm[1, 2], -1, 1))))
            roll = float(np.degrees(np.arctan2(Rm[1, 0], Rm[1, 1])))
            g = lambda a, b, c: float((xs[c] - xs[a]) / max(1e-6, xs[b] - xs[a]))
            gaze = (g(33, 133, 468) + g(362, 263, 473)) / 2
            gy = lambda t, b, c: float((ys[c] - ys[t]) / max(1e-6, ys[b] - ys[t]))
            gazey = (gy(159, 145, 468) + gy(386, 374, 473)) / 2
            fw = (xs.max() - xs.min()) * (x1 - x0) / 720
            fl.append({"bs": bs, "yaw": yaw, "pitch": pitch, "roll": roll, "gaze": gaze, "gazey": gazey,
                       "w": float(fw), "c": [float((x0 + xs.mean() * (x1 - x0)) / 720),
                                             float((y0 + ys.mean() * (y1 - y0)) / 1280)]})
        if fl:
            res[i] = fl
    i += 1
json.dump(res, open(out, "w"))
print(vid, "frames with face crops:", len(res))
