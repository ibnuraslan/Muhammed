"""Preview grade match (per-channel 1D LUTs: a first 3D-LUT version extrapolated badly in colours the fit frames never
contained, e.g. the lime counter turned magenta, so the robust monotone 1D fit is used). The final .blend got a stronger NL-K grade (curve + saturation, see package.py) after most preview
frames were rendered with the earlier grade. This fits a 3D LUT (17^3, display space) from frame pairs rendered with the
old and the new compositor at identical settings, and applies it to the preview frames so the preview shows the final grade.
python3 grade_lut.py fit PAIRS_DIR LUT.npy        (PAIRS_DIR has old_NNNN.png / new_NNNN.png)
python3 grade_lut.py apply LUT.npy IN_DIR OUT_DIR
python3 grade_lut.py fit1d PAIRS_DIR LUT1D.npy ; python3 grade_lut.py apply1d LUT1D.npy IN_DIR OUT_DIR   (used)"""
import sys, os, glob, numpy as np
from PIL import Image
N = 17
def fit(d, out):
    acc = np.zeros((N, N, N, 3)); cnt = np.zeros((N, N, N))
    for po in sorted(glob.glob(os.path.join(d, 'old_*.png'))):
        a = np.asarray(Image.open(po).convert('RGB'), np.float64) / 255; b = np.asarray(Image.open(po.replace('old_', 'new_')).convert('RGB'), np.float64) / 255
        idx = np.clip(np.rint(a * (N - 1)).astype(int), 0, N - 1).reshape(-1, 3); bb = b.reshape(-1, 3)
        np.add.at(acc, (idx[:, 0], idx[:, 1], idx[:, 2]), bb); np.add.at(cnt, (idx[:, 0], idx[:, 1], idx[:, 2]), 1)
    g = np.linspace(0, 1, N); ident = np.stack(np.meshgrid(g, g, g, indexing='ij'), -1)
    lut = ident.copy(); m = cnt > 0
    lut[m] = acc[m] / cnt[m][:, None]
    # fill empty cells: identity + mean offset of the nearest filled cells (iterative smoothing of the offset field)
    off = np.where(m[..., None], lut - ident, 0.0); w = m.astype(float)
    for _ in range(40):
        s = np.zeros_like(off); ws = np.zeros_like(w)
        for ax in range(3):
            for sh in (-1, 1):
                s += np.roll(off * w[..., None], sh, ax); ws += np.roll(w, sh, ax)
        fill = (~m) & (ws > 0)
        off[fill] = s[fill] / ws[fill][:, None]; w = np.where(fill, 1.0, w); m = m | fill
    lut = np.clip(ident + off, 0, 1); np.save(out, lut); print('LUT', out, int(cnt.astype(bool).sum()), 'cells measured')
def apply(lutp, ind, outd):
    lut = np.load(lutp); os.makedirs(outd, exist_ok=True)
    for p in sorted(glob.glob(os.path.join(ind, 'f*.jpg'))):
        q = os.path.join(outd, os.path.basename(p))
        if os.path.exists(q) and os.path.getmtime(q) >= os.path.getmtime(p): continue
        a = np.asarray(Image.open(p).convert('RGB'), np.float64) / 255 * (N - 1)
        i0 = np.clip(np.floor(a).astype(int), 0, N - 2); t = a - i0
        out = np.zeros_like(a)
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1):
                    wgt = (t[..., 0] if dx else 1 - t[..., 0]) * (t[..., 1] if dy else 1 - t[..., 1]) * (t[..., 2] if dz else 1 - t[..., 2])
                    out += wgt[..., None] * lut[i0[..., 0] + dx, i0[..., 1] + dy, i0[..., 2] + dz]
        Image.fromarray(np.clip(out * 255 + 0.5, 0, 255).astype(np.uint8)).save(q, quality=93)
    print('APPLIED', outd)
def fit1d(d, out):
    acc = np.zeros((3, 256)); cnt = np.zeros((3, 256))
    for po in sorted(glob.glob(os.path.join(d, 'old_*.png'))):
        a = np.asarray(Image.open(po).convert('RGB')).reshape(-1, 3); b = np.asarray(Image.open(po.replace('old_', 'new_')).convert('RGB'), np.float64).reshape(-1, 3)
        for c in range(3):
            np.add.at(acc[c], a[:, c], b[:, c]); np.add.at(cnt[c], a[:, c], 1)
    lut = np.zeros((3, 256)); x = np.arange(256)
    for c in range(3):
        m = cnt[c] > 20
        y = np.interp(x, x[m], acc[c][m] / cnt[c][m])
        y = np.maximum.accumulate(y)                      # monotone
        y[0] = min(y[0], 0); lut[c] = np.clip(y, 0, 255)
    np.save(out, lut); print('LUT1D', out)
def apply1d(lutp, ind, outd):
    lut = np.load(lutp).astype(np.float64); os.makedirs(outd, exist_ok=True)
    for p in sorted(glob.glob(os.path.join(ind, 'f*.jpg'))):
        q = os.path.join(outd, os.path.basename(p))
        a = np.asarray(Image.open(p).convert('RGB'))
        o = np.stack([lut[c][a[..., c]] for c in range(3)], -1)
        Image.fromarray(np.clip(o + 0.5, 0, 255).astype(np.uint8)).save(q, quality=93)
    print('APPLIED1D', outd)
cmd = sys.argv[1]
if cmd == 'fit': fit(sys.argv[2], sys.argv[3])
elif cmd == 'fit1d': fit1d(sys.argv[2], sys.argv[3])
elif cmd == 'apply1d': apply1d(sys.argv[2], sys.argv[3], sys.argv[4])
else: apply(sys.argv[2], sys.argv[3], sys.argv[4])
