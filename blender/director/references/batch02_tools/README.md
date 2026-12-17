# Batch 02 analysis tools
Run from a work dir holding vids/vNN.mp4 (+ vNN.wav, vNN.words.json) and data/:
`track.py vid data/v.json models` → `face2.py vid data/v.json data/v_face.json models` → `captions.py v` → `analyze.py v` → `summary.py v` / `agg.py v...`; `strip.py vid out.jpg f0 n step [cx cy size] [cols]` makes 60 fps strips. Models: MediaPipe face_landmarker.task and pose_landmarker_full.task.
