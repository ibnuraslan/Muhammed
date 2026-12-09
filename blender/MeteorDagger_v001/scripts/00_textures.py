"""MeteorDagger v001: recoloured CC0 MakeHuman garment textures (prints and logos painted out).
python3 00_textures.py <mpfb_clothes_dir> <out_dir>"""
import sys, os
from PIL import Image, ImageFilter
import numpy as np
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
def colorize(arr, mask, col, blur_lum=None, gamma=0.6):
    if blur_lum and blur_lum >= 14: gamma = 0.2
    rgb = arr[..., :3].astype(np.float32) / 255
    lum = rgb @ np.array([0.3, 0.59, 0.11], np.float32)
    if blur_lum:
        L = Image.fromarray((lum * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(blur_lum))
        lum = np.asarray(L).astype(np.float32) / 255
    m = lum[mask].mean() if mask.any() else 0.5
    k = np.clip((lum / max(m, 1e-3)) ** gamma, 0.55 if gamma > 0.3 else 0.9, 1.25 if gamma > 0.3 else 1.06)
    for c in range(3):
        ch = rgb[..., c]; ch[mask] = np.clip(col[c] * k[mask], 0, 1)
    arr[..., :3] = (rgb * 255).astype(np.uint8)
def job(name, regions, outname):
    im = Image.open(os.path.join(src, name, name + "_diffuse.png")).convert("RGBA"); a = np.array(im)
    H, W = a.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]; u = xx / W; v = yy / H
    for fn, col, blur in regions: colorize(a, fn(u, v), col, blur)
    Image.fromarray(a).save(os.path.join(out, outname)); print("TEX", outname)
# archaeologist 1925: cream shirt, khaki trousers
job("male_casualsuit01", [(lambda u, v: (u > 0.40) & (u < 0.73) & (v < 0.95), (0.60, 0.47, 0.28), None),
                          (lambda u, v: ~((u > 0.40) & (u < 0.73)) & ~((u < 0.32) & (v < 0.30)) & ~((u > 0.70) & (v < 0.18)), (0.93, 0.89, 0.80), 3)],
    "arch_suit_diffuse.png")
# smith: linen tunic and linen trousers (MakeHuman print removed by the blurred luminance)
job("male_casualsuit06", [(lambda u, v: v < 0.44, (0.95, 0.90, 0.78), 40), (lambda u, v: v >= 0.44, (0.16, 0.22, 0.42), None)],
    "smith_suit_diffuse.png")
# scientist: white top (print removed), navy trousers
job("female_casualsuit01", [(lambda u, v: (v < 0.47) | ((u > 0.68) & (v > 0.55)), (0.95, 0.96, 0.98), 40),
                            (lambda u, v: (v >= 0.47) & (u <= 0.68), (0.10, 0.13, 0.32), None)],
    "sci_suit_diffuse.png")
