"""Strip of consecutive 60-fps frames. python3 -I strip.py video.mp4 out.jpg f0 n step [cx cy size] [cols]
cx,cy normalised centre of a square-ish crop (size = fraction of width); omit for full frame."""
import sys, subprocess, numpy as np, cv2
vid, outp, f0, n, step = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
crop = [float(x) for x in sys.argv[6:9]] if len(sys.argv) >= 9 else None
cols = int(sys.argv[9]) if len(sys.argv) >= 10 else n
t0 = max(0, f0 - 2) / 60.0
p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{t0:.4f}", "-i", vid, "-vf", "fps=60,scale=720:1280", "-f", "rawvideo",
                      "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
start = int(round(t0 * 60))
tiles = []
k = start
need = set(range(f0, f0 + n * step, step))
while len(tiles) < n:
    b = p.stdout.read(720 * 1280 * 3)
    if len(b) < 720 * 1280 * 3: break
    if k in need:
        fr = np.frombuffer(b, np.uint8).reshape(1280, 720, 3)
        if crop:
            cx, cy, s = crop; w = int(s * 720); h = int(w * 1.25)
            x0 = int(np.clip(cx * 720 - w / 2, 0, 720 - w)); y0 = int(np.clip(cy * 1280 - h / 2, 0, 1280 - h))
            t = cv2.resize(fr[y0:y0 + h, x0:x0 + w], (200, 250))
        else:
            t = cv2.resize(fr, (162, 288))
        t = np.ascontiguousarray(t)
        cv2.putText(t, f"{k} {k/60:.2f}s", (3, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 255, 255), 1)
        tiles.append(t)
    k += 1
p.kill()
rows = [np.hstack(tiles[i:i + cols] + [np.zeros_like(tiles[0])] * (cols - len(tiles[i:i + cols]))) for i in range(0, len(tiles), cols)]
cv2.imwrite(outp, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 80])
