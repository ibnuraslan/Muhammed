"""Stylised CT screen graphics (no text): axial + lateral slice of the head with the blade (bright white) and the artery
(red ring). python3 make_ct.py OUT_DIR -> ct_full.png (blade + artery), ct_empty.png (after: no blade)."""
import sys, os, math
from PIL import Image, ImageDraw, ImageFilter
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
W, H = 1600, 1000
def panel(d, cx, cy, s, lateral, blade=True, artery=True):
    # skull + brain
    if not lateral:
        d.ellipse([cx - 300*s, cy - 360*s, cx + 300*s, cy + 360*s], fill=(235, 235, 230))
        d.ellipse([cx - 272*s, cy - 330*s, cx + 272*s, cy + 330*s], fill=(120, 124, 128))
        for k in range(14):   # gyri texture
            a = k / 14 * 2 * math.pi; r = 200*s
            d.arc([cx + math.cos(a)*r - 60*s, cy + math.sin(a)*r*1.15 - 60*s, cx + math.cos(a)*r + 60*s, cy + math.sin(a)*r*1.15 + 60*s], 0, 300, fill=(150, 154, 158), width=int(6*s))
        d.ellipse([cx - 40*s, cy - 20*s, cx + 40*s, cy + 60*s], fill=(60, 64, 70))        # ventricle
        # eyes (top = front)
        for sx in (-1, 1):
            d.ellipse([cx + sx*140*s - 60*s, cy - 420*s, cx + sx*140*s + 60*s, cy - 300*s], fill=(90, 96, 104), outline=(235, 235, 230), width=int(8*s))
        if blade:  # from the patient's right eye (image left) back into the brain
            p0 = (cx - 140*s, cy - 400*s); p1 = (cx - 40*s, cy + 40*s)
            d.polygon([(p0[0] - 18*s, p0[1]), (p0[0] + 18*s, p0[1]), (p1[0] + 4*s, p1[1]), (p1[0] - 6*s, p1[1] - 6*s)], fill=(255, 255, 255))
            d.rectangle([p0[0] - 26*s, p0[1] - 120*s, p0[0] + 26*s, p0[1]], fill=(255, 255, 255))
        if artery:
            d.ellipse([cx - 10*s, cy + 30*s, cx + 50*s, cy + 90*s], outline=(255, 40, 40), width=int(10*s))
            d.ellipse([cx + 4*s, cy + 44*s, cx + 36*s, cy + 76*s], fill=(230, 60, 60))
    else:
        d.ellipse([cx - 380*s, cy - 300*s, cx + 380*s, cy + 320*s], fill=(235, 235, 230))
        d.ellipse([cx - 350*s, cy - 272*s, cx + 350*s, cy + 290*s], fill=(120, 124, 128))
        d.polygon([(cx + 300*s, cy + 180*s), (cx + 420*s, cy + 120*s), (cx + 430*s, cy + 330*s), (cx + 260*s, cy + 420*s)], fill=(235, 235, 230))
        d.ellipse([cx + 300*s, cy + 40*s, cx + 400*s, cy + 140*s], fill=(90, 96, 104), outline=(235, 235, 230), width=int(8*s))  # orbit
        for k in range(10):
            a = math.pi + k / 10 * math.pi; r = 230*s
            d.arc([cx + math.cos(a)*r*1.2 - 60*s, cy + math.sin(a)*r - 60*s, cx + math.cos(a)*r*1.2 + 60*s, cy + math.sin(a)*r + 60*s], 0, 300, fill=(150, 154, 158), width=int(6*s))
        if blade:
            p0 = (cx + 380*s, cy + 90*s); p1 = (cx + 20*s, cy + 60*s)
            d.polygon([(p0[0], p0[1] - 20*s), (p0[0], p0[1] + 16*s), (p1[0], p1[1] + 2*s), (p1[0] + 10*s, p1[1] - 8*s)], fill=(255, 255, 255))
            d.rectangle([p0[0], p0[1] - 26*s, p0[0] + 130*s, p0[1] + 22*s], fill=(255, 255, 255))
        if artery:
            d.line([(cx - 60*s, cy + 260*s), (cx - 20*s, cy + 120*s), (cx + 10*s, cy + 75*s), (cx + 120*s, cy + 30*s)], fill=(255, 50, 50), width=int(16*s), joint='curve')
            d.ellipse([cx - 30*s, cy + 40*s, cx + 50*s, cy + 120*s], outline=(255, 210, 60), width=int(8*s))
for name, blade in (('ct_full', True), ('ct_empty', False)):
    im = Image.new('RGB', (W, H), (14, 26, 40)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 70], fill=(24, 60, 92)); d.rectangle([0, H - 60, W, H], fill=(24, 60, 92))
    for i in range(6): d.rounded_rectangle([40 + i*120, 18, 130 + i*120, 52], 8, fill=(60, 140, 200))
    d.line([(W//2, 90), (W//2, H - 80)], fill=(40, 90, 130), width=4)
    panel(d, W*0.26, H*0.53, 0.95, False, blade)
    panel(d, W*0.73, H*0.53, 0.85, True, blade)
    im = im.filter(ImageFilter.GaussianBlur(1.2))
    im.save(os.path.join(out, name + '.png'))
# heart-monitor screen (ECG trace, no digits): 4 frames of a scrolling trace are made by UV offset in Blender
im = Image.new('RGB', (1200, 700), (10, 22, 30)); d = ImageDraw.Draw(im)
for row, col in ((150, (80, 255, 120)), (360, (255, 220, 80)), (560, (90, 200, 255))):
    pts = []
    for x in range(0, 1200, 4):
        ph = (x % 300) / 300.0
        if row == 150: y = -150*math.exp(-((ph - 0.5)*40)**2) + 40*math.exp(-((ph - 0.62)*18)**2) - 20*math.exp(-((ph - 0.3)*20)**2)
        elif row == 360: y = -60*math.sin(ph*2*math.pi)*math.exp(-((ph-0.4)*3)**2)
        else: y = -40*math.sin(ph*2*math.pi*1.0) - 15*math.sin(ph*4*math.pi)
        pts.append((x, row + y))
    d.line(pts, fill=col, width=7)
for i, col in enumerate(((80, 255, 120), (255, 220, 80), (90, 200, 255))):
    d.rounded_rectangle([1020, 90 + i*210, 1170, 200 + i*210], 12, outline=col, width=6)
im.filter(ImageFilter.GaussianBlur(1.0)).save(os.path.join(out, 'ecg.png'))
# portrait version for the portrait boom/ward monitors (900x1600): axial on top, lateral below
for name, blade in (('ct_portrait', True), ('ct_portrait_empty', False)):
    im = Image.new('RGB', (900, 1600), (14, 26, 40)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 900, 80], fill=(24, 60, 92)); d.rectangle([0, 1530, 900, 1600], fill=(24, 60, 92))
    for i in range(4): d.rounded_rectangle([40 + i * 150, 22, 160 + i * 150, 58], 8, fill=(60, 140, 200))
    d.line([(60, 800), (840, 800)], fill=(40, 90, 130), width=4)
    panel(d, 450, 470, 0.74, False, blade)
    panel(d, 430, 1170, 0.78, True, blade)
    im.filter(ImageFilter.GaussianBlur(1.2)).save(os.path.join(out, name + '.png'))
