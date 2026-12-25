"""CC-BY on-screen credit line (client rule: small, centred under the captions, shown only from end-10 s to end-5 s).
python3 credit_line.py OUT_DIR  -> OUT_DIR/credit_540.png, OUT_DIR/credit_1440.png"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
FP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "fonts", "Montserrat-ExtraBold.ttf")
LINES = ["3D models (Sketchfab, CC BY 4.0): 1catalogue, Al, Daniel Brück, Jasmin Daniel,", "Libau Media, Matthew Collings, Simon T Griffiths, allenbranch, assg709,", "ayumi ikeda, mornaista, swingonaset"]
for W, H in ((540, 960), (1440, 2560)):
    k = H / 960.0; font = ImageFont.truetype(FP, round(H * 0.0135))
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im); ds = ImageDraw.Draw(sh)
    for i, t in enumerate(LINES):
        w = d.textlength(t, font=font); x = (W - w) / 2; y = H * 0.905 + i * H * 0.018
        ds.text((x + k, y + 2 * k), t, font=font, fill=200)
    sh = sh.filter(ImageFilter.GaussianBlur(2 * k)); im.putalpha(sh)
    for i, t in enumerate(LINES):
        w = d.textlength(t, font=font); x = (W - w) / 2; y = H * 0.905 + i * H * 0.018
        d.text((x, y), t, font=font, fill=(255, 255, 255, 235))
    im.save(os.path.join(OUT, f"credit_{W}.png"))
print("CREDIT_LINE", OUT)
