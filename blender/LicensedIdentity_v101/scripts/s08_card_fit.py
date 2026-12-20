"""Card fit, run on the saved film:  blender -b film.blend --python s08_card_fit.py
The S16 license is pinched between LEAD's right thumb and fingers. The grip pose is fixed while he holds it, so the
card's placement (in the wrist's space, Child Of) is searched once: offsets along the card normal and within its
plane; the chosen placement has no hand edge crossing the card and keeps the thumb tip closest to the card front.
Saves in place."""
import bpy
from mathutils import Vector
S = bpy.context.scene
card = bpy.data.objects["License_card"]; r = bpy.data.objects["LEAD"]
body = [c for c in r.children if c.name.endswith(".body")][0]
for m in body.modifiers:
    if m.type in ('MASK', 'SUBSURF'): m.show_viewport = False
gi = {g.index: g.name for g in body.vertex_groups}
HAND = ("wrist.R", "metacarpal", "finger")
hv = set()
for v in body.data.vertices:
    gs = [g for g in v.groups if g.weight > 0.05]
    if any(gi[g.group].endswith(".R") and gi[g.group].startswith(HAND) for g in gs): hv.add(v.index)
HW, HH, HT = 0.0856 / 2 + 0.004, 0.054 / 2 + 0.004, 0.0006 + 0.003
FR = (4350, 4400, 4450, 4478)


def hand_edges(f):
    S.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    e = body.evaluated_get(dg); me = e.to_mesh(); M = body.matrix_world
    P = {i: M @ me.vertices[i].co for i in hv}
    E = [(P[a], P[b]) for a, b in (ed.vertices for ed in me.edges) if a in P and b in P]
    e.to_mesh_clear()
    T = r.matrix_world @ r.pose.bones["finger1-3.R"].tail
    return E, T


def crossings(Mc, E):
    Mi = Mc.inverted(); n = 0
    for p, q in E:
        a = Mi @ p; b = Mi @ q
        if (a.z > HT and b.z > HT) or (a.z < -HT and b.z < -HT):
            # same side: also inside the slab?
            continue
        if a.z == b.z: t = 0.5
        else: t = max(0.0, min(1.0, (0 - a.z) / (b.z - a.z)))
        c = a.lerp(b, t)
        if abs(c.x) < HW and abs(c.y) < HH: n += 1
    return n


data = [hand_edges(f) for f in FR]
S.frame_set(FR[0]); bpy.context.view_layer.update()
M0 = card.matrix_world.copy(); Mb0 = card.matrix_basis.copy()
R0 = M0.to_3x3().normalized(); nrm = R0 @ Vector((0, 0, 1)); ax = R0 @ Vector((1, 0, 0)); ay = R0 @ Vector((0, 1, 0))
best = None
for dz in [i * 0.002 for i in range(-15, 16)]:
    for dx in [i * 0.005 for i in range(-6, 7)]:
        for dy in [i * 0.005 for i in range(-6, 7)]:
            off = nrm * dz + ax * dx + ay * dy
            tot = 0
            for (E, T), f in zip(data, FR):
                S.frame_set(f); Mc = card.matrix_world.copy(); Mc.translation += off
                tot += crossings(Mc, E)
                if tot: break
            if tot: continue
            S.frame_set(FR[1]); Mc = card.matrix_world.copy(); Mc.translation += off
            tz = (Mc.inverted() @ data[1][1])
            inside = abs(tz.x) < HW + 0.01 and abs(tz.y) < HH + 0.01
            score = abs(tz.z - 0.009) + (0 if inside else 0.05) + (dx * dx + dy * dy) * 2
            if best is None or score < best[0]: best = (score, off.copy(), tz.copy())
if best is None:
    print("CARD_FIT none found")
else:
    S.frame_set(FR[0]); bpy.context.view_layer.update()
    W = card.matrix_world.copy(); W.translation += best[1]
    # apply in basis space: world = parent_chain(ChildOf) @ basis -> shift basis by the same world offset expressed via the constraint
    card.matrix_world = W
    print("CARD_FIT offset", [round(x, 4) for x in best[1]], "thumb local", [round(x, 4) for x in best[2]])
S.frame_set(1)
bpy.ops.wm.save_mainfile(compress=True)
