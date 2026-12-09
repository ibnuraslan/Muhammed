"""Paw contact / slip audit for the dog's run: blender -b B.blend --python check_paws.py -- f0 f1
For each frame, every toe-bone tail within 4 cm of the ground counts as a contact; prints the mean and max horizontal
slip speed of contacting paws (m/s), and the deepest penetration below the ground."""
import bpy, sys
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]
f0, f1 = int(a[0]), int(a[1])
sc = bpy.context.scene; R = bpy.data.objects["Dog_rig"]
TOES = ["front_toe.L_19", "front_toe.R_24", "toe.L_37", "toe.R_41"]
prev = {}; slips = []; deep = 0.0; cont = 0
for f in range(f0, f1 + 1):
    sc.frame_set(f)
    for t in TOES:
        p = R.matrix_world @ R.pose.bones[t].tail
        deep = min(deep, p.z)
        if t in prev and p.z < 0.04 and prev[t].z < 0.04:
            v = (p - prev[t]); v.z = 0; slips.append(v.length * 60); cont += 1
        prev[t] = p.copy()
slips.sort()
print("PAWS frames %d-%d contacts %d mean slip %.2f m/s p90 %.2f max %.2f deepest %.3f m" % (
    f0, f1, cont, sum(slips) / max(1, len(slips)), slips[int(0.9 * len(slips))] if slips else 0, slips[-1] if slips else 0, deep))
