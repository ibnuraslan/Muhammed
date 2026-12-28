"""CC-BY on-screen credit (client rule, Dec 28): ONE small line, fontsize ~0.008 x H (set so the line fits 92% of the
width), white at 55% opacity, soft shadow, ~60 px above the bottom at 1080x1920; shown over the last 2 s of the final
shot only. No logo card, no end card, no title.   python3 credit_line.py OUT_DIR -> credit_540.png, credit_1440.png"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
FP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "fonts", "Montserrat-ExtraBold.ttf")
LINE = "Models CC BY 4.0: Content House Studios, novusod, Kishikov, mbuannoart, Blender3D, Libau Media, Barbo, rhcreations \u00b7 Earth: NASA"
for W, H in ((540, 960), (1440, 2560)):
    size = H * 0.008
    while ImageFont.truetype(FP, size).getlength(LINE) > 0.92 * W: size *= 0.98
    font = ImageFont.truetype(FP, size); k = H / 1920.0
    w = font.getlength(LINE); x = (W - w) / 2
    asc, desc = font.getmetrics(); y = H - 60 * k - (asc + desc)         # bottom of the text ~60 px (at 1920) above the edge
    sh = Image.new("L", (W, H), 0); ImageDraw.Draw(sh).text((x + 1.5 * k, y + 2 * k), LINE, font=font, fill=150)
    sh = sh.filter(ImageFilter.GaussianBlur(2.5 * k))
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); im.putalpha(sh)
    txt = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(txt).text((x, y), LINE, font=font, fill=(255, 255, 255, 140))  # 55 %
    im = Image.alpha_composite(im, txt); im.save(os.path.join(OUT, f"credit_{W}.png"))
    print("CREDIT", W, "font %.1f px = %.4f x H" % (size, size / H), "width %.0f / %d" % (w, W))
