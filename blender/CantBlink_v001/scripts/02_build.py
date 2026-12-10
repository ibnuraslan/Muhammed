"""C25 CantBlink: build the whole film (sets, characters, anatomy cutaway, sling, camera).

blender -b --python 02_build.py -- out.blend
"""
import bpy, sys, os, math, random
from mathutils import Vector, Matrix, Euler
sys.path.insert(0, os.path.dirname(__file__))
import charlib as C
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
exec(open(os.path.join(REPO, 'blender/pipeline/anim_lib.py')).read())
exec(open(os.path.join(REPO, 'blender/pipeline/hand_poses.py')).read())
out = sys.argv[sys.argv.index('--') + 1]
R_ = math.radians
random.seed(25)

for ob in list(bpy.data.objects): bpy.data.objects.remove(ob, do_unlink=True)
sc = bpy.context.scene
FPS = 60
sc.render.fps = FPS
# ---------------------------------------------------------------- beat table (blocking at 2.4 w/s from 0.3 s)
WORDS = [15, 6, 11, 17, 12, 10, 15, 16, 15]
B = []; t = 0.3
for w in WORDS:
    B.append(1 + round(t * FPS)); t += w / 2.4
B.append(1 + round(t * FPS))
END = B[-1] + 40
sc.frame_start, sc.frame_end = 1, END
print('BEATS', B, 'END', END)

# ---------------------------------------------------------------- material helpers
def mat(name, col, rough=0.5, metal=0.0, emit=None, estr=0.0, noise=None, alpha=1.0, coat=0.0, sss=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; p = nt.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*col, 1)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    p.inputs['Coat Weight'].default_value = coat
    if sss:
        p.inputs['Subsurface Weight'].default_value = sss
    if emit:
        p.inputs['Emission Color'].default_value = (*emit, 1); p.inputs['Emission Strength'].default_value = estr
    if noise:  # subtle texture so nothing is a flat colour: (scale, contrast, bump)
        tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = noise[0]; nz.inputs['Detail'].default_value = 6
        nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        ramp = nt.nodes.new('ShaderNodeValToRGB')
        c0 = Vector(col) * (1 - noise[1]); c1 = Vector(col) * (1 + noise[1] * 0.5)
        ramp.color_ramp.elements[0].color = (*c0, 1); ramp.color_ramp.elements[1].color = (*[min(1, x) for x in c1], 1)
        nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], p.inputs['Base Color'])
        if noise[2]:
            bm = nt.nodes.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = noise[2]
            bm.inputs['Distance'].default_value = 0.01
            nt.links.new(nz.outputs['Fac'], bm.inputs['Height']); nt.links.new(bm.outputs['Normal'], p.inputs['Normal'])
    if alpha < 1:
        p.inputs['Alpha'].default_value = alpha
    return m

def obj(name, mesh_fn, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), m=None, **kw):
    mesh_fn(location=loc, rotation=rot, **kw)
    o = bpy.context.active_object; o.name = name; o.scale = scale
    if m: o.data.materials.append(m)
    return o

def box(name, loc, dims, m, bevel=0.01):
    o = obj(name, bpy.ops.mesh.primitive_cube_add, loc=loc, size=1, m=m)
    o.scale = dims
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        bv = o.modifiers.new('bev', 'BEVEL'); bv.width = bevel; bv.segments = 3
    return o

def light(name, kind, loc, target, energy, col=(1, 1, 1), size=0.5, spot=None):
    L = bpy.data.objects.new(name, bpy.data.lights.new(name, kind)); sc.collection.objects.link(L)
    L.location = loc; L.data.energy = energy; L.data.color = col
    if kind == 'AREA': L.data.size = size
    if kind in ('POINT', 'SPOT'): L.data.shadow_soft_size = size
    if spot: L.data.spot_size = R_(spot)
    d = Vector(target) - Vector(loc); L.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return L

def logo_plane(name, loc, rot, width, white=True, parent=None):
    fn = 'DaKrasFilms_logo_white.png' if white else 'DaKrasFilms_logo_dark.png'
    img = bpy.data.images.load(os.path.join(REPO, 'blender/assets/brand', fn))
    m = bpy.data.materials.new(name + 'M'); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img
    nt.links.new(tx.outputs['Color'], p.inputs['Base Color']); nt.links.new(tx.outputs['Alpha'], p.inputs['Alpha'])
    p.inputs['Roughness'].default_value = 0.4
    o = obj(name, bpy.ops.mesh.primitive_plane_add, loc=loc, rot=rot, size=1, m=m)
    o.scale = (width, width * 414 / 967, 1)
    if parent:
        mw = o.matrix_world.copy(); o.parent = parent; o.matrix_world = mw
    return o

# ---------------------------------------------------------------- character helpers
def tint(objs, part, col, rough=None, mult=True, fabric=False):
    for o in objs:
        if part not in o.name or o.type != 'MESH': continue
        for sl in o.material_slots:
            m = sl.material
            if not m: continue
            m = m.copy(); sl.material = m
            nt = m.node_tree
            for n in list(nt.nodes):
                if n.type == 'BSDF_PRINCIPLED':
                    bc = n.inputs['Base Color']
                    if bc.is_linked and mult:
                        src = bc.links[0].from_socket
                        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
                        mx.inputs['Factor'].default_value = 1.0; mx.inputs[7].default_value = (*col, 1)
                        nt.links.new(src, mx.inputs[6]); nt.links.new(mx.outputs[2], bc)
                    else:
                        if bc.is_linked: nt.links.remove(bc.links[0])
                        bc.default_value = (*col, 1)
                        if fabric:  # woven fabric texture in a solid colour (no print, no logo)
                            tc = nt.nodes.new('ShaderNodeTexCoord'); wv = nt.nodes.new('ShaderNodeTexWave')
                            wv.wave_type = 'BANDS'; wv.inputs['Scale'].default_value = 260; wv.inputs['Distortion'].default_value = 1.5
                            nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 40
                            nt.links.new(tc.outputs['Object'], wv.inputs['Vector']); nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
                            mm = nt.nodes.new('ShaderNodeMath'); mm.operation = 'MULTIPLY_ADD'; mm.inputs[1].default_value = 0.5; mm.inputs[2].default_value = 0.0
                            nt.links.new(wv.outputs['Fac'], mm.inputs[0])
                            ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'ADD'
                            nt.links.new(mm.outputs[0], ad.inputs[0]); nt.links.new(nz.outputs['Fac'], ad.inputs[1])
                            ramp = nt.nodes.new('ShaderNodeValToRGB')
                            ramp.color_ramp.elements[0].position = 0.3; ramp.color_ramp.elements[1].position = 1.0
                            ramp.color_ramp.elements[0].color = (*[c * 0.7 for c in col], 1); ramp.color_ramp.elements[1].color = (*[min(1, c * 1.15) for c in col], 1)
                            nt.links.new(ad.outputs[0], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], bc)
                    if rough is not None and not n.inputs['Roughness'].is_linked:
                        n.inputs['Roughness'].default_value = rough
                elif n.type == 'GROUP' and n.node_tree:
                    # MPFB hair/skin groups expose colour inputs in some versions
                    for inp in n.inputs:
                        if inp.type == 'RGBA' and 'olor' in inp.name and not inp.is_linked:
                            inp.default_value = (*col, 1)

def P(rig, n): return rig.matrix_world @ rig.data.bones[n].head_local
def PT(rig, n): return rig.matrix_world @ rig.data.bones[n].tail_local

def relax_arms(rig, f, down=None, fwd=6, bend=14, side=('L', 'R')):
    """Arms from the MPFB A-pose to hanging relaxed with a slight elbow bend (armature space)."""
    R = Rig(rig)
    for s in side:
        hd = rig.data.bones['upperarm01.' + s].head_local; tl = rig.data.bones['lowerarm01.' + s].head_local
        v = (tl - hd).normalized(); cur = math.degrees(math.atan2(-v.z, abs(v.x)))  # below horizontal
        d = (down if down is not None else (85 - cur))
        sg = 1 if s == 'L' else -1
        R.key_rot('upperarm01.' + s, f, [('Y', sg * d), ('X', -fwd)])
        R.key_rot('lowerarm01.' + s, f, [('X', -bend)])
        apply_pose(rig, s, 'relaxed', f)

def aim(rig, bone, f, d):
    """Key `bone` so its axis points along armature-space direction d, given the parents already evaluated at f."""
    sc.frame_set(int(f)); bpy.context.view_layer.update()
    pb = rig.pose.bones[bone]; M = pb.matrix.copy()
    q = M.to_3x3().col[1].normalized().rotation_difference(Vector(d).normalized())
    R3 = q.to_matrix() @ M.to_3x3()
    pb.matrix = Matrix.Translation(M.translation) @ R3.to_4x4()
    bpy.context.view_layer.update()
    pb.keyframe_insert('rotation_quaternion', frame=f, group=bone)

def breathe(rig, f0, f1, amp=1.2, period=200, phase=0.0):
    R = Rig(rig)
    for f in range(f0, f1 + 1, 25):
        a = math.sin((f / period + phase) * 2 * math.pi)
        R.key_rot('spine03', f, [('X', amp * a)])
        R.key_rot('neck01', f, [('X', -amp * 0.5 * a), ('Z', amp * 0.6 * math.sin((f / (period * 1.7) + phase) * 2 * math.pi))])

def head_turn(rig, f, yaw=0, pitch=0, roll=0, bone='head'):
    Rig(rig).key_rot(bone, f, [('Z', yaw), ('X', pitch), ('Y', roll)])

def lids(rig, f, v, side=('L', 'R')): C.lids(rig, f, v, side)

SAD = {}   # rig name -> [(frame, sadness 0..1)]: inner brows up (sad), composed with every brow key
def sad_at(rig, f):
    ks = SAD.get(rig.name)
    if not ks: return 0.0
    if f <= ks[0][0]: return ks[0][1]
    for (f0, v0), (f1, v1) in zip(ks, ks[1:]):
        if f0 <= f <= f1: return v0 + (v1 - v0) * (f - f0) / max(1, f1 - f0)
    return ks[-1][1]

def brow(rig, f, mm, side=('L', 'R')):
    sd = sad_at(rig, f)
    for s in side:
        sg = 1 if s == 'L' else -1
        mm_ = mm * 1.3
        for b, v in (('oculi01.', Vector((-sg * sd * 0.001, 0, mm_ / 1000.0 + sd * 0.005))), ('oculi02.', Vector((0, 0, mm_ / 1000.0 - sd * 0.001)))):
            bn = rig.data.bones[b + s]
            loc = bn.matrix_local.to_3x3().inverted() @ v
            C.key_bone(rig, b + s, f, loc=tuple(loc))

def mouth(rig, f, smile=0.0, open_=0.0):
    """smile: +1 gentle smile (corners up/out, cheeks and lower lids lift), negative = sad corners down; open_: jaw degrees"""
    R = Rig(rig)
    R.key_rot('jaw', f, [('X', open_)])
    for s, sg in (('L', 1), ('R', -1)):
        for b, v in (('levator05.', (sg * 0.0045, 0.002, 0.005)), ('levator04.', (sg * 0.002, 0.001, 0.0025)),
                     ('levator03.', (0, -0.001, 0.0015)), ('oris07.', (sg * 0.002, 0, 0.0015)), ('oris03.', (sg * 0.002, 0, 0.002))):
            bn = rig.data.bones[b + s]
            loc = bn.matrix_local.to_3x3().inverted() @ (Vector(v) * smile)
            C.key_bone(rig, b + s, f, loc=tuple(loc))
        R.key_rot('orbicularis04.' + s, f, [('X', max(0.0, smile) * 4)])

def warm_skin(objs, col=(0.95, 0.6, 0.45), k=0.22):
    for o in objs:
        if not o.name.endswith('.body'): continue
        for sl in o.material_slots:
            m = sl.material
            if not m: continue
            for n in m.node_tree.nodes:
                if n.type == 'GROUP' and 'colorMixIn' in n.inputs:
                    n.inputs['colorMixIn'].default_value = (*col, 1); n.inputs['colorMixInStrength'].default_value = k

