"""LoveCanal v005: hold the S19 logo shot >= 1.5 s with a gentle, continuous time map (no warp above 1.3x).
S19 1608-1694 (87 f) -> 1608-1700 (93 f, x1.069); S20 1695-1784 (90 f) -> 1701-1784 (84 f, x0.933).
Every key of every action (objects, rigs, camera, materials, shape keys) inside 1608-1785 is remapped;
keys outside are unchanged and the map is continuous at 1608 and 1785. The VO strip is not touched.
blender -b in.blend -P 22_logo_hold.py -- out.blend"""
import bpy, sys
out = sys.argv[sys.argv.index("--") + 1:][0]
A0, A1, B1, E = 1608.0, 1695.0, 1701.0, 1785.0
def m(t):
    if t < A0 or t >= E: return t
    if t < A1: return A0 + (t - A0) * (B1 - A0) / (A1 - A0)
    return B1 + (t - A1) * (E - B1) / (E - A1)
def fcurves(a):
    out_ = []
    if getattr(a, "layers", None):
        out_ = [fc for l in a.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
    if not out_ and hasattr(a, "fcurves"):
        try: out_ = list(a.fcurves)
        except Exception: pass
    return out_
nk = 0
for a in bpy.data.actions:
    for fc in fcurves(a):
        for k in fc.keyframe_points:
            x = k.co.x
            if A0 <= x < E:
                nx = m(x); d = nx - x
                k.co.x = nx; k.handle_left.x = m(k.handle_left.x) if A0 <= k.handle_left.x < E else k.handle_left.x + d
                k.handle_right.x = m(k.handle_right.x) if A0 <= k.handle_right.x < E else k.handle_right.x + d
                nk += 1
        fc.update()
print("[logo_hold] keys remapped", nk)
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print("[logo_hold] saved", out)
