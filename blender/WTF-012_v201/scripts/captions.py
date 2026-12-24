"""(from C27 / SUR-001) WTF-012 captions, client's FINAL fixed style (HQ_V2_BRIEF.md "CAPTION STYLE", ref client_notes/caption_reference.png):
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
# hand-phrased chunks: 2-4 words, natural spoken groups, one line each
CHUNKS = """scientists grew|around 200,000|living human|brain cells|on a computer chip|and connected them|to a video game|called doom|
whenever an enemy|appeared on the screen|the computer sent|electrical signals|to different groups|of brain cells|depending on|how those cells|
responded|the character|would turn|move forward|or shoot|the cells were|actually able|to find enemies|and fire at them|despite having|no eyes|
ears|or hands|and these cells|had never even|been inside|a human brain|scientists had grown|most of them|using blood|donated by|the company's|own ceo"""
chunks, i = [], 0
for ph in [x.strip() for x in CHUNKS.replace("\n", "").split("|") if x.strip()]:
    n = len(ph.split()); c = words[i:i + n]; i += n
    assert 1 <= n <= 4 and " ".join(spoken(w[2]) for w in c) == ph, (ph, [w[2] for w in c])
    chunks.append(c)
assert i == len(words), (i, len(words))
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

for W, H in ((540, 960), (1440, 2560)):
    d = os.path.join(OUT, str(W)); os.makedirs(d, exist_ok=True)
    for f in os.listdir(d): os.remove(os.path.join(d, f))
    ws = [draw(W, H, t, os.path.join(d, f"c_{n:02d}.png")) for n, (_, _, t) in enumerate(caps, 1)]
    assert max(ws) <= 0.86 * W, max(ws)                        # one line, never touching the edges
    pre = ("scale=1440:2560:flags=lanczos,unsharp=5:5:0.5:5:5:0.0," if W == 1440 else "") + "eq=saturation=1.5:contrast=1.28:brightness=-0.03,tpad=stop_mode=clone:stop_duration=2"   # style-gate grade (style_check 4/5), before captions
    g = [f"[0:v]{pre}[v0]"]
    for n, (a, b, _) in enumerate(caps, 1):
        g.append(f"[v{n - 1}][{n}:v]overlay=0:0:enable='between(t,{a:.3f},{b - 0.001:.3f})'[v{n}]")
    open(os.path.join(OUT, f"filter_{W}.txt"), "w").write(";\n".join(g))
    if W == 540: wmax = max(ws)
# CC-BY credit line (DIRECTOR RULE Dec 24: ONLY on a 2 s end card after the film; never mid-film)
END_S = float(os.environ.get('FILM_END_S', '34.6'))
CREDIT = ('3D models CC BY 4.0 (Sketchfab): Konstantin_Keller, Eugen Vahrushin, thethieme, AH, teeart')
for W, H in ((540, 960), (1440, 2560)):
    k = H / 960.0; font = ImageFont.truetype(FP, max(8, round(H * 0.0125)))
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = d.textbbox((0, 0), CREDIT, font=font)
    if x1 - x0 > 0.94 * W:
        font = ImageFont.truetype(FP, max(7, int(round(H * 0.0125) * 0.94 * W / (x1 - x0)))); x0, y0, x1, y1 = d.textbbox((0, 0), CREDIT, font=font)
    d.rectangle([0, H * 0.86, W, H * 0.96], fill=(20, 120, 150, 200)); d.text(((W - (x1 - x0)) / 2 - x0, H * 0.895), CREDIT, font=font, fill=(255, 255, 255, 235), stroke_width=max(1, round(k)), stroke_fill=(20, 20, 20, 220))
    n = len(caps) + 1; im.save(os.path.join(OUT, str(W), f"c_{n:02d}.png"))
    f = os.path.join(OUT, f"filter_{W}.txt"); g = open(f).read()
    g += f";\n[v{n - 1}][{n}:v]overlay=0:0:enable='gte(t,{END_S:.3f})'[v{n}]"
    open(f, 'w').write(g)
