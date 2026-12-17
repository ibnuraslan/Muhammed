import sys, os
from PIL import Image, ImageDraw, ImageFont
src, dst, title = sys.argv[1], sys.argv[2], sys.argv[3]
items = [l.split('|') for l in sys.argv[4:]]
cols = 4; W, H, LB = 540, 720, 44
rows = (len(items) + cols - 1) // cols
f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 24); ft = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 32)
sheet = Image.new('RGB', (cols * W, 60 + rows * (H + LB)), (20, 24, 30)); d = ImageDraw.Draw(sheet)
d.text((16, 12), title, fill='white', font=ft)
for i, (fn, lab) in enumerate(items):
    x, y = (i % cols) * W, 60 + (i // cols) * (H + LB)
    im = Image.open(os.path.join(src, fn)).convert('RGB'); im = im.resize((W, int(im.height * W / im.width)))
    if im.height > H: im = im.crop((0, (im.height - H) // 2, W, (im.height - H) // 2 + H))
    sheet.paste(im, (x, y + LB)); d.text((x + 10, y + 8), lab, fill='white', font=f)
sheet.save(dst, quality=87); print(sheet.size)
