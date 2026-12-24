"""Cast for v201: LEAD (Grafter as-is), DOUBLE (suit), supporting rigs (shaven, other hair, per-role clothes), and
baked static extras (posed rig snapshots, decimated, per-object colours) for crowds and soft backgrounds."""
import bpy, math, random
from mathutils import Vector, Matrix, Euler
from hlib import srgb, coll, link_to
import char as CH, wardrobe, hairfix

def _objattr(N, name):
    a = N.new('ShaderNodeAttribute'); a.attribute_type = 'OBJECT'; a.attribute_name = name; return a

def support_materials(prefix):
    """Turn a rig copy's materials into per-object-driven ones: shirt colour ['shirtcol'], trouser colour ['pantcol'],
    hair value ['hairval'] + hue ['hairhue'], shaven ['shaven'] (moustache/brow pixels -> skin), skin tone ['skinmul']."""
    M = {m.name: m for m in bpy.data.materials if m.name.startswith(prefix)}
    sh = M[prefix + 'Shirt']; N = sh.node_tree.nodes; L = sh.node_tree.links
    for n in N:
        if n.type == 'GROUP' and n.node_tree and n.node_tree.name.startswith('ShirtSwap'):
            n.inputs['Use Original'].default_value = 0.0
            L.new(_objattr(N, 'shirtcol').outputs['Color'], n.inputs['Shirt Colour'])
    tr = M[prefix + 'Trousers']; N = tr.node_tree.nodes; L = tr.node_tree.links; P = N['Principled BSDF']
    src = P.inputs['Base Color'].links[0].from_socket
    bw = N.new('ShaderNodeRGBToBW'); L.new(src, bw.inputs[0])
    mr = N.new('ShaderNodeMapRange'); L.new(bw.outputs[0], mr.inputs['Value']); mr.inputs['From Max'].default_value = 0.55
    mr.inputs['To Min'].default_value = 0.75; mr.inputs['To Max'].default_value = 1.1
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
    L.new(_objattr(N, 'pantcol').outputs['Color'], mx.inputs[6]); L.new(mr.outputs['Result'], mx.inputs[7]); L.new(mx.outputs[2], P.inputs['Base Color'])
    hm = M[prefix + 'Hair']; N = hm.node_tree.nodes; L = hm.node_tree.links; P = N['Principled BSDF']
    src = P.inputs['Base Color'].links[0].from_socket
    hs = N.new('ShaderNodeHueSaturation'); L.new(src, hs.inputs['Color'])
    L.new(_objattr(N, 'hairval').outputs['Fac'], hs.inputs['Value']); L.new(_objattr(N, 'hairhue').outputs['Fac'], hs.inputs['Hue'])
    L.new(hs.outputs['Color'], P.inputs['Base Color'])
    sk = M[prefix + 'Skin']; N = sk.node_tree.nodes; L = sk.node_tree.links; P = N['Principled BSDF']
    src = P.inputs['Base Color'].links[0].from_socket
    bw = N.new('ShaderNodeRGBToBW'); L.new(N['TEX_color'].outputs['Color'], bw.inputs[0])
    mr = N.new('ShaderNodeMapRange'); L.new(bw.outputs[0], mr.inputs['Value']); mr.inputs['From Min'].default_value = 0.12; mr.inputs['From Max'].default_value = 0.25
    mr.inputs['To Min'].default_value = 1.0; mr.inputs['To Max'].default_value = 0.0
    mf = N.new('ShaderNodeMath'); mf.operation = 'MULTIPLY'; L.new(mr.outputs['Result'], mf.inputs[0]); L.new(_objattr(N, 'shaven').outputs['Fac'], mf.inputs[1])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(mf.outputs[0], mx.inputs['Factor']); L.new(src, mx.inputs[6]); mx.inputs[7].default_value = (*srgb('#C99A84'), 1)
    tone = N.new('ShaderNodeMix'); tone.data_type = 'RGBA'; tone.blend_type = 'MULTIPLY'; tone.inputs['Factor'].default_value = 1.0
    L.new(mx.outputs[2], tone.inputs[6]); L.new(_objattr(N, 'skinmul').outputs['Color'], tone.inputs[7]); L.new(tone.outputs[2], P.inputs['Base Color'])
    return M

def set_look(objs, shirt='#FFFFFF', pants='#333333', hairval=1.0, hairhue=0.5, shaven=1.0, skin='#FFFFFF', frame=None):
    for o in objs:
        if o.type != 'MESH': continue
        o['shirtcol'] = [*srgb(shirt), 1.0]; o['pantcol'] = [*srgb(pants), 1.0]; o['hairval'] = hairval; o['hairhue'] = hairhue
        o['shaven'] = shaven; o['skinmul'] = [*srgb(skin), 1.0]
        if frame is not None:
            for k in ('shirtcol', 'pantcol', 'hairval', 'hairhue', 'shaven', 'skinmul'):
                o.keyframe_insert(f'["{k}"]', frame=frame)
                for fc in (o.animation_data.action.fcurves if hasattr(o.animation_data.action, 'fcurves') else []):
                    pass

