"""Fixed caption style (HQ_V2_BRIEF): Montserrat ExtraBold, lowercase, 2-4 words, one line, px = H*0.034, white fill,
1 px dark stroke (@960), soft shadow (+1,+3, blur 3, black 80%), centred, text top at y = H*0.765. Drawn AFTER scaling.
python3 captions.py words.json IN_DIR OUT_DIR FONT [step=2] [scale_to=WxH]
IN_DIR holds f_####.jpg (film frame numbers, 60 fps). Writes captioned JPGs with the same names + captions.json."""
import sys, os, json, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter

words_p, IN, OUT, FONT = sys.argv[1:5]
step = int(sys.argv[5]) if len(sys.argv) > 5 else 2
scale_to = tuple(int(v) for v in sys.argv[6].split("x")) if len(sys.argv) > 6 else None
os.makedirs(OUT, exist_ok=True)
W = json.load(open(words_p))
LINE_S = [0.00, 5.47, 11.86, 14.84, 17.18, 21.08, 23.30, 27.59, 30.16, 32.67, 36.01, 38.12, 41.82, 45.98, 48.58,
          50.99, 51.81, 52.98, 54.32, 59.02, 61.34, 63.15, 65.26, 67.34, 69.05, 71.23, 72.83, 75.09, 77.80, 79.71,
          82.46, 83.43, 84.78, 85.89, 87.22, 89.13, 94.03, 95.92, 99.38]


def clean(w):
    return re.sub(r"[^a-z0-9'$%-]", "", w.lower())


# group words by VO line (a chunk never spans two lines), then 2-4 word chunks (prefer 3, break at commas)
lines = [[] for _ in LINE_S]
for s, e, w in W:
    li = max(i for i, t in enumerate(LINE_S) if t <= s + 0.15)
    lines[li].append((s, e, w))
chunks = []
for ln in lines:
    i = 0
    while i < len(ln):
        rest = len(ln) - i
        n = 3 if rest > 4 else rest if rest <= 4 else 3
        if rest == 5: n = 3
        if rest == 1 and chunks:
            pass
        for k in range(min(n, 4)):  # break after a comma
            if ln[i + k][2].endswith(",") and k + 1 >= 2:
                n = k + 1; break
        grp = ln[i:i + n]
        chunks.append([grp[0][0], grp[-1][1], " ".join(clean(g[2]) for g in grp)])
        i += n
for a, b in zip(chunks, chunks[1:]):
    a[1] = min(max(a[1] + 0.25, a[1]), b[0])
json.dump(chunks, open(os.path.join(OUT, "captions.json"), "w"), indent=0)


def caption_at(t):
    for s, e, txt in chunks:
        if s - 0.03 <= t < e:
            return txt
    return None


def draw(im, txt):
    Wd, H = im.size
    k = H / 960.0
    f = ImageFont.truetype(FONT, int(round(H * 0.034)))
    d0 = ImageDraw.Draw(im)
    tw = d0.textlength(txt, font=f)
    asc = f.getbbox(txt)[1]
    x = (Wd - tw) / 2; y = H * 0.765 - asc
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((x + 1 * k, y + 3 * k), txt, font=f, fill=(0, 0, 0, 204))
    sh = sh.filter(ImageFilter.GaussianBlur(3 * k))
    base = im.convert("RGBA"); base.alpha_composite(sh)
    d = ImageDraw.Draw(base)
    d.text((x, y), txt, font=f, fill=(255, 255, 255, 255), stroke_width=max(1, int(round(1 * k))), stroke_fill=(20, 20, 24, 255))
    return base.convert("RGB")


files = sorted(fn for fn in os.listdir(IN) if fn.startswith("f_") and fn.endswith(".jpg"))
for fn in files:
    fr = int(re.findall(r"\d+", fn)[0])
    im = Image.open(os.path.join(IN, fn)).convert("RGB")
    if scale_to and im.size != scale_to:
        im = im.resize(scale_to, Image.LANCZOS)
    t = (fr - 1) / 60.0
    txt = caption_at(t)
    if txt:
        im = draw(im, txt)
    im.save(os.path.join(OUT, fn), quality=92)
print("CAPTIONED", len(files), "frames,", len(chunks), "chunks ->", OUT)
