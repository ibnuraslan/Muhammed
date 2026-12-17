import sys, os
from PIL import Image, ImageDraw, ImageFont
src, dst = sys.argv[1], sys.argv[2]
labels = {'A': 'A  T-pose', 'B': 'B  Arms overhead', 'C': 'C  Deep squat', 'D': 'D  60° torso+head turn',
          'E': 'E  Elbows 120° + fists', 'F': 'F  Walk stride'}
W, H, LB = 540, 960, 54
cols, rows = 6, 2
sheet = Image.new('RGB', (cols * W, rows * (H + LB) + 70), (20, 24, 30))
d = ImageDraw.Draw(sheet)
try:
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
    ft = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 40)
except OSError:
    f = ft = ImageFont.load_default()
d.text((20, 14), 'Leo Hartley v2 rig check (leo_rigged_v2.blend, pure FK test poses, no mocap). Row 1: front · Row 2: 3/4', fill='white', font=ft)
for ci, k in enumerate('ABCDEF'):
    for ri, v in enumerate(('front', 'q34')):
        x, y = ci * W, 70 + ri * (H + LB)
        im = Image.open(os.path.join(src, f'pose_{k}_{v}.png')).convert('RGB')
        sheet.paste(im, (x, y + LB))
        d.text((x + 14, y + 10), f"{labels[k]}  ({'front' if v == 'front' else '3/4'})", fill='white', font=f)
sheet.save(dst, quality=88)
print(sheet.size)
