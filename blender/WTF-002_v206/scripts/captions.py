"""(from ESC-001 v201, WTF-002 chunks) Captions, client's fixed style (Montserrat ExtraBold, lowercase as spoken, 2-4 words, one line, H*0.034, white, 1 px dark
stroke, soft shadow, text top at H*0.765). python3 captions.py WORDS.json OUT_DIR END_SECONDS
-> OUT_DIR/captions.json, OUT_DIR/{540,1440}/c_NN.png, OUT_DIR/filter_{540,1440}.txt (+ the 5 s CC-BY credit line, end-10..end-5 s)"""
import json, sys, os, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter
WJ, OUT, END = sys.argv[1], sys.argv[2], float(sys.argv[3])
FP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "fonts", "Montserrat-ExtraBold.ttf")
words = json.load(open(WJ))
mw = []
for w in words:                      # merge transcript splits: '100' ',000', 'fully' '-loaded', 'D' '.C.,'
    if mw and (w[2][:1] in ',.-%'):
        mw[-1] = [mw[-1][0], w[1], mw[-1][2] + w[2]]
    else: mw.append(list(w))
words = mw
def spoken(t): return re.sub(r"[,;:!?]+$|(?<![A-Z])\.+$", "", t).lower().rstrip('.')
CHUNKS = """an earthquake|traps you beneath|a collapsed building|and through|a tiny crack|a giant cockroach|starts crawling|toward you|
but strapped|to its back|is a camera|electronics|and a tiny needle|scientists implant|electrodes into|the cockroach|so an operator|
can steer it|through rubble|using a controller|one cockroach|can crawl ahead|with a camera|to find you|then another follows|
carrying medicine|once it gets|close enough|the injector|on its back|fires a needle|into your skin|and delivers the drug|in testing|
the cockroaches|successfully reached|every checkpoint|and at close range|the injector worked|up to 95%|of the time|so in the future|
if rescuers can't|physically reach you|the first paramedic|that gets there|might be a cockroach"""
chunks, i = [], 0
for ph in [x.strip() for x in CHUNKS.replace("\n", "").split("|") if x.strip()]:
    n = len(ph.split()); c = words[i:i + n]; i += n
    got = " ".join(spoken(w[2]) for w in c)
    assert 1 <= n <= 4 and got == ph, (ph, got)
    chunks.append((c, ph))
assert i == len(words), (i, len(words))
caps = []
for k, (c, ph) in enumerate(chunks):
    a = c[0][0]; e = c[-1][1]
    b = chunks[k + 1][0][0][0] if k + 1 < len(chunks) else e + 0.6
    caps.append([round(a, 3), round(min(b, e + 0.6), 3), ph])
os.makedirs(OUT, exist_ok=True); json.dump(caps, open(os.path.join(OUT, "captions.json"), "w"), indent=0)
def draw(W, H, txt, path):
    k = H / 960.0; font = ImageFont.truetype(FP, round(H * 0.034))
    x0, y0, x1, y1 = ImageDraw.Draw(Image.new("L", (1, 1))).textbbox((0, 0), txt, font=font)
    x = (W - (x1 - x0)) / 2 - x0; y = H * 0.765 - y0; sw = max(1, round(1 * k))
    mask = Image.new("L", (W, H), 0); ImageDraw.Draw(mask).text((x, y), txt, font=font, fill=255, stroke_width=sw, stroke_fill=255)
    sh = Image.new("L", (W, H), 0); sh.paste(mask, (round(1 * k), round(3 * k)))
    sh = sh.filter(ImageFilter.GaussianBlur(3 * k)).point(lambda v: int(v * 0.8))
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); im.putalpha(sh)
    ImageDraw.Draw(im).text((x, y), txt, font=font, fill=(255, 255, 255, 255), stroke_width=sw, stroke_fill=(20, 20, 20, 255))
    im.save(path); return x1 - x0 + 2 * sw
CREDIT = [l for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "credit_line.txt")).read().strip().split("\n")]
for W, H in ((540, 960), (1440, 2560)):
    d = os.path.join(OUT, str(W)); os.makedirs(d, exist_ok=True)
    for f in os.listdir(d): os.remove(os.path.join(d, f))
    ws = [draw(W, H, t, os.path.join(d, f"c_{n:02d}.png")) for n, (_, _, t) in enumerate(caps, 1)]
    assert max(ws) <= 0.86 * W, max(ws)
    pre = "scale=1440:2560:flags=lanczos,unsharp=5:5:0.5:5:5:0.0" if W == 1440 else "null"
    g = [f"[0:v]{pre}[v0]"]   # no end card (client, Dec 28): the film ends on the final action shot
    for n, (a, b, _) in enumerate(caps, 1): g.append(f"[v{n - 1}][{n}:v]overlay=0:0:enable='between(t,{a:.3f},{b - 0.001:.3f})'[v{n}]")
    # CC-BY credit (client, Dec 28): ONE small line, font ~0.008*H, white 55 %, soft shadow, ~60 px (at 1920) above the bottom,
    # over the LAST 2 s of the final shot only
    nc = len(caps) + 1; cf = ImageFont.truetype(FP, max(8, round(H * 0.008)))
    line = " ".join(CREDIT)
    x0, y0, x1, y1 = ImageDraw.Draw(Image.new("L", (1, 1))).textbbox((0, 0), line, font=cf)
    assert x1 - x0 <= 0.96 * W, (x1 - x0, W)
    x = (W - (x1 - x0)) / 2 - x0; y = H - H * 60 / 1920 - (y1 - y0) - y0
    sh = Image.new("L", (W, H), 0); ImageDraw.Draw(sh).text((x + 1, y + 1), line, font=cf, fill=255)
    sh = sh.filter(ImageFilter.GaussianBlur(max(1, H / 960))).point(lambda v: int(v * 0.5))
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); im.putalpha(sh)
    ImageDraw.Draw(im).text((x, y), line, font=cf, fill=(255, 255, 255, 140))
    im.save(os.path.join(d, f"c_{nc:02d}.png"))
    g.append(f"[v{nc - 1}][{nc}:v]overlay=0:0:enable='between(t,{END - 2:.3f},{END:.3f})'[v{nc}]")
    open(os.path.join(OUT, f"filter_{W}.txt"), "w").write(";\n".join(g))
print("CAPTIONS", len(caps), "widest px@540", max(ws) if False else "ok")
