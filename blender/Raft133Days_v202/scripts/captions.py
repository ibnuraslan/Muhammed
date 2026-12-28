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
# hand-phrased chunks: 2-4 words, natural spoken groups, one line each
CHUNKS = """he pulled the spring|out of his flashlight|bent it into|a fishing hook|and used it|to catch a|small fish|then he used|
that fish as bait|to catch|a larger one|cut the bigger fish|into strips|and dried the meat|in the sun|the smell attracted|a bird|
which gave him|another source|of food|he even used|bait to catch|a shark|but when he dragged|it onto the raft|the shark|attacked him|
so he grabbed|his water container|beat it to death|and ate that too|his ship had|been torpedoed|leaving him alone|on a raft|
with almost nothing|but by repeatedly|turning one catch|into bait|for the next|he managed|to survive|133 days|at sea|before he was|
finally rescued"""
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

def draw(W, H, txt, path, size=0.034, top=0.765):
    k = H / 960.0
    font = ImageFont.truetype(FP, round(H * size))
    tmp = ImageDraw.Draw(Image.new("L", (1, 1)))
    x0, y0, x1, y1 = tmp.textbbox((0, 0), txt, font=font)
    x = (W - (x1 - x0)) / 2 - x0; y = H * top - y0          # text top at H*0.765, centred
    sw = max(1, round(1 * k))
    mask = Image.new("L", (W, H), 0); ImageDraw.Draw(mask).text((x, y), txt, font=font, fill=255, stroke_width=sw, stroke_fill=255)
    sh = Image.new("L", (W, H), 0); sh.paste(mask, (round(1 * k), round(3 * k)))
    sh = sh.filter(ImageFilter.GaussianBlur(3 * k)).point(lambda v: int(v * 0.8))
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); im.putalpha(sh)
    ImageDraw.Draw(im).text((x, y), txt, font=font, fill=(255, 255, 255, 255), stroke_width=sw, stroke_fill=(20, 20, 20, 255))
    im.save(path)
    return x1 - x0 + 2 * sw

def credit(W, H, txt, path):
    """one line, font H*0.008, white @ 55 %, soft shadow, baseline area ~60 px (at 1920) above the bottom"""
    font = ImageFont.truetype(FP, max(6, round(H * 0.008)))
    tmp = ImageDraw.Draw(Image.new("L", (1, 1)))
    x0, y0, x1, y1 = tmp.textbbox((0, 0), txt, font=font)
    x = (W - (x1 - x0)) / 2 - x0; y = H - H * 60 / 1920 - (y1 - y0) - y0
    k = H / 1920.0
    mask = Image.new("L", (W, H), 0); ImageDraw.Draw(mask).text((x, y), txt, font=font, fill=255)
    sh = Image.new("L", (W, H), 0); sh.paste(mask, (max(1, round(1 * k)), max(1, round(2 * k))))
    sh = sh.filter(ImageFilter.GaussianBlur(max(1.0, 2.5 * k))).point(lambda v: int(v * 0.45))
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); im.putalpha(sh)
    txtl = Image.new("RGBA", (W, H), (255, 255, 255, 0)); txtl.putalpha(mask.point(lambda v: int(v * 0.55)))
    im = Image.alpha_composite(im, txtl); im.save(path)
    return x1 - x0

for W, H in ((540, 960), (1440, 2560)):
    d = os.path.join(OUT, str(W)); os.makedirs(d, exist_ok=True)
    for f in os.listdir(d): os.remove(os.path.join(d, f))
    ws = [draw(W, H, t, os.path.join(d, f"c_{n:02d}.png")) for n, (_, _, t) in enumerate(caps, 1)]
    assert max(ws) <= 0.86 * W, max(ws)
    # CC-BY credit line (client rule, Dec 28): ONE small line, fontsize 0.008 x H, white at 55 % opacity, soft shadow, ~60 px (at
    # 1920) above the bottom edge, over the last 2 s of the final shot only. All eleven names do not fit one line at that size, so the
    # line points to the full attribution in the video description (CREDITS.md).
    CR = "3D models: Sketchfab artists, CC BY 4.0 \u2014 full credits in the description"
    wc = credit(W, H, CR, os.path.join(d, f"c_{len(caps) + 1:02d}.png"))
    assert wc <= 0.92 * W, wc
    pre = "scale=1440:2560:flags=lanczos,unsharp=5:5:0.5:5:5:0.0" if W == 1440 else "null"
    g = [f"[0:v]{pre}[v0]"]
    END = 2330 / 60
    for n, (a, b, _) in enumerate(caps + [[END - 2, END + 1, 'credit']], 1):
        g.append(f"[v{n - 1}][{n}:v]overlay=0:0:enable='between(t,{a:.3f},{b - 0.001:.3f})'[v{n}]")
    open(os.path.join(OUT, f"filter_{W}.txt"), "w").write(";\n".join(g))
    if W == 540: wmax = max(ws)
for a, b, t in caps: print(f"{a:6.2f}-{b:6.2f} {len(t.split())}w  {t}")
print("CAPTIONS", len(caps), "words min/max", min(len(t.split()) for *_, t in caps), max(len(t.split()) for *_, t in caps), "widest px@540", wmax)
