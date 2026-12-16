"""Burn script captions (no VO yet) into a preview MP4, in short word chunks (centred, y ~ 62% of the frame).
python3 caption_preview.py IN.mp4 OUT.mp4 [captions.json]"""
import json, sys, os, subprocess, tempfile
src, dst = sys.argv[1], sys.argv[2]
cj = sys.argv[3] if len(sys.argv) > 3 else os.path.join(os.path.dirname(__file__), "..", "captions.json")
FONT = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
caps = json.load(open(cj))
tmp = tempfile.mkdtemp()
filters = []
n = 0
for a, b, text in caps:
    words = text.split()
    chunks = []
    cur = []
    for w in words:
        cur.append(w)
        if len(" ".join(cur)) >= 15 or len(cur) >= 3 or w.endswith((",", ".", "...")):
            chunks.append(cur); cur = []
    if cur:
        chunks.append(cur)
    total = sum(len(c) for c in chunks)
    t = a
    for c in chunks:
        d = (b - a) * len(c) / total
        n += 1
        p = os.path.join(tmp, f"c{n}.txt")
        open(p, "w").write(" ".join(c).upper())
        filters.append(
            f"drawtext=fontfile={FONT}:textfile={p}:fontcolor=white:fontsize=h*0.032:borderw=4:bordercolor=black@0.85:"
            f"x=(w-text_w)/2:y=h*0.62:enable='between(t,{t:.3f},{t + d:.3f})'")
        t += d
vf = ",".join(filters)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf", vf, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", dst], check=True)
print("CAPTIONED", dst, n, "chunks")
