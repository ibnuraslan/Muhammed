"""(from C27) SUR-001 captions, client's FINAL fixed style (HQ_V2_BRIEF.md "CAPTION STYLE", ref client_notes/caption_reference.png):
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
    if mw and w[2].startswith((",", "-")): mw[-1] = [mw[-1][0], w[1], mw[-1][2] + w[2]]
    else: mw.append(list(w))
words = mw
def spoken(t):
    return re.sub(r"[.,;:!?]+$", "", t).lower()
# hand-phrased chunks: 2-4 words, natural spoken groups, one line each
CHUNKS = """when doctors|x-rayed his|swollen abdomen|they discovered|a large mass|of metal|sitting inside|his stomach|so they lowered|a tiny camera|down his throat|and found dozens|of metal objects|that had already|started damaging|his stomach lining|but instead|of cutting him open|doctors used tiny|surgical instruments|to grab each object|and pull it back|out through his mouth|by the time|they finished|they had removed|30 metal keys|and two magnets|without making|a single incision"""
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
# CC-BY credit line (client rule): small, centred under the captions, shown 5 s from (end - 10 s) to (end - 5 s)
END_S = float(os.environ.get('FILM_END_S', '27.32'))
CREDIT = (open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'CREDIT_LINE.txt')).read().strip())
# client rule (Dec 28): ONE small credit line, fontsize ~0.008*H, white @ 55 %, soft shadow, ~60 px (at 1920) above the bottom,
# laid over the last 2 s of the final shot only (assemble_segments.sh). No end card.
for W, H in ((540, 960), (1440, 2560)):
    font = ImageFont.truetype(FP, max(6, round(H * 0.008)))
    tmp = ImageDraw.Draw(Image.new('L', (1, 1))); x0, y0, x1, y1 = tmp.textbbox((0, 0), CREDIT, font=font)
    if x1 - x0 > 0.94 * W:
        font = ImageFont.truetype(FP, max(6, int(round(H * 0.008) * 0.94 * W / (x1 - x0)))); x0, y0, x1, y1 = tmp.textbbox((0, 0), CREDIT, font=font)
    x = (W - (x1 - x0)) / 2 - x0; y = H - round(60 * H / 1920) - (y1 - y0) - y0
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).text((x, y), CREDIT, font=font, fill=255)
    sh = Image.new('L', (W, H), 0); sh.paste(m, (max(1, round(H / 960)), max(1, round(H / 960))))
    sh = sh.filter(ImageFilter.GaussianBlur(max(1, H / 640))).point(lambda v: int(v * 0.5))
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); im.putalpha(sh)
    fg = Image.new('RGBA', (W, H), (255, 255, 255, 0)); fg.putalpha(m.point(lambda v: int(v * 0.55)))
    im = Image.alpha_composite(im, fg)
    im.save(os.path.join(OUT, f'credit_{W}.png'))
for a, b, t in caps: print(f"{a:6.2f}-{b:6.2f} {len(t.split())}w  {t}")
print("CAPTIONS", len(caps), "words min/max", min(len(t.split()) for *_, t in caps), max(len(t.split()) for *_, t in caps), "widest px@540", wmax)
