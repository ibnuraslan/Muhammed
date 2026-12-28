"""CC-BY credit line (client rule, Dec 28; blender/briefs/MASTER_CHECKLIST.md "Credits"): NO end card / logo card / title.
ONE small line, font px = 0.008*H, white at 55% opacity, soft shadow, ~60 px (at 1920) above the bottom edge,
laid over the LAST 2 s of the final action shot by assemble_final.sh.
python3 credit_line.py OUT_DIR -> OUT_DIR/credit_{540,1440}.png (transparent, full frame)"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
FP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "fonts", "Montserrat-ExtraBold.ttf")
TXT = "Golf cart: maxdragonn (Sketchfab), CC BY 4.0  \u00b7  Earth textures: Solar System Scope, CC BY 4.0"
for W, H in ((540, 960), (1440, 2560)):
    font = ImageFont.truetype(FP, max(1, round(H * 0.008)))
    x0, y0, x1, y1 = ImageDraw.Draw(Image.new("L", (1, 1))).textbbox((0, 0), TXT, font=font)
    assert x1 - x0 < 0.9 * W, (W, x1 - x0)
    x = (W - (x1 - x0)) / 2 - x0; y = H - round(H * 60 / 1920) - (y1 - y0) - y0
    sh = Image.new("L", (W, H), 0); ImageDraw.Draw(sh).text((x + 0.0, y + H / 1920), TXT, font=font, fill=255)
    sh = sh.filter(ImageFilter.GaussianBlur(max(1.0, H / 960)))
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); im.putalpha(sh.point(lambda v: int(v * 0.45)))
    tx = Image.new("L", (W, H), 0); ImageDraw.Draw(tx).text((x, y), TXT, font=font, fill=255)
    im = Image.alpha_composite(im, Image.merge("RGBA", (*[Image.new("L", (W, H), 255)] * 3, tx.point(lambda v: int(v * 0.55)))))
    im.save(os.path.join(OUT, f"credit_{W}.png")); print("CREDIT", W, "font px", round(H * 0.008), "width px", x1 - x0)
