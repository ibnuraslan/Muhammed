"""Burn 3-5-word captions (VO word timing, C21_VO.words.json) onto every preview frame in place.
   python3 captions_v103.py FRAMES_DIR words.json      frames: f_NNNN.jpg = film frame NNNN (60 fps)
Style as the approved previews: white bold, black outline, centred, lower-middle band."""
import sys, glob, os, re, json
from PIL import Image, ImageDraw, ImageFont
d, wj = sys.argv[1], sys.argv[2]
W = json.load(open(wj))
# clauses end at punctuation; each clause is cut into 3-5 word groups (short clauses join their neighbour)
clauses, cur = [], []
for s_, e_, w_ in W:
    cur.append((s_, e_, w_))
    if w_[-1] in ",.;:!?": clauses.append(cur); cur = []
if cur: clauses.append(cur)
merged = []
for c in clauses:
    if merged and (len(c) < 3 or len(merged[-1]) < 3) and len(merged[-1]) + len(c) <= 5: merged[-1] += c
    else: merged.append(c)
groups = []
for c in merged:
    n = len(c); k = max(1, -(-n // 5))
    while n / k < 3 and k > 1: k -= 1
    size = -(-n // k); i = 0
    for j in range(k):
        m = n - i if j == k - 1 else min(size, n - i - 3 * (k - j - 1))
        groups.append(c[i:i + m]); i += m
rows = []
for i, g in enumerate(groups):
    a = g[0][0]; b = g[-1][1]
    nxt = groups[i + 1][0][0] if i + 1 < len(groups) else b + 0.6
    b = min(nxt, b + 0.35) if nxt - b < 0.6 else b + 0.35
    rows.append((1 + round(a * 60), 1 + round(b * 60), " ".join(w for _, _, w in g)))
json.dump(rows, open(os.path.join(d, "..", "captions_v103.json"), "w"), indent=0)
fp = next(p for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf") if os.path.exists(p))
n = 0
for p in sorted(glob.glob(os.path.join(d, "f_*.jpg"))):
    f = int(re.findall(r"f_(\d+)", p)[0])
    txt = next((t for a, b, t in rows if a <= f < b), None)
    if not txt: continue
    im = Image.open(p).convert("RGB"); Wd, H = im.size; dr = ImageDraw.Draw(im)
    font = ImageFont.truetype(fp, int(Wd * 0.068))
    lines, cur = [], ""
    for w in txt.split():
        t2 = (cur + " " + w).strip()
        if dr.textlength(t2, font=font) > Wd * 0.86 and cur: lines.append(cur); cur = w
        else: cur = t2
    lines.append(cur)
    y = int(H * 0.64)
    for ln in lines:
        tw = dr.textlength(ln, font=font)
        dr.text(((Wd - tw) / 2, y), ln, font=font, fill=(255, 255, 255), stroke_width=max(3, Wd // 150), stroke_fill=(0, 0, 0))
        y += int(font.size * 1.22)
    im.save(p, quality=92); n += 1
print("captions", len(rows), "groups;", n, "frames")
for r in rows: print(r)
