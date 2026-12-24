"""Captions, client's FINAL fixed style (HQ_V2_BRIEF.md "CAPTION STYLE", ref client_notes/caption_reference.png):
Montserrat ExtraBold, all lowercase as spoken, 2-4 words, ONE line, font px = H*0.034, white fill, 1 px dark stroke,
soft drop shadow (+1,+3 px, blur 3, black 80%), centred, text top at y = H*0.765. 2K: all values x2.667.
Each chunk is drawn once as a transparent overlay PNG per size; assemble_preview.sh composites them with ffmpeg.
python3 captions.py WORDS.json OUT_DIR  -> OUT_DIR/captions.json, OUT_DIR/{540,1440}/c_NN.png, OUT_DIR/filter_{540,1440}.txt"""
import json, sys, os, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter
WJ, OUT = sys.argv[1], sys.argv[2]
FP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "fonts", "Montserrat-ExtraBold.ttf")
words = json.load(open(WJ))
mw = []
for w in words:                                   # merge transcript splits like "$200" ",000"
    if mw and w[2].startswith(','): mw[-1] = [mw[-1][0], w[1], mw[-1][2] + w[2]]
    else: mw.append(list(w))
words = mw
def spoken(t):                                    # lowercase, as spoken: drop sentence punctuation, keep $200,000
    return re.sub(r"[.,;:!?]+$", "", t).lower()
# auto-phrased chunks: 2-4 words, <= 19 characters (one line), break after punctuation, never a 1-word chunk
chunks, cur = [], []
def clen(c): return len(" ".join(spoken(w[2]) for w in c))
for k, w in enumerate(words):
    if cur and (len(cur) >= 4 or clen(cur + [w]) > 19) and len(cur) >= 2:
        chunks.append(cur); cur = []
    cur.append(w)
    if re.search(r"[.,;:!?]$", w[2]) and len(cur) >= 2 and len(words) - k - 1 != 1:
        chunks.append(cur); cur = []
if cur:
    if len(cur) == 1 and chunks: chunks[-1] += cur
    else: chunks.append(cur)
assert all(1 <= len(c) <= 5 for c in chunks)
caps = []
for k, c in enumerate(chunks):
    a = c[0][0]; e = c[-1][1]
    b = chunks[k + 1][0][0] if k + 1 < len(chunks) else e + 0.6
    b = min(b, e + 0.6)
    caps.append([round(a, 3), round(b, 3), " ".join(spoken(w[2]) for w in c)])
os.makedirs(OUT, exist_ok=True)
json.dump(caps, open(os.path.join(OUT, "captions.json"), "w"), indent=0)

def draw(W, H, txt, path):
    k = H / 960.0
    font = ImageFont.truetype(FP, round(H * 0.034))
    tmp = ImageDraw.Draw(Image.new("L", (1, 1)))
    x0, y0, x1, y1 = tmp.textbbox((0, 0), txt, font=font)
    x = (W - (x1 - x0)) / 2 - x0; y = H * 0.765 - y0          # text top at H*0.765, centred
    sw = max(1, round(1 * k))
    mask = Image.new("L", (W, H), 0); ImageDraw.Draw(mask).text((x, y), txt, font=font, fill=255, stroke_width=sw, stroke_fill=255)
    sh = Image.new("L", (W, H), 0); sh.paste(mask, (round(1 * k), round(3 * k)))
    sh = sh.filter(ImageFilter.GaussianBlur(3 * k)).point(lambda v: int(v * 0.8))
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); im.putalpha(sh)
    ImageDraw.Draw(im).text((x, y), txt, font=font, fill=(255, 255, 255, 255), stroke_width=sw, stroke_fill=(20, 20, 20, 255))
    im.save(path)
    return x1 - x0 + 2 * sw

END = float(sys.argv[3]) / 60.0 if len(sys.argv) > 3 else 6037 / 60.0   # film end frame (VO-timed)
CREDIT = ["3D models CC BY 4.0 (Sketchfab): tediuminteractive, FDU_oficial, IvanPetrov,", "Danil Mishatkin, ElectroNick. Earth texture: Solar System Scope (CC BY 4.0)"]
for W, H in ((540, 960), (1440, 2560)):
    d = os.path.join(OUT, str(W)); os.makedirs(d, exist_ok=True)
    for f in os.listdir(d): os.remove(os.path.join(d, f))
    ws = [draw(W, H, t, os.path.join(d, f"c_{n:02d}.png")) for n, (_, _, t) in enumerate(caps, 1)]
    assert max(ws) <= 0.90 * W, max(ws)                        # one line, never touching the edges
    pre = "scale=1440:2560:flags=lanczos,unsharp=5:5:0.5:5:5:0.0" if W == 1440 else "null"
    g = [f"[0:v]{pre}[v0]"]
    for n, (a, b, _) in enumerate(caps, 1):
        g.append(f"[v{n - 1}][{n}:v]overlay=0:0:enable='between(t,{a:.3f},{b - 0.001:.3f})'[v{n}]")
    # CC-BY credit line (director rule, Dec 24): only on the last 2 s (end card), small, centred under the captions
    nc = len(caps) + 1
    k = H / 960.0; cf = ImageFont.truetype(FP, round(H * 0.0135))
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    for li, line in enumerate(CREDIT):
        x0, y0, x1, y1 = dr.textbbox((0, 0), line, font=cf)
        x = (W - (x1 - x0)) / 2 - x0; y = H * 0.862 + li * H * 0.019 - y0
        dr.text((x + k, y + k), line, font=cf, fill=(0, 0, 0, 170)); dr.text((x, y), line, font=cf, fill=(255, 255, 255, 230))
    im.save(os.path.join(d, f"c_{nc:02d}.png"))
    g.append(f"[v{nc - 1}][{nc}:v]overlay=0:0:enable='between(t,{END - 2:.3f},{END:.3f})'[v{nc}]")   # director rule: credit only on the 2 s end card
    open(os.path.join(OUT, f"filter_{W}.txt"), "w").write(";\n".join(g))
    if W == 540: wmax = max(ws)
for a, b, t in caps: print(f"{a:6.2f}-{b:6.2f} {len(t.split())}w  {t}")
print("CAPTIONS", len(caps), "words min/max", min(len(t.split()) for *_, t in caps), max(len(t.split()) for *_, t in caps), "widest px@540", wmax)
