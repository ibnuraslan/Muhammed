"""2-second end card carrying the CC-BY credit line (client: credit on the end card only). Post-production, like the captions.
python3 end_card.py LAST_FRAME.jpg OUT_DIR [N=60] [FIRST_FILM_FRAME=2291]
Writes N preview frames f_2291, f_2293, ... (30 fps): the last film frame softly blurs, a bright white card fades in with the
Da Kras Films logo and the credit line (bright ending, no dark frame)."""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
LAST, OUT = sys.argv[1], sys.argv[2]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 60; F0 = int(sys.argv[4]) if len(sys.argv) > 4 else 2291
os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, '..', '..', 'assets')
base = Image.open(LAST).convert('RGB'); W, H = base.size; k = H / 960.0
logo = Image.open(os.path.join(A, 'brand', 'DaKrasFilms_logo_dark.png')).convert('RGBA')
lw = int(W * 0.56); lg = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
fb = ImageFont.truetype(os.path.join(A, 'fonts', 'Montserrat-ExtraBold.ttf'), round(H * 0.0175))
fs = ImageFont.truetype(os.path.join(A, 'fonts', 'Montserrat-ExtraBold.ttf'), round(H * 0.0150))
L1 = '3d models (cc by):'; L2 = 'chenchanchong, house doctor,'; L3 = 'bralunit, hilman mauludin'
blurred = base.filter(ImageFilter.GaussianBlur(14 * k))
cw, ch = int(W * 0.78), int(H * 0.36); cx, cy = (W - cw) // 2, int(H * 0.30)
card = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
d.rounded_rectangle((cx, cy, cx + cw, cy + ch), radius=int(28 * k), fill=(255, 255, 255, 240))
card.alpha_composite(lg, (cx + (cw - lg.width) // 2, cy + int(ch * 0.12)))
y = cy + int(ch * 0.12) + lg.height + int(26 * k)
for t, f_, col in ((L1, fb, (60, 60, 70, 255)), (L2, fs, (90, 90, 100, 255)), (L3, fs, (90, 90, 100, 255))):
    x0, y0, x1, y1 = d.textbbox((0, 0), t, font=f_); d.text(((W - (x1 - x0)) / 2 - x0, y - y0), t, font=f_, fill=col); y += (y1 - y0) + int(10 * k)
sh = card.split()[3].filter(ImageFilter.GaussianBlur(10 * k)).point(lambda v: v * 0.25)
for i in range(N):
    t = min(1.0, i / 9.0)                          # 0.3 s blur-in, card fades in over the same time
    fr = Image.blend(base, blurred, t)
    lift = Image.new('RGB', (W, H), (255, 255, 255)); fr = Image.blend(fr, lift, 0.12 * t)   # brighter, never dimmer
    sha = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sha.putalpha(sh.point(lambda v: v * t))
    c2 = card.copy(); c2.putalpha(card.split()[3].point(lambda v: v * t))
    out = fr.convert('RGBA'); out.alpha_composite(sha, (0, int(6 * k))); out.alpha_composite(c2)
    out.convert('RGB').save(os.path.join(OUT, f'f_{F0 + 2 * i:04d}.jpg'), quality=95)
print('END_CARD', N, 'frames from', F0)
