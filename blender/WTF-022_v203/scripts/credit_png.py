"""credit_png.py OUT.png: the one-line credit (client rule Dec 28): fontsize ~0.008*H (15 px at 1080x1920),
white @ 55 % opacity, soft shadow, baseline ~60 px above the bottom edge, centred. Transparent 1080x1920 PNG,
laid over the last 2 s of the final shot by the compositor in the .blend."""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H = 1080, 1920
TXT = "3D models: Poly Haven (CC0)"
FP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "fonts", "Montserrat-ExtraBold.ttf")
fnt = ImageFont.truetype(FP, 15)
x0, y0, x1, y1 = fnt.getbbox(TXT); tw = x1 - x0
x = (W - tw) // 2 - x0; base = H - 60
y = base - y1
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((x + 1, y + 1), TXT, font=fnt, fill=(0, 0, 0, 150))
sh = sh.filter(ImageFilter.GaussianBlur(1.6))
fg = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(fg).text((x, y), TXT, font=fnt, fill=(255, 255, 255, 140))  # 55 %
Image.alpha_composite(sh, fg).save(sys.argv[1])
print("CREDIT", TXT, "width", tw, "px")
