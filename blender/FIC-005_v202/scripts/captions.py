"""FIC-005 captions (pseudo word timings until the VO lands). Captions, client's FINAL fixed style (HQ_V2_BRIEF.md "CAPTION STYLE", ref client_notes/caption_reference.png):
Montserrat ExtraBold, all lowercase as spoken, 2-4 words, ONE line, font px = H*0.034, white fill, 1 px dark stroke,
soft drop shadow (+1,+3 px, blur 3, black 80%), centred, text top at y = H*0.765. 2K: all values x2.667.
Each chunk is drawn once as a transparent overlay PNG per size; assemble_preview.sh composites them with ffmpeg.
python3 captions.py WORDS.json OUT_DIR  -> OUT_DIR/captions.json, OUT_DIR/{540,1440}/c_NN.png, OUT_DIR/filter_{540,1440}.txt"""
import json, sys, os, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter
WJ, OUT = sys.argv[1], sys.argv[2]
CREDIT = open(sys.argv[3]).read().strip() if len(sys.argv) > 3 else ''
END = 52.3
FP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "fonts", "Montserrat-ExtraBold.ttf")
words = [list(w) for w in json.load(open(WJ))]          # [start, end, word]
def spoken(t):
    return re.sub(r"[.,;:!?]+$", "", t).lower()
CHUNKS = """a new museum|becomes famous|because every exhibit|is supposedly|from the future|a phone|from 2041|a newspaper describing|a war that|hasn't happened|a championship trophy|from a game|still years away|nobody knows|where the objects|come from|one employee notices|a locked exhibit|labeled do not open|until thursday|it's tuesday|he breaks the glass|inside is a|blood-covered shirt|with his name|stitched into it|terrified he steals|the shirt|and burns it|thursday arrives|nothing happens|he laughs|convinced he changed|the future|then alarms|suddenly erupt|inside the museum|a fire starts|where he burned|the shirt|he runs back|inside to help|a collapsing display|cuts him badly|when paramedics|remove his shirt|a curator quietly|places it inside|an empty glass case|the label|automatically changes|exhibit acquired"""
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

YTOP = {"exhibit acquired": 0.17}   # drawn high: in its shot the label itself reads EXHIBIT ACQUIRED in the lower third
def draw(W, H, txt, path):
    k = H / 960.0
    font = ImageFont.truetype(FP, round(H * 0.034))
    tmp = ImageDraw.Draw(Image.new("L", (1, 1)))
    x0, y0, x1, y1 = tmp.textbbox((0, 0), txt, font=font)
    x = (W - (x1 - x0)) / 2 - x0; y = H * YTOP.get(txt, 0.765) - y0          # text top at H*0.765 (or YTOP), centred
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
    ws = [draw(W, H, t, os.path.join(d, f"c_{n:03d}.png")) for n, (_, _, t) in enumerate(caps, 1)]
    assert max(ws) <= 0.86 * W, max(ws)                        # one line, never touching the edges
    pre = "scale=1440:2560:flags=lanczos,unsharp=5:5:0.5:5:5:0.0" if W == 1440 else "null"
    g = [f"[0:v]{pre}[v0]"]
    for n, (a, b, _) in enumerate(caps, 1):
        g.append(f"[v{n - 1}][{n}:v]overlay=0:0:enable='between(t,{a:.3f},{b - 0.001:.3f})'[v{n}]")
    if CREDIT:        # CC-BY credit line: small, centred near the bottom (under the captions), end-10 s .. end-5 s only
        k = H / 960.0; font = ImageFont.truetype(FP, round(H * 0.0135)); im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
        words_ = CREDIT.split(' '); lines_ = ['']
        for w_ in words_:
            if dd.textlength((lines_[-1] + ' ' + w_).strip(), font=font) > 0.9 * W: lines_.append(w_)
            else: lines_[-1] = (lines_[-1] + ' ' + w_).strip()
        for li, t_ in enumerate(lines_):
            tw = dd.textlength(t_, font=font); dd.text(((W - tw) / 2, H * 0.885 + li * H * 0.018), t_, font=font, fill=(255, 255, 255, 220), stroke_width=max(1, round(k)), stroke_fill=(0, 0, 0, 200))
        n = len(caps) + 1; im.save(os.path.join(d, f"c_{n:03d}.png"))
        g.append(f"[v{n - 1}][{n}:v]overlay=0:0:enable='between(t,{END - 10:.3f},{END - 5:.3f})'[v{n}]")
    open(os.path.join(OUT, f"filter_{W}.txt"), "w").write(";\n".join(g))
    if W == 540: wmax = max(ws)
for a, b, t in caps: print(f"{a:6.2f}-{b:6.2f} {len(t.split())}w  {t}")
print("CAPTIONS", len(caps), "words min/max", min(len(t.split()) for *_, t in caps), max(len(t.split()) for *_, t in caps), "widest px@540", wmax)
