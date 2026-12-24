"""LoadedGloves v201 stage 1b: ringside crowd.  blender -b set.blend --python crowd.py -- WORK_DIR OUT.blend
Our own earlier cast (Adam, Benny, Mia, Frank, Cole; Tripo-built, auto-rigged here), posed with IK into cheering / watching poses,
baked to static meshes (decimated), instanced in a ringside row behind the barrier on all four sides, clothing hue varied per
instance, a gentle bob so nobody is frozen. Heads are far and soft in the DOF; they react only as an audience."""
import bpy, sys, os, math, random, glob
from mathutils import Vector, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from hlib import *
from chars import add_ik, key_ik, append_char, P
A = sys.argv[sys.argv.index('--') + 1:]
WK, OUT = os.path.abspath(A[0]), os.path.abspath(A[1])
rnd = random.Random(77)
sc = bpy.context.scene; OB = bpy.data.objects; V = Vector
C_CROWD = coll('CROWD'); C_TMP = coll('CROWD_TMP')
POSES = {'cheer': {'L': (0.10, 0.25, 1.17), 'R': (0.10, -0.25, 1.19)},
         'pumpR': {'L': (0.12, 0.20, 0.55), 'R': (0.14, -0.22, 1.14)},
         'watch': {'L': (0.20, 0.13, 0.58), 'R': (0.20, -0.13, 0.59)},
         'pointR': {'L': (0.10, 0.20, 0.53), 'R': (0.42, -0.16, 0.82)}}
VAR = []
for path in sorted(glob.glob(os.path.join(WK, 'crowd_*.blend'))):
    cname = 'C_' + os.path.basename(path)[6:-6]
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c == cname]
    if cname not in bpy.data.collections: continue
    c = bpy.data.collections[cname]; C_TMP.children.link(c)
    rig = [o for o in c.objects if o.type == 'ARMATURE'][0]; body = [o for o in c.objects if o.type == 'MESH'][0]
    if not body.vertex_groups or sum(1 for v in body.data.vertices[:2000] if v.groups) < 100:
        print('SKIP (no weights)', cname); continue
    H = max((body.matrix_world @ V(b)).z for b in body.bound_box)
    T = add_ik(rig, C_TMP, cname)
    for pname, pz in POSES.items():
        for s in ('L', 'R'):
            x, y, z = pz[s]; sg = 1 if s == 'L' else -1
            key_ik(T, s, 1, V((x, y, z * H)), (0, 0, 0), V((-0.3, sg * 0.7, 0.45 * H)), 1.0, 0.0)
        pb = rig.pose.bones[P + 'Head']; pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = Euler((math.radians(-6 if pname == 'cheer' else 2), math.radians(rnd.uniform(-10, 10)), 0)).to_quaternion()
        sc.frame_set(1); bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(body.evaluated_get(dg), preserve_all_data_layers=False, depsgraph=dg)
        o = OB.new(f'{cname}_{pname}', me); C_TMP.objects.link(o)
        d = o.modifiers.new('Dec', 'DECIMATE'); d.ratio = 30000 / max(1, len(me.polygons))
        bpy.context.view_layer.objects.active = o
        for ob_ in bpy.context.selected_objects: ob_.select_set(False)
        o.select_set(True); bpy.ops.object.modifier_apply(modifier='Dec')
        o.data.name = o.name
        for p in o.data.polygons: p.use_smooth = True
        VAR.append(o.data)
    print('CROWD VAR', cname, len(VAR))
# per-instance clothing hue variation: wrap each source material's base colour with an object-random hue shift on saturated pixels
done = set()
for me in VAR:
    for m in me.materials:
        if m is None or m.name in done: continue
        done.add(m.name); N = m.node_tree.nodes; L = m.node_tree.links; p = N.get('Principled BSDF')
        if not p or not p.inputs['Base Color'].links: continue
        for l in list(L):
            if l.to_node == p and l.to_socket.name == 'Metallic': L.remove(l)
        p.inputs['Metallic'].default_value = 0.0
        continue          # v202: no per-fan hue shift (director: pink/purple mannequins) - fans keep the real cast colours
        src = p.inputs['Base Color'].links[0].from_socket
        oi = N.new('ShaderNodeObjectInfo'); hs = N.new('ShaderNodeHueSaturation'); L.new(src, hs.inputs['Color'])
        mr = N.new('ShaderNodeMapRange'); L.new(oi.outputs['Random'], mr.inputs['Value']); mr.inputs['To Min'].default_value = 0.30; mr.inputs['To Max'].default_value = 0.70
        L.new(mr.outputs['Result'], hs.inputs['Hue'])
        sep = N.new('ShaderNodeSeparateColor'); sep.mode = 'HSV'; L.new(src, sep.inputs[0])
        sm = N.new('ShaderNodeMapRange'); L.new(sep.outputs[1], sm.inputs['Value']); sm.inputs['From Min'].default_value = 0.80; sm.inputs['From Max'].default_value = 0.90   # clothes only: skin (sat 0.4-0.6) keeps its colour
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(sm.outputs['Result'], mx.inputs['Factor']); L.new(src, mx.inputs[6]); L.new(hs.outputs['Color'], mx.inputs[7])
        L.new(mx.outputs[2], p.inputs['Base Color'])
        for l in list(L):
            if l.to_node == p and l.to_socket.name == 'Metallic': L.remove(l)
        p.inputs['Metallic'].default_value = 0.0
# placement: one dense ringside row behind the barrier (d = 6.12), 4 sides; the south side leaves the table zone clear
n = 0
for side in range(4):
    for i in range(19):
        a = -5.1 + i * 0.57 + rnd.uniform(-0.08, 0.08)
        d = 6.12 + rnd.uniform(-0.06, 0.08)
        if side == 0: x, y = a, d
        elif side == 1: x, y = a, -d
        elif side == 2: x, y = d, a
        else: x, y = -d, a
        if side == 1 and 2.6 < x < 6.0: continue          # officials' table zone (camera looks this way in S09)
        me = rnd.choice(VAR)
        o = OB.new('Fan%03d' % n, me); C_CROWD.objects.link(o); n += 1
        yaw = math.atan2(-y, -x) + rnd.uniform(-0.25, 0.25)
        s_ = rnd.uniform(0.95, 1.05)
        o.location = (x, y, 0); o.rotation_euler = (0, 0, yaw); o.scale = (s_, s_, s_)
        ph = rnd.uniform(0, 6.28); amp = rnd.uniform(0.006, 0.02)
        for f in range(1, 2826, 24):
            o.location.z = amp * (0.5 + 0.5 * math.sin(f * 0.11 + ph)); o.keyframe_insert('location', index=2, frame=f)
print('CROWD placed', n)
bpy.data.collections.remove(C_TMP)
for o in [o for o in OB if o.users == 0]: bpy.data.objects.remove(o)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('CROWD_SAVED', OUT)
