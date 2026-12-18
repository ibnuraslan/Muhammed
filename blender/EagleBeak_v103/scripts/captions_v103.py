"""Burn the client's FIXED caption style (HQ_V2_BRIEF.md "CAPTION STYLE") onto clean frames, in place.
   python3 captions_v103.py FRAMES_DIR words.json FONT.ttf        frames: f_NNNN.jpg = film frame NNNN (60 fps), any size
 - Montserrat ExtraBold, all lowercase as spoken, 2-4 words per chunk, ONE line
 - font px = H*0.034; white fill; dark stroke 1 px @960 (scaled with H); soft drop shadow +1,+3 px, blur 3, black 80 % (scaled)
 - centred horizontally, text top at y = H*0.765; no boxes"""
import sys, glob, os, re, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
d, wj, font_path = sys.argv[1], sys.argv[2], sys.argv[3]
W = json.load(open(wj))
words = [(s_, e_, re.sub(r"[^\w'’-]", "", w_).lower(), w_[-1] in ",.;:!?") for s_, e_, w_ in W]
# chunks: break at punctuation; long clauses split into 2-4 words (no 1-word chunk)
chunks, cur = [], []
for w in words:
    cur.append(w)
    if w[3] or len(cur) == 4:
        chunks.append(cur); cur = []
if cur: chunks.append(cur)
out = []
for c in chunks:
    if len(c) == 1 and out:
        if len(out[-1]) < 4: out[-1] = out[-1] + c; continue      # a lone word joins the previous chunk
        prev = out[-1]; out[-1] = prev[:-1]; c = prev[-1:] + c     # or takes one word from it (3 + 2)
    out.append(c)
groups = []
for c in out:
    f0 = 1 + round(c[0][0] * 60); f1 = 1 + round(c[-1][1] * 60)
    groups.append([f0, f1, " ".join(w[2] for w in c if w[2])])
for i in range(len(groups) - 1):                        # hold each chunk until the next starts (max 0.6 s)
    groups[i][1] = min(groups[i + 1][0], max(groups[i][1], groups[i][1] + 36))
fs = sorted(glob.glob(os.path.join(d, "f_*.jpg")))
if not fs: sys.exit("no frames")
Wd, Ht = Image.open(fs[0]).size
k = Ht / 960.0
font = ImageFont.truetype(font_path, round(Ht * 0.034))
stroke = max(1, round(1 * k)); off = (round(1 * k), round(3 * k)); blur = 3 * k
cache = {}
def overlay(text):
    if text in cache: return cache[text]
    lay = Image.new("RGBA", (Wd, Ht), (0, 0, 0, 0))
    tw = font.getlength(text); x = (Wd - tw) / 2; y = Ht * 0.765 - font.getbbox(text)[1]
    sh = Image.new("RGBA", (Wd, Ht), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    ds.text((x + off[0], y + off[1]), text, font=font, fill=(0, 0, 0, 204), stroke_width=stroke, stroke_fill=(0, 0, 0, 204))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    lay = Image.alpha_composite(lay, sh)
    dt = ImageDraw.Draw(lay)
    dt.text((x, y), text, font=font, fill=(255, 255, 255, 255), stroke_width=stroke, stroke_fill=(20, 20, 24, 255))
    cache[text] = lay; return lay
n = 0
for f0, f1, text in groups:
    if not text: continue
    ov = overlay(text)
    for f in range(f0, f1):
        p = os.path.join(d, "f_%04d.jpg" % f)
        if not os.path.exists(p): continue
        im = Image.open(p).convert("RGBA")
        Image.alpha_composite(im, ov).convert("RGB").save(p, quality=93); n += 1
for g in groups: print(tuple(g))
print("CAPTIONED", n, "frames,", len(groups), "chunks, font px", round(Ht * 0.034))
