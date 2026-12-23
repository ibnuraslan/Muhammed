"""WTF-007 textures (system python + PIL): python3 make_tex.py TEX_DIR BRAND_DIR -> logo_screen.png, ruler.png"""
import sys, os
from PIL import Image, ImageDraw
TEX, BRAND = sys.argv[1].rstrip('/') + '/', sys.argv[2].rstrip('/') + '/'
os.makedirs(TEX, exist_ok=True)
lg = Image.open(BRAND + 'DaKrasFilms_logo_dark.png').convert('RGBA'); W, H = 1600, 960
bg = Image.new('RGBA', (W, H), (250, 252, 252, 255)); lw = int(W * 0.62); lh = int(lg.height * lw / lg.width)
bg.alpha_composite(lg.resize((lw, lh)), ((W - lw) // 2, (H - lh) // 2)); bg.convert('RGB').save(TEX + 'logo_screen.png')
im = Image.new('RGB', (1200, 120), (255, 255, 255)); d = ImageDraw.Draw(im)
for i in range(0, 41):   # 40 ticks at 1 mm, longer every 5 and 10 (no numerals)
    x = 40 + i * 28; h = 70 if i % 10 == 0 else (48 if i % 5 == 0 else 30); d.line([(x, 0), (x, h)], fill=(30, 40, 50), width=4)
im.save(TEX + 'ruler.png'); print('TEX_DONE')
