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
CHUNKS = """drivers in the city|had learned that|if they handed|a traffic officer|some money|they could often|avoid punishment|
the corruption|became so widespread|that the mayor decided|normal enforcement|wasn't working|so he fired|almost 2,000|traffic officers|
then he tried something|completely different|he hired mimes|instead of|giving tickets|the performers|would stand|in the street|
and publicly imitate|dangerous drivers|and jaywalkers|if someone|behaved badly|the mimes|would exaggerate|the exact thing|they had done|
and embarrass them|in front of|everyone nearby|the mayor also|gave residents|thumbs down signs|so ordinary people|could shame reckless|
drivers themselves|and after|the campaign began|traffic deaths|reportedly dropped|by more than half"""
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

for W, H in ((540, 960), (1440, 2560)):
    d = os.path.join(OUT, str(W)); os.makedirs(d, exist_ok=True)
    for f in os.listdir(d): os.remove(os.path.join(d, f))
    ws = [draw(W, H, t, os.path.join(d, f"c_{n:02d}.png")) for n, (_, _, t) in enumerate(caps, 1)]
    assert max(ws) <= 0.86 * W, max(ws)                        # one line, never touching the edges
    pre = "scale=1440:2560:flags=lanczos,unsharp=5:5:0.5:5:5:0.0" if W == 1440 else "null"
    g = [f"[0:v]{pre}[v0]"]   # v204: no end card (client rule Dec 28): the film ends on the final action shot
    for n, (a, b, _) in enumerate(caps, 1):
        g.append(f"[v{n - 1}][{n}:v]overlay=0:0:enable='between(t,{a:.3f},{b - 0.001:.3f})'[v{n}]")
    # v204 CC-BY credit (client rule Dec 28): ONE small line, font ~0.008*H, white 55 %, soft shadow, ~60 px (at 1920) from
    # the bottom, over the last 2 s of the final action shot only
    CREDIT = "3D models CC BY 4.0: Daniel Zhabotinsky, aleksey.matveenko, ROH3D, JalenJacobson, AFX/CGMotion, mateochoque, Kisielev Mikhail, dudecon"
    END_S = 2700 / 60.0
    from PIL import ImageFilter
    fsz = max(7, round(H * 0.008)); font2 = ImageFont.truetype(FP, fsz)
    while ImageDraw.Draw(Image.new("L", (1, 1))).textlength(CREDIT, font=font2) > 0.94 * W and fsz > 6:
        fsz -= 1; font2 = ImageFont.truetype(FP, fsz)
    tw = ImageDraw.Draw(Image.new("L", (1, 1))).textlength(CREDIT, font=font2)
    x0 = (W - tw) / 2; y0 = H - round(60 * H / 1920) - fsz
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((x0 + 1, y0 + 1), CREDIT, font=font2, fill=(0, 0, 0, 150))
    sh = sh.filter(ImageFilter.GaussianBlur(max(1.0, fsz * 0.18)))
    imc = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(imc).text((x0, y0), CREDIT, font=font2, fill=(255, 255, 255, 140))
    sh.alpha_composite(imc); imc = sh
    imc.save(os.path.join(d, "c_credit.png")); print('CREDIT', W, 'font', fsz, 'px, width', round(tw))
    n = len(caps) + 1
    g.append(f"[v{n - 1}][{n}:v]overlay=0:0:enable='between(t,{END_S - 2:.3f},{END_S:.3f})'[v{n}]")
    open(os.path.join(OUT, f"filter_{W}.txt"), "w").write(";\n".join(g))
    if W == 540: wmax = max(ws)
for a, b, t in caps: print(f"{a:6.2f}-{b:6.2f} {len(t.split())}w  {t}")
print("CAPTIONS", len(caps), "words min/max", min(len(t.split()) for *_, t in caps), max(len(t.split()) for *_, t in caps), "widest px@540", wmax)
