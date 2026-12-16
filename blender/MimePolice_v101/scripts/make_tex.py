"""Generate the flat graphics used in C31: thumbs-down card, DA KRAS FILMS banner, city-hall plate, chart labels."""
from PIL import Image, ImageDraw, ImageFont
import sys, os
D = sys.argv[1]; os.makedirs(D, exist_ok=True)
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def font(s): return ImageFont.truetype(F, s)
# thumbs-down card (white card, red rounded border, red thumbs-down glyph)
W, H = 600, 440
im = Image.new("RGB", (W, H), (250, 248, 242)); d = ImageDraw.Draw(im)
d.rounded_rectangle((14, 14, W - 14, H - 14), 36, outline=(226, 40, 46), width=22)
R = (226, 40, 46)
# fist (four stacked fingers) on top, thumb pointing down on the left
cx, cy = 330, 150
for i in range(4):
    d.rounded_rectangle((cx - 40 + i * 0, cy - 90 + i * 48, cx + 130, cy - 48 + i * 48), 22, fill=R)
d.rounded_rectangle((cx - 110, cy - 100, cx + 10, cy + 110), 40, fill=R)   # palm / back of hand
d.rounded_rectangle((cx - 105, cy + 60, cx - 45, cy + 250), 30, fill=R)    # thumb down
d.rounded_rectangle((cx - 230, cy - 95, cx - 120, cy + 105), 18, fill=R)   # cuff
im.save(D + "/card_thumbsdown.png")
# banner: red/white awning stripes with the logo
W, H = 2400, 520
im = Image.new("RGB", (W, H), (255, 255, 255)); d = ImageDraw.Draw(im)
for i in range(0, W, 120):
    d.rectangle((i, 0, i + 60, 70), fill=(20, 20, 20)); d.rectangle((i, H - 70, i + 60, H), fill=(20, 20, 20))
d.rectangle((0, 70, W, H - 70), fill=(255, 196, 30))
t = "DA KRAS FILMS"; f = font(250); bb = d.textbbox((0, 0), t, font=f)
d.text(((W - bb[2]) / 2 + 6, (H - bb[3]) / 2 - 10 + 6), t, font=f, fill=(150, 80, 0))
d.text(((W - bb[2]) / 2, (H - bb[3]) / 2 - 10), t, font=f, fill=(20, 20, 20))
im.save(D + "/banner_dakras.png")
# city hall plate
W, H = 1200, 160
im = Image.new("RGB", (W, H), (34, 70, 140)); d = ImageDraw.Draw(im)
t = "CITY HALL"; f = font(110); bb = d.textbbox((0, 0), t, font=f)
d.text(((W - bb[2]) / 2, (H - bb[3]) / 2 - 12), t, font=f, fill=(255, 214, 90)); im.save(D + "/cityhall_plate.png")
print("ok")