def strand_hair(objs, part):
    """Hair cards: fine strand bands along the card UV, anisotropic sheen, darker roots -> less 'helmet'."""
    for o in objs:
        if part not in o.name or o.type != 'MESH': continue
        for sl in o.material_slots:
            m = sl.material
            if not m: continue
            nt = m.node_tree
            pr = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED']
            if not pr: continue
            pr = pr[0]; bc = pr.inputs['Base Color']
            uv = nt.nodes.new('ShaderNodeUVMap')
            wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'
            wv.inputs['Scale'].default_value = 220; wv.inputs['Distortion'].default_value = 4; wv.inputs['Detail'].default_value = 2
            nt.links.new(uv.outputs['UV'], wv.inputs['Vector'])
            rp = nt.nodes.new('ShaderNodeValToRGB')
            rp.color_ramp.elements[0].color = (0.78, 0.78, 0.78, 1); rp.color_ramp.elements[1].color = (1.08, 1.08, 1.08, 1)
            nt.links.new(wv.outputs['Fac'], rp.inputs['Fac'])
            mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
            if bc.is_linked: nt.links.new(bc.links[0].from_socket, mx.inputs[6])
            else: mx.inputs[6].default_value = bc.default_value[:]
            nt.links.new(rp.outputs['Color'], mx.inputs[7]); nt.links.new(mx.outputs[2], bc)
            bmp = nt.nodes.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.12
            nt.links.new(wv.outputs['Fac'], bmp.inputs['Height'])
            if not pr.inputs['Normal'].is_linked: nt.links.new(bmp.outputs['Normal'], pr.inputs['Normal'])
            tg = nt.nodes.new('ShaderNodeTangent'); tg.direction_type = 'UV_MAP'
            if 'Specular Tangent' in pr.inputs: nt.links.new(tg.outputs['Tangent'], pr.inputs['Specular Tangent'])
            if 'Anisotropic' in pr.inputs: pr.inputs['Anisotropic'].default_value = 0.4
            if 'Specular IOR Level' in pr.inputs: pr.inputs['Specular IOR Level'].default_value = 0.25
            if not pr.inputs['Roughness'].is_linked: pr.inputs['Roughness'].default_value = 0.35
            pr.inputs['Coat Weight'].default_value = 0.0

def make_girl(name, age, top, hair_col=(1.0, 0.86, 0.66), clothes=('female_casualsuit01',), loc=(0, 0, 0), rotz=0):
    rig, objs = C.build(name, age=age, hair='long01', clothes=clothes, skin='young_caucasian_female', brows='eyebrow010')
    C.eye_fix(objs); warm_skin(objs)
    tint(objs, 'long01', hair_col)
    strand_hair(objs, 'long01')
    for c in clothes: tint(objs, c, top, rough=0.7, mult=False, fabric=True)
    rig.location = loc; rig.rotation_euler = (0, 0, R_(rotz))
    for o in objs:
        if o.type == 'MESH': o.data.materials and None
    return rig, objs

def gloves(objs, col=(0.25, 0.55, 0.95)):
    body = [o for o in objs if o.name.endswith('.body')][0]
    gm = mat(body.name + '_Glove', col, 0.3, coat=0.4)
    body.data.materials.append(gm); gi = len(body.data.materials) - 1
    names = {g.index: g.name for g in body.vertex_groups}
    handv = set()
    for v in body.data.vertices:
        w = sum(g.weight for g in v.groups if any(k in names.get(g.group, '') for k in ('finger', 'wrist', 'metacarpal')))
        if w > 0.5: handv.add(v.index)
    for pg in body.data.polygons:
        if all(i in handv for i in pg.vertices): pg.material_index = gi

def make_adult(name, gender, top, hair, hair_col, skin, loc, rotz, clothes, age=0.5, race=None):
    rig, objs = C.build(name, age=age, gender=gender, hair=hair, clothes=clothes, skin=skin, race=race,
                        brows='eyebrow001' if gender > 0.5 else 'eyebrow010', height=0.55)
    C.eye_fix(objs); warm_skin(objs, k=0.12)
    tint(objs, hair, hair_col); strand_hair(objs, hair)
    tint(objs, clothes[0], top, rough=0.7, mult=False, fabric=True)
    rig.location = loc; rig.rotation_euler = (0, 0, R_(rotz))
    return rig, objs

def make_kid(name, age, gender, top, hair, hair_col, skin, race, loc, rotz, clothes):
    rig, objs = C.build(name, age=age, gender=gender, hair=hair, clothes=clothes, skin=skin, race=race,
                        brows='eyebrow001' if gender > 0.5 else 'eyebrow010')
    C.eye_fix(objs); warm_skin(objs, k=0.12)
    tint(objs, hair, hair_col)
    tint(objs, clothes[0], top, rough=0.7, mult=False, fabric=True)
    rig.location = loc; rig.rotation_euler = (0, 0, R_(rotz))
    return rig, objs

# ---------------------------------------------------------------- cutaway: skin window + muscle shell + sling
def add_cutaway(rig, objs, side='L'):
    """Clean cross-section: inside a growing circle around the eye the skin shader becomes colour-coded muscle
    (orbicularis rings round the eye, frontalis vertical fibres above the brow) with a peach/yellow cut rim.
    Same surface, so it follows the lids exactly and nothing can poke through."""
    body = [o for o in objs if o.name.endswith('.body')][0]
    brows_o = [o for o in objs if 'eyebrow' in o.name]
    eye_c = P(rig, 'eye.' + side)
    E = bpy.data.objects.new(rig.name + '_CutMask', None); sc.collection.objects.link(E)
    E.empty_display_type = 'SPHERE'
    E.parent = rig; E.parent_type = 'BONE'; E.parent_bone = 'head'
    sc.frame_set(1); bpy.context.view_layer.update()
    E.matrix_world = Matrix.Translation(eye_c + Vector((0, -0.006, 0.010))) @ Matrix.Diagonal((1e-4, 1e-4, 1e-4, 1))
    TR = bpy.data.objects.new(rig.name + '_TexRef', None); sc.collection.objects.link(TR)
    TR.parent = rig; TR.parent_type = 'BONE'; TR.parent_bone = 'head'
    bpy.context.view_layer.update(); TR.matrix_world = Matrix.Translation(eye_c) @ rig.matrix_world.to_3x3().normalized().to_4x4()
    glow = None
    for o in [body] + brows_o:
        for sl in o.material_slots:
            m = sl.material
            if m is None: continue
            m = m.copy(); sl.material = m
            nt = m.node_tree
            outn = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]
            if not outn.inputs['Surface'].is_linked: continue
            src = outn.inputs['Surface'].links[0].from_socket
            tc = nt.nodes.new('ShaderNodeTexCoord'); tc.object = E
            ln = nt.nodes.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'
            nt.links.new(tc.outputs['Object'], ln.inputs[0])
            lt = nt.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 1.0
            nt.links.new(ln.outputs['Value'], lt.inputs[0])
            mx = nt.nodes.new('ShaderNodeMixShader')
            nt.links.new(lt.outputs[0], mx.inputs[0]); nt.links.new(src, mx.inputs[1])
            nt.links.new(mx.outputs[0], outn.inputs['Surface'])
            if o is not body:
                tr = nt.nodes.new('ShaderNodeBsdfTransparent'); nt.links.new(tr.outputs[0], mx.inputs[2]); continue
            # muscle shader: fine fibres (orbicularis around the eye, frontalis vertical above), tarsal plate on the lid,
            # a shadowed wall and a cut skin/fat lip at the window edge so the window reads as a recess with depth
            p = nt.nodes.new('ShaderNodeBsdfPrincipled')
            t2 = nt.nodes.new('ShaderNodeTexCoord'); t2.object = TR
            nzv = nt.nodes.new('ShaderNodeTexNoise'); nzv.inputs['Scale'].default_value = 900; nzv.inputs['Detail'].default_value = 4
            nt.links.new(t2.outputs['Object'], nzv.inputs['Vector'])
            w1 = nt.nodes.new('ShaderNodeTexWave'); w1.wave_type = 'RINGS'; w1.rings_direction = 'Y'
            w1.inputs['Scale'].default_value = 420; w1.inputs['Distortion'].default_value = 6; w1.inputs['Detail'].default_value = 4; w1.inputs['Detail Scale'].default_value = 3
            w2 = nt.nodes.new('ShaderNodeTexWave'); w2.wave_type = 'BANDS'; w2.bands_direction = 'X'
            w2.inputs['Scale'].default_value = 520; w2.inputs['Distortion'].default_value = 6; w2.inputs['Detail'].default_value = 4; w2.inputs['Detail Scale'].default_value = 3
            for w in (w1, w2): nt.links.new(t2.outputs['Object'], w.inputs['Vector'])
            sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(t2.outputs['Object'], sep.inputs[0])
            zr = nt.nodes.new('ShaderNodeMapRange'); zr.inputs['From Min'].default_value = 0.008; zr.inputs['From Max'].default_value = 0.022
            nt.links.new(sep.outputs['Z'], zr.inputs['Value'])
            mixf = nt.nodes.new('ShaderNodeMix'); mixf.data_type = 'FLOAT'
            nt.links.new(zr.outputs[0], mixf.inputs[0]); nt.links.new(w1.outputs['Fac'], mixf.inputs[2]); nt.links.new(w2.outputs['Fac'], mixf.inputs[3])
            fib = nt.nodes.new('ShaderNodeMath'); fib.operation = 'MULTIPLY_ADD'; fib.inputs[1].default_value = 0.8
            nt.links.new(mixf.outputs[0], fib.inputs[0]); nt.links.new(nzv.outputs['Fac'], fib.inputs[2])
            ramp = nt.nodes.new('ShaderNodeValToRGB')
            ramp.color_ramp.elements[0].position = 0.35; ramp.color_ramp.elements[1].position = 1.2
            ramp.color_ramp.elements[0].color = (0.42, 0.03, 0.05, 1); ramp.color_ramp.elements[1].color = (0.85, 0.22, 0.24, 1)
            nt.links.new(fib.outputs[0], ramp.inputs['Fac'])
            # tarsal plate: the upper-lid region (vertex group of the lid bone) is a firm, glossy cream plate
            at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'orbicularis03.' + side
            tp = nt.nodes.new('ShaderNodeMapRange'); tp.inputs['From Min'].default_value = 0.45; tp.inputs['From Max'].default_value = 0.6
            nt.links.new(at.outputs['Fac'], tp.inputs['Value'])
            cpl = nt.nodes.new('ShaderNodeMix'); cpl.data_type = 'RGBA'; cpl.inputs[7].default_value = (0.98, 0.86, 0.72, 1)
            nt.links.new(tp.outputs[0], cpl.inputs[0]); nt.links.new(ramp.outputs['Color'], cpl.inputs[6])
            # wall shadow just inside the edge (stronger at the top: light comes from above)
            wsh = nt.nodes.new('ShaderNodeMapRange'); wsh.inputs['From Min'].default_value = 0.72; wsh.inputs['From Max'].default_value = 0.9
            wsh.inputs['To Min'].default_value = 1.0; wsh.inputs['To Max'].default_value = 0.35
            nt.links.new(ln.outputs['Value'], wsh.inputs['Value'])
            dk = nt.nodes.new('ShaderNodeMix'); dk.data_type = 'RGBA'; dk.blend_type = 'MULTIPLY'; dk.inputs[0].default_value = 1.0
            cv = nt.nodes.new('ShaderNodeCombineColor'); nt.links.new(wsh.outputs[0], cv.inputs[0]); nt.links.new(wsh.outputs[0], cv.inputs[1]); nt.links.new(wsh.outputs[0], cv.inputs[2])
            nt.links.new(cpl.outputs[2], dk.inputs[6]); nt.links.new(cv.outputs[0], dk.inputs[7])
            # cut lip: lumpy yellow fat, then a thin pale skin edge at the very rim
            fat = nt.nodes.new('ShaderNodeMapRange'); fat.inputs['From Min'].default_value = 0.9; fat.inputs['From Max'].default_value = 0.93
            nt.links.new(ln.outputs['Value'], fat.inputs['Value'])
            fz = nt.nodes.new('ShaderNodeTexVoronoi'); fz.inputs['Scale'].default_value = 1200; nt.links.new(t2.outputs['Object'], fz.inputs['Vector'])
            fc = nt.nodes.new('ShaderNodeMix'); fc.data_type = 'RGBA'; fc.inputs[6].default_value = (1.0, 0.75, 0.25, 1); fc.inputs[7].default_value = (0.95, 0.6, 0.15, 1)
            nt.links.new(fz.outputs['Distance'], fc.inputs[0])
            cm = nt.nodes.new('ShaderNodeMix'); cm.data_type = 'RGBA'
            nt.links.new(fat.outputs[0], cm.inputs[0]); nt.links.new(dk.outputs[2], cm.inputs[6]); nt.links.new(fc.outputs[2], cm.inputs[7])
            skn = nt.nodes.new('ShaderNodeMapRange'); skn.inputs['From Min'].default_value = 0.965; skn.inputs['From Max'].default_value = 0.98
            nt.links.new(ln.outputs['Value'], skn.inputs['Value'])
            cm2 = nt.nodes.new('ShaderNodeMix'); cm2.data_type = 'RGBA'; cm2.inputs[7].default_value = (1.0, 0.86, 0.8, 1)
            nt.links.new(skn.outputs[0], cm2.inputs[0]); nt.links.new(cm.outputs[2], cm2.inputs[6])
            nt.links.new(cm2.outputs[2], p.inputs['Base Color'])
            # relief: fibres + a bevelled lip (height rises toward the rim)
            hh = nt.nodes.new('ShaderNodeMath'); hh.operation = 'MULTIPLY_ADD'; hh.inputs[1].default_value = 0.25
            nt.links.new(fib.outputs[0], hh.inputs[0]); nt.links.new(fat.outputs[0], hh.inputs[2])
            bm_ = nt.nodes.new('ShaderNodeBump'); bm_.inputs['Strength'].default_value = 0.9; bm_.inputs['Distance'].default_value = 0.0006
            nt.links.new(hh.outputs[0], bm_.inputs['Height']); nt.links.new(bm_.outputs['Normal'], p.inputs['Normal'])
            p.inputs['Roughness'].default_value = 0.38; p.inputs['Coat Weight'].default_value = 0.35; p.inputs['Coat Roughness'].default_value = 0.2
            p.inputs['Subsurface Weight'].default_value = 0.25; p.inputs['Subsurface Radius'].default_value = (0.002, 0.0008, 0.0005)
            gl = nt.nodes.new('ShaderNodeValue'); gl.name = 'FrontGlow'; gl.outputs[0].default_value = 0.0
            gm = nt.nodes.new('ShaderNodeMath'); gm.operation = 'MULTIPLY'
            nt.links.new(zr.outputs[0], gm.inputs[0]); nt.links.new(gl.outputs[0], gm.inputs[1])
            p.inputs['Emission Color'].default_value = (1.0, 0.4, 0.3, 1)
            nt.links.new(gm.outputs[0], p.inputs['Emission Strength'])
            nt.links.new(p.outputs[0], mx.inputs[2])
            glow = m
    m = glow
    # empty levator slot: a dark recess with a pulsing red dashed outline, just above the lid crease
    bpy.ops.mesh.primitive_circle_add(vertices=48, radius=1, fill_type='NGON')
    slot = bpy.context.active_object; slot.name = rig.name + '_LevatorSlot'
    el = rig.data.bones['eye.' + side].head_local
    sp_ = surface_point(body, el.x, el.z + 0.0085, el.y, -0.0004, rig)
    RM = rig.matrix_world.to_3x3()
    slot.matrix_world = Matrix.Translation(sp_ if sp_ else eye_c) @ (RM @ Euler((R_(80), 0, 0)).to_matrix()).to_4x4()
    sm = bpy.data.materials.new(rig.name + '_SlotM'); sm.use_nodes = True; snt = sm.node_tree; sp = snt.nodes['Principled BSDF']
    sp.inputs['Base Color'].default_value = (0.08, 0.01, 0.02, 1); sp.inputs['Roughness'].default_value = 0.6
    slot.data.materials.append(sm)
    bpy.ops.curve.primitive_bezier_circle_add(radius=1)
    ol = bpy.context.active_object; ol.name = rig.name + '_SlotOutline'
    for bp in ol.data.splines[0].bezier_points:
        for at in ('co', 'handle_left', 'handle_right'):
            v = getattr(bp, at); setattr(bp, at, Vector((v.x * 0.0075, v.y * 0.0026, 0)))
    ol.data.bevel_depth = 0.0003; ol.data.resolution_u = 24
    bpy.context.view_layer.update()
    slot.scale = (1, 1, 1)
    for v in slot.data.vertices: v.co = Vector((v.co.x * 0.0062, v.co.y * 0.0021, 0))
    ol.matrix_world = slot.matrix_world.copy()
    om = bpy.data.materials.new(rig.name + '_SlotOutM'); om.use_nodes = True; ont = om.node_tree; op = ont.nodes['Principled BSDF']
    op.inputs['Base Color'].default_value = (1, 0.1, 0.1, 1)
    op.inputs['Emission Color'].default_value = (1, 0.02, 0.02, 1); op.inputs['Emission Strength'].default_value = 3
    # dashes
    tco = ont.nodes.new('ShaderNodeTexCoord'); gr = ont.nodes.new('ShaderNodeTexGradient'); gr.gradient_type = 'RADIAL'
    ont.links.new(tco.outputs['Object'], gr.inputs['Vector'])
    mu = ont.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 18
    fr = ont.nodes.new('ShaderNodeMath'); fr.operation = 'FRACT'
    lt = ont.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0.6
    ont.links.new(gr.outputs['Fac'], mu.inputs[0]); ont.links.new(mu.outputs[0], fr.inputs[0]); ont.links.new(fr.outputs[0], lt.inputs[0])
    tr2 = ont.nodes.new('ShaderNodeBsdfTransparent'); mx3 = ont.nodes.new('ShaderNodeMixShader')
    outn = ont.nodes['Material Output']
    ont.links.new(lt.outputs[0], mx3.inputs[0]); ont.links.new(tr2.outputs[0], mx3.inputs[1]); ont.links.new(op.outputs[0], mx3.inputs[2])
    ont.links.new(mx3.outputs[0], outn.inputs['Surface'])
    ol.data.materials.append(om)
    for o in (slot, ol):
        mw = o.matrix_world.copy(); o.parent = rig; o.parent_type = 'BONE'; o.parent_bone = 'head'
        bpy.context.view_layer.update(); o.matrix_world = mw
    return dict(mask=E, slot=slot, outline=ol, shellmat=m, body=body, eye=eye_c)

