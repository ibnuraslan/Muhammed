"""v202 end card (director: short end card after the final beat): 1.5 s, aqua gradient + the DA KRAS FILMS logo, no other text.
python3 end_card.py OUT.mkv  (540x960, 45 frames at 30 fps, ffv1: appended as the last segment)"""
import sys, os, subprocess, tempfile
from PIL import Image
W, H = 540, 960
top, bot = (15, 178, 200), (150, 236, 232)
bg = Image.new('RGB', (W, H))
for y in range(H):
    t = y / (H - 1); bg.paste(tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3)), (0, y, W, y + 1))
logo = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'brand', 'DaKrasFilms_logo_dark.png')).convert('RGBA')
d = tempfile.mkdtemp()
for i in range(45):
    s = 0.62 + 0.04 * (i / 44)                     # slow push on the logo (the card is never static)
    lw = int(W * s); lh = int(logo.height * lw / logo.width); lg = logo.resize((lw, lh), Image.LANCZOS)
    a = min(1.0, i / 8)                            # 8-frame fade-in of the logo
    if a < 1: lg.putalpha(lg.getchannel('A').point(lambda v: int(v * a)))
    im = bg.copy(); im.paste(lg, ((W - lw) // 2, (H - lh) // 2), lg); im.save(f'{d}/c_{i:03d}.png')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', f'{d}/c_%03d.png', '-c:v', 'ffv1', '-level', '3', '-pix_fmt', 'yuv444p', sys.argv[1]], check=True)
print('END_CARD', sys.argv[1])
