import sys, glob, os
from PIL import Image, ImageDraw
d, cols = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 10
fs = sorted(glob.glob(d + '/f_*.jpg')); im0 = Image.open(fs[0]); w, h = im0.size
S = Image.new('RGB', (cols * w, ((len(fs) + cols - 1) // cols) * (h + 14)), 'white'); D = ImageDraw.Draw(S)
for i, f in enumerate(fs):
    x, y = (i % cols) * w, (i // cols) * (h + 14); S.paste(Image.open(f), (x, y + 14)); D.text((x + 3, y + 1), os.path.basename(f)[2:6], fill='black')
S.save(d + '/sheet.jpg', quality=88); print(d + '/sheet.jpg')
