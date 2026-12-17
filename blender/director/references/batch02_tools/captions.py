"""Caption-card change times = VO beat onsets (captions are burned in, 1-3 words per card).
python3 -I captions.py vNN -> data/vNN_caps.json [frame60, ...]"""
import sys, subprocess, numpy as np, json, cv2
v = sys.argv[1]
D = "/tmp/claude-0/s/332575555829/scratchpad/"
p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", D + f"vids/{v}.mp4", "-vf", "fps=60,scale=720:1280,crop=720:150:0:925,scale=360:75",
                      "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
masks = []
while True:
    b = p.stdout.read(360 * 75 * 3)
    if len(b) < 360 * 75 * 3: break
    a = np.frombuffer(b, np.uint8).reshape(75, 360, 3).astype(int)
    white = (a.min(axis=2) > 225)
    # caption text: white pixels with a dark neighbour (outline)
    dark = cv2.dilate((a.max(axis=2) < 70).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    masks.append(white & dark)
ch = []
last = None
for i, m in enumerate(masks):
    if m.sum() < 15:
        continue
    if last is None:
        ch.append(i); last = m; continue
    inter = (m & last).sum(); uni = (m | last).sum()
    if uni and inter / uni < 0.35:
        if not ch or i - ch[-1] > 8:
            ch.append(i)
        last = m
    else:
        last = m if m.sum() > last.sum() else last
json.dump(ch, open(D + f"data/{v}_caps.json", "w"))
print(v, len(ch), "caption changes; mean interval %.2f s" % (np.mean(np.diff(ch)) / 60 if len(ch) > 1 else 0), ch[:20])