def surface_point(body, x, z, y0, depth, rig=None):
    """x, y0, z in the rig's own space (front = -y); ray cast toward +y onto the skin."""
    dg = bpy.context.evaluated_depsgraph_get(); be = body.evaluated_get(dg)
    inv = body.matrix_world.inverted(); RW = rig.matrix_world if rig else Matrix.Identity(4)
    o = inv @ (RW @ Vector((x, y0 - 0.2, z))); d = (inv.to_3x3() @ (RW.to_3x3() @ Vector((0, 1, 0)))).normalized()
    hit, loc, nrm, idx = be.ray_cast(o, d)
    if not hit: return None
    w = body.matrix_world @ loc; n = (body.matrix_world.to_3x3() @ nrm).normalized()
    return w - n * depth

def add_sling(rig, cut, side='L', depth=-0.0004):
    """Glowing frontalis sling: lid margin <-> brow muscle, hooked to the lid and brow bones so it tightens for real."""
    body = cut['body']; ec = cut['eye']
    sc.frame_set(1); bpy.context.view_layer.update()
    pts = []
    spec = [(0.0, 0.0072, 'orbicularis03.' + side), (0.006, 0.0065, 'orbicularis03.' + side),
            (0.007, 0.0175, 'oculi01.' + side), (0.0, 0.0195, 'oculi01.' + side), (-0.007, 0.0175, 'oculi02.' + side),
            (-0.006, 0.0065, 'orbicularis03.' + side), (0.0, 0.0072, 'orbicularis03.' + side)]
    # make sure oculi01/02 order matches x direction
    el = rig.data.bones['eye.' + side].head_local
    for dx, dz, bone in spec:
        p = surface_point(body, el.x + dx, el.z + dz, el.y, depth, rig)
        if p is None: p = rig.matrix_world @ (el + Vector((dx, -0.012, dz)))
        pts.append((p, bone))
    cu = bpy.data.curves.new(rig.name + '_SlingC', 'CURVE'); cu.dimensions = '3D'
    sp = cu.splines.new('NURBS'); sp.points.add(len(pts) - 1); sp.order_u = 3; sp.use_cyclic_u = False; sp.use_endpoint_u = True
    for i, (p, b) in enumerate(pts): sp.points[i].co = (*p, 1)
    cu.bevel_depth = 0.0004; cu.bevel_resolution = 4; cu.resolution_u = 24
    so = bpy.data.objects.new(rig.name + '_Sling', cu); sc.collection.objects.link(so)
    m = bpy.data.materials.new(rig.name + '_SlingM'); m.use_nodes = True; p_ = m.node_tree.nodes['Principled BSDF']
    p_.inputs['Base Color'].default_value = (0.05, 0.9, 0.1, 1)
    p_.inputs['Emission Color'].default_value = (0.05, 1.0, 0.12, 1); p_.inputs['Emission Strength'].default_value = 0.25
    p_.inputs['Roughness'].default_value = 0.2; p_.inputs['Coat Weight'].default_value = 0.8
    # only visible inside the cutaway window (it lies under the skin)
    snt = m.node_tree; tcs = snt.nodes.new('ShaderNodeTexCoord'); tcs.object = cut['mask']
    lns = snt.nodes.new('ShaderNodeVectorMath'); lns.operation = 'LENGTH'; snt.links.new(tcs.outputs['Object'], lns.inputs[0])
    lts = snt.nodes.new('ShaderNodeMath'); lts.operation = 'LESS_THAN'; lts.inputs[1].default_value = 0.97; snt.links.new(lns.outputs['Value'], lts.inputs[0])
    trs = snt.nodes.new('ShaderNodeBsdfTransparent'); mxs = snt.nodes.new('ShaderNodeMixShader')
    snt.links.new(lts.outputs[0], mxs.inputs[0]); snt.links.new(trs.outputs[0], mxs.inputs[1]); snt.links.new(p_.outputs[0], mxs.inputs[2])
    snt.links.new(mxs.outputs[0], snt.nodes['Material Output'].inputs['Surface'])
    cu.materials.append(m)
    for i, (p, b) in enumerate(pts):
        bn = b or 'oculi01.' + side
        e = bpy.data.objects.new(rig.name + '_SlingH%d' % i, None); sc.collection.objects.link(e)
        e.empty_display_size = 0.002
        e.parent = rig; e.parent_type = 'BONE'; e.parent_bone = bn if b else 'head'
        bpy.context.view_layer.update(); e.matrix_world = Matrix.Translation(p)
        bpy.context.view_layer.update()
        h = so.modifiers.new('hook%d' % i, 'HOOK'); h.object = e
        h.vertex_indices_set([i]); h.matrix_inverse = e.matrix_world.inverted()
    return so

