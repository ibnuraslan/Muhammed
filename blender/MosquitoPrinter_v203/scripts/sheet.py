import sys, glob
from PIL import Image, ImageDraw
d = sys.argv[1]; fs = sorted(glob.glob(d + '/*.png')) + sorted(glob.glob(d + '/*.jpg')); n = int(sys.argv[2]) if len(sys.argv) > 2 else 6
w, h = Image.open(fs[0]).size; S = Image.new('RGB', (w * n, h * ((len(fs) + n - 1) // n)), 'white'); D = ImageDraw.Draw(S)
for i, f in enumerate(fs):
    S.paste(Image.open(f).convert('RGB'), (w * (i % n), h * (i // n))); D.text((w * (i % n) + 3, h * (i // n) + 3), f.split('/')[-1][:18], fill=(255, 0, 0))
S.save(sys.argv[3] if len(sys.argv) > 3 else d + '/sheet.jpg'); print(len(fs))
