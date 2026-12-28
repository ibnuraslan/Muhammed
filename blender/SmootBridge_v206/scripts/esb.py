# exec'd from film_props.py (v206, director audit): the real Empire State Building replaces the generic deco tower.
# Massing after the 1931 building: 5-storey podium, setbacks at floors 6, 21, 25 and 30, the shaft with recessed corners to the
# 72nd floor, the 72-85 step-backs, the 86th-floor terrace, the octagonal mooring mast with its four wing buttresses, the
# 102nd-floor cap and the broadcast antenna. Total 443.2 m, scaled to TOWER_H. Limestone piers, window columns with aluminium spandrels.
import bmesh as _bm
_old = bpy.data.objects.get('DecoTower')
_TP = V(INFO['TOWER_P']); _S = INFO['TOWER_H'] / 443.2
if _old: bpy.data.objects.remove(_old, do_unlink=True)
_b = _bm.new()
def _box(cx, cy, z0, z1, w, d, mat=0):
    r = _bm.ops.create_cube(_b, size=1.0)
    for v in r['verts']:
        v.co.x = cx + v.co.x * w; v.co.y = cy + v.co.y * d; v.co.z = z0 + (v.co.z + 0.5) * (z1 - z0)
    for f in {f for v in r['verts'] for f in v.link_faces}: f.material_index = mat
def _prism(n, z0, z1, r0, r1, mat=0, rot=0.0):
    bot = [_b.verts.new((r0 * math.cos(rot + 2 * math.pi * i / n), r0 * math.sin(rot + 2 * math.pi * i / n), z0)) for i in range(n)]
    top = [_b.verts.new((r1 * math.cos(rot + 2 * math.pi * i / n), r1 * math.sin(rot + 2 * math.pi * i / n), z1)) for i in range(n)]
    fs = [_b.faces.new((bot[i], bot[(i + 1) % n], top[(i + 1) % n], top[i])) for i in range(n)]
    fs.append(_b.faces.new(list(reversed(bot)))); fs.append(_b.faces.new(top))
    for f in fs: f.material_index = mat
def _shaft(z0, z1, w, d, notch):          # cross plan: recessed corners (the shaft's chamfered silhouette)
    _box(0, 0, z0, z1, w, d - 2 * notch); _box(0, 0, z0, z1, w - 2 * notch, d)
_box(0, 0, 0, 25, 128, 57)                 # podium, floors 1-5
_shaft(25, 82, 96, 50, 5)                  # floors 6-20
_shaft(82, 96, 86, 46, 5)                  # 21-24
_shaft(96, 116, 78, 42, 5)                 # 25-29
_shaft(116, 288, 66, 40, 6)                # the main shaft, floors 30-72
_box(0, 0, 116, 288, 30, 46)               # the shallow central bays that read as the vertical "spine"
_shaft(288, 304, 54, 34, 5)                # 72-78
_shaft(304, 314, 44, 30, 4)                # 79-81
_box(0, 0, 314, 322, 38, 26)               # 82-85
_box(0, 0, 322, 326, 32, 22, 1)            # 86th-floor observatory parapet
_prism(8, 326, 352, 11.0, 9.2, 1, math.pi / 8)     # mooring mast, lower drum
for a_ in range(4):                        # the four wing buttresses at the mast's foot
    aa = math.pi / 2 * a_; cx_, cy_ = 9.5 * math.cos(aa), 9.5 * math.sin(aa)
    _box(cx_, cy_, 326, 346, 5.0 if a_ % 2 == 0 else 2.2, 2.2 if a_ % 2 == 0 else 5.0, 1)
