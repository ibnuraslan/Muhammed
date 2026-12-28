"""(exec'd by fix_v15.py) Generations in 3D (director audit item 5): six figure groups in the queue row behind the six
numbered stands. 1 pregnant woman | 2 the woman with her toddler | 3 the child grown up (young man) | 4 he with his child
| 5 that child grown up (young woman) | 6 she with her toddler. Adults are the baked crowd figures (WOMAN, SECOND),
children are the kids_nl CHILD models (decimated, static). Each group's OWN OUTLINE glows neon only while the VO names
it (fade 0.3 s), per the client highlight rule; no rings. The crowd members on those queue spots are removed."""
import bpy, bmesh, math, os
from mathutils import Vector
sc = bpy.context.scene
KIDS = os.environ.get('KIDS_BLEND', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets_kids', 'kids_lowpoly.blend'))
with bpy.data.libraries.load(KIDS, link=False) as (src, dst): dst.objects = ['KidTee', 'KidOveralls']
KT, KO = bpy.data.objects['KidTee'], bpy.data.objects['KidOveralls']
COLL = bpy.data.collections.new('GENERATIONS'); sc.collection.children.link(COLL)
# remove the crowd members on the spots we use
q = bpy.data.objects['QueueNear']; bm = bmesh.new(); bm.from_mesh(q.data); bm.verts.ensure_lookup_table()
SPOTS = {42: -2.05, 45: -3.55, 44: -3.05, 47: -4.55, 50: -6.05, 49: -5.55, 52: -7.05, 53: -7.55, 55: -8.55, 54: -8.05}
dead = [v for v in bm.verts if any(abs(v.co.x - x) < 0.05 and abs(v.co.y - 4.8) < 0.1 for x in SPOTS.values())]
print('GEN crowd spots removed', len(dead)); bmesh.ops.delete(bm, geom=dead, context='VERTS'); bm.to_mesh(q.data); bm.free()
def pregnant_mesh(src_name):
    me = bpy.data.objects[src_name].data.copy(); me.name = 'PregnantWoman'
    vs = me.vertices
    torso = [v for v in vs if 0.95 < v.co.z < 1.1 and abs(v.co.y) < 0.07]
    xf = max(v.co.x for v in torso); xb = min(v.co.x for v in torso); xm = (xf + xb) / 2
    for v in vs:
        z, y, x = v.co.z, v.co.y, v.co.x
        if x < xm: continue
        w = math.exp(-((z - 1.0) ** 2) / (2 * 0.085 ** 2) - (y ** 2) / (2 * 0.10 ** 2))
        w *= min(1.0, (x - xm) / max(1e-6, xf - xm))
        v.co.x += 0.15 * w
    return me
def fig(name, data, loc, yaw, scale=1.0, rot_fix=0.0, src=None):
    o = bpy.data.objects.new(name, data); COLL.objects.link(o)
    if src is not None:                     # crowd meshes carry their materials on the OBJECT (shared colour variants)
        for i, sl in enumerate(bpy.data.objects[src].material_slots):
            if i < len(o.material_slots): o.material_slots[i].link = 'OBJECT'; o.material_slots[i].material = sl.material
    o.location = Vector(loc); o.rotation_euler = (0, 0, yaw + rot_fix); o.scale = (scale,) * 3; return o
YAW = -1.1                                  # baked adults face +X; turned toward the aisle/camera
KID_FIX = float(os.environ.get('KID_FIX', '0'))   # kids_nl models' own facing vs +X
W1, W2, S1 = 'Crowd_Woman_00', 'Crowd_Woman_11', 'Crowd_Second_01'
G = [
  [fig('Gen1_Woman', pregnant_mesh(W1), (-2.05, 4.8, 0), YAW, src=W1)],
  [fig('Gen2_Woman', bpy.data.objects[W1].data, (-3.55, 4.8, 0), YAW, src=W1), fig('Gen2_Kid', KO.data, (-3.12, 4.72, 0), YAW, 0.92, KID_FIX)],
  [fig('Gen3_Man', bpy.data.objects[S1].data, (-4.55, 4.8, 0), YAW, src=S1)],
  [fig('Gen4_Man', bpy.data.objects[S1].data, (-6.05, 4.8, 0), YAW, src=S1), fig('Gen4_Kid', KT.data, (-5.6, 4.72, 0), YAW, 1.18, KID_FIX)],
  [fig('Gen5_Woman', bpy.data.objects[W2].data, (-7.3, 4.8, 0), YAW, src=W2)],
  [fig('Gen6_Woman', bpy.data.objects[W2].data, (-8.55, 4.8, 0), YAW, src=W2), fig('Gen6_Kid', KO.data, (-8.12, 4.72, 0), YAW, 0.92, KID_FIX)],
]
# neon OWN-OUTLINE highlight (client rule): each figure's own materials get a silhouette rim emission (Layer Weight
# facing, sharp), cyan, keyed 0 -> 1 -> 0 over ~0.3 s while the VO names that generation. Colours otherwise unchanged.
VO = [(1734, 1830), (1839, 1876), (1877, 1916), (1917, 1976), (1977, 2050), (2083, 2216)]
for g, objs in enumerate(G):
    a, b = VO[g]
    for o in objs:
        for sl in o.material_slots:
            if not sl.material: continue
            m = sl.material.copy(); m.name = f'{sl.material.name}_G{g + 1}'
            sl.link = 'OBJECT'; sl.material = m
            nt = m.node_tree; N = nt.nodes; L = nt.links
            out = next(n for n in N if n.type == 'OUTPUT_MATERIAL' and n.is_active_output)
            if not out.inputs['Surface'].links: continue
            src = out.inputs['Surface'].links[0].from_socket
            lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
            pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 3.0
            fd = N.new('ShaderNodeValue'); fd.name = 'GlowFade'
            mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
            st = N.new('ShaderNodeMath'); st.operation = 'MULTIPLY'; st.inputs[1].default_value = 12.0
            em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (0.05, 1.0, 0.95, 1)
            ad = N.new('ShaderNodeAddShader')
            L.new(lw.outputs['Facing'], pw.inputs[0]); L.new(pw.outputs[0], mul.inputs[0]); L.new(fd.outputs[0], mul.inputs[1])
            L.new(mul.outputs[0], st.inputs[0]); L.new(st.outputs[0], em.inputs['Strength'])
            L.new(src, ad.inputs[0]); L.new(em.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], out.inputs['Surface'])
            sk = fd.outputs[0]
            for f, v in ((1, 0.0), (a - 1, 0.0), (a + 17, 1.0), (b - 17, 1.0), (b + 1, 0.0)):
                sk.default_value = v; sk.keyframe_insert('default_value', frame=f)
print('GEN figures', sum(len(x) for x in G))
