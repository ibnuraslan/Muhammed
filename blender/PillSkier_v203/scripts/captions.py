"""Captions, client's FINAL fixed style (HQ_V2_BRIEF.md "CAPTION STYLE", ref client_notes/caption_reference.png):
Montserrat ExtraBold, all lowercase as spoken, 2-4 words, ONE line, font px = H*0.034, white fill, 1 px dark stroke,
soft drop shadow (+1,+3 px, blur 3, black 80%), centred, text top at y = H*0.765. 2K: all values x2.667.
Each chunk is drawn once as a transparent overlay PNG per size; assemble_preview.sh composites them with ffmpeg.
python3 captions.py WORDS.json OUT_DIR  -> OUT_DIR/captions.json, OUT_DIR/{540,1440}/c_NN.png, OUT_DIR/filter_{540,1440}.txt"""
import numpy as np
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
CHUNKS = """during world war ii|soldiers were|sometimes given|stimulant pills|to help them|stay awake|and keep moving|
one soldier reached|into the container|trying to take|a single pill|but around 30 pills|stuck to his hand|and he swallowed|
the entire dose|he then started skiing|away from|enemy soldiers|while leading his unit|through the wilderness|but the amount|
of meth|in his system|was so extreme|that he eventually|lost the rest|of his men|and continued alone|he skied more than|60 miles while|
completely isolated|then kept moving|day and night|until he had|traveled roughly|250 miles|eventually he stepped|
on a land mine|and was badly injured|but the drugs|were still keeping|him awake|so he remained conscious|while waiting|
for rescue|finally a plane|spotted him|and carried him|back to safety"""
chunks, i = [], 0
for ph in [x.strip() for x in CHUNKS.replace("\n", "").split("|") if x.strip()]:
    n = len(ph.split()); c = words[i:i + n]; i += n
    assert 2 <= n <= 4 and " ".join(spoken(w[2]) for w in c) == ph, (ph, [w[2] for w in c])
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

# v202 director rule: credits live on an END CARD (2 s after the last film frame), not over the picture.
CREDIT = ('CREDITS', 'CC BY 4.0 models:', '"Piper PA-18" by helijah', '"Landmine" by AdamKozakGrafika',
          '"Old Soviet Backpack" by TwilightFox', 'Sound effects: CC0 (Freesound)', 'Sky, textures, trees: CC0 (Poly Haven)')
FILM_T = 2820 / 60.0
END_A, END_LEN = FILM_T + 0.10, 2.0                          # starts after the last VO word (47.06 s)
LOGO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'brand', 'DaKrasFilms_logo_white.png')
def draw_endcard(W, H, path):
    yy, xx = np.mgrid[0:H, 0:W]; r = np.clip(np.hypot((xx - W / 2) / (W * 0.75), (yy - H * 0.40) / (H * 0.55)), 0, 1)[..., None]
    c0, c1 = np.array([0xB8, 0xD8, 0xE0]), np.array([0x2C, 0xD3, 0xD9])  # studio backdrop: glow centre -> aqua edges
    im = Image.fromarray((c0 * (1 - r) + c1 * r).astype(np.uint8)).convert('RGBA')
    lg = Image.open(LOGO).convert('RGBA'); s = W * 0.62 / lg.width; lg = lg.resize((round(lg.width * s), round(lg.height * s)), Image.LANCZOS)
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); a = lg.split()[-1].point(lambda v: int(v * 0.45))
    blk = Image.new('RGBA', lg.size, (10, 40, 50, 255)); blk.putalpha(a)
    lx, ly = (W - lg.width) // 2, round(H * 0.26); sh.paste(blk, (lx + round(W * 0.004), ly + round(W * 0.008)), blk)
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(W * 0.006))); im.alpha_composite(lg, (lx, ly))
    d = ImageDraw.Draw(im); y = ly + lg.height + H * 0.07
    for i, line in enumerate(CREDIT):
        f = ImageFont.truetype(FP, round(H * (0.024 if i == 0 else 0.0165)))
        x0, y0, x1, y1 = d.textbbox((0, 0), line, font=f); assert x1 - x0 <= 0.9 * W, line
        d.text(((W - (x1 - x0)) / 2 - x0, y - y0), line, font=f, fill=(12, 48, 58, 255) if i else (255, 255, 255, 255),
               stroke_width=max(1, round(H / 960)) if i == 0 else 0, stroke_fill=(12, 48, 58, 255))
        y += H * (0.050 if i == 0 else 0.0285)
    assert y < H * 0.74, y                                     # above the caption band
    im.save(path); return 0
caps.append([round(END_A, 3), round(END_A + END_LEN + 0.2, 3), '__CREDIT__'])
for W, H in ((540, 960), (1440, 2560)):
    d = os.path.join(OUT, str(W)); os.makedirs(d, exist_ok=True)
    for f in os.listdir(d): os.remove(os.path.join(d, f))
    ws = [draw(W, H, t, os.path.join(d, f"c_{n:02d}.png")) if t != '__CREDIT__' else draw_endcard(W, H, os.path.join(d, f"c_{n:02d}.png"))
          for n, (_, _, t) in enumerate(caps, 1)]
    assert max(ws) <= 0.86 * W, max(ws)                        # one line, never touching the edges
    pre = ("scale=1440:2560:flags=lanczos,unsharp=5:5:0.5:5:5:0.0," if W == 1440 else "") + f"tpad=stop_mode=clone:stop_duration={END_A + END_LEN - FILM_T:.2f}"
    g = [f"[0:v]{pre}[v0]"]
    for n, (a, b, _) in enumerate(caps, 1):
        g.append(f"[v{n - 1}][{n}:v]overlay=0:0:enable='between(t,{a:.3f},{b - 0.001:.3f})'[v{n}]")
    open(os.path.join(OUT, f"filter_{W}.txt"), "w").write(";\n".join(g))
    if W == 540: wmax = max(ws)
for a, b, t in caps: print(f"{a:6.2f}-{b:6.2f} {len(t.split())}w  {t}")
print("CAPTIONS", len(caps) - 1, "+ end card, widest px@540", wmax)
