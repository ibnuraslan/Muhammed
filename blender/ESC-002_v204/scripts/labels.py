"""Number labels for ESC-002 (composited inside the render by the compositor, upper part of the frame, never mirrored).
python3 labels.py OUT_DIR  -> OUT_DIR/<key>.png (RGBA, designed for a 1080-wide frame) + labels.json (key -> text)"""
import sys, os, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')
LIME, WHITE, CYAN, ORANGE = (182, 255, 58), (255, 255, 255), (56, 232, 240), (255, 170, 60)
L = {}
def label(key, text, size=120, col=WHITE, sub=None, subcol=LIME, ss=0.42):
    f = ImageFont.truetype(FONT, size); fs = ImageFont.truetype(FONT, int(size * ss))
    d0 = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
    bb = d0.textbbox((0, 0), text, font=f, stroke_width=12)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    sh = 0
    if sub:
        sb = d0.textbbox((0, 0), sub, font=fs, stroke_width=8); sw, sh = sb[2] - sb[0], sb[3] - sb[1]; w = max(w, sw)
    W, H = w + 80, h + (sh + 24 if sub else 0) + 80
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    # soft shadow
    shd = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(shd)
    ds.text((W / 2 + 6, 40 + 8), text, font=f, fill=(0, 0, 0, 150), anchor='mt', stroke_width=12, stroke_fill=(0, 0, 0, 150))
    shd = shd.filter(ImageFilter.GaussianBlur(10)); im.alpha_composite(shd)
    d = ImageDraw.Draw(im)
    d.text((W / 2, 40), text, font=f, fill=col + (255,), anchor='mt', stroke_width=12, stroke_fill=(10, 14, 20, 255))
    if sub:
        d.text((W / 2, 40 + h + 24), sub, font=fs, fill=subcol + (255,), anchor='mt', stroke_width=8, stroke_fill=(10, 14, 20, 255))
    im.save(os.path.join(OUT, key + '.png')); L[key] = text + (' / ' + sub if sub else '')
label('year', '1 YEAR', 150, WHITE, 'OF STEEL', ORANGE)
for k, v in enumerate(['0', '120,000', '9,000,000', '480,000,000', '1,400,000,000', '2,300,000,000', '3,000,000,000']):
    label(f'cnt3_{k}', v, 104 if len(v) > 9 else 130, WHITE, 'KM OF WIRE', LIME)
label('bn3', '3 BILLION KM', 120, LIME, 'OF WIRE', WHITE)
label('div', '÷ 8.1 BILLION', 118, WHITE, 'PEOPLE', CYAN)
label('m360', '360 m', 170, LIME, 'EACH', WHITE)
label('m346', '346 m', 150, WHITE, 'AROUND A PITCH', CYAN)
label('fits', '360 m > 346 m', 112, LIME, 'IT FITS!', WHITE)
label('cm1', '1 cm', 170, CYAN, 'FROM EVERYONE', WHITE)
label('cmthick', '1 cm', 180, LIME, 'THICK', WHITE)
for k, v in enumerate(['0', '9,000', '27,000', '48,000', '66,000', '80,000']):
    label(f'cnt8_{k}', v, 150, WHITE, 'KM', CYAN)
label('x1', '×1', 200, WHITE, 'AROUND EARTH', CYAN)
label('x2', '×2', 230, LIME, 'TWICE AROUND EARTH', WHITE, 0.3)
label('left360', '360 m', 170, WHITE, 'LEFT', LIME)
label('left35999', '359.99 m', 150, LIME, 'STILL LEFT', WHITE)
json.dump(L, open(os.path.join(OUT, 'labels.json'), 'w'), indent=1, ensure_ascii=False)
print('LABELS', len(L))
