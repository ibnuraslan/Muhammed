"""Judge costume on the rigged OLDER (rig_support.py output): remove the baked flat cap (texture-classified brown cap pixels
above the brows + everything above the crown), cover the skull with a combed-back white hair cap skinned to the Head bone,
and add a black judge's robe = an offset shell of the upper body (same weights), sleeves to the wrist, with a white collar band.
blender -b older_rig.blend --python judge_fix.py -- OUT.blend"""
import bpy, bmesh, sys, math, colorsys
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from hairfix import _strands
OUT = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene
body = bpy.data.objects['Judge_Body']; rig = bpy.data.objects['Judge_Rig']
me = body.data
mat = me.materials[0]
img = [n for n in mat.node_tree.nodes if n.type == 'TEX_IMAGE' and 'basecolor' in n.image.name.lower()]
img = img[0].image if img else [n for n in mat.node_tree.nodes if n.type == 'TEX_IMAGE'][0].image
W, H = img.size
px = np.empty(W * H * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(H, W, 4)
uv = me.uv_layers.active.data
vcol = {}
for p in me.polygons:
    for li in p.loop_indices:
        vi = me.loops[li].vertex_index
        if vi in vcol: continue
        u, v = uv[li].uv; x = min(W - 1, max(0, int(u % 1.0 * W))); y = min(H - 1, max(0, int(v % 1.0 * H)))
        vcol[vi] = px[y, x, :3]
# head bone region: verts with Head weight dominant
gi = body.vertex_groups['mixamorig:Head'].index
def hw(v):
    for g in v.groups:
        if g.group == gi: return g.weight
    return 0.0
zs = [v.co.z for v in me.vertices]; ZT = max(zs)
def hsv(vi):
    r, g, b = [float(c) for c in vcol.get(vi, (1, 1, 1))]     # byte image pixels are the stored sRGB values
    return colorsys.rgb_to_hsv(r, g, b)
cap = set()
for v in me.vertices:
    if v.co.z < ZT - 0.2 or hw(v) < 0.5: continue
    h, s_, val = hsv(v.index)
    if (0.05 < val < 0.6 and s_ > 0.12 and (h < 0.17 or h > 0.95) and v.co.z > ZT - 0.13) or v.co.z > ZT - 0.05: cap.add(v.index)
print('cap verts', len(cap), 'ZT', ZT)
# the flat cap becomes a black felt cap (a judge's black cap): faces of cap verts get their own material, original normal map kept
felt = mat.copy(); felt.name = 'Judge_BlackCap'; Nf = felt.node_tree.nodes; Pf = Nf['Principled BSDF']
for l in list(Pf.inputs['Base Color'].links): felt.node_tree.links.remove(l)
Pf.inputs['Base Color'].default_value = (0.018, 0.018, 0.022, 1)
for l in list(Pf.inputs['Roughness'].links): felt.node_tree.links.remove(l)
Pf.inputs['Roughness'].default_value = 0.75; Pf.inputs['Sheen Weight'].default_value = 0.5
for l in list(Pf.inputs['Metallic'].links): felt.node_tree.links.remove(l)
Pf.inputs['Metallic'].default_value = 0.0
me.materials.append(felt); fi = len(me.materials) - 1
n = 0
for p in me.polygons:
    if sum(1 for vi in p.vertices if vi in cap) >= 2: p.material_index = fi; n += 1
print('cap faces', n)
# ---- robe shell: upper-body verts (spine/shoulder/arm/forearm dominant), offset outward
REG = ('Spine', 'Shoulder', 'Arm', 'ForeArm', 'Hips')
names = {g.index: g.name.replace('mixamorig:', '') for g in body.vertex_groups}
def dom(v):
    best = max(v.groups, key=lambda g: g.weight, default=None)
    return names.get(best.group, '') if best else ''
keep = set()
for v in me.vertices:
    d = dom(v)
    if v.co.z < 0.78: continue
    if 'Hand' in d or 'Head' in d: continue
    if d.startswith('Neck'): continue
    if v.co.x > 0.02 and abs(v.co.y) < 0.035 + 0.09 * max(0.0, min(1.0, (v.co.z - 1.05) / 0.35)) and v.co.z > 1.0: continue   # V opening: scarf + shirt show
    if any(d.endswith(r) or d.startswith(r) or r in d for r in REG): keep.add(v.index)
robe = body.copy(); robe.data = me.copy(); robe.name = 'Judge_Robe'; body.users_collection[0].objects.link(robe)
for m in list(robe.modifiers): robe.modifiers.remove(m)
robe.parent = None; robe.matrix_world = body.matrix_world.copy()
bm = bmesh.new(); bm.from_mesh(robe.data)
kill = [f for f in bm.faces if not all(v.index in keep for v in f.verts)]
bmesh.ops.delete(bm, geom=kill, context='FACES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
bm.to_mesh(robe.data); bm.free()
for g in list(robe.vertex_groups): robe.vertex_groups.remove(g)
# watertight smooth shell: solidify outward then voxel remesh
bpy.context.view_layer.objects.active = robe
for o in bpy.context.scene.objects: o.select_set(o == robe)
so = robe.modifiers.new('So', 'SOLIDIFY'); so.thickness = 0.026; so.offset = 1.0
bpy.ops.object.modifier_apply(modifier='So')
rm = robe.modifiers.new('R', 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = 0.007; rm.use_smooth_shade = True
bpy.ops.object.modifier_apply(modifier='R')
sm = robe.modifiers.new('Sm', 'SMOOTH'); sm.iterations = 6; sm.factor = 0.6
bpy.ops.object.modifier_apply(modifier='Sm')
for g in body.vertex_groups: robe.vertex_groups.new(name=g.name)
dt = robe.modifiers.new('DT', 'DATA_TRANSFER'); dt.object = body; dt.use_vert_data = True
dt.data_types_verts = {'VGROUP_WEIGHTS'}; dt.vert_mapping = 'POLYINTERP_NEAREST'
dt.layers_vgroup_select_src = 'ALL'; dt.layers_vgroup_select_dst = 'NAME'
arm_m = body.modifiers.get('Armature'); arm_show = arm_m.show_viewport; arm_m.show_viewport = False
bpy.context.view_layer.update()
bpy.ops.object.modifier_apply(modifier='DT')
arm_m.show_viewport = arm_show
bpy.ops.object.vertex_group_normalize_all(lock_active=False)
robe.parent = rig; robe.matrix_parent_inverse = rig.matrix_world.inverted()
robe.modifiers.new('Armature', 'ARMATURE').object = rig
robe.data.materials.clear()
rmat = bpy.data.materials.new('Judge_RobeMat'); rmat.use_nodes = True; N = rmat.node_tree.nodes; L = rmat.node_tree.links
Pr = N['Principled BSDF']; Pr.inputs['Base Color'].default_value = (0.012, 0.012, 0.016, 1); Pr.inputs['Roughness'].default_value = 0.42
Pr.inputs['Sheen Weight'].default_value = 0.25; Pr.inputs['Sheen Tint'].default_value = (0.4, 0.45, 0.6, 1); Pr.inputs['Specular IOR Level'].default_value = 0.5
tc = N.new('ShaderNodeTexCoord'); wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'Z'
wv.inputs['Scale'].default_value = 9.0; wv.inputs['Distortion'].default_value = 3.0; L.new(tc.outputs['Object'], wv.inputs['Vector'])
bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.25; L.new(wv.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], Pr.inputs['Normal'])
robe.data.materials.append(rmat)

print('robe faces', len(robe.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('JUDGE_SAVED', OUT)