_prism(8, 352, 368, 9.2, 7.0, 1, math.pi / 8)      # upper drum (the lit crown)
_prism(8, 368, 373, 7.0, 6.2, 1, math.pi / 8)      # 102nd floor
_prism(8, 373, 381, 6.2, 2.4, 1, math.pi / 8)      # cap
_prism(12, 381, 395, 1.9, 1.5, 2)                  # antenna base
_prism(12, 395, 398, 2.6, 2.6, 2)                  # service ring
_prism(12, 398, 443.2, 1.2, 0.18, 2)               # antenna mast
_me = bpy.data.meshes.new('ESB'); _b.to_mesh(_me); _b.free()
for p_ in _me.polygons: p_.use_smooth = False
def _esb_mat():
    m = bpy.data.materials.new('esb_facade'); m.use_nodes = True; nt = m.node_tree; n = nt.nodes; l = nt.links
    bs = n['Principled BSDF']; tc = n.new('ShaderNodeTexCoord'); gm = n.new('ShaderNodeNewGeometry')
    sp = n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Object'], sp.inputs[0])
    sn = n.new('ShaderNodeSeparateXYZ'); l.new(gm.outputs['Normal'], sn.inputs[0])
    def M_(op, a, b=None, v=None):
        k = n.new('ShaderNodeMath'); k.operation = op
        (l.new(a, k.inputs[0]) if not isinstance(a, float) else setattr(k.inputs[0], 'default_value', a))
        if b is not None: (l.new(b, k.inputs[1]) if not isinstance(b, float) else setattr(k.inputs[1], 'default_value', b))
        return k.outputs[0]
    # world normal is rotated 15 deg with the object: use the object-space normal via a vector transform
    vt = n.new('ShaderNodeVectorTransform'); vt.vector_type = 'NORMAL'; vt.convert_from = 'WORLD'; vt.convert_to = 'OBJECT'
    l.new(gm.outputs['Normal'], vt.inputs[0]); l.new(vt.outputs[0], sn.inputs[0])
    ax = M_('ABSOLUTE', sn.outputs['X']); az = M_('ABSOLUTE', sn.outputs['Z'])
    facex = M_('GREATER_THAN', ax, 0.5)                                   # wall facing +-X: run the columns along object Y
    u = M_('ADD', M_('MULTIPLY', facex, sp.outputs['Y']), M_('MULTIPLY', M_('SUBTRACT', 1.0, facex), sp.outputs['X']))
    col = M_('GREATER_THAN', M_('FRACT', M_('DIVIDE', u, 1.6 / _S)), 0.42)  # window column (dark) vs limestone pier
    flr = M_('GREATER_THAN', M_('FRACT', M_('DIVIDE', sp.outputs['Z'], 3.9 / _S)), 0.30)   # window vs aluminium spandrel
    wall = M_('LESS_THAN', az, 0.5)
    win = M_('MULTIPLY', M_('MULTIPLY', col, flr), wall); spd = M_('MULTIPLY', M_('MULTIPLY', col, M_('SUBTRACT', 1.0, flr)), wall)
    lime = n.new('ShaderNodeRGB'); lime.outputs[0].default_value = (0.74, 0.70, 0.62, 1)
    glass = n.new('ShaderNodeRGB'); glass.outputs[0].default_value = (0.16, 0.19, 0.23, 1)
    alu = n.new('ShaderNodeRGB'); alu.outputs[0].default_value = (0.52, 0.53, 0.55, 1)
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.08; l.new(tc.outputs['Object'], nz.inputs['Vector'])
    st = n.new('ShaderNodeMix'); st.data_type = 'RGBA'; st.blend_type = 'MULTIPLY'; st.inputs[0].default_value = 0.18
    l.new(lime.outputs[0], st.inputs[6]); l.new(nz.outputs['Color'], st.inputs[7])
    m1 = n.new('ShaderNodeMix'); m1.data_type = 'RGBA'; l.new(spd, m1.inputs[0]); l.new(st.outputs[2], m1.inputs[6]); l.new(alu.outputs[0], m1.inputs[7])
    m2 = n.new('ShaderNodeMix'); m2.data_type = 'RGBA'; l.new(win, m2.inputs[0]); l.new(m1.outputs[2], m2.inputs[6]); l.new(glass.outputs[0], m2.inputs[7])
    l.new(m2.outputs[2], bs.inputs['Base Color'])
    rf = n.new('ShaderNodeMapRange'); l.new(win, rf.inputs[0]); rf.inputs[3].default_value = 0.75; rf.inputs[4].default_value = 0.18
    l.new(rf.outputs[0], bs.inputs['Roughness'])
    return m
def _plain(nm, rgb, rough, metal=0.0):
    m = bpy.data.materials.new(nm); m.use_nodes = True; b_ = m.node_tree.nodes['Principled BSDF']
    b_.inputs['Base Color'].default_value = (*rgb, 1); b_.inputs['Roughness'].default_value = rough; b_.inputs['Metallic'].default_value = metal
    return m
_me.materials.append(_esb_mat()); _me.materials.append(_plain('esb_crown', (0.80, 0.78, 0.72), 0.45, 0.15)); _me.materials.append(_plain('esb_antenna', (0.55, 0.56, 0.58), 0.35, 0.8))
esb = bpy.data.objects.new('DecoTower', _me)
_cfar = bpy.data.collections.get('SET_far') or sc.collection
_cfar.objects.link(esb)
esb.location = _TP; esb.rotation_euler = (0, 0, math.radians(15)); esb.scale = (_S, _S, _S)
print('ESB_BUILT', len(_me.polygons), flush=True)
