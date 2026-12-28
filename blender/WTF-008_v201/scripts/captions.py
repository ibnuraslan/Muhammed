"""(from C27 / SUR-001) WTF-008 captions, client's FINAL fixed style (HQ_V2_BRIEF.md "CAPTION STYLE", ref client_notes/caption_reference.png):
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
CHUNKS = """doctors discovered|a four-centimeter|sewing needle|inside her abdomen|but when they scanned|her again|the following day|the needle had moved|further down|her body|she then remembered|falling asleep|while sewing|and believed|she had accidentally|rolled onto the needle|pushing it completely|through her skin|surgeons inserted|a tiny camera|into her abdomen|but couldn't find|the needle anywhere|so while she|was still on|the operating table|they took x-rays|from different angles|until they located it|buried inside|a layer of|fatty tissue|beside her colon|they removed the needle|through a|five-millimeter opening|without finding|a single puncture|in her intestines"""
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
    # director review v2: slow digital push-in on the static tray/ruler ending (36.75 s -> end, +10 %)
    # v4: the ruler ending now has a real 3D orbit + push (camera.py), so the v2 post zoom is removed
    pre = "scale=1440:2560:flags=lanczos,unsharp=5:5:0.5:5:5:0.0" if W == 1440 else "null"
    g = [f"[0:v]{pre}[v0]"]
    for n, (a, b, _) in enumerate(caps, 1):
        g.append(f"[v{n - 1}][{n}:v]overlay=0:0:enable='between(t,{a:.3f},{b - 0.001:.3f})'[v{n}]")
    open(os.path.join(OUT, f"filter_{W}.txt"), "w").write(";\n".join(g))
    if W == 540: wmax = max(ws)
# CC-BY credit line: small, centred under the captions, on the end card only = the final tray/ruler shot, f2201-2300 (director review v2, Dec 24; replaces the end-10..end-5 window)
END_S = float(os.environ.get('FILM_END_S', '38.33'))
CREDIT = os.environ.get('CREDIT_LINE', '3D models CC BY 4.0 (Sketchfab): Somar52, foxart3d')
# client rule Dec 28 (MASTER_CHECKLIST "Credits"): ONE small line, font ≈ 0.008×H, white @ 55 % opacity, soft shadow,
# ~60 px above the bottom edge at 1080×1920 (scaled), over the final action shot only. No logo / end card / box / title.
for W, H in ((540, 960), (1440, 2560)):
    k = H / 1920.0; font = ImageFont.truetype(FP, max(7, round(H * 0.008)))
    d0 = ImageDraw.Draw(Image.new("L", (1, 1)))
    x0, y0, x1, y1 = d0.textbbox((0, 0), CREDIT, font=font)
    x = (W - (x1 - x0)) / 2 - x0; y = H - round(60 * k) - (y1 - y0) - y0
    sh = Image.new("L", (W, H), 0); ImageDraw.Draw(sh).text((x + max(1, round(2 * k)), y + max(1, round(2 * k))), CREDIT, font=font, fill=255)
    sh = sh.filter(ImageFilter.GaussianBlur(max(1.0, 2.5 * k))).point(lambda v: int(v * 0.45))
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); im.putalpha(sh)
    ImageDraw.Draw(im).text((x, y), CREDIT, font=font, fill=(255, 255, 255, 140))   # 55 % opacity
    n = len(caps) + 1; im.save(os.path.join(OUT, str(W), f"c_{n:02d}.png"))
    f = os.path.join(OUT, f"filter_{W}.txt"); g = open(f).read()
    g += f";\n[v{n - 1}][{n}:v]overlay=0:0:enable='between(t,{(2201 - 1) / 60:.3f},{END_S:.3f})'[v{n}]"
    open(f, 'w').write(g)
for a, b, t in caps: print(f"{a:6.2f}-{b:6.2f} {len(t.split())}w  {t}")
print("CAPTIONS", len(caps), "words min/max", min(len(t.split()) for *_, t in caps), max(len(t.split()) for *_, t in caps), "widest px@540", wmax)
