"""v204 watch fixes (after the first full preview):
- the voice glow washed her face/body out: rim (outline) 2.2 -> 0.8 and tighter to the silhouette; ear pulses softer;
  the second voice's ear glow is neon violet instead of cream (cream read as a blob).
- balcony 11.70-13.60: no standing hold - she strolls toward the camera along the railing, stops on her mark at 13.6."""
import bpy, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v204_lib import *
# ---- glow
SCALE = {'["rim"]': 0.8 / 2.2, '["earA"]': 0.7, '["earB"]': 0.75}
n_mat = 0
for m in bpy.data.materials:
    if not m.get('v204_glow') or not m.node_tree: continue
    n_mat += 1
    for n in m.node_tree.nodes:
        if n.type == 'LAYER_WEIGHT': n.inputs['Blend'].default_value = 0.30
        if n.type == 'MATH' and n.operation == 'POWER' and n.inputs[0].is_linked and n.inputs[0].links[0].from_node.type == 'LAYER_WEIGHT':
            n.inputs[1].default_value = 3.0
        if n.type == 'EMISSION':
            c = tuple(n.inputs['Color'].default_value)[:3]
            if abs(c[0] - 1.0) < 1e-3 and abs(c[1] - 0.78) < 1e-3: n.inputs['Color'].default_value = (0.78, 0.32, 1.0, 1)
seen = set()
for o in bpy.data.objects:
    for fc in fcurves(o):
        if fc.data_path in SCALE:
            for k in fc.keyframe_points:
                k.co.y *= SCALE[fc.data_path]; k.handle_left.y *= SCALE[fc.data_path]; k.handle_right.y *= SCALE[fc.data_path]
            seen.add((o.name, fc.data_path))
print('glow mats', n_mat, 'curves', len(seen))
# ---- balcony stroll
W = Actor('Woman_Rig', 'WOMAN_ROOT')
S0, S1 = F(11.70), F(13.60)
A_, B_ = V((79.30, 1.45)), V((79.55, 0.25))
def spos(f):
    u = max(0.0, min(1.0, (f - S0) / (S1 - 8 - S0)))
    u = 0.25 * ss(u) + 0.75 * u if u < 1 else 1.0
    return A_.lerp(B_, u)
def syaw(f):
    d = B_ - A_; base = math.degrees(math.atan2(d.y, d.x))
    return base + (-90 - base) * ss((f - (S1 - 20)) / 20.0)
W.walk(S0, S1, spos, syaw, step_len=0.45, amp=18)
cam = Cam()
cam.linear()
bpy.ops.wm.save_mainfile(compress=True)
print('PATCH8 DONE')
