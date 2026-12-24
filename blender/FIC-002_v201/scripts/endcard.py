"""2 s end card (director rule: the credit line only on an end card, never mid-film).
python3 endcard.py LAST_FRAME.jpg OUT_DIR -> OUT_DIR/endcard_540.png, endcard_1440.png (blurred last frame + centred credits)"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
src, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
FP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "fonts", "Montserrat-ExtraBold.ttf")
L = ["3D models (Sketchfab, CC BY 4.0):", "1catalogue, Al, Daniel Brück,", "Jasmin Daniel, Libau Media,", "Matthew Collings, Simon T Griffiths,",
     "allenbranch, assg709, ayumi ikeda,", "mornaista, swingonaset", "", "Poly Haven (CC0) · SFX CC0"]
for W, H in ((540, 960), (1440, 2560)):
    bg = Image.open(src).convert('RGB').resize((W, H)).filter(ImageFilter.GaussianBlur(W / 40))
    bg = ImageEnhance.Brightness(bg).enhance(0.55)
    d = ImageDraw.Draw(bg); f = ImageFont.truetype(FP, round(H * 0.022)); lh = H * 0.034
    y0 = H * 0.42 - len(L) * lh / 2
    for i, t in enumerate(L):
        w = d.textlength(t, font=f); d.text(((W - w) / 2, y0 + i * lh), t, font=f, fill=(255, 255, 255))
    bg.save(os.path.join(OUT, f"endcard_{W}.png"))
print("ENDCARD", OUT)
