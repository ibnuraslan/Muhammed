"""WTF-012 textures: game atlas (from game.py frames), neuron-culture screen, chip cell film, labels.
python3 make_tex.py GAME_FRAMES_DIR OUT_DIR"""
import sys, os, glob, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
G, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')
fs = sorted(glob.glob(os.path.join(G, 'g_*.png')))
COLS = 32; ROWS = math.ceil(len(fs) / COLS); TW, TH = 256, 144
A = Image.new('RGB', (COLS * TW, ROWS * TH))
for i, f in enumerate(fs): A.paste(Image.open(f), ((i % COLS) * TW, (i // COLS) * TH))
A.save(os.path.join(OUT, 'game_atlas.png'), optimize=True)
print('ATLAS', COLS, ROWS, len(fs))
random.seed(7)
def neurons(W, H, bg, n, soma, dend, grid=True, zones=False):
    im = Image.new('RGB', (W, H), bg); d = ImageDraw.Draw(im)
    if grid:
        for gx in range(8):
            for gy in range(8):
                x = W * (0.1 + 0.8 * gx / 7); y = H * (0.1 + 0.8 * gy / 7); r = W * 0.012
                d.ellipse([x - r, y - r, x + r, y + r], fill=(214, 172, 60), outline=(150, 110, 30))
    pts = [(random.uniform(0.04, 0.96) * W, random.uniform(0.04, 0.96) * H) for _ in range(n)]
    for (x, y) in pts:
        for _ in range(4):
            a = random.uniform(0, 6.28); L = random.uniform(0.04, 0.14) * W; px, py = x, y
            for s in range(6):
                a += random.uniform(-0.5, 0.5); nx, ny = px + math.cos(a) * L / 6, py + math.sin(a) * L / 6
                d.line([px, py, nx, ny], fill=dend, width=max(1, int(W * 0.003 * (1 - s / 7)))); px, py = nx, ny
    for (x, y) in pts:
        r = random.uniform(0.010, 0.020) * W
        d.ellipse([x - r, y - r, x + r, y + r], fill=soma); d.ellipse([x - r * 0.4, y - r * 0.5, x + r * 0.2, y], fill=(255, 210, 235))
    return im
# microscope-feed screen (landscape monitor 16:9), bright field, never black
scr = neurons(1280, 720, (196, 236, 246), 110, (236, 72, 150), (150, 70, 190))
d = ImageDraw.Draw(scr)
f = ImageFont.truetype(FONT, 34); f2 = ImageFont.truetype(FONT, 24)
d.rectangle([0, 0, 1280, 56], fill=(20, 120, 150)); d.text((24, 10), "LIVE CULTURE  -  MEA 8x8", font=f, fill=(255, 255, 255))
d.rectangle([0, 640, 1280, 720], fill=(240, 250, 252))
# spike trace strip
pts = []; x = 0
while x < 1280:
    y = 680 + random.uniform(-4, 4)
    if random.random() < 0.06: pts += [(x, 680), (x + 3, 648), (x + 6, 700), (x + 9, 680)]; x += 12
    else: pts.append((x, y)); x += 6
d.line(pts, fill=(230, 40, 120), width=3)
scr.save(os.path.join(OUT, 'neuron_screen.png'))
# cell film on the chip (square, soft pink medium with neurons)
cf = neurons(1024, 1024, (250, 170, 196), 140, (225, 20, 110), (150, 40, 170), grid=False).filter(ImageFilter.GaussianBlur(0.8))
cf.save(os.path.join(OUT, 'cell_film.png'))
def label(text, sub, name, W=512, H=256, bg=(255, 255, 255), fg=(30, 30, 30), acc=(220, 30, 50)):
    im = Image.new('RGB', (W, H), bg); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, int(H * 0.22)], fill=acc)
    d.text((int(W * 0.05), int(H * 0.28)), text, font=ImageFont.truetype(FONT, int(H * 0.30)), fill=fg)
    d.text((int(W * 0.05), int(H * 0.68)), sub, font=ImageFont.truetype(FONT, int(H * 0.15)), fill=(90, 90, 90))
    im.save(os.path.join(OUT, name))
label('DONOR 001', 'CEO  -  WHOLE BLOOD', 'label_donor.png')
label('CEO', 'ID 001', 'badge_ceo.png', 256, 160, acc=(20, 120, 150))
label('CL-CHIP', '200,000 NEURONS', 'label_chip.png', 512, 160, acc=(20, 120, 150))
