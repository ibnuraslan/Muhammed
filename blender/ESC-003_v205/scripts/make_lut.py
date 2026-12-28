"""Finishing grade as a 33^3 .cube LUT (display-referred sRGB in/out): sigmoidal contrast + vibrance (saturation lift weighted
toward low-saturation pixels). python3 make_lut.py OUT.cube [contrast] [vibrance]"""
import sys, numpy as np
out = sys.argv[1]; K = float(sys.argv[2]) if len(sys.argv) > 2 else 5.5; VB = float(sys.argv[3]) if len(sys.argv) > 3 else 0.12
PV = float(sys.argv[4]) if len(sys.argv) > 4 else 0.42      # pivot below mid-grey: keeps shadows open
N = 33; g = np.linspace(0, 1, N)
b, gg, r = np.meshgrid(g, g, g, indexing='ij')          # .cube order: R fastest
rgb = np.stack([r, gg, b], -1).reshape(-1, 3)
def sig(x):
    s = lambda v: 1 / (1 + np.exp(-K * (v - PV)))
    return (s(x) - s(0)) / (s(1) - s(0))
y = sig(rgb)
mx = y.max(1, keepdims=True); mn = y.min(1, keepdims=True); sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
lum = (y * np.array([0.2126, 0.7152, 0.0722])).sum(1, keepdims=True)
amt = 1 + VB * (1 - sat)                                 # vibrance: more lift for duller pixels
y = np.clip(lum + (y - lum) * amt, 0, 1)
with open(out, 'w') as f:
    f.write(f'TITLE "ESC-003 finishing grade (contrast {K}, vibrance {VB}, pivot {PV})"\nLUT_3D_SIZE {N}\nDOMAIN_MIN 0 0 0\nDOMAIN_MAX 1 1 1\n')
    for p in y: f.write('%.6f %.6f %.6f\n' % tuple(p))
print('LUT', out)
