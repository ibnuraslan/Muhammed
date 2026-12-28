"""CC-BY credit line (client rule: 5 s only, from end-10 s to end-5 s, small, centred near the bottom under the captions).
python3 credit_line.py CAPS_DIR END_SECONDS  -> CAPS_DIR/{540,1440}/z_credit.png and appends the overlay to filter_{W}.txt"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
CAP, END = sys.argv[1], float(sys.argv[2])
FP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "fonts", "Montserrat-ExtraBold.ttf")
L1 = "3D models (CC BY, Sketchfab): dilan, Gohar.Munir, iyaroslavm, Arcaino1013, AK STUDIO,"
L2 = "KaramellGlass, Ted Mebratu, Rivaldragon, Kuutti Siitonen, quedlin, Jan Koorteman"
a, b = END - 10.0, END - 5.0
for W, H in ((540, 960), (1440, 2560)):
    k = H / 960.0; font = ImageFont.truetype(FP, round(10 * k))
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, t in enumerate((L1, L2)):
        x0, y0, x1, y1 = d.textbbox((0, 0), t, font=font)
        x = (W - (x1 - x0)) / 2 - x0; y = H * 0.905 + i * 13 * k - y0
        d.text((x, y), t, font=font, fill=(255, 255, 255, 235), stroke_width=max(1, round(0.8 * k)), stroke_fill=(20, 20, 20, 200))
        assert x1 - x0 < 0.96 * W, (W, x1 - x0)
    d_ = os.path.join(CAP, str(W)); im.save(os.path.join(d_, "z_credit.png"))
    f = os.path.join(CAP, f"filter_{W}.txt"); g = open(f).read().rstrip()
    n = len([p for p in os.listdir(d_) if p.startswith("c_")])
    g += f";\n[v{n}][{n + 1}:v]overlay=0:0:enable='between(t,{a:.3f},{b:.3f})'[v{n + 1}]"
    open(f, "w").write(g)
print("CREDIT", a, b)
