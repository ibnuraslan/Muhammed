"""Numeric rig checks for a cast_nl rig: per test pose (rig_sheet poses) stretched edges (>3x rest and >1 cm) per object,
flung vertices, unweighted vertices, bones, face keys, IK/grip presence. args: rig.blend PREFIX out.json"""
import bpy, sys, json, numpy as np
a = sys.argv[sys.argv.index('--') + 1:]; MY = list(a)
src = open('/tmp/claude-0/s/115549059715/scratchpad/pipe/rig_sheet.py').read(); cut = src.index('POSES = ')
sys.argv = ['x', '--', MY[0], MY[1], '/tmp/claude-0/s/115549059715/scratchpad/dbgout', 'poses', '1']
exec(compile(src[:cut], 'rs', 'exec')); a = MY; P = a[1]
res = {'prefix': P}
arm = bpy.data.objects[P + '_Rig']
res['bones'] = len(arm.data.bones); res['deform_bones'] = sum(b.use_deform for b in arm.data.bones)
body = bpy.data.objects[P + '_Body']
res['face_keys'] = [k.name for k in body.data.shape_keys.key_blocks[1:]] if body.data.shape_keys else []
res['ik'] = {s: [c.type for c in arm.pose.bones['mixamorig:%sForeArm' % s].constraints] for s in ('Left', 'Right')}
res['grip_sockets'] = [b for b in ('GripL', 'GripR') if b in arm.data.bones]
res['finger_presets'] = list(json.loads(arm.get('finger_presets', '{}')).keys())
meshes = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render and o.find_armature() is not None]
unw = {}
for o in meshes:
    n = sum(1 for v in o.data.vertices if not any(g.weight > 0 for g in v.groups)); unw[o.name] = n
res['unweighted_verts'] = unw
def snap(ob):
    e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); c = np.array([v.co[:] for v in m.vertices]); e.to_mesh_clear(); return c
poses = {'A': 'T-pose', 'B': 'arms up', 'C': 'squat', 'D': 'torso+head turn', 'E': 'elbows+fists+wrist roll', 'F': 'walk'}
res['poses'] = {}
for k, label in poses.items():
    out = {}
    for o in meshes:
        reset(); upd(); c0 = snap(o); globals()['pose_' + k](); upd(); c1 = snap(o)
        ed = np.array([e.vertices[:] for e in o.data.edges]) if len(o.data.edges) else np.zeros((0, 2), int)
        if len(ed):
            l0 = np.linalg.norm(c0[ed[:, 0]] - c0[ed[:, 1]], axis=1); l1 = np.linalg.norm(c1[ed[:, 0]] - c1[ed[:, 1]], axis=1)
            st = int(((l1 / np.maximum(l0, 1e-6) > 3) & (l1 > 0.01)).sum())
        else: st = 0
        W = np.array(o.matrix_world); cw = c1 @ W[:3, :3].T + W[:3, 3]
        far = int(((cw[:, 2] > 2.4) | (cw[:, 2] < -0.25) | (np.abs(cw[:, 0]) > 1.2) | (np.abs(cw[:, 1]) > 1.2)).sum())
        out[o.name.replace(P + '_', '')] = {'stretched_edges': st, 'flung_verts': far}
    res['poses'][label] = out
reset(); upd()
json.dump(res, open(a[2], 'w'), indent=1)
tot = {lab: sum(v['stretched_edges'] for v in d.values()) for lab, d in res['poses'].items()}
print('RIGCHECK', P, 'unweighted', sum(unw.values()), 'stretched per pose', tot, 'flung', sum(v['flung_verts'] for d in res['poses'].values() for v in d.values()))
