"""neon outline glow images for the print (the figure's own silhouette edge), from the photo-mode masks.
python3 make_glow.py PHOTO_DIR"""
import sys, os
from PIL import Image, ImageFilter, ImageChops
D = sys.argv[1]
for name in ('man', 'brother', 'girls'):
    m = Image.open(os.path.join(D, f'mask_{name}.png')).convert('L')
    big = m.filter(ImageFilter.MaxFilter(7)); ring = ImageChops.subtract(big, m).filter(ImageFilter.GaussianBlur(2.2))
    ring = ring.point(lambda v: min(255, int(v * 2.2))); ring.save(os.path.join(D, f'glow_{name}.png'))
print('GLOW DONE')
