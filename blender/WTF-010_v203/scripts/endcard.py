"""2 s end card (director rule): aqua radial backdrop (#B8D8E0 centre -> #2CD3D9 edges), DA KRAS FILMS logo, credit lines.
python3 endcard.py OUT_DIR  -> endcard_540x960.png, endcard_1080x1920.png, endcard_1440x2560.png"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, '..', '..', 'assets')
FP = os.path.join(A, 'fonts', 'Montserrat-ExtraBold.ttf'); LOGO = os.path.join(A, 'brand', 'DaKrasFilms_logo_dark.png')
LINES = ["3D models: Poly Haven (CC0)", "Sound effects: Freesound (CC0)", "Robot and lab props: Da Kras Films"]
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
for W, H in ((540, 960), (1080, 1920), (1440, 2560)):
    y, x = np.mgrid[0:H, 0:W]; d = np.sqrt(((x - W / 2) / (W * 0.75)) ** 2 + ((y - H * 0.42) / (H * 0.6)) ** 2).clip(0, 1)[..., None]
    c0 = np.array([0xB8, 0xD8, 0xE0]); c1 = np.array([0x2C, 0xD3, 0xD9])
    im = Image.fromarray((c0 * (1 - d) + c1 * d).astype(np.uint8), 'RGB').convert('RGBA')
    lg = Image.open(LOGO).convert('RGBA'); lw = int(W * 0.62); lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
    im.alpha_composite(lg, ((W - lw) // 2, int(H * 0.36)))
    dr = ImageDraw.Draw(im); f = ImageFont.truetype(FP, round(H * 0.022)); y0 = int(H * 0.36) + lg.height + int(H * 0.06)
    for i, t in enumerate(LINES):
        bx = dr.textbbox((0, 0), t, font=f); tw = bx[2] - bx[0]
        dr.text(((W - tw) / 2 - bx[0], y0 + i * H * 0.034), t, font=f, fill=(20, 60, 70, 255))
    im.convert('RGB').save(os.path.join(out, f'endcard_{W}x{H}.png'))
print('ENDCARD', out)
