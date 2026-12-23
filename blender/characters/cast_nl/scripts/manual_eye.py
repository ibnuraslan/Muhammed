"""Write an almond eye contour into feat.json from pixel landmarks (flat render: 1e-4 units/px, centre CY,CZ at px 500,500).
args: feat.json CZ side x_inner_or_left x_right row_mid open_px [top_bias]"""
import sys, json, numpy as np
p, CZ, side = sys.argv[1], float(sys.argv[2]), sys.argv[3]
x0, x1, rm, op = map(float, sys.argv[4:8]); tb = float(sys.argv[8]) if len(sys.argv) > 8 else 0.6
d = json.load(open(p)); X = np.arange(int(x0), int(x1) + 1)
t = (X - x0) / (x1 - x0); prof = np.sin(np.pi * t) ** 0.8
top = rm - op * tb * prof; bot = rm + op * (1 - tb) * prof
d['eye' + side] = {'y': [float((x - 500) * 1e-4) for x in X], 'ztop': [float(CZ + (500 - r) * 1e-4) for r in top], 'zbot': [float(CZ + (500 - r) * 1e-4) for r in bot]}
json.dump(d, open(p, 'w')); print(side, 'eye manual', x0, x1, rm, op)
