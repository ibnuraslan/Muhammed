"""CarWontStop v001: generic sign / road-paint / gauge textures (no brands). python3 00_textures.py <assets_dir>"""
import sys, math
from PIL import Image, ImageDraw, ImageFont
OUT = sys.argv[1]
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def font(sz): return ImageFont.truetype(BOLD, sz)

# 1. overhead freeway sign: green, white border, "FREEWAY ENDS / ½ MILE"
W, H = 1600, 800
im = Image.new("RGB", (W, H), (0, 104, 62)); d = ImageDraw.Draw(im)
d.rounded_rectangle((18, 18, W - 18, H - 18), radius=46, outline=(245, 245, 245), width=16)
for txt, y, sz in (("FREEWAY", 120, 210), ("ENDS", 330, 210), ("½ MILE", 560, 170)):
    f = font(sz); w = d.textlength(txt, font=f); d.text(((W - w) / 2, y), txt, font=f, fill=(250, 250, 250))
im.save(OUT + "/sign_freeway_ends.png")

# 2. road paint countdown: tall white letters on transparent (read from the driver's seat)
for v in ("0.5", "0.4", "0.3", "0.2", "0.1"):
    im = Image.new("RGBA", (600, 1500), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f = font(260)
    for txt, y in (("MI", 120), (v, 800)):   # far word on top, near word below (read from the driver seat)
        w = d.textlength(txt, font=f); d.text(((600 - w) / 2, y), txt, font=f, fill=(255, 255, 255, 255))
    im = im.resize((600, 1500))
    im.save(OUT + "/pave_%s.png" % v.replace(".", ""))

# 3. speedometer dial 0..160 mph, needle drawn separately in 3D
S = 1024; im = Image.new("RGB", (S, S), (8, 10, 16)); d = ImageDraw.Draw(im)
c = S / 2; R = 470
d.ellipse((c - R, c - R, c + R, c + R), outline=(90, 200, 255), width=10)
a0, a1, vmax = 225.0, -45.0, 160.0          # angle (deg, maths convention) of 0 and of vmax
def ang(v): return math.radians(a0 + (a1 - a0) * v / vmax)
for v in range(0, 161, 5):
    a = ang(v); major = v % 20 == 0
    r0 = R - (70 if major else 38); col = (255, 70, 50) if v >= 120 else (235, 240, 255)
    d.line((c + r0 * math.cos(a), c - r0 * math.sin(a), c + (R - 14) * math.cos(a), c - (R - 14) * math.sin(a)), fill=col, width=12 if major else 5)
    if major:
        f = font(64); t = str(v); w = d.textlength(t, font=f)
        rr = R - 135; d.text((c + rr * math.cos(a) - w / 2, c - rr * math.sin(a) - 38), t, font=f, fill=col)
f = font(54); t = "MPH"; w = d.textlength(t, font=f); d.text((c - w / 2, c + 170), t, font=f, fill=(160, 210, 255))
im.save(OUT + "/speedo_dial.png")
print("textures done")
