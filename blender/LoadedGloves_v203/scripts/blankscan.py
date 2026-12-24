"""flag near-black / flat / near-white frames: python3 blankscan.py DIR"""
import sys, os
from PIL import Image, ImageStat
d = sys.argv[1]; bad = []
for f in sorted(os.listdir(d)):
    if not f.endswith('.jpg'): continue
    im = Image.open(os.path.join(d, f)).convert('L').resize((54, 96)); st = ImageStat.Stat(im)
    m, sd = st.mean[0], st.stddev[0]
    if m < 25 or sd < 10 or m > 235: bad.append((f, round(m), round(sd)))
print('BLANK', len(bad), bad[:40])
