"""v206 credit line (client rule, Dec 28): NO end card or logo card. The CC-BY credit is ONE small line laid over the
last 2 s of the final action shot: fontsize 0.008*H, white at 55% opacity, soft shadow, ~60 px (at 1920) above the bottom.
python3 credit.py OUT.png W H   -> full-frame RGBA overlay (transparent except the line)"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT, OW, OH = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
W, H = 1080, 1920      # drawn at the delivery size, then resampled to OW x OH (keeps the same proportions at 540 and 1440)
FONT = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'   # Inter (OFL); narrow enough for one line
TEXT = ('Models (CC BY 4.0): tediuminteractive, FDU_oficial, IvanPetrov, Danil Mishatkin, ElectroNick'
        ' \u00b7 Earth: Solar System Scope (CC BY 4.0)')
k = H / 1920.0
font = ImageFont.truetype(FONT, max(1, round(0.008 * H)))
x0, y0, x1, y1 = font.getbbox(TEXT)
tw = x1 - x0
assert tw <= W * 0.94, ('credit wider than the frame', tw, W)
x = (W - tw) / 2 - x0
y = H - round(60 * k) - (y1 - y0) - y0          # text bottom ~60 px (1920 scale) above the bottom edge
sh = Image.new('L', (W, H), 0)
ImageDraw.Draw(sh).text((x + 1.0 * k, y + 1.5 * k), TEXT, font=font, fill=round(255 * 0.45))
sh = sh.filter(ImageFilter.GaussianBlur(max(0.8, 2.0 * k)))
im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
im.putalpha(sh)
txt = Image.new('L', (W, H), 0)
ImageDraw.Draw(txt).text((x, y), TEXT, font=font, fill=round(255 * 0.55))
white = Image.new('RGBA', (W, H), (255, 255, 255, 0)); white.putalpha(txt)
im = Image.alpha_composite(im, white)
if (OW, OH) != (W, H): im = im.resize((OW, OH), Image.LANCZOS)
im.save(OUT); print('CREDIT', OUT, OW, OH, 'font', font.size, 'px, width', tw)