ASSETS = os.path.join(HERE, '..', 'assets')
def glb(name, fname, loc, size, axis='z', rot=(0, 0, 0), tintc=None, sat=1.0, solid=False):
    """Import a CC-BY GLB, parent it to an empty, scale so its `axis` extent = size, bottom-centre at loc."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(ASSETS, fname))
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new(name, None); sc.collection.objects.link(root)
    for o in new:
        if o.parent is None or o.parent not in new:
            mw = o.matrix_world.copy(); o.parent = root; o.matrix_world = mw
    root.rotation_euler = Euler(rot); bpy.context.view_layer.update()
    ms = [o for o in new if o.type == 'MESH']
    pts = [o.matrix_world @ Vector(c) for o in ms for c in o.bound_box]
    mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
    ext = (mx - mn)['xyz'.index(axis)]; k = size / ext
    root.scale = (k, k, k); bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in ms for c in o.bound_box]
    mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
    root.location += Vector(loc) - Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z))
    for o in ms:
        o.name = name + '_' + o.name
        for sl in o.material_slots:
            m = sl.material
            if not m or not m.use_nodes: continue
            for n in m.node_tree.nodes:
                if n.type == 'BSDF_PRINCIPLED':
                    if not n.inputs['Roughness'].is_linked: n.inputs['Roughness'].default_value = max(0.3, n.inputs['Roughness'].default_value)
                    if tintc is not None:
                        bc = n.inputs['Base Color']
                        if bc.is_linked and solid:
                            m.node_tree.links.remove(bc.links[0])
                        if bc.is_linked:
                            src = bc.links[0].from_socket
                            mx_ = m.node_tree.nodes.new('ShaderNodeMix'); mx_.data_type = 'RGBA'; mx_.blend_type = 'MULTIPLY'
                            mx_.inputs['Factor'].default_value = 1.0; mx_.inputs[7].default_value = (*tintc, 1)
                            m.node_tree.links.new(src, mx_.inputs[6]); m.node_tree.links.new(mx_.outputs[2], bc)
                        else:
                            bc.default_value = (*tintc, 1)
    bpy.context.view_layer.update()
    return root, ms

# ================================================================= BUILD SETS
# ---------- S1 clinic room (x=0)
teal = mat('TealWall', (0.05, 0.42, 0.45), 0.6, noise=(60, 0.12, 0.1))
floorm = mat('ClinicFloor', (0.75, 0.72, 0.68), 0.3, noise=(8, 0.15, 0.05), coat=0.3)
white = mat('WhitePaint', (0.9, 0.92, 0.95), 0.4, noise=(40, 0.05, 0.05))
box('S1_Back', (0, 1.4, 1.5), (6, 0.1, 3), teal, 0)
box('S1_Left', (-1.6, -0.5, 1.5), (0.1, 5, 3), teal, 0)
box('S1_Right', (1.6, -0.5, 1.5), (0.1, 5, 3), teal, 0)
box('S1_Floor', (0, -0.5, -0.02), (6, 6, 0.04), floorm, 0)
box('S1_Ceil', (0, -0.5, 2.62), (6, 6, 0.04), white, 0)
lampm = mat('PanelLight', (1, 1, 1), 0.2, emit=(1, 0.97, 0.9), estr=25)
obj('S1_CeilLight', bpy.ops.mesh.primitive_cylinder_add, loc=(0, -0.55, 2.58), radius=0.35, depth=0.04, m=lampm)
# window with bright sky on the left wall
skym = mat('WindowSky', (0.5, 0.8, 1.0), 0.5, emit=(0.55, 0.82, 1.0), estr=3)
box('S1_Window', (-1.54, -0.2, 1.55), (0.02, 1.1, 1.0), skym, 0)
box('S1_WinFrame', (-1.53, -0.2, 1.55), (0.04, 1.2, 0.06), white, 0.005)
# eye-diagram poster (picture only)
posm = mat('Poster', (0.95, 0.93, 0.85), 0.5)
box('S1_Poster', (0.12, 1.33, 1.42), (0.55, 0.02, 0.75), posm, 0.004)
irm = mat('PosterIris', (0.15, 0.45, 0.7), 0.4)
obj('S1_PosterEye', bpy.ops.mesh.primitive_uv_sphere_add, loc=(0.12, 1.30, 1.49), radius=0.13, m=white).scale = (1, 0.1, 0.6)
obj('S1_PosterIris', bpy.ops.mesh.primitive_cylinder_add, loc=(0.12, 1.284, 1.49), rot=(R_(90), 0, 0), radius=0.065, depth=0.005, m=irm)
# exam bed behind her (reads as a clinic)
bedm = mat('BedPad', (0.15, 0.35, 0.75), 0.45, noise=(30, 0.1, 0.1))
box('S1_Bed', (-0.9, 0.7, 0.55), (0.8, 1.6, 0.18), bedm, 0.05)
box('S1_BedBase', (-0.9, 0.7, 0.25), (0.6, 1.3, 0.45), white, 0.02)
glb('S1_Cabinet', 'cabinet.glb', (-1.25, 1.12, 0.0), 1.9, 'z', rot=(0, 0, 0))
glb('S1_Plant', 'plant.glb', (1.15, 1.0, 0.0), 1.1, 'z')
light('S1_Key', 'AREA', (-0.9, -1.4, 1.9), (0, 0, 1.15), 120, (1, 0.93, 0.85), 1.2)
light('S1_Rim', 'AREA', (0.7, 0.9, 1.7), (0, 0, 1.15), 90, (0.6, 0.85, 1.0), 0.6)
light('S1_Fill', 'AREA', (1.2, -1.1, 1.0), (0, 0, 1.1), 30, (1.0, 0.55, 0.75), 1.0)

# ---------- S2 operating room (x=10)
X2 = 10.0
orwall = mat('ORWall', (0.12, 0.55, 0.5), 0.5, noise=(50, 0.1, 0.1))
box('S2_Back', (X2, 2.2, 1.5), (6, 0.1, 3), orwall, 0)
box('S2_Left', (X2 - 2.2, 0, 1.5), (0.1, 6, 3), orwall, 0)
box('S2_Right', (X2 + 2.2, 0, 1.5), (0.1, 6, 3), orwall, 0)
box('S2_Floor', (X2, 0, -0.02), (6, 6, 0.04), mat('ORFloor', (0.35, 0.45, 0.48), 0.25, noise=(10, 0.1, 0.05), coat=0.4), 0)
box('S2_Ceil', (X2, 0, 2.9), (6, 6, 0.04), white, 0)
steel = mat('Steel', (0.75, 0.77, 0.8), 0.25, metal=1.0, noise=(200, 0.05, 0.05))
optable, _ = glb('S2_OpTable', 'optable.glb', (X2, 0.2, 0.0), 0.9, 'z', rot=(0, 0, R_(90)), tintc=(0.55, 0.85, 0.95))
obj('S2_Pillow', bpy.ops.mesh.primitive_uv_sphere_add, loc=(X2, 0.95, 0.94), radius=0.2, m=mat('Pillow', (0.85, 0.95, 1.0), 0.6, noise=(30, 0.05, 0.1))).scale = (1.1, 0.7, 0.28)
# OR lamps (CC-BY model) hanging from the ceiling; their dome faces get a glow disc that bursts on
orlamp, olm = glb('S2_ORLamp', 'orlamp.glb', (X2, 0.75, 1.95), 1.7, 'x')
bpy.context.view_layer.update()
lamp_bulbm = mat('ORLampGlow', (1, 1, 1), 0.1, emit=(1, 0.98, 0.92), estr=0.5)
dg_ = bpy.context.evaluated_depsgraph_get()
vs = [o.matrix_world @ v.co for o in olm for v in o.evaluated_get(dg_).to_mesh().vertices]
zmin = min(v.z for v in vs)
low = [v for v in vs if v.z < zmin + 0.01]
xs_ = sorted(v.x for v in low); mid = (xs_[0] + xs_[-1]) / 2
DOMES = []
for grp in ([v for v in low if v.x < mid], [v for v in low if v.x >= mid]):
    c = sum(grp, Vector()) / len(grp)
    allg = [v for v in vs if abs(v.x - c.x) < 0.2 and abs(v.y - c.y) < 0.2 and v.z < zmin + 0.06]
    rad = max(((v - c).to_2d().length for v in allg), default=0.1) * 0.85
    d = obj('S2_LampGlow%d' % len(DOMES), bpy.ops.mesh.primitive_cylinder_add, loc=(c.x, c.y, zmin - 0.004), radius=max(rad * 0.7, 0.06), depth=0.006, m=lamp_bulbm)
    DOMES.append(Vector((c.x, c.y, zmin - 0.008)))
lampc0 = DOMES[0]
or_spot = light('S2_LampSpot', 'SPOT', (lampc0.x, lampc0.y, lampc0.z - 0.02), (X2, 0.85, 0.95), 0, (1, 0.97, 0.9), 0.3, spot=55)
monitor, _ = glb('S2_Monitor', 'monitor.glb', (X2 + 0.75, 1.3, 0.0), 1.7, 'z', rot=(0, 0, R_(-150)))
glb('S2_Cabinet', 'cabinet.glb', (X2 - 1.3, 1.95, 0.0), 1.9, 'z', rot=(0, 0, 0))
glb('S2_Cabinet2', 'cabinet.glb', (X2 - 0.6, 1.95, 0.0), 1.9, 'z', rot=(0, 0, 0))
light('S2_Key', 'AREA', (X2 - 1.0, -0.6, 2.0), (X2, 0.8, 0.95), 50, (1, 0.95, 0.9), 1.0)
light('S2_Rim', 'AREA', (X2 + 0.8, 1.8, 1.6), (X2, 0.8, 0.95), 60, (0.5, 0.9, 1.0), 0.6)
light('S2_Fill', 'AREA', (X2 + 1.0, -0.5, 1.2), (X2, 0.8, 0.95), 20, (0.6, 1.0, 0.8), 1.0)

# ---------- S3 school corridor (x=20)
X3 = 20.0
LK = None
for i in range(4):
    col = [(0.75, 0.06, 0.04), (0.03, 0.18, 0.7), (0.85, 0.5, 0.01)][i % 3]
    r_, ms_ = glb('S3_Lockers%d' % i, 'lockers2.glb', (X3 - 3.0 + i * (LK or 1.0), 0.80, 0.0), 1.95, 'z', tintc=col, solid=True)
    if LK is None:
        pts = [o.matrix_world @ Vector(c) for o in ms_ for c in o.bound_box]
        LK = max(p.x for p in pts) - min(p.x for p in pts)
        print('LOCKER width', LK, 'depth', max(p.y for p in pts) - min(p.y for p in pts))
box('S3_WallTop', (X3, 0.8, 2.4), (10, 0.3, 1.0), mat('CorrWall', (0.95, 0.85, 0.6), 0.6, noise=(40, 0.08, 0.1)), 0)
box('S3_Floor', (X3, -1.5, -0.02), (10, 5, 0.04), mat('CorrFloor', (0.7, 0.2, 0.25), 0.15, noise=(12, 0.12, 0.05), coat=0.6), 0)
box('S3_Ceil', (X3, -1.5, 2.9), (10, 5, 0.04), white, 0)
box('S3_FrontWall', (X3, -3.8, 1.5), (10, 0.1, 3), bpy.data.materials['CorrWall'], 0)
for i in range(5):
    obj('S3_CeilLamp%d' % i, bpy.ops.mesh.primitive_cube_add, loc=(X3 - 4 + i * 2, -1.0, 2.86), size=1, m=lampm).scale = (1.2, 0.3, 0.03)
glb('S3_Plant', 'plant.glb', (X3 + 2.7, 0.35, 0.0), 1.1, 'z')
glb('S3_Board', 'board.glb', (X3 - 1.6, -0.1, 0.0), 1.9, 'z', rot=(0, 0, R_(15)))
light('S3_Key', 'AREA', (X3 - 1.2, -2.0, 2.2), (X3, 0.2, 1.3), 160, (1, 0.9, 0.8), 1.5)
light('S3_Rim', 'AREA', (X3 + 1.0, 0.3, 2.2), (X3, 0.2, 1.3), 90, (0.6, 0.8, 1.0), 0.8)
light('S3_Fill', 'AREA', (X3 + 1.5, -2.0, 1.0), (X3, 0.2, 1.2), 30, (1.0, 0.6, 0.8), 1.5)
light('S3_Ambient', 'AREA', (X3 + 1.5, -1.0, 2.7), (X3 + 1.5, -1.0, 0), 250, (1, 0.97, 0.9), 4)

# ---------- S4 bedroom at night (x=30)
X4 = 30.0
purple = mat('PurpleWall', (0.16, 0.06, 0.3), 0.6, noise=(50, 0.1, 0.1))
box('S4_Back', (X4, 1.2, 1.5), (6, 0.1, 3), purple, 0)
box('S4_Left', (X4 - 1.8, -0.5, 1.5), (0.1, 5, 3), purple, 0)
box('S4_Right', (X4 + 1.8, -0.5, 1.5), (0.1, 5, 3), purple, 0)
box('S4_Floor', (X4, -0.5, -0.02), (6, 6, 0.04), mat('Wood', (0.45, 0.25, 0.12), 0.4, noise=(4, 0.25, 0.1)), 0)
woodm = mat('DeskWood', (0.6, 0.38, 0.2), 0.35, noise=(3, 0.25, 0.15), coat=0.3)
DESK_Z = 0.72
box('S4_Desk', (X4, -0.55, DESK_Z - 0.02), (1.3, 0.65, 0.04), woodm, 0.006)
for dx in (-0.6, 0.6):
    for dy in (-0.82, -0.28):
        box('S4_DeskLeg', (X4 + dx, dy, (DESK_Z - 0.04) / 2), (0.04, 0.04, DESK_Z - 0.04), woodm, 0.004)
# laptop facing the girl (who sits on the +y side, facing -y)
laptop, lapms = glb('S4_Laptop', 'laptop.glb', (X4, -0.55, DESK_Z), 0.34, 'x', rot=(0, 0, R_(180)))
bpy.context.view_layer.update()
# lid back = the laptop part with the largest height; the logo plane sits on its outer (-y) face
lidob = max(lapms, key=lambda o: o.dimensions.z * max(o.matrix_world.to_scale()))
dg_ = bpy.context.evaluated_depsgraph_get()
lv = [lidob.matrix_world @ v.co for v in lidob.evaluated_get(dg_).to_mesh().vertices]
top_ = max(lv, key=lambda v: v.z); lowz = min(v.z for v in lv)
H_ = top_.z - lowz
zs_ = sorted(lv, key=lambda v: v.z); n_ = len(zs_)
pts_lo = zs_[:max(3, n_ // 5)]; pts_hi = zs_[-max(3, n_ // 5):]
y_hi = min(v.y for v in pts_hi); y_lo = min(v.y for v in pts_lo)
z_hi = sum(v.z for v in pts_hi) / len(pts_hi); z_lo = sum(v.z for v in pts_lo) / len(pts_lo)
tilt = math.atan2(y_lo - y_hi, z_hi - z_lo)
cz = lowz + 0.58 * H_
cy = y_lo + (y_hi - y_lo) * (cz - z_lo) / (z_hi - z_lo) - 0.0015
print('LID', round(H_, 3), 'tilt', round(math.degrees(tilt), 1), 'cy', round(cy, 3), 'cz', round(cz, 3))
lg = logo_plane('S4_LidLogo', (X4, cy, cz), (R_(90) - tilt, 0, 0), 0.2, white=True)
LID_TOP = top_.z
# mug with logo
mug, mugms = glb('S4_Mug', 'mug.glb', (X4 + 0.42, -0.6, DESK_Z), 0.11, 'z', rot=(0, 0, R_(200)))
# logo decal wrapped onto the mug surface (shrinkwrap)
bpy.ops.mesh.primitive_grid_add(x_subdivisions=16, y_subdivisions=8, size=1, location=(X4 + 0.42, -0.6 - 0.06, DESK_Z + 0.055), rotation=(R_(90), 0, 0))
mdec = bpy.context.active_object; mdec.name = 'S4_MugLogo'; mdec.scale = (0.06, 0.06 * 414 / 967, 1)
mdec.data.materials.append(bpy.data.materials['S4_LidLogoM'].copy())
mdec.data.materials[0].node_tree.nodes['Image Texture'].image = bpy.data.images.load(os.path.join(REPO, 'blender/assets/brand/DaKrasFilms_logo_dark.png'))
swm = mdec.modifiers.new('wrap', 'SHRINKWRAP'); swm.target = max(mugms, key=lambda o: len(o.data.vertices)); swm.wrap_method = 'NEAREST_SURFACEPOINT'; swm.offset = 0.0008
# fairy lights + bed + chair
for i in range(14):
    obj('S4_Fairy%02d' % i, bpy.ops.mesh.primitive_uv_sphere_add, loc=(X4 - 1.4 + i * 0.2, 1.14, 2.1 - 0.12 * math.sin(i / 13 * math.pi)), radius=0.025,
        m=mat('Fairy%d' % (i % 3), [(1, 0.7, 0.3), (1, 0.4, 0.7), (0.4, 0.8, 1)][i % 3], 0.3, emit=[(1, 0.7, 0.3), (1, 0.4, 0.7), (0.4, 0.8, 1)][i % 3], estr=12) if i < 3 else bpy.data.materials['Fairy%d' % (i % 3)])
glb('S4_Chair', 'chair.glb', (X4, 0.16, 0.0), 0.95, 'z', rot=(0, 0, 0))
glb('S4_Shelf', 'bookshelf.glb', (X4 - 1.05, 1.0, 0.0), 1.75, 'z')
glb('S4_Plant', 'plant.glb', (X4 + 1.2, 0.9, 0.0), 1.0, 'z')
glb('S4_DeskLamp', 'desklamp.glb', (X4 - 0.5, -0.62, DESK_Z), 0.45, 'z', rot=(0, 0, R_(-30)))
light('S4_ScreenLight', 'AREA', (X4, -0.6, DESK_Z + 0.16), (X4, 0.05, 1.2), 22, (0.55, 0.72, 1.0), 0.3)
light('S4_Key', 'AREA', (X4 - 1.0, -1.2, 1.8), (X4, 0.05, 1.1), 16, (1.0, 0.68, 0.45), 0.8)
light('S4_FaceWarm', 'AREA', (X4 - 0.35, -0.75, 1.25), (X4, 0.05, 1.15), 10, (1.0, 0.62, 0.42), 0.5)
light('S4_DeskLampL', 'POINT', (X4 - 0.45, -0.55, DESK_Z + 0.38), (X4, -0.5, DESK_Z), 18, (1.0, 0.7, 0.4), 0.05)
light('S4_Rim', 'AREA', (X4 + 0.8, 0.9, 1.7), (X4, 0.05, 1.1), 70, (0.8, 0.5, 1.0), 0.6)
light('S4_Fill', 'AREA', (X4 + 1.0, -1.0, 0.9), (X4, 0.05, 1.0), 4, (0.3, 0.5, 1.0), 1.0)

# ================================================================= CHARACTERS
TOP_A = (0.85, 0.12, 0.55)
C.PTOSIS.update({'MiaA', 'MiaB', 'Mia13'})
gA, oA = make_girl('MiaA', 0.15, TOP_A, loc=(0, 0, 0))
gB, oB = make_girl('MiaB', 0.15, TOP_A, loc=(X2, 0, 0))
g13, o13 = make_girl('Mia13', 0.26, (0.05, 0.55, 0.6), clothes=('female_casualsuit01',), loc=(X3, 0.15, 0))
g19, o19 = make_girl('Mia19', 0.38, (0.95, 0.7, 0.1), clothes=('female_casualsuit02',), loc=(X4, -0.06, 0))
warm_skin(o19, col=(0.95, 0.55, 0.42), k=0.35)
k1, ok1 = make_kid('KidA', 0.27, 1.0, (0.1, 0.6, 0.15), 'short02', (0.12, 0.07, 0.04), 'young_african_male', {'african': 0.9, 'caucasian': 0.1, 'asian': 0.0}, (X3 + 1.0, 0.3, 0), -62, ('male_casualsuit02',))
k2, ok2 = make_kid('KidB', 0.26, 0.0, (0.08, 0.2, 0.8), 'bob01', (0.1, 0.06, 0.03), 'young_asian_female', {'asian': 0.9, 'caucasian': 0.1, 'african': 0.0}, (X3 + 1.45, 0.05, 0), -55, ('female_casualsuit01',))
mom, omom = make_adult('Mom', 0.0, (0.1, 0.18, 0.5), 'ponytail01', (0.25, 0.14, 0.07), 'middleage_caucasian_female', (0.8, 0.85, 0), -38, ('female_elegantsuit01',))
surg, osurg = make_adult('Surgeon', 1.0, (0.1, 0.45, 0.55), 'short02', (0.1, 0.06, 0.03), 'middleage_african_male', (X2 + 0.05, 1.55, 0), 0, ('male_worksuit01',), race={'african': 0.8, 'caucasian': 0.2, 'asian': 0.0})
gloves(osurg)
for o_ in [k2] + ok2: o_.hide_render = True; o_.hide_viewport = True
k3, ok3 = make_kid('KidC', 0.28, 1.0, (0.8, 0.08, 0.12), 'short04', (0.5, 0.3, 0.12), 'young_caucasian_male', None, (X3 + 1.7, 0.25, 0), -50, ('male_casualsuit04',))

# OR girl lies on her back on the table: head toward +y, face up
gB.rotation_euler = (R_(-90), 0, 0)
gB.location = (X2, 1.15 - 1.27 * 0.0, 0.92 + 0.0)
bpy.context.view_layer.update()
hb = P(gB, 'head'); ft = P(gB, 'foot.L')
# place so the back of the head rests on the pillow, body on the pad
gB.location.y += 0.95 - hb.y - 0.05
bpy.context.view_layer.update()
back_z = min((gB.matrix_world @ v.co).z for v in [o for o in oB if o.name.endswith('.body')][0].data.vertices)
gB.location.z += 0.905 - back_z
bpy.context.view_layer.update()

# ---------------------------------------------------------------- base poses
for rig in (gA, gB, k1, k2, k3, mom):
    relax_arms(rig, 1)
# surgeon: scrubbed-in pose (forearms up, gloved hands in front of the chest, touching nothing)
for s_, sg_ in (('L', 1), ('R', -1)):
    aim(surg, 'upperarm01.' + s_, 1, (sg_ * 0.18, -0.22, -0.96)); aim(surg, 'lowerarm01.' + s_, 1, (-sg_ * 0.2, -0.92, 0.33))
    apply_pose(surg, s_, 'relaxed', 1)
Rig(surg).key_rot('spine03', 1, [('X', 12)]); Rig(surg).key_rot('neck01', 1, [('X', 18)])
# surgical cap on the head bone
sc.frame_set(1); bpy.context.view_layer.update()
hb_ = surg.pose.bones['head']; htop = surg.matrix_world @ hb_.tail
cap = obj('S2_SurgeonCap', bpy.ops.mesh.primitive_uv_sphere_add, loc=(0, 0, 0), radius=1, m=mat('CapM', (0.1, 0.45, 0.55), 0.7, noise=(200, 0.1, 0.2)), segments=32, ring_count=16)
for v in cap.data.vertices:
    if v.co.z < -0.15: v.co.z = -0.15
cap.data.polygons.foreach_set('use_smooth', [True] * len(cap.data.polygons))
hair_s = [o for o in osurg if 'short02' in o.name][0]
dgc_ = bpy.context.evaluated_depsgraph_get(); hme_ = hair_s.evaluated_get(dgc_).to_mesh()
hp_ = [hair_s.matrix_world @ v.co for v in hme_.vertices]
cc_ = sum(hp_, Vector()) / len(hp_)
ext = Vector([max(v[i] for v in hp_) - min(v[i] for v in hp_) for i in range(3)])
cap.matrix_world = Matrix.Translation(cc_ + Vector((0, 0, ext.z * 0.12))) @ Matrix.Diagonal((ext.x * 0.56, ext.y * 0.56, ext.z * 0.62, 1))
mw_ = cap.matrix_world.copy(); cap.parent = surg; cap.parent_type = 'BONE'; cap.parent_bone = 'head'
bpy.context.view_layer.update(); cap.matrix_world = mw_
hair_s.hide_render = True; hair_s.hide_viewport = True
for s_, sg_ in (('L', 1), ('R', -1)):
    aim(g13, 'upperarm01.' + s_, 1, (sg_ * 0.17, 0.04, -1.0)); aim(g13, 'lowerarm01.' + s_, 1, (sg_ * 0.04, -0.2, -0.98))
    apply_pose(g13, s_, 'relaxed', 1)
for s_, sg_ in (('L', 1), ('R', -1)):
    aim(gB, 'upperarm01.' + s_, 1, (sg_ * 0.18, 0.06, -1.0)); aim(gB, 'lowerarm01.' + s_, 1, (sg_ * 0.08, -0.12, -1.0))
# seated Mia19 at the desk: thighs forward, shins down, forearms on the desk toward the laptop
R19 = Rig(g19)
for s in ('L', 'R'):
    R19.key_rot('upperleg01.' + s, 1, [('X', 88)])
    R19.key_rot('lowerleg01.' + s, 1, [('X', -88)])
bpy.context.view_layer.update()
sc.frame_set(1)
hip = P(g19, 'upperleg01.L')
g19.location.z += 0.50 - hip.z + 0.0
g19.location.y += 0.0
bpy.context.view_layer.update()
for s, sg in (('L', 1), ('R', -1)):
    hd = g19.data.bones['upperarm01.' + s].head_local; tl = g19.data.bones['lowerarm01.' + s].head_local
    v = (tl - hd).normalized(); cur = math.degrees(math.atan2(-v.z, abs(v.x)))
    aim(g19, 'upperarm01.' + s, 1, (sg * 0.12, -0.42, -0.9))
    aim(g19, 'lowerarm01.' + s, 1, (-sg * 0.38, -0.92, -0.06))
    apply_pose(g19, s, 'relaxed', 1)
R19.key_rot('spine03', 1, [('X', 6)])

# drape over the OR girl up to the chin (no arms to fake): ray-cast a sheet onto body + table
def build_drape():
    sc.frame_set(1); bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    chin = P(gB, 'neck02')
    nx, ny = 46, 90
    x0, x1 = X2 - 0.42, X2 + 0.42; y0, y1 = 0.2 - 1.0, chin.y - 0.035
    import bmesh
    top = 0.90
    # height map from the posed body + clothes vertices (max z per cell, dilated by one cell)
    hm = {}
    cx_ = (x1 - x0) / nx; cy_ = (y1 - y0) / ny
    for o in oB:
        if o.type != 'MESH' or 'shoes' in o.name: continue
        me_ = o.evaluated_get(dg).to_mesh()
        for v in me_.vertices:
            w = o.matrix_world @ v.co
            i = int(round((w.x - x0) / cx_)); j = int(round((w.y - y0) / cy_))
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    k = (i + di, j + dj)
                    if hm.get(k, -1) < w.z: hm[k] = w.z
        o.evaluated_get(dg).to_mesh_clear()
    bm = bmesh.new(); grid = {}
    for j in range(ny + 1):
        for i in range(nx + 1):
            x = x0 + cx_ * i; y = y0 + cy_ * j
            z = top + 0.012
            if (i, j) in hm: z = max(z, hm[i, j] + 0.03)
            over = abs(x - X2) - 0.31
            if over > 0: z = min(z, top + 0.012) - over * 2.6 if (i, j) not in hm else z
            grid[i, j] = bm.verts.new((x, y, z))
    for j in range(ny):
        for i in range(nx):
            bm.faces.new((grid[i, j], grid[i + 1, j], grid[i + 1, j + 1], grid[i, j + 1]))
    bm.verts.ensure_lookup_table(); base_z = [v.co.z for v in bm.verts]
    for it in range(6):  # relax bumps so it reads as cloth (never below the bodies it covers)
        new = {}
        for v in bm.verts:
            nb = [e.other_vert(v) for e in v.link_edges]
            new[v] = sum((n.co.z for n in nb), 0.0) / len(nb)
        for v, z in new.items(): v.co.z = max(v.co.z * 0.4 + z * 0.6, base_z[v.index])
    me = bpy.data.meshes.new('S2_Drape'); bm.to_mesh(me); bm.free()
    for pg in me.polygons: pg.use_smooth = True
    for v in me.vertices: v.co.z -= top
    dr = bpy.data.objects.new('S2_Drape', me); sc.collection.objects.link(dr); dr.location.z = top
    me.materials.append(mat('DrapeGreen', (0.1, 0.55, 0.45), 0.7, noise=(220, 0.12, 0.25)))
    ss = dr.modifiers.new('ss', 'SUBSURF'); ss.levels = 0; ss.render_levels = 1
    return dr
drape = build_drape()
# drape rises and falls with her breathing
for f in range(B[2], B[4] + 40, 45):
    drape.scale = (1, 1, 1.0 + 0.004 * (1 if (f // 45) % 2 else -1)); drape.keyframe_insert('scale', frame=f)

# ================================================================= CUTAWAYS + SLING
cutA = add_cutaway(gA, oA)
cutB = add_cutaway(gB, oB)
slingA = add_sling(gA, cutA)
slingB = add_sling(gB, cutB)

# ================================================================= ANIMATION (per beat blocks)
def keyv(o, path, f, v, idx=None):
    if idx is None:
        setattr(o, path, v); o.keyframe_insert(path, frame=f)
    else:
        getattr(o, path)[idx] = v; o.keyframe_insert(path, index=idx, frame=f)

def cut_open(cut, f, r):
    E = cut['mask']; s = max(r, 1e-4)
    E.scale = (s, s, s); E.keyframe_insert('scale', frame=f)

def node_key(m, node, f, v):
    n = m.node_tree.nodes[node]; n.outputs[0].default_value = v; n.outputs[0].keyframe_insert('default_value', frame=f)

# --- Mia A: beats 1-2 (ptosis), 5-7 (sling demo)
b1, b2, b3, b4, b5, b6, b7, b8, b9, b10 = B
DROOP = 0.5
SAD['MiaA'] = [(1, 0.8), (b3, 0.8), (b5 - 1, 0.25), (b7 + 150, 0.25), (b7 + 230, 0.0)]
SAD['Mia13'] = [(1, 0.3), (b8 + 110, 0.3), (b8 + 170, 1.0)]
brow(gA, b3, 0)
for f_ in (b8 + 110, b8 + 170): brow(g13, f_, 0)
breathe(gA, 1, b3 + 60); breathe(gA, b5 - 60, b8 + 30, phase=0.3)
lids(gA, 1, DROOP); brow(gA, 1, 0)
# beat 1: straining the brow, lid trembles but can't lift
for i, f in enumerate(range(20, b2 - 20, 44)):
    brow(gA, f, 0.0); lids(gA, f, DROOP)
    brow(gA, f + 14, 4.0); lids(gA, f + 14, DROOP - 0.07)
    lids(gA, f + 22, DROOP + 0.02)
cut_open(cutA, 1, 1e-4); cut_open(cutA, b1 + 100, 1e-4); cut_open(cutA, b1 + 150, 0.024); cut_open(cutA, b1 + 240, 0.024); cut_open(cutA, b1 + 275, 1e-4)
def vis(o, frames):
    for f, on in frames:
        o.hide_render = not on; o.keyframe_insert('hide_render', frame=f); o.hide_viewport = not on; o.keyframe_insert('hide_viewport', frame=f)
vis(slingA, ((1, False), (b5 - 1, True), (b5 + 180, False)))
vis(slingB, ((1, False), (b4 + 168, True), (b5 + 11, False)))
for f, on in ((1, False), (b1 + 150, True), (b1 + 262, False)):
    for o in (cutA['slot'], cutA['outline']):
        o.hide_render = not on; o.keyframe_insert('hide_render', frame=f); o.hide_viewport = not on; o.keyframe_insert('hide_viewport', frame=f)
ol_m = cutA['outline'].data.materials[0]
pb = ol_m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
for f in range(b1, b2 + 40, 30):
    pb.default_value = 8 if (f // 30) % 2 == 0 else 2; pb.keyframe_insert('default_value', frame=f)
# beat 2: she tries to blink: squint, frown, head shake; lids barely move
head_turn(gA, b2, 0, 0, 0); head_turn(gA, b2 + 40, -6, 3, 2); head_turn(gA, b2 + 80, 5, -2, -2); head_turn(gA, b3, 0, -8, 0)
for f in (b1 + 290, b1 + 340, b2 + 15, b2 + 50, b2 + 85):
    lids(gA, f, DROOP); lids(gA, f + 8, DROOP + 0.12); lids(gA, f + 16, DROOP)
    brow(gA, f, 0); brow(gA, f + 8, -2.5); brow(gA, f + 16, 0)
# beats 5-7: sling demo
lids(gA, b5 - 1, DROOP); brow(gA, b5 - 1, 0)
cut_open(cutA, b5 - 1, 0.031); cut_open(cutA, b5 + 60, 0.035); cut_open(cutA, b5 + 150, 0.035); cut_open(cutA, b5 + 185, 1e-4)
head_turn(gA, b5 - 1, 0, 0, 0)
def brow_blink(rig, f, up=7.0, hold=20, ramp=14, mat_=None, rest=None):
    rest = DROOP if rest is None else rest
    brow(rig, f, 0); lids(rig, f, rest)
    brow(rig, f + ramp, up); lids(rig, f + ramp, -0.15)
    brow(rig, f + ramp + hold, up); lids(rig, f + ramp + hold, -0.15)
    brow(rig, f + 2 * ramp + hold, 0); lids(rig, f + 2 * ramp + hold, 1.0)
    lids(rig, f + 2 * ramp + hold + 8, rest)
    if mat_:
        node_key(mat_, 'FrontGlow', f, 0.0); node_key(mat_, 'FrontGlow', f + ramp, 2.5)
        node_key(mat_, 'FrontGlow', f + ramp + hold, 2.5); node_key(mat_, 'FrontGlow', f + 2 * ramp + hold, 0.0)
# beat 5: one big slow raise -> lid opens wide
brow(gA, b5 + 40, 0); lids(gA, b5 + 40, DROOP)
brow(gA, b5 + 110, 8); lids(gA, b5 + 110, -0.18)
node_key(cutA['shellmat'], 'FrontGlow', b5 + 40, 0); node_key(cutA['shellmat'], 'FrontGlow', b5 + 110, 0.8)
# beat 6: relax -> lid closes; repeat once faster
brow(gA, b5 + 150, 8); lids(gA, b5 + 150, -0.18)
brow(gA, b5 + 190, 0); lids(gA, b5 + 190, 1.0); node_key(cutA['shellmat'], 'FrontGlow', b5 + 190, 0)
brow(gA, b5 + 215, 0); lids(gA, b5 + 215, 0.2)
for f_ in (b5 + 235, b6 + 30, b6 + 100, b6 + 170):
    brow_blink(gA, f_, up=7, hold=14, ramp=12, rest=0.2)
head_turn(gA, b5 + 230, 0, 0, 0); head_turn(gA, b6 + 20, 14, 2, -3); head_turn(gA, b6 + 140, 18, 4, -4); head_turn(gA, b6 + 230, 4, 0, 0)
lids(gA, b7 + 10, 0.2); brow(gA, b7 + 10, 0)
lids(gA, b3 - 40, DROOP); lids(gA, b3 - 22, 1.0); lids(gA, b5 - 2, 1.0)
# beat 7: brow-blinks then a smile
for f in (b7 + 40, b7 + 120, b7 + 190):
    brow_blink(gA, f, up=6, hold=10, ramp=12, rest=0.2)
lids(gA, b7 + 240, 0.25); brow(gA, b7 + 240, 4)
mouth(gA, 1, -0.7, 0); mouth(gA, b3, -0.7, 0); mouth(gA, b5 - 1, -0.2, 0); mouth(gA, b5 + 230, -0.2, 0); mouth(gA, b6 + 60, 0.5, 0.3); mouth(gA, b6 + 200, 0.9, 0.6); mouth(gA, b7 + 190, 1.0, 0.6); mouth(gA, b7 + 250, 1.7, 1.4)
head_turn(gA, b7 + 200, 0, 0, 0); head_turn(gA, b7 + 280, 4, 3, 3)

# opening shock image: a tear wells on the lower lid and rolls down her cheek
tearm = mat('Tear', (0.92, 0.97, 1.0), 0.03, emit=(0.8, 0.9, 1.0), estr=0.08)
_tp = tearm.node_tree.nodes['Principled BSDF']; _tp.inputs['Transmission Weight'].default_value = 1.0; _tp.inputs['IOR'].default_value = 1.33
_tp.inputs['Specular IOR Level'].default_value = 1.0
tear = obj('S1_Tear', bpy.ops.mesh.primitive_uv_sphere_add, loc=(0, 0, 0), radius=1, m=tearm, segments=24, ring_count=12)
tear.data.polygons.foreach_set('use_smooth', [True] * len(tear.data.polygons))
tear.visible_shadow = False
sc.frame_set(1); bpy.context.view_layer.update()
elA = gA.data.bones['eye.L'].head_local; bodyA = [o for o in oA if o.name.endswith('.body')][0]
path_ = []
for i, (dx, dz) in enumerate([(-0.003, -0.0105), (-0.0033, -0.0118), (-0.0038, -0.013), (-0.0045, -0.0165), (-0.0052, -0.020), (-0.006, -0.024)]):
    p_ = surface_point(bodyA, elA.x + dx, elA.z + dz, elA.y, -0.0011, gA)
    path_.append(p_ or (gA.matrix_world @ (elA + Vector((dx, -0.012, dz)))))
hb = gA.pose.bones['head']
tear.parent = gA; tear.parent_type = 'BONE'; tear.parent_bone = 'head'
fr_ = [1, 10, 25, 45, 70, 100]
sz_ = [0.0016, 0.0026, 0.0027, 0.0026, 0.0025, 0.0024]
tear.rotation_mode = 'QUATERNION'
def _interp(keys, f):
    if f <= keys[0][0]: return keys[0][1]
    for (f0, v0), (f1, v1) in zip(keys, keys[1:]):
        if f0 <= f <= f1: return v0 + (v1 - v0) * ((f - f0) / (f1 - f0))
    return keys[-1][1]
for f_ in list(range(1, 166, 6)) + [165]:
    sc.frame_set(f_); bpy.context.view_layer.update()
    dg_ = bpy.context.evaluated_depsgraph_get(); be_ = bodyA.evaluated_get(dg_); inv_ = bodyA.matrix_world.inverted()
    tgt = _interp(list(zip(fr_, path_)), f_)
    ok_, loc_, nrm_, _i = be_.ray_cast(inv_ @ (tgt + Vector((0, -0.05, 0))), (inv_.to_3x3() @ Vector((0, 1, 0))).normalized())
    if not ok_: ok_, loc_, nrm_, _i = be_.closest_point_on_mesh(inv_ @ tgt)
    n_ = (bodyA.matrix_world.to_3x3() @ nrm_).normalized(); w_ = bodyA.matrix_world @ loc_
    z_ = _interp(list(zip(fr_, sz_)), f_)
    q_ = n_.to_track_quat('Z', 'Y')
    tear.matrix_world = Matrix.Translation(w_ + n_ * z_ * 0.5) @ q_.to_matrix().to_4x4() @ Matrix.Diagonal((z_ * 0.85, z_ * 1.9, z_ * 0.5, 1))
    tear.keyframe_insert('location', frame=f_); tear.keyframe_insert('rotation_quaternion', frame=f_); tear.keyframe_insert('scale', frame=f_)
vis(tear, ((1, True), (108, False)))

# --- Mia B (OR, asleep): breathing, ECG, lamp burst, sling threading
lids(gB, 1, 1.0); brow(gB, 1, 0)
breathe(gB, b3, b5 + 20, amp=1.0, period=180)
lamp_bulbm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.5
es = lamp_bulbm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
for f, v in ((1, 0.6), (b3 + 112, 0.6), (b3 + 118, 7), (b3 + 136, 4)):
    es.default_value = v; es.keyframe_insert('default_value', frame=f)
for f, v in ((1, 0), (b3 + 112, 0), (b3 + 118, 260), (b3 + 150, 200)):
    or_spot.data.energy = v; or_spot.data.keyframe_insert('energy', frame=f)
cut_open(cutB, 1, 1e-4); cut_open(cutB, b4 + 120, 1e-4); cut_open(cutB, b4 + 170, 0.031); cut_open(cutB, b5 + 10, 0.031)
slingB.data.bevel_factor_mapping_end = 'SPLINE'
sc.frame_set(b4 + 175); bpy.context.view_layer.update()
bd = slingB.data.bevel_depth; slingB.data.bevel_depth = 0.0; bpy.context.view_layer.update()
dg_ = bpy.context.evaluated_depsgraph_get(); cm_ = slingB.evaluated_get(dg_).to_mesh()
line = [slingB.matrix_world @ v.co for v in cm_.vertices]
slingB.evaluated_get(dg_).to_mesh_clear(); slingB.data.bevel_depth = bd
seglen = [0.0]
for a_, b_ in zip(line, line[1:]): seglen.append(seglen[-1] + (b_ - a_).length)
def along(u):
    L_ = u * seglen[-1]
    for k in range(1, len(line)):
        if seglen[k] >= L_:
            w_ = (L_ - seglen[k - 1]) / max(1e-9, seglen[k] - seglen[k - 1])
            return line[k - 1].lerp(line[k], w_), (line[k] - line[k - 1]).normalized()
    return line[-1], (line[-1] - line[-2]).normalized()
needlem = mat('NeedleGlow', (0.6, 1, 0.6), 0.3, emit=(0.4, 1, 0.4), estr=12)
needle = obj('S2_ThreadSpark', bpy.ops.mesh.primitive_uv_sphere_add, loc=(0, 0, 0), radius=0.0011, m=needlem)
T0, T1 = b4 + 170, b5 - 50
NEEDLE = {}
for f in range(T0, T1 + 1, 3):
    u = (f - T0) / (T1 - T0); u = u * u * (3 - 2 * u) * 0.7 + u * 0.3
    slingB.data.bevel_factor_end = max(0.002, u); slingB.data.keyframe_insert('bevel_factor_end', frame=f)
    p_, d_ = along(u)
    needle.location = p_
    needle.keyframe_insert('location', frame=f); needle.keyframe_insert('rotation_euler', frame=f)
    NEEDLE[f] = p_.copy()
slingB.data.bevel_factor_end = 0.002; slingB.data.keyframe_insert('bevel_factor_end', frame=1)
for f, h in ((1, True), (T0 - 2, False), (T1 + 4, True)):
    needle.hide_render = h; needle.keyframe_insert('hide_render', frame=f); needle.hide_viewport = h; needle.keyframe_insert('hide_viewport', frame=f)
for o in (cutB['slot'], cutB['outline']):
    for f, on in ((1, False), (b4 + 150, True), (b5 - 50, False)):
        o.hide_render = not on; o.keyframe_insert('hide_render', frame=f); o.hide_viewport = not on; o.keyframe_insert('hide_viewport', frame=f)
node_key(cutB['shellmat'], 'FrontGlow', b5 - 70, 0); node_key(cutB['shellmat'], 'FrontGlow', b5 - 50, 4); node_key(cutB['shellmat'], 'FrontGlow', b5 - 20, 1.5)

# mom: watches Mia, a smile builds, small nods
for o_ in [mom] + [o for o in omom if o.type == 'MESH']:
    vis(o_, ((1, True), (b7 + 10, False)))
breathe(mom, 1, b8, amp=1.0, period=190, phase=0.5)
head_turn(mom, 1, -18, 14, 0); head_turn(mom, b6, -18, 14, 0)
for k_, f_ in enumerate(range(b6 + 40, b7 + 200, 22)):
    head_turn(mom, f_, -16, 22 if k_ % 2 else 8, 2)
mouth(mom, 1, 0.8, 0.5); mouth(mom, b6 + 20, 1.0, 0.6); mouth(mom, b6 + 150, 1.5, 1.4); mouth(mom, b7 + 200, 1.7, 2.0)
brow(mom, b6 + 20, 0); brow(mom, b6 + 120, 4); brow(mom, b7 + 100, 2)
# surgeon: breathes, leans in a little, looks at her face
breathe(surg, 1, b5, amp=0.8, period=220)
head_turn(surg, b3, 0, 28, 0); head_turn(surg, b3 + 200, 6, 32, 0); head_turn(surg, b4 + 100, 2, 30, 0)

# --- corridor: Mia13 at her locker, classmates point and whisper
lids(g13, 1, 0.3); brow(g13, 1, 0)
R13 = Rig(g13)
for f_, a_ in ((b8, 2), (b8 + 150, 3), (b8 + 200, 12), (b9, 14)):
    R13.key_rot('spine03', f_, [('X', a_)]); R13.key_rot('spine02', f_, [('X', a_ * 0.6)])
    for s_ in ('L', 'R'): R13.key_rot('clavicle.' + s_, f_, [('X', -a_ * 0.5)])
head_turn(k1, b8, 0, 0, 0); head_turn(k1, b8 + 150, -22, 4, 0); head_turn(k1, b8 + 250, -18, 2, 0)
breathe(g13, b8 - 20, b9 + 20, amp=1.4, period=150)
head_turn(g13, b8, 0, 0, 0); head_turn(g13, b8 + 90, -20, 4, 0); head_turn(g13, b8 + 150, -26, 6, 0)
head_turn(g13, b8 + 230, -5, 18, 0); head_turn(g13, b9, 0, 20, 0)
for f in (b8 + 160,):
    brow(g13, f, 0); lids(g13, f, 0.3); brow(g13, f + 12, 5); lids(g13, f + 12, 0.0); brow(g13, f + 30, 0); lids(g13, f + 30, 1.0); lids(g13, f + 40, 0.3)
mouth(g13, b8, 0, 0); mouth(g13, b8 + 130, 0, 0); mouth(g13, b8 + 190, -0.8, 0)
Rk1 = Rig(k1)
# KidA points at her (right arm up and forward, index point)
hd = k1.data.bones['upperarm01.R'].head_local; tl = k1.data.bones['lowerarm01.R'].head_local
v = (tl - hd).normalized(); cur = math.degrees(math.atan2(-v.z, abs(v.x)))
for f in (b8 + 140, b8 + 240):
    aim(k1, 'upperarm01.R', f, (-0.2, -0.1, -1)); aim(k1, 'lowerarm01.R', f, (-0.1, -0.35, -0.93))
    apply_pose(k1, 'R', 'relaxed', f)
for f in (b8 + 172, b8 + 212):
    aim(k1, 'upperarm01.R', f, (-0.35, -0.7, -0.6)); aim(k1, 'lowerarm01.R', f, (-0.55, -0.83, 0.1))
    apply_pose(k1, 'R', 'point', f)
for k, rr in ((k1, 0), (k2, 0.4), (k3, 0.8)):
    R = Rig(k)
    breathe(k, b8 - 20, b9 + 20, amp=1.5, period=90, phase=rr)
    for f in range(b8, b9 + 20, 40):  # laughing bob
        a = math.sin((f - b8) / 40 * math.pi + rr * 3)
        R.key_rot('spine02', f, [('X', 3 + 3 * a)])
        mouth(k, f, smile=1.6, open_=(6.0 + 6.0 * abs(a)) if k is k1 else (2.0 + 3.0 * abs(a)))
k2r = Rig(k2); k2r.key_rot('neck01', b8, [('Z', 0)]); k2r.key_rot('neck01', b8 + 60, [('Z', -18), ('Y', -12)])
k3r = Rig(k3); k3r.key_rot('neck01', b8, [('Z', 0)]); k3r.key_rot('neck01', b8 + 70, [('Z', 15), ('Y', 10)])

# --- bedroom: Mia19 reads, hearts and comment bubbles stream up from the screen, she smiles
lids(g19, 1, -0.05); brow(g19, 1, 0); mouth(g19, 1, 0.15, 0)
breathe(g19, b9 - 20, END, amp=1.0, period=170)
head_turn(g19, b9, 0, 2, 0); head_turn(g19, b9 + 40, 0, 5, 0); head_turn(g19, b9 + 120, 0, 3, 0); head_turn(g19, b9 + 260, 4, -2, 3); head_turn(g19, END - 70, 2, -6, 2); head_turn(g19, END, 2, -7, 2)
brow_blink(g19, b9 + 140, up=6, hold=10, ramp=12)
brow_blink(g19, b9 + 300, up=6, hold=10, ramp=12)
lids(g19, b9 + 330, 0.1); lids(g19, END - 60, 0.05)
mouth(g19, b9 + 160, 0.2, 0); mouth(g19, b9 + 230, 1.6, 2.0); mouth(g19, END, 1.6, 2.0)
heartm = mat('HeartPink', (1.0, 0.3, 0.5), 0.75, emit=(1.0, 0.35, 0.55), estr=0.6, sss=0.3)
bubm = mat('Bubble', (0.95, 0.97, 1.0), 0.3, emit=(0.8, 0.9, 1.0), estr=1.2)
linem = mat('BubbleLine', (0.35, 0.45, 0.65), 0.5)
def heart_mesh(name):
    # a heart from two spheres + a cone, joined
    parts = []
    for dx in (-0.5, 0.5):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.55, location=(dx * 0.75, 0, 0.25), segments=24, ring_count=12); parts.append(bpy.context.active_object)
    bpy.ops.mesh.primitive_cone_add(radius1=1.0, depth=1.25, location=(0, 0, -0.55), rotation=(R_(180), 0, 0), vertices=32); parts.append(bpy.context.active_object)
    parts[-1].scale = (1.0, 0.5, 1)
    for p in parts[:2]: p.scale = (1, 0.5, 1)
    bpy.ops.object.select_all(action='DESELECT')
    for p in parts: p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join()
    h = bpy.context.active_object; h.name = name
    h.data.materials.clear(); h.data.materials.append(heartm)
    rm = h.modifiers.new('rm', 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = 0.05; rm.use_smooth_shade = True
    sm = h.modifiers.new('ss', 'SUBSURF'); sm.levels = 2; sm.render_levels = 3
    for pg in h.data.polygons: pg.use_smooth = True
    return h
heart_proto = heart_mesh('S4_HeartProto')
def bubble_mesh(name):
    bpy.ops.mesh.primitive_cube_add(size=1); b = bpy.context.active_object; b.name = name
    b.scale = (1.0, 0.12, 0.55); bpy.ops.object.transform_apply(scale=True)
    bv = b.modifiers.new('bev', 'BEVEL'); bv.width = 0.2; bv.segments = 5
    b.data.materials.append(bubm)
    for i, w in enumerate((0.7, 0.5)):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.4 + w / 2 - 0.0, -0.07, 0.12 - i * 0.22)); ln = bpy.context.active_object
        ln.scale = (w, 0.02, 0.07); ln.data.materials.append(linem); ln.parent = b; ln.name = name + 'L%d' % i
    return b
spawn = Vector((X4, -0.6, LID_TOP - 0.02))
fx = []
for i in range(14):
    isheart = i % 3 != 2
    if isheart:
        o = heart_proto.copy(); o.data = heart_proto.data; sc.collection.objects.link(o); o.name = 'S4_Heart%02d' % i; sz = random.uniform(0.022, 0.04)
    else:
        o = bubble_mesh('S4_Bubble%02d' % i); sz = random.uniform(0.045, 0.06)
    f0 = b9 + 150 + i * 8
    dur = 150
    ang = random.choice((-1, 1)) * random.uniform(0.45, 1.0)
    end = spawn + Vector((ang * random.uniform(0.32, 0.5), random.uniform(0.0, 0.12), random.uniform(0.5, 0.85)))
    start = spawn + Vector((ang * 0.16, 0.0, 0.03))
    o.rotation_euler = (0, 0, 0)
    for f, s, p in ((f0 - 1, 0.0001, start), (f0, 0.0001, start), (f0 + 20, sz * 1.15, start.lerp(end, 0.15)), (f0 + 30, sz, start.lerp(end, 0.22)), (f0 + dur, sz, end)):
        o.scale = (s, s, s); o.keyframe_insert('scale', frame=f); o.location = p; o.keyframe_insert('location', frame=f)
    o.rotation_euler = (0, R_(random.uniform(-15, 15)), 0); o.keyframe_insert('rotation_euler', frame=f0)
    o.rotation_euler = (0, R_(random.uniform(-25, 25)), 0); o.keyframe_insert('rotation_euler', frame=f0 + dur)
    fx.append(o)
heart_proto.hide_render = True; heart_proto.hide_viewport = True; heart_proto.location = (X4, 5, -5)

# ================================================================= CAMERA (one camera; jumps only inside full-frame wipes)
camd = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', camd); sc.collection.objects.link(cam); sc.camera = cam
camd.sensor_width = 36; camd.dof.use_dof = True; camd.clip_start = 0.005
sc.frame_set(1); bpy.context.view_layer.update()
def eyeP(rig, s='L'): return P(rig, 'eye.' + s)
def faceP(rig): return (P(rig, 'eye.L') + P(rig, 'eye.R')) / 2
eA = eyeP(gA); fA = faceP(gA); eB = eyeP(gB); fB = faceP(gB); e13 = faceP(g13); e19 = faceP(g19)
def eyeAt(rig, f, s='L'):
    sc.frame_set(int(f)); bpy.context.view_layer.update()
    pb = rig.pose.bones['eye.' + s]; return rig.matrix_world @ pb.head, (rig.matrix_world.to_3x3() @ (pb.tail - pb.head)).normalized()
def irisKey(rig, f, dist=0.03, lens=60, s='L'):
    e, d = eyeAt(rig, f, s); return (f, e + d * dist, e, lens)
eA_L13 = eyeP(g13, 'L'); eA_L19 = eyeP(g19, 'L')
fM = faceP(mom); TW = (fA * 0.55 + fM * 0.45)
V = Vector
# segments: list of keys (frame, cam_pos, target, lens)
SEG = []
# S1 beat 1-2: macro eye push in, cutaway, pull back, whip up to ceiling light
SEG.append([
    (1, eA + V((0.03, -0.155, 0.03)), eA + V((0, 0, -0.008)), 60),
    (b1 + 110, eA + V((0.012, -0.10, 0.03)), eA + V((0, 0, 0.0)), 60),
    (b1 + 190, eA + V((-0.03, -0.12, 0.014)), eA + V((0, 0, 0.007)), 55),
    (b1 + 300, fA + V((0.13, -0.30, 0.03)), fA + V((0.02, 0, 0.0)), 50),
    (b2 + 50, fA + V((0.06, -0.34, -0.01)), fA + V((0, 0, -0.01)), 50),
    (b3 - 45, fA + V((-0.03, -0.30, -0.01)), fA + V((0, 0, 0.0)), 50),
    irisKey(gA, b3 - 8, 0.10),
    irisKey(gA, b3 - 1, 0.06),
])
# S2 beat 3-4: from the lamp disc, crane down to her face, macro to the eye, ride the sling
lampc = lampc0
SEG.append([
    irisKey(gB, b3, 0.06),
    irisKey(gB, b3 + 8, 0.11),
    (b3 + 45, eB + V((-0.02, -0.2, 0.2)), fB + V((0, -0.06, 0)), 45),
    (b3 + 62, eB + V((-0.02, -0.26, 0.2)), fB + V((0, -0.06, 0)), 45),
    (b3 + 80, V((X2 + 1.0, fB.y - 0.35, 1.45)), V((X2, fB.y + 0.3, 1.3)), 28),
    (b3 + 205, V((X2 + 0.85, fB.y - 0.05, 1.5)), V((X2, fB.y + 0.35, 1.28)), 30),
    (b3 + 226, fB + V((-0.1, -0.3, 0.25)), fB + V((0, -0.06, 0)), 50),
    (b4 + 20, fB + V((-0.08, -0.28, 0.25)), fB + V((0, -0.06, 0)), 50),
    (b4 + 120, eB + V((0.03, -0.14, 0.2)), eB + V((0, 0, 0.004)), 60),
] + [(f, (NEEDLE[f] + eB) / 2 + V((0.04 * math.cos(k * 0.9), -0.08, 0.13)), (NEEDLE[f] + eB) / 2, 60) for k, f in enumerate(sorted(NEEDLE)[::12])] + [
    (b5 - 8, eB + V((-0.01, -0.05, 0.11)), eB + V((0, 0.006, 0.01)), 60),
    (b5 - 1, eB + V((0.0, -0.04, 0.095)), eB + V((0, 0.008, 0.01)), 60),
])
# S1 beats 5-7: same anatomy view on awake Mia, pull back, orbit, push into iris
SEG.append([
    (b5, eA + V((0.0, -0.1, 0.01)), eA + V((0, 0, 0.008)), 60),
    (b5 + 60, eA + V((0.03, -0.12, 0.014)), eA + V((0, 0, 0.008)), 60),
    (b5 + 140, fA + V((0.05, -0.24, 0.03)), fA + V((0.012, 0, 0.012)), 50),
    (b5 + 230, fA + V((-0.06, -0.30, 0.02)), fA, 50),
    (b6 + 15, fA + V((-0.04, -0.29, 0.015)), fA, 50),
    (b6 + 50, TW + V((-0.3, -1.45, 0.1)), TW + V((0, 0, 0.12)), 26),
    (b6 + 120, fM + V((-0.1, -0.75, 0.02)), fM + V((0, 0, -0.03)), 45),
    (b6 + 175, TW + V((0.2, -1.4, 0.08)), TW + V((0, 0, 0.12)), 26),
    (b7 - 28, TW + V((0.15, -1.35, 0.08)), TW + V((0, 0, 0.12)), 26),
    (b7, fA + V((0.06, -0.34, 0.0)), fA, 50),
    (b7 + 120, fA + V((-0.08, -0.32, 0.01)), fA, 50),
    (b7 + 260, fA + V((0.04, -0.30, 0.0)), fA, 50),
    irisKey(gA, b8 - 14, 0.10),
    irisKey(gA, b8 - 1, 0.045),
])
# S3 beat 8: out of Mia13's iris, pull back + low arc showing the kids, back into her iris
SEG.append([
    irisKey(g13, b8, 0.045, s='R'),
    irisKey(g13, b8 + 12, 0.11, s='R'),
    (b8 + 60, e13 + V((0.1, -0.6, -0.02)), e13 + V((0.05, 0, -0.05)), 40),
    (b8 + 170, e13 + V((-0.1, -1.8, -0.2)), e13 + V((0.35, 0.15, -0.12)), 34),
    (b8 + 300, e13 + V((-0.25, -0.75, -0.1)), e13 + V((0.05, 0, -0.03)), 45),
    irisKey(g13, b9 - 8, 0.10, s='R'),
    irisKey(g13, b9 - 1, 0.055, s='R'),
])
# S4 beat 9: out of Mia19's iris, pull back over the laptop, rising orbit through hearts
SEG.append([
    irisKey(g19, b9, 0.055, s='R'),
    irisKey(g19, b9 + 8, 0.11, s='R'),
    (b9 + 60, e19 + V((0.0, -0.42, 0.02)), e19 + V((0, 0, -0.03)), 45),
    (b9 + 150, e19 + V((0.05, -1.15, 0.0)), e19 + V((0, 0, -0.18)), 35),
    (b9 + 280, e19 + V((0.55, -1.0, 0.12)), e19 + V((0, -0.2, -0.12)), 35),
    (END, e19 + V((-0.12, -0.85, 0.02)), e19 + V((0, 0, -0.14)), 42),
])
seg_up = {id(SEG[1]): Vector((0, 0.75, 0.66)).normalized()}
foc = []
for seg in SEG:
    xs = [k[0] for k in seg]
    fp_ = [pchip([(k[0], k[1][i]) for k in seg]) for i in range(3)]
    ft_ = [pchip([(k[0], k[2][i]) for k in seg]) for i in range(3)]
    fl_ = pchip([(k[0], k[3]) for k in seg])
    for f in range(xs[0], xs[-1] + 1):
        p = V([g(f) for g in fp_]); tg = V([g(f) for g in ft_])
        cam.location = p
        upv = Vector((0, 0, 1))
        if id(seg) in seg_up:
            yv = seg_up[id(seg)]
            w_ = 1.0 - smooth((f - b3) / 50.0) + smooth((f - (b4 + 60)) / 60.0)
            upv = upv.lerp(yv, max(0.0, min(1.0, w_))).normalized()
        fw = (tg - p).normalized(); rt = fw.cross(upv)
        if rt.length < 1e-4: rt = fw.cross(Vector((0, 1, 0)))
        rt.normalize(); uu = rt.cross(fw)
        cam.rotation_euler = Matrix((rt, uu, -fw)).transposed().to_euler()
        cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
        camd.lens = fl_(f); camd.keyframe_insert('lens', frame=f)
        u = (tg - p).length
        camd.dof.focus_distance = u; camd.dof.keyframe_insert('focus_distance', frame=f)
        # f-number so ~max(2.5 cm, 20% of distance) stays sharp (never a blurry eye)
        flen = camd.lens / 1000.0; c = 0.00003
        N = max(2.8, min(32.0, max(0.025, 0.2 * u) * flen * flen / (2 * c * u * u)))
        camd.dof.aperture_fstop = N; camd.dof.keyframe_insert('aperture_fstop', frame=f)
for fc in (cam.animation_data.action.fcurves if hasattr(cam.animation_data.action, 'fcurves') else []):
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
# camera-only catchlight
catm = mat('CatchCard', (1, 1, 1), 0.5, emit=(1, 0.98, 0.95), estr=40)
cl = obj('CatchLight', bpy.ops.mesh.primitive_plane_add, loc=(0, 0, 0), size=1, m=catm)
cl.parent = cam; cl.location = (0.10, 0.12, 0.05); cl.scale = (0.05, 0.05, 1); cl.rotation_euler = (0, 0, 0)
cl.visible_camera = False; cl.visible_diffuse = False; cl.visible_shadow = False; cl.visible_transmission = False; cl.visible_volume_scatter = False

# drop any heart/bubble that would pass in front of her face from the camera
from bpy_extras.object_utils import world_to_camera_view
dropped = []
for o in fx:
    bad = False
    for f in range(b9, END + 1, 4):
        sc.frame_set(f)
        if o.scale[0] < 0.005: continue
        hp = world_to_camera_view(sc, cam, o.matrix_world.translation)
        fp = world_to_camera_view(sc, cam, g19.matrix_world @ g19.pose.bones['head'].tail)
        nk = world_to_camera_view(sc, cam, g19.matrix_world @ g19.pose.bones['neck01'].head)
        if 0 < hp.z < fp.z + 0.1 and abs(hp.x - fp.x) < 0.17 and (nk.y - 0.05) < hp.y < (fp.y + 0.12):
            bad = True; break
    if bad:
        dropped.append(o.name); o.hide_render = True; o.hide_viewport = True
        for c in o.children: c.hide_render = True; c.hide_viewport = True
print('HEARTS_DROPPED', dropped)
# ================================================================= RENDER SETTINGS
w = bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.35, 0.6, 0.85, 1); bg.inputs[1].default_value = 0.25
r = sc.render
r.engine = 'CYCLES'; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
sc.cycles.samples = 64; sc.cycles.adaptive_threshold = 0.04; sc.cycles.use_adaptive_sampling = True
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3
sc.cycles.transmission_bounces = 6; sc.cycles.transparent_max_bounces = 16; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
r.use_persistent_data = True
r.use_motion_blur = True; r.motion_blur_shutter = 0.2
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
r.use_simplify = True; r.simplify_subdivision_render = 2
r.image_settings.file_format = 'PNG'; r.filepath = '//render/CantBlink_'
import json
json.dump({'beats': B, 'end': END}, open(os.path.join(HERE, 'beats_blocking.json'), 'w'))
bpy.ops.wm.save_as_mainfile(filepath=out)
print('BUILD_OK', out)
