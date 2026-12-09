"""C22 notice texture (system python3 with PIL): python3 00_notice.py"""
import os
HERE = os.path.dirname(os.path.abspath(__file__)); PKG = os.path.dirname(HERE)
LOGO_D = "/home/user/Muhammed/blender/assets/brand/DaKrasFilms_logo_dark.png"
from PIL import Image, ImageDraw, ImageFont
W_, H_ = 1000, 1400
img = Image.new("RGB", (W_, H_), (250, 248, 240)); dr = ImageDraw.Draw(img)
lg = Image.open(LOGO_D).convert("RGBA"); s_ = 640 / lg.width; lg = lg.resize((640, int(lg.height * s_)))
img.paste(lg, ((W_ - 640) // 2, 50), lg)
def font(sz):
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"):
        if os.path.exists(f): return ImageFont.truetype(f, sz)
    return ImageFont.load_default()
y0 = 60 + lg.height + 30
dr.rectangle((60, y0, W_ - 60, y0 + 8), fill=(200, 30, 30))
dr.text((W_ // 2, y0 + 70), "ORDER TO REOPEN", font=font(70), fill=(25, 25, 30), anchor="mm")
dr.text((W_ // 2, y0 + 150), "STORM DRAIN", font=font(70), fill=(25, 25, 30), anchor="mm")
for k in range(6):
    yy = y0 + 240 + k * 46; dr.rectangle((110, yy, W_ - 110 - (k % 3) * 90, yy + 16), fill=(150, 150, 160))
dr.text((W_ // 2, H_ - 260), "$300/DAY", font=font(150), fill=(205, 20, 25), anchor="mm")
dr.rectangle((60, H_ - 120, W_ - 60, H_ - 112), fill=(200, 30, 30))
NOTICE_PNG = os.path.join(PKG, "assets", "notice.png"); os.makedirs(os.path.dirname(NOTICE_PNG), exist_ok=True); img.save(NOTICE_PNG); print("saved", NOTICE_PNG)
