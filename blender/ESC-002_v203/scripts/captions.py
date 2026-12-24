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
    return re.sub(r"[.,;:!?\u2014]+$", "", t).lower()
# hand-phrased chunks: 2-4 words, natural spoken groups, one line each
CHUNKS = """take all the|steel produced|around the world|in one year|melt it down|and stretch it|into a wire only|one centimeter thick|
you'd end up with|roughly three billion|kilometers of wire|but instead of making|one giant line|cut it into|equal pieces|and give one piece|to every person|on earth|
each person would get|around 360 meters|of steel wire|that's enough for|every single person|on the planet|to take their|own piece|and wrap it around|an entire|football field|
now take just|one centimeter|from every person's wire|and connect those|tiny pieces together|that alone would|stretch for more than|80,000 kilometers|
enough to circle|earth twice|and everyone would|still have almost|their entire 360|meter piece left"""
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

END = 2742 / 60.0
CREDIT = ["Golf cart model CC BY 4.0: maxdragonn (Sketchfab)", "Earth textures CC BY 4.0: Solar System Scope"]
for W, H in ((540, 960), (1440, 2560)):  # noqa
    d = os.path.join(OUT, str(W)); os.makedirs(d, exist_ok=True)
    for f in os.listdir(d): os.remove(os.path.join(d, f))
    ws = [draw(W, H, t, os.path.join(d, f"c_{n:02d}.png")) for n, (_, _, t) in enumerate(caps, 1)]
    assert max(ws) <= 0.86 * W, [(w, c[2]) for w, c in zip(ws, caps) if w > 0.86 * W]                        # one line, never touching the edges
    pre = "scale=1440:2560:flags=lanczos,unsharp=5:5:0.5:5:5:0.0" if W == 1440 else "null"
    g = [f"[0:v]{pre}[v0]"]
    for n, (a, b, _) in enumerate(caps, 1):
        g.append(f"[v{n - 1}][{n}:v]overlay=0:0:enable='between(t,{a:.3f},{b - 0.001:.3f})'[v{n}]")
    # CC-BY credit line: ONLY on the 2 s end card (director rule, Dec 24) -> endcard_{W}.png, appended by assemble_final.sh
    k = H / 960.0; cf = ImageFont.truetype(FP, round(H * 0.017)); tf = ImageFont.truetype(FP, round(H * 0.03))
    im = Image.new("RGB", (W, H), (14, 22, 30)); dr = ImageDraw.Draw(im)
    lines = [("CREDITS", tf), ("Golf cart model (CC BY 4.0):", cf), ("maxdragonn, Sketchfab", cf), ("Earth textures (CC BY 4.0):", cf), ("Solar System Scope", cf), ("Textures & models: Poly Haven (CC0)", cf), ("Sound effects: Freesound (CC0)", cf)]
    y = H * 0.40
    for line, fnt in lines:
        x0, y0, x1, y1 = dr.textbbox((0, 0), line, font=fnt); dr.text(((W - (x1 - x0)) / 2 - x0, y - y0), line, font=fnt, fill=(235, 240, 245)); y += (y1 - y0) + H * 0.025
    assert all(dr.textbbox((0, 0), l, font=f_)[2] < 0.9 * W for l, f_ in lines)
    im.save(os.path.join(OUT, f"endcard_{W}.png"))
    open(os.path.join(OUT, f"filter_{W}.txt"), "w").write(";\n".join(g))
    if W == 540: wmax = max(ws)
for a, b, t in caps: print(f"{a:6.2f}-{b:6.2f} {len(t.split())}w  {t}")
print("CAPTIONS", len(caps), "words min/max", min(len(t.split()) for *_, t in caps), max(len(t.split()) for *_, t in caps), "widest px@540", wmax)
