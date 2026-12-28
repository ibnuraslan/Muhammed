"""(from C32) Captions, client's FINAL fixed style (HQ_V2_BRIEF.md "CAPTION STYLE", ref client_notes/caption_reference.png):
Montserrat ExtraBold, all lowercase as spoken, 2-4 words, ONE line, font px = H*0.034, white fill, 1 px dark stroke,
soft drop shadow (+1,+3 px, blur 3, black 80%), centred, text top at y = H*0.765. 2K: all values x2.667.
Each chunk is drawn once as a transparent overlay PNG per size; assemble_preview.sh composites them with ffmpeg.
python3 captions.py WORDS.json OUT_DIR  -> OUT_DIR/captions.json, OUT_DIR/{540,1440}/c_NN.png, OUT_DIR/filter_{540,1440}.txt"""
import json, sys, os, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter
WJ, OUT = sys.argv[1], sys.argv[2]
FP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "fonts", "Montserrat-ExtraBold.ttf")
words = [[a + 0.3, b + 0.3, w] for a, b, w in json.load(open(WJ))]     # VO strip starts at f19 (0.30 s)
mw = []
for w in words:                                   # merge transcript splits like "$200" ",000"
    if mw and (w[2].startswith(',') or (w[2][:1] == '.' and w[2][1:2].isdigit())): mw[-1] = [mw[-1][0], w[1], mw[-1][2] + w[2]]
    else: mw.append(list(w))
words = mw
def spoken(t):                                    # lowercase, as spoken: drop sentence punctuation, keep $200,000
    return re.sub(r"[.,;:!?]+$", "", t).lower()
# auto-phrased chunks: 2-4 words, break after punctuation, never a single trailing word
words = [w for w in words if re.sub(r"[^\w]", "", w[2])]
chunks, cur = [], []
for k, w in enumerate(words):
    if cur and len(' '.join(spoken(x[2]) for x in cur + [w])) > 21 and len(cur) >= 2:
        chunks.append(cur); cur = []
    cur.append(w)
    end_p = bool(re.search(r"[.,;:!?\u2014]$", w[2])) or (k + 1 < len(words) and words[k + 1][0] - w[1] > 0.2)
    if len(cur) >= 4 or (end_p and len(cur) >= 2) or (len(cur) == 3 and not end_p and k + 2 < len(words) and False):
        chunks.append(cur); cur = []
if cur:
    if len(cur) == 1 and chunks: chunks[-1] = chunks[-1] + cur
    else: chunks.append(cur)
# merge any 1-word chunk into its neighbour
out = []
for c in chunks:
    if len(c) == 1 and out and len(out[-1]) < 4: out[-1] = out[-1] + c
    else: out.append(c)
chunks = out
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

END = 4843 / 60.0
# client rule (Dec 28): NO end card / logo card / white box / title. The film ends on its final action shot.
# The CC-BY credit is ONE small line over the LAST 2 s of that shot: font = 0.008*H, white @ 55%, soft shadow, ~60 px (at 1920) above the bottom.
CREDIT = "3D models (Sketchfab, CC BY 4.0): NanoRay, Harry van Alst, novusod, Funky, own.guest, Alt, Spellkaze, Albn, RedC130"
CRED_T = 2.0
CFP = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"      # plain sans: one small, quiet line
def credit_line(W, H, path):
    font = ImageFont.truetype(CFP, max(1, round(H * 0.008)))
    tmp = ImageDraw.Draw(Image.new("L", (1, 1)))
    x0, y0, x1, y1 = tmp.textbbox((0, 0), CREDIT, font=font)
    assert x1 - x0 <= 0.92 * W, (W, x1 - x0)                     # one line, inside the frame
    x = (W - (x1 - x0)) / 2 - x0; y = H - H * (60 / 1920.0) - (y1 - y0) - y0
    k = H / 1920.0
    mask = Image.new("L", (W, H), 0); ImageDraw.Draw(mask).text((x, y), CREDIT, font=font, fill=255)
    sh = Image.new("L", (W, H), 0); sh.paste(mask, (round(1 * k), round(2 * k)))
    sh = sh.filter(ImageFilter.GaussianBlur(max(0.6, 2 * k))).point(lambda v: int(v * 0.45))
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); im.putalpha(sh)
    txt = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(txt).text((x, y), CREDIT, font=font, fill=(255, 255, 255, 140))   # 55 %
    im = Image.alpha_composite(im, txt); im.save(path)
    return x1 - x0
for W, H in ((540, 960), (1440, 2560)):
    d = os.path.join(OUT, str(W)); os.makedirs(d, exist_ok=True)
    for f in os.listdir(d): os.remove(os.path.join(d, f))
    ws = [draw(W, H, t, os.path.join(d, f"c_{n:02d}.png")) for n, (_, _, t) in enumerate(caps, 1)]
    assert max(ws) <= 0.86 * W, max(ws)                        # one line, never touching the edges
    pre = ("scale=1440:2560:flags=lanczos,unsharp=5:5:0.5:5:5:0.0" if W == 1440 else "null")
    g = [f"[0:v]{pre}[v0]"]
    for n, (a, b, _) in enumerate(caps, 1):
        g.append(f"[v{n - 1}][{n}:v]overlay=0:0:enable='between(t,{a:.3f},{b - 0.001:.3f})'[v{n}]")
    nc = len(caps) + 1
    cw = credit_line(W, H, os.path.join(d, f"c_{nc:02d}.png"))
    g.append(f"[v{nc - 1}][{nc}:v]overlay=0:0:enable='gte(t,{END - CRED_T:.3f})'[v{nc}]")
    open(os.path.join(OUT, f"filter_{W}.txt"), "w").write(";\n".join(g))
    print("CREDIT_LINE", W, "x", H, "font px", round(H * 0.008), "width px", cw)
    if W == 540: wmax = max(ws)
for a, b, t in caps: print(f"{a:6.2f}-{b:6.2f} {len(t.split())}w  {t}")
print("CAPTIONS", len(caps), "words min/max", min(len(t.split()) for *_, t in caps), max(len(t.split()) for *_, t in caps), "widest px@540", wmax)
