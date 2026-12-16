"""Texture repair for make_expressions.py (SYSTEM python3 with OpenCV; mediapipe pulls in opencv-contrib).
Usage: python3 retexture.py in.npz out.npz
in.npz : base (H,W,4) float [Blender pixel order, row 0 = bottom], normal (H,W,4) or empty,
         tris (N,3,2) UVs of head triangles near the mouth, w_inpaint/w_mid/w_soften (N,) per-triangle weights.
out.npz: base, normal (same layout), plus mask previews."""
import sys
import numpy as np
import cv2

d = np.load(sys.argv[1])
base, normal, tris = d["base"], d["normal"], d["tris"]
H, W = base.shape[:2]


def raster(weights, blur):
    m = np.zeros((H, W), np.float32)
    pts = np.round(tris * [W - 1, H - 1]).astype(np.int32)
    order = np.argsort(weights)  # draw stronger weights last
    for i in order:
        if weights[i] > 0.02:
            cv2.fillPoly(m, [pts[i]], float(weights[i]))
    if blur:
        m = cv2.GaussianBlur(m, (0, 0), blur)
    return m


# texels that belong to the head's UV islands (everything else is gutter and must never bleed in)
valid = np.zeros((H, W), np.uint8)
allp = np.round(d["all_tris"] * [W - 1, H - 1]).astype(np.int32)
for i in range(0, len(allp), 50000):
    cv2.fillPoly(valid, list(allp[i:i + 50000]), 1)
valid = cv2.erode(valid, np.ones((3, 3), np.uint8)).astype(np.float32)


def masked_blur(img, sigma):
    num = cv2.GaussianBlur(img.astype(np.float32) * valid[..., None], (0, 0), sigma)
    den = cv2.GaussianBlur(valid, (0, 0), sigma)[..., None]
    return num / np.maximum(den, 1e-4)


m_in = raster(d["w_inpaint"], 0)
m_mid = raster(d["w_mid"], 1.5)
m_soft = raster(d["w_soften"], 4)

rgb = (np.clip(base[..., :3], 0, 1) * 255).astype(np.uint8)
region = (m_in > 0.5) & (valid > 0)
hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
teeth = (hsv[..., 2] > 150) & (hsv[..., 1] < 70)
dark = hsv[..., 2] < 95
hole = ((region & (teeth | dark)).astype(np.uint8)) * 255
hole = cv2.morphologyEx(hole, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
hole = cv2.dilate(hole, np.ones((5, 5), np.uint8)) & (region.astype(np.uint8) * 255)
np.save(sys.argv[2] + ".hole.npy", hole)
if hole.any():
    # fill the gutter with nearby island colour first so the inpaint only draws from real skin/lip texels
    fill = masked_blur(rgb, 6)
    work = np.where(valid[..., None] > 0, rgb, np.clip(fill, 0, 255)).astype(np.uint8)
    inp = cv2.inpaint(work, hole, 9, cv2.INPAINT_TELEA)
    rgb = np.where(hole[..., None] > 0, inp, rgb).astype(np.uint8)
    # a lip crease where the lips now meet
    shade = np.array([70, 30, 30], np.float32)
    a = (np.clip(m_mid, 0, 1) * 0.75)[..., None]
    rgb = (rgb * (1 - a) + shade * a).astype(np.uint8)
# soften painted smile creases: blend toward a heavily blurred copy
if m_soft.max() > 0:
    bl = masked_blur(rgb, 7)
    a = (np.clip(cv2.GaussianBlur(m_soft, (0, 0), 6), 0, 1) * 0.55 * valid)[..., None]   # soft edge: no halo
    rgb = (rgb * (1 - a) + bl * a).astype(np.uint8)
out = base.copy()
out[..., :3] = rgb / 255.0

nout = normal
if normal.size:
    n = normal.copy()
    flat = np.array([0.5, 0.5, 1.0])
    a = np.clip(np.maximum(m_soft * 0.85, (m_in > 0.5) * 1.0), 0, 1)[..., None]
    a = cv2.GaussianBlur(a[..., 0], (0, 0), 2)[..., None]
    n[..., :3] = n[..., :3] * (1 - a) + flat * a
    nout = n
np.savez(sys.argv[2], base=out.astype(np.float32), normal=nout.astype(np.float32),
         m_in=m_in, m_mid=m_mid, m_soft=m_soft)
print("retexture ok", H, W, int((m_in > 0.5).sum()), float(m_soft.max()))
