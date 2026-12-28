"""FIC-004 v205 (client rules Dec 28):
 - no 'DA KRAS FILMS' title anywhere -> the etched logo on the LETHE room glass is removed;
 - no circles/rings/boxes as highlights -> the glowing platform ring + disc, the red aura cylinder, the lime plate boxes and the
   star outlines (the VO never names the star) are removed; the one highlight is MAIN's OWN silhouette: a red neon rim glow
   (original colours kept) while the VO says "the father / is the recipient again" (f3037-3162), fading 0.3 s.
Prints the film frames where it was in the camera view (to re-render only those).  blender -b v204.blend --python fix_v205.py -- OUT.blend"""
import bpy, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector as V
OUT = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene; cam = sc.camera; OB = bpy.data.objects
def seen_ranges(objs, cond=lambda f: True):
    seen = []
    for f in range(sc.frame_start, sc.frame_end + 1):
        sc.frame_set(f)
        if not cond(f): continue
        for o in objs:
            if o.hide_render: continue
            pts = [w2c(sc, cam, o.matrix_world @ V(c)) for c in o.bound_box]
            if any(p.z > 0 for p in pts) and max(p.x for p in pts) > 0 and min(p.x for p in pts) < 1 and max(p.y for p in pts) > 0 and min(p.y for p in pts) < 1:
                seen.append(f); break
    rng = []
    for f in seen:
        if rng and f - rng[-1][1] <= 2: rng[-1][1] = f
        else: rng.append([f, f])
    return rng
lg = OB['DaKrasEtch']; print('LOGO_SEEN', seen_ranges([lg])); bpy.data.objects.remove(lg)
# highlight devices to remove
dev = [o for o in OB if o.name.startswith('PlateLime') or o.name.endswith('_OL') or o.name == 'Aura']
print('DEVICES', [o.name for o in dev]); print('DEVICES_SEEN', seen_ranges(dev))
for o in dev: bpy.data.objects.remove(o)
# platform ring + disc: emission off for the whole film
def emis(mn): return bpy.data.materials[mn].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
ringobjs = [o for o in OB if o.type == 'MESH' and any(m and m.name in ('FloorRingM', 'RingDiscM') for m in o.data.materials)]
print('RING_OBJS', [o.name for o in ringobjs])
print('RING_GLOW_SEEN', seen_ranges(ringobjs, lambda f: emis('FloorRingM').default_value > 0.05 or emis('RingDiscM').default_value > 0.05))
for mn in ('FloorRingM', 'RingDiscM'):
    m = bpy.data.materials[mn]; ad = m.node_tree.animation_data
    if ad and ad.action:
        from hlib import iter_fcurves
        for fc in list(iter_fcurves(ad.action)):
            if 'Emission Strength' in fc.data_path or 'inputs[28]' in fc.data_path or 'inputs[27]' in fc.data_path:
                for k in fc.keyframe_points: k.co.y = 0.0; k.handle_left.y = 0.0; k.handle_right.y = 0.0
                fc.update()
    emis(mn).default_value = 0.0
# MAIN's own silhouette: red neon rim glow while the VO names him (keeps his colours)
A, B, FADE = 3037, 3162, 18
mats = {m for o in OB if o.type == 'MESH' and o.parent and o.parent.name == 'Main_Rig' and not any(k in o.name for k in ('Teeth', 'Tongue', 'MouthBag', 'Eye'))
        for m in o.data.materials if m and m.use_nodes}
for m in mats:
    N = m.node_tree.nodes; L = m.node_tree.links; out = next(n for n in N if n.type == 'OUTPUT_MATERIAL' and n.is_active_output)
    if not out.inputs['Surface'].links: continue
    src = out.inputs['Surface'].links[0].from_socket
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.3
    pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.2; L.new(lw.outputs['Facing'], pw.inputs[0])
    rv = N.new('ShaderNodeValue'); rv.name = 'RIM'; rv.outputs[0].default_value = 0.0
    mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L.new(pw.outputs[0], mu.inputs[0]); L.new(rv.outputs[0], mu.inputs[1])
    em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (1.0, 0.06, 0.09, 1.0); L.new(mu.outputs[0], em.inputs['Strength'])
    ad_ = N.new('ShaderNodeAddShader'); L.new(src, ad_.inputs[0]); L.new(em.outputs[0], ad_.inputs[1]); L.new(ad_.outputs[0], out.inputs['Surface'])
    for f, v in ((1, 0.0), (A, 0.0), (A + FADE, 9.0), (B, 9.0), (B + FADE, 0.0)):
        rv.outputs[0].default_value = v; rv.outputs[0].keyframe_insert('default_value', frame=f)
print('RIM_MATS', len(mats))
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print('SAVED')
