"""WOMAN heuristic part labels (ids as MAIN char.json). args: prefix (reads prefix_co.npy, prefix_hsv.npy; writes prefix_labels.npy)"""
import numpy as np, sys
from scipy.spatial import cKDTree
P = sys.argv[1]
co = np.load(P + '_co.npy'); h, S, V = np.load(P + '_hsv.npy').T
x, y, z = co.T; ay = np.abs(y)
L = np.full(len(co), -1)
dark = (V < 0.40) & (h > 6) & (h < 40) & (S > 0.28)
red = ((h < 9) | (h > 330)) & (S > 0.45)
skin = (h > 5) & (h < 28) & (S > 0.22) & (S < 0.55) & (V > 0.45)
cream = (S < 0.3) & (V > 0.6) & (h > 22) & (h < 45)
face_feat = ((y / 0.038) ** 2 + ((z - 0.895) / 0.05) ** 2 < 1) & (x > 0.025) & (z < 0.935)
hair = dark & (z > 0.62) & ~face_feat
# head: above the collar (neck/face) + skin of the V-neck
headm = ((z > 0.845) | (skin & (z > 0.775) & (ay < 0.06) & (x > -0.02))) & ~hair
# feet
foot = ((z < 0.065) & red) | (z < 0.018)
# arm boundary (sleeves): outside the torso wall, upper cap left to the shirt
yb = 0.078 + np.clip(z - 0.745, 0, None) * 1.0
armzone = (ay > yb) & (z > 0.40) & (z < 0.83)
# below the armpit contact the sleeves are separate loops in each horizontal slab: 2D component labelling decides arm vs torso
from scipy import ndimage
RES = 0.0015
for z0 in np.arange(0.40, 0.70, 0.004):
    m = np.nonzero((z >= z0) & (z < z0 + 0.004))[0]
    if len(m) == 0: continue
    gy = ((y[m] + 0.2) / RES).astype(int); gx = ((x[m] + 0.2) / RES).astype(int)
    g = np.zeros((gy.max() + 3, gx.max() + 3), bool); g[gy, gx] = True
    g = ndimage.binary_dilation(g, iterations=1)
    lab_, nl = ndimage.label(g)
    cl = lab_[gy, gx]
    # torso component(s): those containing points with |y| < 0.05
    tor_ids = set(np.unique(cl[ay[m] < 0.05]).tolist())
    isarm = ~np.isin(cl, list(tor_ids))
    armzone[m] |= isarm & (ay[m] > 0.06)
hand = armzone & skin & (z < 0.503)
arm = armzone & ~hair & ~headm & (z > 0.45) & ((~skin & (red | (z > 0.64))) | (skin & (z >= 0.503) & (z < 0.6)))
# hem: lowest red per angular sector on the torso (non-arm) and cream below it = jeans
tor = (~armzone) & (z > 0.5) & (z < 0.75) & red
ang = np.arctan2(y, x - 0.0); nb = 72
bi = ((ang + np.pi) / (2 * np.pi) * nb).astype(int) % nb
hem = np.full(nb, 0.62)
for b in range(nb):
    m = tor & (bi == b)
    if m.sum() > 20: hem[b] = np.percentile(z[m], 0.5)
print('hem z per sector', hem.round(3))
hemv = hem[bi]
legm = ((~armzone) | (~red & ~skin & (z < 0.6))) & (~foot) & (z < hemv - 0.002) & ~hair & ~(skin & (ay > 0.07))
shirt = (~armzone) & (~foot) & ~legm & ~headm & ~hair & (z >= hemv - 0.002)
L[shirt] = 0
L[legm & (y > 0)] = 2; L[legm & (y <= 0)] = 1
L[arm & (y > 0)] = 5; L[arm & (y <= 0)] = 4
L[hand & (y > 0)] = 10; L[hand & (y <= 0)] = 9
L[foot & (y > 0)] = 7; L[foot & (y <= 0)] = 6
L[headm] = 8
L[hair] = 3
lab = L >= 0; print('unlabeled', (~lab).sum())
t = cKDTree(co[lab][::2]); d, i = t.query(co[~lab], k=1); L[~lab] = L[lab][::2][i]
np.save(P + '_labels.npy', L.astype(np.int32))
print(np.bincount(L))
