import numpy as np, itertools
def shoulder(side, lean, d):
    k = lean / 45.0; y = 0.179 if side == 'L' else -0.179
    return np.array([-0.039 + 0.184 * k + 0.02, y, 1.424 - 0.063 * k - d])
phases = [  # (u, roll, hd, lean, desired tip z, desired R)
    ((-0.42, -0.03, 1.0), 0.08, 26, 0.12, (0.30, -0.12, 1.0)),
    ((-0.30, -0.02, 1.0), 0.22, 46, 0.0, (0.40, -0.10, 0.82)),
    ((-0.62, -0.04, 1.0), 0.20, 40, 0.06, (0.30, -0.12, 0.88)),
    ((-0.92, -0.05, 1.0), 0.12, 30, 0.30, (0.28, -0.14, 1.0)),
    ((-1.10, -0.04, 1.0), 0.05, 16, 0.55, (0.34, -0.12, 1.12)),
]
GR, SP = 0.95, 0.30
for u, hd, lean, tz, R0 in phases:
    u = np.array(u) / np.linalg.norm(u); best = None
    shL, shR = shoulder('L', lean, hd), shoulder('R', lean, hd)
    for x, y, z in itertools.product(np.arange(0.15, 0.55, 0.01), np.arange(-0.2, 0.05, 0.01), np.arange(0.6, 1.3, 0.01)):
        R = np.array([x, y, z]); tip = R - u * GR; L = R - u * SP
        wR = R + (shR - R) / np.linalg.norm(shR - R) * 0.09; wL = L + (shL - L) / np.linalg.norm(shL - L) * 0.09
        dR, dL = np.linalg.norm(wR - shR), np.linalg.norm(wL - shL)
        if dR > 0.46 or dL > 0.46: continue
        if x < 0.24: continue     # right fist clear of the belly
        cost = (tip[2] - tz) ** 2 * 4 + np.sum((R - R0) ** 2)
        if best is None or cost < best[0]: best = (cost, R, tip, dR, dL)
    print('PHASE lean', lean, 'R', np.round(best[1], 3) if best else None, 'tip', np.round(best[2], 3) if best else None, 'dR dL', (round(best[3], 3), round(best[4], 3)) if best else None)
