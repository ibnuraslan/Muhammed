"""Replace the detected lip line by a smooth polynomial fit (robust to bake specks). args: feat.json [deg]"""
import sys, json, numpy as np
p = sys.argv[1]; deg = int(sys.argv[2]) if len(sys.argv) > 2 else 4
d = json.load(open(p)); L = np.array(d['lip'])
y, z = L[:, 0], L[:, 1]
for _ in range(3):
    c = np.polyfit(y, z, deg); r = z - np.polyval(c, y); s = np.std(r)
    keep = np.abs(r) < 2.0 * s + 1e-6; y, z = y[keep], z[keep]
c = np.polyfit(y, z, deg); Y = np.array(d['lip'])[:, 0]
d['lip'] = [[float(a), float(np.polyval(c, a))] for a in Y]
json.dump(d, open(p, 'w')); print('lip fitted deg', deg, 'resid sd', float(s))
