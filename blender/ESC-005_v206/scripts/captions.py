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
CHUNKS = """if every passenger|who boarded a|commercial flight|around the world|in a single year|had to go through|one airport|security line|
more than five billion|passengers would|be waiting|even if everyone|stood extremely|close together|the queue would stretch|for around 2.5|million kilometers|
now open just|one security gate|and let one|passenger through|every second|without ever stopping|that single gate|would have to|keep running for|
more than 160 years|in that time|a pregnant woman|could give birth|her child could|grow up and have|another child|then that child|could do the same|
for roughly|six generations|if we opened|100 security gates|and ran them|24 hours a day|even then|the person at|the very back|would still|be waiting|
for around a year|and a half|in that time|you could walk|around the earth once|cycle around it|several times|sail around it|more than ten times|
or fly around|the planet|hundreds of times|and by the time|you come back|the last passenger|would still only|just be|reaching security"""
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

END = 3647 / 60.0
CREDIT_LINE = "3D models CC BY 4.0 (Sketchfab): Mauro3D, Alan Zimmerman, masterjack20, CvO, scailman, ioannapnl, Arline Tjandra, massive-graphisme"
FPC = next((p for p in [os.path.join(os.path.dirname(FP), n) for n in ("Montserrat-Medium.ttf", "Montserrat-Regular.ttf", "Montserrat-SemiBold.ttf")] if os.path.exists(p)), FP)
for W, H in ((540, 960), (1440, 2560)):
    d = os.path.join(OUT, str(W)); os.makedirs(d, exist_ok=True)
    for f in os.listdir(d): os.remove(os.path.join(d, f))
    ws = [draw(W, H, t, os.path.join(d, f"c_{n:02d}.png")) for n, (_, _, t) in enumerate(caps, 1)]
    assert max(ws) <= 0.86 * W, max(ws)                        # one line, never touching the edges
    pre = "scale=1440:2560:flags=lanczos,unsharp=5:5:0.5:5:5:0.0" if W == 1440 else "null"
    g = [f"[0:v]{pre}[v0]"]
    for n, (a, b, _) in enumerate(caps, 1):
        g.append(f"[v{n - 1}][{n}:v]overlay=0:0:enable='between(t,{a:.3f},{b - 0.001:.3f})'[v{n}]")
    # CC-BY credit (client rule, Dec 28): NO end card. ONE small line, fontsize ~0.008*H, white @ 55 %, soft shadow,
    # ~60 px (at 1920) above the bottom edge, over the LAST 2 s of the final shot only.
    nc = len(caps) + 1
    fs = H * 0.008; cf = ImageFont.truetype(FPC, round(fs))
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    x0, y0, x1, y1 = dr.textbbox((0, 0), CREDIT_LINE, font=cf)
    while x1 - x0 > 0.94 * W:                                   # keep it one line inside the frame
        fs *= 0.95; cf = ImageFont.truetype(FPC, round(fs)); x0, y0, x1, y1 = dr.textbbox((0, 0), CREDIT_LINE, font=cf)
    x = (W - (x1 - x0)) / 2 - x0; y = H - H * (60 / 1920) - (y1 - y0) - y0
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    ds.text((x + max(1, H / 1920), y + max(1, H / 1920)), CREDIT_LINE, font=cf, fill=(0, 0, 0, 120))
    sh = sh.filter(ImageFilter.GaussianBlur(max(0.6, H / 1600)))
    dr.text((x, y), CREDIT_LINE, font=cf, fill=(255, 255, 255, 140))   # 55 % of 255
    im = Image.alpha_composite(sh, im)
    im.save(os.path.join(d, f"c_{nc:02d}.png"))
    g.append(f"[v{nc - 1}][{nc}:v]overlay=0:0:enable='gte(t,{END - 2.0:.3f})'[v{nc}]")
    print('CREDIT', W, H, 'fontsize', round(fs, 1), 'width', x1 - x0)
    open(os.path.join(OUT, f"filter_{W}.txt"), "w").write(";\n".join(g))
    if W == 540: wmax = max(ws)
for a, b, t in caps: print(f"{a:6.2f}-{b:6.2f} {len(t.split())}w  {t}")
print("CAPTIONS", len(caps), "words min/max", min(len(t.split()) for *_, t in caps), max(len(t.split()) for *_, t in caps), "widest px@540", wmax)