# ---- retention overlays (graphics on screen = their own visible source): the 200,000 counter, and eye / ear / hand icons crossed out
def overlay_png(W, H, draw_fn, path):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); draw_fn(ImageDraw.Draw(im), W, H, H / 960.0); im.save(path)
def counter(txt, scale):
    def fn(d, W, H, k):
        font = ImageFont.truetype(FP, round(H * 0.075 * scale)); x0, y0, x1, y1 = d.textbbox((0, 0), txt, font=font)
        x = (W - (x1 - x0)) / 2 - x0; y = H * 0.065 - y0
        d.rounded_rectangle([x - 18 * k, y + y0 - 10 * k, x + (x1 - x0) + 18 * k, y + y1 + 10 * k], radius=round(14 * k), fill=(20, 120, 150, 215))
        d.text((x, y), txt, font=font, fill=(255, 255, 255, 255), stroke_width=round(2 * k), stroke_fill=(10, 40, 50, 255))
        f2 = ImageFont.truetype(FP, round(H * 0.026)); t2 = 'LIVING HUMAN BRAIN CELLS'; a0, b0, a1, b1 = d.textbbox((0, 0), t2, font=f2)
        d.text(((W - (a1 - a0)) / 2 - a0, y + y1 + 18 * k), t2, font=f2, fill=(255, 255, 255, 255), stroke_width=round(2 * k), stroke_fill=(10, 40, 50, 255))
    return fn
def icons(n_crossed):
    def fn(d, W, H, k):
        cx0 = W * 0.5; cy = H * 0.16; r = 46 * k; gap = 120 * k
        for i in range(3):
            cx = cx0 + (i - 1) * gap
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, 235), outline=(20, 120, 150, 255), width=round(4 * k))
            c = (30, 40, 55, 255); w = round(5 * k)
            if i == 0:   # eye
                d.ellipse([cx - 30 * k, cy - 16 * k, cx + 30 * k, cy + 16 * k], outline=c, width=w); d.ellipse([cx - 9 * k, cy - 9 * k, cx + 9 * k, cy + 9 * k], fill=c)
            elif i == 1:  # ear
                d.arc([cx - 20 * k, cy - 30 * k, cx + 22 * k, cy + 22 * k], 160, 470, fill=c, width=w); d.arc([cx - 8 * k, cy - 14 * k, cx + 10 * k, cy + 6 * k], 200, 420, fill=c, width=round(4 * k))
                d.line([cx - 18 * k, cy + 8 * k, cx - 4 * k, cy + 30 * k], fill=c, width=w)
            else:         # hand
                d.rounded_rectangle([cx - 18 * k, cy - 4 * k, cx + 18 * k, cy + 30 * k], radius=round(8 * k), fill=c)
                for j in range(4): d.rounded_rectangle([cx - 18 * k + j * 9.5 * k, cy - 30 * k + (abs(j - 1.5) * 4 * k), cx - 11 * k + j * 9.5 * k, cy], radius=round(3 * k), fill=c)
                d.rounded_rectangle([cx - 30 * k, cy + 2 * k, cx - 16 * k, cy + 10 * k], radius=round(3 * k), fill=c)
            if i < n_crossed:
                rr = r * 0.8; ww = round(9 * k)
                d.line([cx - rr, cy - rr, cx + rr, cy + rr], fill=(230, 30, 50, 255), width=ww); d.line([cx - rr, cy + rr, cx + rr, cy - rr], fill=(230, 30, 50, 255), width=ww)
    return fn
OVER = [(counter('50,000', 0.85), 1.22, 1.45), (counter('120,000', 0.92), 1.45, 1.68), (counter('200,000', 1.0), 1.68, 2.62),
        (icons(0), 23.0, 23.72), (icons(1), 23.72, 24.30), (icons(2), 24.30, 24.88), (icons(3), 24.88, 25.84)]
for W, H in ((540, 960), (1440, 2560)):
    f = os.path.join(OUT, f"filter_{W}.txt"); g = open(f).read(); n = len(caps) + 1
    for fn, a, b in OVER:
        n += 1; overlay_png(W, H, fn, os.path.join(OUT, str(W), f"c_{n:02d}.png"))
        g += f";\n[v{n - 1}][{n}:v]overlay=0:0:enable='between(t,{a:.3f},{b - 0.001:.3f})'[v{n}]"
    open(f, 'w').write(g)
for a, b, t in caps: print(f"{a:6.2f}-{b:6.2f} {len(t.split())}w  {t}")
print("CAPTIONS", len(caps), "words min/max", min(len(t.split()) for *_, t in caps), max(len(t.split()) for *_, t in caps), "widest px@540", wmax)