LOOKS = {
    'emp': dict(shirt='#F2F4F6', pants='#23262D', hairval=0.55, hairhue=0.5, shaven=1.0, skin='#E9D2C2'),
    'guard': dict(shirt='#1D2A44', pants='#151A26', hairval=0.35, hairhue=0.5, shaven=1.0, skin='#C9A58E'),
    'friend': dict(shirt='#3D7A5A', pants='#3B4A62', hairval=2.2, hairhue=0.56, shaven=1.0, skin='#FFE3D2'),
    'streetman': dict(shirt='#7A2E2E', pants='#4A4038', hairval=0.25, hairhue=0.5, shaven=1.0, skin='#B98B70'),
    'teller': dict(shirt='#DDE4EA', pants='#2B2F38', hairval=2.5, hairhue=0.55, shaven=1.0, skin='#FFE6D6'),
    'stranger': dict(shirt='#3A5C8A', pants='#2F3440', hairval=2.8, hairhue=0.56, shaven=1.0, skin='#F2D6C4'),
}
EXTRA_SHIRTS = ['#3E5C76', '#8C3B3B', '#2F6B4F', '#C7B9A6', '#5A4A7A', '#D9D4CC', '#1F1F24', '#7A6A3A', '#2D4F7C', '#A65E3B', '#4B5D5A', '#E0C9A6']
EXTRA_PANTS = ['#26292F', '#3A4A63', '#5B5246', '#1C1E22', '#6B6457', '#2E3440']

def duplicate_rig(coll_main, name):
    """copy every object of the Main collection (rig + meshes) with remapped armature; materials shared."""
    c = bpy.data.collections.new(name); mp = {}
    for o in coll_main.objects:
        n = o.copy()
        if o.data: n.data = o.data.copy() if o.type == 'MESH' or o.type == 'ARMATURE' else o.data
        n.name = name + '_' + o.name.split('_', 1)[-1]; c.objects.link(n); mp[o] = n
    for o, n in mp.items():
        if o.parent in mp: n.parent = mp[o.parent]
        for md in n.modifiers:
            if md.type == 'ARMATURE' and md.object in mp: md.object = mp[md.object]
        if n.type == 'ARMATURE':
            for pb in n.pose.bones:
                for cn in pb.constraints:
                    if hasattr(cn, 'target') and cn.target in mp: cn.target = mp[cn.target]
    rig = next(n for n in mp.values() if n.type == 'ARMATURE')
    return c, rig, mp

def bake_pose(rig, meshes, name, coll_, decimate=0.3):
    """snapshot the evaluated meshes of a posed rig into one static mesh object (materials kept), decimated."""
    dg = bpy.context.evaluated_depsgraph_get(); parts = []
    for o in meshes:
        if o.type != 'MESH' or o.hide_render: continue
        if any(k in o.name for k in ('Teeth', 'Tongue', 'MouthBag')): continue
        oe = o.evaluated_get(dg); me = bpy.data.meshes.new_from_object(oe, preserve_all_data_layers=True, depsgraph=dg)
        me.transform(o.matrix_world); p = bpy.data.objects.new(name + '_p', me); coll_.objects.link(p); parts.append(p)
        for i, s in enumerate(o.material_slots):
            if i < len(p.material_slots): p.material_slots[i].material = s.material
        if 'Eye' in o.name:
            # the eye shader builds the iris from object coordinates, which break once joined into the body (blank white
            # eyes on every extra): snapshots get a plain dark eye
            em = bpy.data.materials.get('ExtraEye')
            if em is None:
                em = bpy.data.materials.new('ExtraEye'); em.use_nodes = True; P_ = em.node_tree.nodes['Principled BSDF']
                P_.inputs['Base Color'].default_value = (0.045, 0.028, 0.018, 1); P_.inputs['Roughness'].default_value = 0.15
            for s_ in p.material_slots: s_.material = em
    # one UV layer name for every part before the join: parts whose layer names differ (eyes 'UV_map_01' vs body 'UVMap')
    # lost their UVs in the join -> the eyes sampled the texture's white corner (blank white eyes on every extra)
    for p in parts:
        uvs = p.data.uv_layers
        if not len(uvs): continue
        act = next((u for u in uvs if u.active_render), uvs.active)
        for u in list(uvs):
            if u is not act: uvs.remove(u)
        uvs[0].name = 'UVMap'
    bpy.ops.object.select_all(action='DESELECT')
    for p in parts: p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join(); ob = bpy.context.view_layer.objects.active; ob.name = name
    if decimate < 1.0:
        d = ob.modifiers.new('Dec', 'DECIMATE'); d.ratio = decimate; bpy.ops.object.modifier_apply(modifier='Dec')
    # origin to the feet (rig root position)
    root = rig.matrix_world.translation.copy(); ob.data.transform(Matrix.Translation(-Vector((root.x, root.y, 0)))); ob.location = (0, 0, 0)
    return ob
