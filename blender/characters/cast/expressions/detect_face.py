"""Face landmark helper for make_expressions.py (runs in SYSTEM python3, not Blender's).
Needs: pip install mediapipe.  Usage: python3 detect_face.py model.task out.json img1.png [img2.png ...]
Writes {image: [[x_px, y_px, z], ...478] or null}."""
import json, sys
import mediapipe as mp
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision

model, out, imgs = sys.argv[1], sys.argv[2], sys.argv[3:]
opts = vision.FaceLandmarkerOptions(base_options=mpt.BaseOptions(model_asset_path=model), num_faces=1,
                                    min_face_detection_confidence=0.2, min_face_presence_confidence=0.2)
res = {}
with vision.FaceLandmarker.create_from_options(opts) as det:
    for p in imgs:
        im = mp.Image.create_from_file(p)
        r = det.detect(im)
        if not r.face_landmarks:
            res[p] = None
            continue
        res[p] = [[l.x * im.width, l.y * im.height, l.z * im.width] for l in r.face_landmarks[0]]
json.dump(res, open(out, "w"))
