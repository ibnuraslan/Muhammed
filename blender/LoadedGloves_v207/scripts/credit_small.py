"""v205 (client rule Dec 28): the CC-BY credit is ONE small line over the last 2 s of the film's final shot. No end card.
fontsize ~0.008 x H, white at 55 % opacity, soft shadow, ~60 px above the bottom edge at 1920 high (0.03125 x H).
python3 credit_small.py CAPS_DIR END_SECONDS -> CAPS_DIR/{540,1440}/z_credit.png + appends the overlay to filter_{W}.txt"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
CAP, END = sys.argv[1], float(sys.argv[2])
FP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "fonts", "Carlito-Bold.ttf")
T = "Models CC BY, Sketchfab: dilan, Gohar.Munir, iyaroslavm, Arcaino1013, AK STUDIO, KaramellGlass, Ted Mebratu, Rivaldragon, Kuutti Siitonen, quedlin, Jan Koorteman"
a, b = END - 2.0, END
for W, H in ((540, 960), (1440, 2560)):
    fs = 0.0078 * H; font = ImageFont.truetype(FP, fs)          # ~0.008 x H (15 px at 1920), fractional so the one line fits
    tmp = ImageDraw.Draw(Image.new("L", (8, 8))); x0, y0, x1, y1 = tmp.textbbox((0, 0), T, font=font)
    assert x1 - x0 < 0.97 * W, (W, x1 - x0)
    x = (W - (x1 - x0)) / 2 - x0; y = H - round(0.03125 * H) - (y1 - y0) - y0
    sh = Image.new("L", (W, H), 0); ImageDraw.Draw(sh).text((x + max(1, fs / 12), y + max(1, fs / 12)), T, font=font, fill=150)
    sh = sh.filter(ImageFilter.GaussianBlur(max(1.0, fs / 8)))
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); im.putalpha(sh)
    tx = Image.new("RGBA", (W, H), (255, 255, 255, 0)); ImageDraw.Draw(tx).text((x, y), T, font=font, fill=(255, 255, 255, 140))   # 55 %
    im = Image.alpha_composite(im, tx)
    d_ = os.path.join(CAP, str(W)); im.save(os.path.join(d_, "z_credit.png"))
    f = os.path.join(CAP, f"filter_{W}.txt"); g = open(f).read().rstrip()
    n = len([p for p in os.listdir(d_) if p.startswith("c_")])
    g += f";\n[v{n}][{n + 1}:v]overlay=0:0:enable='between(t,{a:.3f},{b:.3f})'[v{n + 1}]"
    open(f, "w").write(g)
    print("CREDIT", W, "font", round(fs, 2), "px, width", x1 - x0, "of", W)
print("CREDIT", a, b)
