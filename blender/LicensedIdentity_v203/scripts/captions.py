"""Captions, client's FINAL fixed style (HQ_V2_BRIEF.md "CAPTION STYLE", ref client_notes/caption_reference.png):
Montserrat ExtraBold, all lowercase as spoken, 2-4 words, ONE line, font px = H*0.034, white fill, 1 px dark stroke,
soft drop shadow (+1,+3 px, blur 3, black 80%), centred, text top at y = H*0.765. 2K: all values x2.667.
Each chunk is drawn once as a transparent overlay PNG per size; assemble_preview.sh composites them with ffmpeg.
python3 captions.py WORDS.json OUT_DIR  -> OUT_DIR/captions.json, OUT_DIR/{540,1440}/c_NN.png, OUT_DIR/filter_{540,1440}.txt"""
import json, sys, os, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter
WJ, OUT = sys.argv[1], sys.argv[2]
CREDIT = open(sys.argv[3]).read().strip() if len(sys.argv) > 3 else ''
END = 101.88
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
CHUNKS = """he sat inside|the scanning booth|while dozens of|cameras photographed|every angle|of his face|the company told him|they would use it|for ai advertisements|and every time|his face|appeared somewhere|he would get paid|a few weeks later|he saw himself|on a billboard|then as a character|in a video game|then as a|virtual assistant|answering questions|on his friend's phone|the money was incredible|until one morning|someone stopped him|on the street|and called him|a thief|that night|he searched|his face online|security footage|showed him|robbing a bank|another video|showed him|attacking someone|at a political rally|then he found|something worse|police were looking|for a man|with his face|after a murder|he rushed back|to the company|and demanded|they delete|every version of him|the employee calmly|opened his contract|he had given them|permission to use|his face|his voice|his fingerprints|even his name|he grabbed the contract|and told them|none of that mattered|because he was|the original|security immediately|entered the room|one guard|scanned his face|identity not recognized|he pressed his thumb|against the scanner|fingerprint invalid|panicking he opened|his banking app|account unavailable|his driver's license|no longer matched him|even his passport|showed a|different photograph|then the elevator opened|a man walked out|wearing his face|same voice|same fingerprints|same name|the scanner|looked at him|identity verified|as security dragged|the real man away|he screamed|that they had|stolen his life|the other man|watched him leave|then sat down|at his desk|and signed|another contract|this time|licensing the face|to someone else"""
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

CREDIT_T0 = max(END - 2.0, (6006 - 1) / 60.0)      # the final shot (stranger in the booth) starts at f6006
def draw_credit(W, H, txt, path):
    font = ImageFont.truetype(FP, max(6, round(H * 0.008)))
    dd = ImageDraw.Draw(Image.new("L", (1, 1))); x0, y0, x1, y1 = dd.textbbox((0, 0), txt, font=font)
    assert x1 - x0 <= 0.92 * W, (x1 - x0, W)                # one line
    x = (W - (x1 - x0)) / 2 - x0; y = H - H * 60 / 1920 - (y1 - y0) - y0
    mask = Image.new("L", (W, H), 0); ImageDraw.Draw(mask).text((x, y), txt, font=font, fill=255)
    sh = Image.new("L", (W, H), 0); sh.paste(mask, (0, max(1, round(H / 960))))
    sh = sh.filter(ImageFilter.GaussianBlur(max(1, H / 640))).point(lambda v: int(v * 0.6))
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); im.putalpha(sh)
    txt_l = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(txt_l).text((x, y), txt, font=font, fill=(255, 255, 255, 140))
    im = Image.alpha_composite(im, txt_l); im.save(path)

for W, H in ((540, 960), (1440, 2560)):
    d = os.path.join(OUT, str(W)); os.makedirs(d, exist_ok=True)
    for f in os.listdir(d): os.remove(os.path.join(d, f))
    ws = [draw(W, H, t, os.path.join(d, f"c_{n:03d}.png")) for n, (_, _, t) in enumerate(caps, 1)]
    assert max(ws) <= 0.86 * W, max(ws)                        # one line, never touching the edges
    pre = "scale=1440:2560:flags=lanczos,unsharp=5:5:0.5:5:5:0.0" if W == 1440 else "null"
    g = [f"[0:v]{pre}[v0]"]
    for n, (a, b, _) in enumerate(caps, 1):
        g.append(f"[v{n - 1}][{n}:v]overlay=0:0:enable='between(t,{a:.3f},{b - 0.001:.3f})'[v{n}]")
    if CREDIT:        # CC-BY credit (client rule Dec 28): ONE small line, font = 0.008*H, white @ 55 %, soft shadow,
                      # ~60 px above the bottom at 1920 high, over the final action shot only (it starts at f6006)
        n = len(caps) + 1; draw_credit(W, H, CREDIT, os.path.join(d, f"c_{n:03d}.png"))
        g.append(f"[v{n - 1}][{n}:v]overlay=0:0:enable='between(t,{CREDIT_T0:.3f},{END + 0.02:.3f})'[v{n}]")
    open(os.path.join(OUT, f"filter_{W}.txt"), "w").write(";\n".join(g))
    if W == 540: wmax = max(ws)
for a, b, t in caps: print(f"{a:6.2f}-{b:6.2f} {len(t.split())}w  {t}")
print("CAPTIONS", len(caps), "words min/max", min(len(t.split()) for *_, t in caps), max(len(t.split()) for *_, t in caps), "widest px@540", wmax)
