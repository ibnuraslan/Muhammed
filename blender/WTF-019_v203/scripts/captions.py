"""(from WTF-012 / C27 / SUR-001) WTF-019 captions, client's FINAL fixed style (HQ_V2_BRIEF.md "CAPTION STYLE", ref client_notes/caption_reference.png):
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
    if mw and (w[2].startswith(',') or w[2].startswith('-')): mw[-1] = [mw[-1][0], w[1], mw[-1][2] + w[2]]
    else: mw.append(list(w))
words = mw
def spoken(t):                                    # lowercase, as spoken: drop sentence punctuation, keep $200,000
    return re.sub(r"[.,;:!?]+$", "", t).lower()
# hand-phrased chunks: 2-4 words, natural spoken groups, one line each
CHUNKS = """an orca grabbed|a dead sunfish|by its tail|and held it|in place|while another orca|accelerated toward it|just before|they collided|
the first orca|released the fish|allowing the other|to slam into it|so hard that|thousands of fragments|scattered through|the water|a younger orca|
then swam into|the cloud of flesh|and started eating|the smaller pieces|scientists believe|the adults may|have been preparing|bite-sized pieces|
for their young|although there's|another possibility|the orcas might|have been doing it|for fun"""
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
    b = min(b, e + 0.6, 28.88)          # never under the end card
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
    pre = ("scale=1440:2560:flags=lanczos,unsharp=5:5:0.5:5:5:0.0," if W == 1440 else "") + os.environ.get("GRADE", "null")   # style-gate grade (style_check 4/5), before captions
    g = [f"[0:v]{pre}[v0]"]
    for n, (a, b, _) in enumerate(caps, 1):
        g.append(f"[v{n - 1}][{n}:v]overlay=0:0:enable='between(t,{a:.3f},{b - 0.001:.3f})'[v{n}]")
    open(os.path.join(OUT, f"filter_{W}.txt"), "w").write(";\n".join(g))
    if W == 540: wmax = max(ws)
# CC-BY credit line (client rule Dec 28): ONE small line, fontsize ~0.008*H, white @ 55 %, soft shadow, ~60 px (at 1920) above the bottom,
# over the LAST 2 s of the final action shot only. No band, no box, no end card.
END_S = float(os.environ.get('FILM_END_S', '28.9'))   # last 2 s of the film (28.9-30.9 s)
CREDIT = ('3D models CC BY 4.0 (Sketchfab): Orca by Chicy3, Sunfish by Batton, RCRV research vessel by Alan Dennis')
for W, H in ((540, 960), (1440, 2560)):
    font = ImageFont.truetype(FP, max(7, round(H * 0.008)))
    tmp = ImageDraw.Draw(Image.new("L", (1, 1))); x0, y0, x1, y1 = tmp.textbbox((0, 0), CREDIT, font=font)
    x = (W - (x1 - x0)) / 2 - x0; y = H - 60 * H / 1920 - (y1 - y0) - y0
    sh = Image.new("L", (W, H), 0); ImageDraw.Draw(sh).text((x + H / 960, y + H / 960), CREDIT, font=font, fill=255)
    sh = sh.filter(ImageFilter.GaussianBlur(1.2 * H / 960)).point(lambda v: int(v * 0.45))
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); im.putalpha(sh)
    txt = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(txt).text((x, y), CREDIT, font=font, fill=(255, 255, 255, 140))
    im = Image.alpha_composite(im, txt)
    n = len(caps) + 1; im.save(os.path.join(OUT, str(W), f"c_{n:02d}.png"))
    f = os.path.join(OUT, f"filter_{W}.txt"); g = open(f).read()
    g += f";\n[v{n - 1}][{n}:v]overlay=0:0:enable='gte(t,{END_S:.3f})'[v{n}]"
    open(f, 'w').write(g)
for a, b, t in caps: print(f"{a:6.2f}-{b:6.2f} {len(t.split())}w  {t}")
print("CAPTIONS", len(caps), "words min/max", min(len(t.split()) for *_, t in caps), max(len(t.split()) for *_, t in caps), "widest px@540", wmax)
