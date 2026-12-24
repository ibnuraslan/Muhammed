"""(from C27 via SUR-001) WTF-020 captions, client's FINAL fixed style (HQ_V2_BRIEF.md "CAPTION STYLE", ref client_notes/caption_reference.png):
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
CHUNKS = """if you cut open|certain sea sponges|you might find|what looks like|hundreds of worms|crawling through them|but they're actually|all connected|
to one single head|as the worm grows|its body repeatedly|branches into|smaller branches|spreading through|the tunnels|inside the sponge|like the roots|of a tree|
even its|digestive system|branches along|with its body|and some specimens|have developed|more than|500 branches|but when|it's time|to reproduce|sections at|
the ends of|its tails|develop heads|and eyes|of their own|detach from|the worm|and swim away|independently|to reproduce"""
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
    pre = "scale=1440:2560:flags=lanczos,unsharp=5:5:0.5:5:5:0.0" if W == 1440 else "null"
    g = [f"[0:v]{pre}[v0]"]
    for n, (a, b, _) in enumerate(caps, 1):
        g.append(f"[v{n - 1}][{n}:v]overlay=0:0:enable='between(t,{a:.3f},{b - 0.001:.3f})'[v{n}]")
    open(os.path.join(OUT, f"filter_{W}.txt"), "w").write(";\n".join(g))
    if W == 540: wmax = max(ws)
# CC-BY credit line: director rule (Dec 24) = ONLY on a 2 s end card after the film, never mid-film.
CREDIT = ('3D props CC0 Poly Haven  ·  SFX CC0 Freesound')
from PIL import Image as _I2
for W, H in ((540, 960), (1440, 2560)):
    k = H / 960.0
    card = _I2.new('RGB', (W, H)); px = card.load()
    top, bot = (0x4f, 0xc3, 0xd0), (0x13, 0x86, 0xa8)
    for y in range(H):
        t = y / (H - 1); c = tuple(round(top[i] * (1 - t) + bot[i] * t) for i in range(3))
        for x in range(W): px[x, y] = c
    lg = _I2.open(os.path.join(os.path.dirname(FP), "..", "brand", "DaKrasFilms_logo_white.png")).convert("RGBA")
    s_ = 0.62 * W / lg.width; lg = lg.resize((round(lg.width * s_), round(lg.height * s_)), _I2.LANCZOS)
    card.paste(lg, ((W - lg.width) // 2, round(H * 0.38)), lg)
    d = ImageDraw.Draw(card); font = ImageFont.truetype(FP, max(8, round(H * 0.0135)))
    x0, y0, x1, y1 = d.textbbox((0, 0), CREDIT, font=font)
    if x1 - x0 > 0.92 * W:
        font = ImageFont.truetype(FP, max(7, int(round(H * 0.0135) * 0.92 * W / (x1 - x0)))); x0, y0, x1, y1 = d.textbbox((0, 0), CREDIT, font=font)
    d.text(((W - (x1 - x0)) / 2 - x0, H * 0.62), CREDIT, font=font, fill=(255, 255, 255))
    card.save(os.path.join(OUT, f"endcard_{W}.png"))
for a, b, t in caps: print(f"{a:6.2f}-{b:6.2f} {len(t.split())}w  {t}")
print("CAPTIONS", len(caps), "words min/max", min(len(t.split()) for *_, t in caps), max(len(t.split()) for *_, t in caps), "widest px@540", wmax)

# DA KRAS FILMS logo (plan S10): top area, 26.6-28.5 s, clear of the captions
from PIL import Image as _I
LOGO = os.path.join(os.path.dirname(FP), "..", "brand", "DaKrasFilms_logo_white.png")
for W, H in ((540, 960), (1440, 2560)):
    lg = _I.open(LOGO).convert("RGBA"); s_ = 0.46 * W / lg.width; lg = lg.resize((round(lg.width * s_), round(lg.height * s_)), _I.LANCZOS)
    im = _I.new("RGBA", (W, H), (0, 0, 0, 0)); im.paste(lg, ((W - lg.width) // 2, round(H * 0.06)), lg)
    n = len(caps) + 1; im.save(os.path.join(OUT, str(W), f"c_{n:02d}.png"))
    f = os.path.join(OUT, f"filter_{W}.txt"); g = open(f).read()
    g += f";\n[v{n - 1}][{n}:v]overlay=0:0:enable='between(t,31.700,33.000)'[v{n}]"
    open(f, 'w').write(g)
print("LOGO overlay 31.7-33.0 s")
