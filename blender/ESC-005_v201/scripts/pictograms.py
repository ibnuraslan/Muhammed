"""ESC-005: airport-signage pictogram panels for the six generations (white on teal, no words). python3 pictograms.py OUTDIR"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')
W, H = 900, 1200
BG = (14, 120, 140); FG = (255, 255, 255); ACC = (255, 210, 31)

def person(d, cx, base, h, belly=False, arm_to=None):
    """a clean signage figure: head, rounded torso, two legs, arms. base = feet y, h = height (px)"""
    hr = h * 0.085; head_c = (cx, base - h + hr)
    d.ellipse([head_c[0] - hr, head_c[1] - hr, head_c[0] + hr, head_c[1] + hr], fill=FG)
    sh_y = base - h + hr * 2.5; hip_y = base - h * 0.47; tw = h * 0.19
    d.rounded_rectangle([cx - tw / 2, sh_y, cx + tw / 2, hip_y], radius=tw * 0.35, fill=FG)
    if belly:
        br = h * 0.11; d.ellipse([cx - tw * 0.1, sh_y + h * 0.12, cx + tw * 0.5 + br, sh_y + h * 0.12 + br * 2.0], fill=FG)
    lw = tw * 0.42
    for sx in (-1, 1):
        x = cx + sx * tw * 0.26
        d.rounded_rectangle([x - lw / 2, hip_y - 4, x + lw / 2, base], radius=lw * 0.45, fill=FG)
    aw = tw * 0.3
    for sx in (-1, 1):
        x = cx + sx * (tw / 2 + aw * 0.7)
        if arm_to and sx == 1:
            continue
        d.rounded_rectangle([x - aw / 2, sh_y + 6, x + aw / 2, hip_y + h * 0.06], radius=aw * 0.45, fill=FG)
    if arm_to:   # right arm reaching down to the child's hand
        x0 = cx + tw / 2; y0 = sh_y + 14
        d.line([x0, y0, arm_to[0], arm_to[1]], fill=FG, width=int(aw)); d.ellipse([arm_to[0] - aw / 2, arm_to[1] - aw / 2, arm_to[0] + aw / 2, arm_to[1] + aw / 2], fill=FG)
        d.ellipse([x0 - aw / 2, y0 - aw / 2, x0 + aw / 2, y0 + aw / 2], fill=FG)
    return head_c

f_num = ImageFont.truetype(FONT, 230)
for g in range(1, 7):
    im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im)
    d.rounded_rectangle([24, 24, W - 24, H - 24], radius=48, outline=FG, width=14)
    # generation number badge
    d.ellipse([W / 2 - 150, 70, W / 2 + 150, 370], fill=ACC)
    tw = d.textlength(str(g), font=f_num); d.text((W / 2 - tw / 2, 75), str(g), font=f_num, fill=BG)
    base = H - 110
    if g == 1:
        person(d, W / 2, base, 640, belly=True)
    else:
        ch_h = 360; ch_x = W / 2 + 150
        person(d, ch_x, base, ch_h)
        sh = (ch_x - 0.19 * ch_h / 2 - 0.3 * 0.19 * ch_h * 0.7, base - ch_h * 0.6)
        person(d, W / 2 - 110, base, 640, arm_to=(ch_x - 40, base - ch_h * 0.58))
    im.save(os.path.join(OUT, f'gen{g}.png'))
print('PICTOGRAMS OK')
