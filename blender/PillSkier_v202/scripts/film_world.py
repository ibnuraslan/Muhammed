# exec'd by film.py (shares its namespace): clones, mine + blast FX, plane, devices, sky day/night, grade.

C_CL = coll('CLONES')
def strip_hide_curves(o):
    ad = o.animation_data
    if not ad or not ad.action: return
    act = ad.action.copy(); slot = ad.action_slot
    ad.action = act
    if ad.action_slot is None and len(act.slots): ad.action_slot = act.slots[0]
    for fc in list(iter_fcurves(act)):
        if fc.data_path in ('hide_render', 'hide_viewport'):
            try:
                for layer in act.layers:
                    for st in layer.strips:
                        for cb in st.channelbags:
                            if fc in list(cb.fcurves): cb.fcurves.remove(fc)
            except AttributeError:
                act.fcurves.remove(fc)

def shift_action(o, off):
    ad = o.animation_data
    if not ad or not ad.action or not off: return
    for fc in iter_fcurves(ad.action):
        for k in fc.keyframe_points:
            k.co.x += off; k.handle_left.x += off; k.handle_right.x += off

def clone_skier(name, off=0, keep_anim=True):
    src = [root] + [o for o in root.children_recursive if 'Tablet' not in o.name]
    M = {}
    for o in src:
        c = o.copy(); C_CL.objects.link(c); c.name = name + '_' + o.name; M[o] = c
    for o, c in M.items():
        if o.parent in M: c.parent = M[o.parent]
        for md in c.modifiers:
            if getattr(md, 'object', None) in M: md.object = M[md.object]
        if c.type == 'ARMATURE':
            for pb in c.pose.bones:
                for con in pb.constraints:
                    if getattr(con, 'target', None) in M: con.target = M[con.target]
                    if getattr(con, 'pole_target', None) in M: con.pole_target = M[con.pole_target]
        if c.animation_data and c.animation_data.action:
            if keep_anim and o is not root:
                strip_hide_curves(c); shift_action(c, off)
            else:
                c.animation_data_clear()
    for o in M.values(): o.hide_render = False; o.hide_viewport = False
    return M

def override(M, mats):
    """mats: {material name prefix or '*': material}"""
    for c in M.values():
        if c.type != 'MESH': continue
        for sl in c.material_slots:
            nm = sl.material.name if sl.material else ''
            m = mats.get(nm, mats.get('*'))
            if nm.startswith('Main_Eye') or nm.startswith('OL_'): continue
            if m: sl.link = 'OBJECT'; sl.material = m

def window(M, f0, f1):
    for c in M.values():
        if c.type in ('MESH', 'EMPTY') or c.type == 'ARMATURE':
            key_hide(c, 1, True); key_hide(c, f0, False); key_hide(c, f1, True)

def cloth_mat(name, hexc, rough=0.85):
    m = bpy.data.materials.new(name); m.use_nodes = True; N_ = m.node_tree.nodes; L_ = m.node_tree.links; P_ = N_['Principled BSDF']
    P_.inputs['Base Color'].default_value = (*srgb(hexc), 1); P_.inputs['Roughness'].default_value = rough
    nz = N_.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 140; bp = N_.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.2
    L_.new(nz.outputs['Fac'], bp.inputs['Height']); L_.new(bp.outputs['Normal'], P_.inputs['Normal'])
    return m

# ---------- squad (b15-b19): 3 white-smock skiers with masks, behind him; each turns into a ghost and dissolves upward
def ghost_mat(name, base_hex):
    m = bpy.data.materials.new(name); m.use_nodes = True; N_ = m.node_tree.nodes; L_ = m.node_tree.links
    P_ = N_['Principled BSDF']; P_.inputs['Base Color'].default_value = (*srgb(base_hex), 1); P_.inputs['Roughness'].default_value = 0.85
    out_ = N_['Material Output']
    ag = N_.new('ShaderNodeAttribute'); ag.attribute_type = 'OBJECT'; ag.attribute_name = 'ghost'
    ad_ = N_.new('ShaderNodeAttribute'); ad_.attribute_type = 'OBJECT'; ad_.attribute_name = 'dissolve'
    em = N_.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*srgb('#5FF2FF'), 1); em.inputs['Strength'].default_value = 2.5
    lw_ = N_.new('ShaderNodeLayerWeight'); lw_.inputs['Blend'].default_value = 0.35
    tr = N_.new('ShaderNodeBsdfTransparent')
    gmix = N_.new('ShaderNodeMixShader'); L_.new(lw_.outputs['Facing'], gmix.inputs['Fac']); L_.new(tr.outputs[0], gmix.inputs[1]); L_.new(em.outputs[0], gmix.inputs[2])
    tr2 = N_.new('ShaderNodeBsdfTransparent'); gm2 = N_.new('ShaderNodeMixShader')
    gfac = N_.new('ShaderNodeMath'); gfac.operation = 'MULTIPLY_ADD'; L_.new(lw_.outputs['Facing'], gfac.inputs[0]); gfac.inputs[1].default_value = 0.5; gfac.inputs[2].default_value = 0.35
    L_.new(gfac.outputs[0], gm2.inputs['Fac']); L_.new(tr2.outputs[0], gm2.inputs[1]); L_.new(em.outputs[0], gm2.inputs[2])
    g_all = N_.new('ShaderNodeMixShader'); L_.new(ag.outputs['Fac'], g_all.inputs['Fac']); L_.new(P_.outputs[0], g_all.inputs[1]); L_.new(gm2.outputs[0], g_all.inputs[2])
    # dissolve upward: object z + noise below the threshold -> transparent
    tc = N_.new('ShaderNodeTexCoord'); sxyz = N_.new('ShaderNodeSeparateXYZ'); L_.new(tc.outputs['Object'], sxyz.inputs[0])
    nz = N_.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 9.0; L_.new(tc.outputs['Object'], nz.inputs['Vector'])
    hsum = N_.new('ShaderNodeMath'); hsum.operation = 'MULTIPLY_ADD'; L_.new(nz.outputs['Fac'], hsum.inputs[0]); hsum.inputs[1].default_value = 0.6; L_.new(sxyz.outputs['Z'], hsum.inputs[2])
    thr = N_.new('ShaderNodeMath'); thr.operation = 'GREATER_THAN'; L_.new(hsum.outputs[0], thr.inputs[0]); L_.new(ad_.outputs['Fac'], thr.inputs[1])
    tr3 = N_.new('ShaderNodeBsdfTransparent'); fin = N_.new('ShaderNodeMixShader')
    L_.new(thr.outputs[0], fin.inputs['Fac']); L_.new(tr3.outputs[0], fin.inputs[1]); L_.new(g_all.outputs[0], fin.inputs[2])
    L_.new(fin.outputs[0], out_.inputs['Surface'])
    m.blend_method = 'HASHED' if hasattr(m, 'blend_method') else None
    return m

SQ_MAT = {'*': ghost_mat('SquadSmock', '#E4E3DC'), 'Main_Footwear': ghost_mat('SquadBoot', '#3A2A1E'), 'Boot_Leather': ghost_mat('SquadBoot2', '#3A2A1E'),
          'SkiWood': ghost_mat('SquadSki', '#7A5030'), 'PoleCane': ghost_mat('SquadPole', '#9A7A4A'), 'Strap': ghost_mat('SquadStrap', '#3A2414'),
          'PoleTip': ghost_mat('SquadTip', '#3A3A3A'), 'Main_Hair': ghost_mat('SquadHood', '#D8D7D0'), 'Cap_Knit': ghost_mat('SquadHood2', '#D8D7D0'),
          'Main_Skin': ghost_mat('SquadMask', '#3B3934'), 'Main_Trousers': ghost_mat('SquadTrousers', '#8A8D86')}
SQUAD = []
SQ_DEF = [(26, 9.5, -0.8, 1430), (8, 13.5, 0.4, 1460)]    # (action offset, distance behind, y, ghost frame); SECOND is the nearest (5.5 m)
# ---------- SECOND (cast rig): the squad mate right behind him, his own double-pole timing, ghost-dissolves at f1401
import second as _second
from anim import double_pole as _dp, key_spine as _ks
S2 = _second.build_second(AS + '/../second/Second_rig.blend', C_CL)
r2 = S2['root']
for f in (1040, 1200, 1352):
    r2.location = (rxB(f) - 5.5, 0.7, 0); r2.keyframe_insert('location', frame=f)
r2.location = (rxB(1500) - 5.5 - 14, 0.98, 0); r2.keyframe_insert('location', frame=1500)
for fc in iter_fcurves(r2.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
_dp(S2, 1040, 1500, 42, 1054)
grip(S2['rig'], 1040, 'L', 'pole'); grip(S2['rig'], 1040, 'R', 'pole')
face_beats(S2['body'], [(1040, 'determined', 8), (1110, 'clench', 8), (1180, 'determined', 8), (1260, 'exhausted', 10), (1360, 'tired', 10), (1395, 'exhausted', 8)], FEND)
blinks(S2['body'], [1080, 1190, 1310, 1420])
S2_objs = [S2['root']] + list(S2['root'].children_recursive)
for o in S2_objs:
    if o.type == 'MESH':
        for sl in o.material_slots: _second.ghostify(sl.material)
        o['ghost'] = 0.0; o['dissolve'] = -0.5
        o.keyframe_insert('["ghost"]', frame=1389); o.keyframe_insert('["dissolve"]', frame=1401)
        o['ghost'] = 1.0; o.keyframe_insert('["ghost"]', frame=1401)
        o['dissolve'] = 2.4; o.keyframe_insert('["dissolve"]', frame=1423)
        o.visible_shadow = True; o.keyframe_insert('visible_shadow', frame=1400)
        o.visible_shadow = False; o.keyframe_insert('visible_shadow', frame=1401)
    if o.type in ('MESH', 'EMPTY', 'ARMATURE'):
        key_hide(o, 1, True); key_hide(o, 1043, False); key_hide(o, 1490, True)
for k, (off, dist, yy, fg) in enumerate(SQ_DEF):
    Mq = clone_skier('Squad%d' % k, off)
    override(Mq, SQ_MAT)
    rq = Mq[root]
    for f in (1040, 1200, 1352):
        rq.location = (rxB(f) - dist, yy, 0); rq.keyframe_insert('location', frame=f)
    # they fall behind from f1352 (slower), then fade
    rq.location = (rxB(1500) - dist - 14 - 4 * k, yy * 1.4, 0); rq.keyframe_insert('location', frame=1500)
    for fc in iter_fcurves(rq.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    for c in Mq.values():
        if c.type == 'MESH':
            c['ghost'] = 0.0; c['dissolve'] = -0.5
            c.keyframe_insert('["ghost"]', frame=fg - 12); c.keyframe_insert('["dissolve"]', frame=fg)
            c['ghost'] = 1.0; c.keyframe_insert('["ghost"]', frame=fg)
            c['dissolve'] = 2.4; c.keyframe_insert('["dissolve"]', frame=fg + 22)
            c.visible_shadow = True; c.keyframe_insert('visible_shadow', frame=fg - 1)
            c.visible_shadow = False; c.keyframe_insert('visible_shadow', frame=fg)
    window(Mq, 1043, 1490)
    SQUAD.append(Mq)

# ---------- enemy (b14): 3 dark figures among the trees behind, rifles raised, muzzle flashes
EN_MAT = {'*': cloth_mat('EnemyDark', '#2A2E29')}
ENEMY = []
rifle_src = [o for o in bpy.data.objects if o.name.startswith('bolt_action_rifle_7_62') and o.type == 'MESH']
FLASH = emit_mat('MuzzleFlash', '#FFD27A', 40.0)
for k, (dx, yy, fr) in enumerate(((-20, 1.6, (995, 1025)), (-23, -1.3, (1010,)), (-26, 3.1, (1003, 1030)))):
    Me = clone_skier('Enemy%d' % k, 0, keep_anim=False)
    override(Me, EN_MAT)
    re_ = Me[root]; rgc = Me[rig]
    base = Vector((rxB(1015) + dx, yy, 0))
    re_.location = base; re_.rotation_euler = (0, 0, math.radians(180 - 8 * k))
    for c in Me.values():
        if 'Pole_' in c.name: c.hide_render = True; c.hide_viewport = True
    # aim pose: FK, IK off
    for pb in rgc.pose.bones:
        for con in pb.constraints:
            if con.type in ('IK', 'COPY_ROTATION') and con.name in ('IK', 'HandRot'): con.influence = 0.0
    for nm, e in (('RightArm', (60, 0, 40)), ('RightForeArm', (0, 0, 70)), ('LeftArm', (75, 0, -20)), ('LeftForeArm', (0, 0, -30)),
                  ('Spine', (6, 0, 0)), ('Head', (8, 0, 0))):
        pb = rgc.pose.bones['mixamorig:' + nm]; pb.rotation_mode = 'XYZ'; pb.rotation_euler = [math.radians(a) for a in e]
    # rifle in front of the chest pointing at MAIN (local +X of the root)
    rf = bpy.data.objects.new('EnemyRifle%d' % k, None); C_CL.objects.link(rf); rf.parent = re_; rf.location = (0.25, -0.10, 1.38)
    for o in rifle_src:
        c = o.copy(); C_CL.objects.link(c); c.parent = rf; c.location = (0, 0, 0); c.rotation_euler = (0, 0, 0)
        for sl in c.material_slots: sl.link = 'OBJECT'; sl.material = EN_MAT['*']
        Me['rf%d' % len(Me)] = c
    rf.rotation_euler = (0, 0, math.radians(0)); Me['rifle'] = rf
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.09); fl = bpy.context.active_object; fl.name = 'Flash%d' % k; link(fl, C_FX)
    fl.data.materials.append(FLASH); fl.parent = re_; fl.location = (0.95, -0.10, 1.40); fl.scale = (1.8, 0.8, 0.8)
    key_hide(fl, 1, True)
    for f in fr:
        key_hide(fl, f, False); key_hide(fl, f + 3, True)
    window(Me, 985, 1050)
    for c in Me.values():
        if 'Pole_' in c.name: key_hide(c, 985, True)
    ENEMY.append(Me)
# snow puffs where the shots land (trunks / snow near the track)
def puff(center, f0, n=18, spread=0.5, up=1.6, life=34, size=0.035, seed=1, mat=None):
    r_ = random.Random(seed); objs = []
    me = bpy.data.meshes.get('PuffChunk')
    if me is None:
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0); me = bpy.data.meshes.new('PuffChunk'); bm.to_mesh(me); bm.free()
        me.materials.append(bpy.data.materials['Snow'])
        for p in me.polygons: p.use_smooth = True
    for i in range(n):
        o = bpy.data.objects.new('Puff', me); C_FX.objects.link(o)
        v = Vector((r_.uniform(-1, 1), r_.uniform(-1, 1), r_.uniform(0.6, 1.4))).normalized() * r_.uniform(0.5, 1.0)
        v.x *= spread * 3; v.y *= spread * 3; v.z *= up
        s0 = size * r_.uniform(0.5, 1.4)
        key_hide(o, 1, True); key_hide(o, f0, False); key_hide(o, f0 + life, True)
        for j in range(0, life + 1, 2):
            t = j / 60.0
            o.location = center + Vector((v.x * t, v.y * t, v.z * t - 4.9 * t * t * 0.6)); o.location.z = max(center.z - 0.02, o.location.z)
            sc_ = s0 * (1.0 + 1.5 * j / life) * (1.0 if j < life * 0.7 else max(0.05, 1 - (j - life * 0.7) / (life * 0.3)))
            o.scale = (sc_,) * 3
            o.keyframe_insert('location', frame=f0 + j); o.keyframe_insert('scale', frame=f0 + j)
        objs.append(o)
    return objs
for k, (f, dx, yy, z) in enumerate(((1000, -6, 3.4, 0.0), (1015, -3, -3.6, 0.0), (1028, -9, 3.8, 0.0))):
    puff(Vector((rxB(f) + dx, yy, z)), f, 16, 0.25, 1.4, 30, 0.04, 10 + k)
# boot stamps at the camp (b5)
for k, (f, y) in enumerate(((286, 0.133), (300, -0.133), (314, 0.133), (328, -0.133))):
    puff(Vector((0.05, y, 0.0)), f, 10, 0.12, 0.6, 22, 0.018, 20 + k)

# ---------- rescuer (b33-b34): pilot in a leather flight suit, balaclava, leather helmet; grips MAIN's wrist
RS_MAT = {'*': cloth_mat('FlightJacket', '#5A4532', 0.6), 'Main_Trousers': cloth_mat('FlightTrousers', '#857A5C'), 'Main_Skin': cloth_mat('Balaclava', '#2A2A2A'),
          'Main_Hair': cloth_mat('FlyHelmet', '#2E2116', 0.45), 'Cap_Knit': cloth_mat('FlyHelmet2', '#2E2116', 0.45), 'Boot_Leather': bpy.data.materials['Boot_Leather']}
Mr = clone_skier('Rescuer', 0, keep_anim=False)
override(Mr, RS_MAT)
rr_ = Mr[root]; rgr = Mr[rig]
for c in list(Mr.values()):
    if ('Ski_' in c.name or 'Pole_' in c.name or 'Rucksack' in c.name or 'bag_' in c.name.lower()) and c.type in ('MESH', 'EMPTY'):
        c.hide_render = True; c.hide_viewport = True
RSP = Vector((LY.x - 1.22, LY.y - 0.98, 0.0))
rr_.location = RSP; rr_.rotation_euler = (0, 0, math.radians(90)); vl.update()
for pb in rgr.pose.bones:
    pb.location = (0, 0, 0)
    for con in pb.constraints:
        if con.type == 'IK' or con.name == 'HandRot': con.influence = 0.0
rgr.location = (0, 0, -0.20)
def rs_spine(f, lean, yaw=0):
    key_pose(rgr, f, {'Spine': (lean * 0.45, yaw * 0.3, 0), 'Spine1': (lean * 0.33, yaw * 0.3, 0), 'Spine2': (lean * 0.22, yaw * 0.3, 0),
                      'Neck': (-lean * 0.25, 0, 0), 'Head': (-lean * 0.2, yaw * 0.3, 0)})
rs_spine(1, 44); rs_spine(2760, 46); rs_spine(2800, 38); rs_spine(FEND, 34)
key_pose(rgr, 1, {'LeftUpLeg': (40, 0, -4), 'LeftLeg': (-70, 0, 0), 'RightUpLeg': (40, 0, 4), 'RightLeg': (-70, 0, 0), 'LeftFoot': (28, 0, 0), 'RightFoot': (28, 0, 0)})   # crouch beside him
ikRr = [con for con in rgr.pose.bones['mixamorig:RightForeArm'].constraints if con.type == 'IK'][0]
tgtRr = Mr[S['T']['R'][0]]; poRr = Mr[S['T']['R'][1]]
grip(rgr, 1, 'R', 'relaxed'); grip(rgr, 2742, 'R', 'palm'); grip(rgr, 2754, 'R', 'cup'); grip(rgr, 1, 'L', 'relaxed')
ikRr.influence = 0.0; ikRr.keyframe_insert('influence', frame=1); ikRr.keyframe_insert('influence', frame=2730)
ikRr.influence = 1.0; ikRr.keyframe_insert('influence', frame=2742)
window(Mr, 2718, FEND + 1)
for c in Mr.values():
    if ('Ski_' in c.name or 'Pole_' in c.name or 'Rucksack' in c.name or 'bag_' in c.name.lower()): key_hide(c, 2718, True)
# ======================= MINE + BLAST =======================
mroot, mobjs = import_glb(AS + '/../sf/models/mine.glb', C_PR, 'Mine')
mroot.scale = (0.6, 0.6, 0.6); mroot.location = MINE + Vector((0, 0, -0.05))
for o in mobjs:
    if o.type == 'MESH':
        for sl in o.material_slots:
            if sl.material and sl.material.use_nodes:
                P_ = next((n for n in sl.material.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
                if P_: P_.inputs['Roughness'].default_value = 0.6
key_vis([mroot], 1, True); key_vis([mroot], 2140, False); key_vis([mroot], 2210, True)
# snow crater ring left after the blast (dark churned snow + scattered clumps)
bpy.ops.mesh.primitive_circle_add(vertices=40, radius=1.1, fill_type='NGON'); cr_ = bpy.context.active_object; cr_.name = 'Crater'; link(cr_, C_FX)
cr_.location = MINE + Vector((0, 0, 0.006)); cm = cloth_mat('CraterSnow', '#A9B0B4', 0.8); cr_.data.materials.append(cm)
key_hide(cr_, 1, True)
# geyser: 160 snow chunks on ballistic paths (keyed, no simulation cache) + 6 expanding mist shells
GEY = puff(MINE + Vector((0, 0, 0.05)), 2209, 150, 0.45, 6.0, 70, 0.035, 99)
puff(MINE + Vector((0, 0, 0.05)), 2210, 120, 0.25, 9.0, 60, 0.018, 98)
puff(MINE + Vector((0, 0, 0.02)), 2209, 80, 1.6, 0.8, 50, 0.03, 97)
# a short warm flash (PG: no fire), 3 frames
fl_l = bpy.data.objects.new('BlastFlash', bpy.data.lights.new('BlastFlash', 'POINT')); C_FX.objects.link(fl_l); fl_l.location = MINE + Vector((0, 0, 0.6))
fl_l.data.color = (1.0, 0.8, 0.55)
for f, e in ((1, 0), (2208, 0), (2213, 0)):      # no flash (it bleached him): the snow spray carries the blast
    fl_l.data.energy = e; fl_l.data.keyframe_insert('energy', frame=f)

# ======================= PLANE =======================
proot, pobjs = import_glb(AS + '/../sf/models/plane.glb', C_PR, 'SkiPlane')
PAINT = props.mat_paint('PlanePaint', '#E3DDCB', 0.4, 0.1)
PAINT2 = props.mat_paint('PlaneTrim', '#4F5A3A', 0.45, 0.1)
for o in pobjs:
    if o.type != 'MESH': continue
    for sl in o.material_slots:
        nm = sl.material.name.lower() if sl.material else ''
        if 'transparent' in nm or 'glass' in nm: continue
        if any(t in nm for t in ('ai', 'alt', 'asi', 'hdg', 'turn', 'vsi', 'panel', 'interior', 'seat')): continue
        sl.material = PAINT
bpy.context.view_layer.update()
pm_ = [o for o in pobjs if o.type == 'MESH']
pts = [o.matrix_world @ Vector(c) for o in pm_ for c in o.bound_box]
pmn = Vector([min(p[i] for p in pts) for i in range(3)]); pmx = Vector([max(p[i] for p in pts) for i in range(3)])
print('PLANE bbox', pmn, pmx)
# ski undercarriage: two skis under the lowest points (wheel positions), parented to the plane root
for k, yy in enumerate((-0.95, 0.95)):
    sk = bpy.data.objects.new('PlaneSki%d' % k, props.ski_mesh('PlaneSki%d' % k)); C_PR.objects.link(sk)
    sk.parent = proot; sk.scale = (1.0 / proot.scale.x * 1.3,) * 3 if proot.scale.x else (1.3,) * 3
    sk.location = (0.9, yy, pmn.z - 0.05); sk.rotation_euler = (0, 0, math.radians(180))
# logo on both fuselage sides
logo_d = bpy.data.images.load(REPO + '/blender/assets/brand/DaKrasFilms_logo_dark.png')
lmd = bpy.data.materials.new('PlaneLogo'); lmd.use_nodes = True; lmd.blend_method = 'HASHED' if hasattr(lmd, 'blend_method') else None
Nl = lmd.node_tree.nodes; Ll_ = lmd.node_tree.links; Pl = Nl['Principled BSDF']
txl = Nl.new('ShaderNodeTexImage'); txl.image = logo_d; txl.extension = 'CLIP'
Ll_.new(txl.outputs['Color'], Pl.inputs['Base Color']); Ll_.new(txl.outputs['Alpha'], Pl.inputs['Alpha']); Pl.inputs['Roughness'].default_value = 0.5
PLOGO = []
for k, sg in enumerate((1, -1)):
    bpy.ops.mesh.primitive_plane_add(size=1.0); lp_ = bpy.context.active_object; lp_.name = 'PlaneLogo%d' % k; link(lp_, C_PR)
    w_ = 2.0; lp_.scale = (w_, w_ * logo_d.size[1] / logo_d.size[0], 1)
    lp_.parent = proot
    # side of the fuselage behind the wing: x -1.6 (tail is -X), facing +-Y; text reads left->right on each side
    lp_.location = (-1.4, sg * 0.43, 0.05); lp_.rotation_euler = (math.radians(90), 0, math.radians(180 if sg > 0 else 0))
    lp_.data.materials.append(lmd); PLOGO.append(lp_)
# flight: bank in from the left high (f2600) -> overhead rocking wings (f2690) -> touchdown behind him (f2724) -> stop (f2770)
PATH = [(2600, Vector((-70, -320, 55)), 200, 25), (2650, Vector((-25, -372, 42)), 225, 32), (2690, Vector((10, -405, 30)), 250, -18),
        (2700, Vector((22, -412, 20)), 230, 14), (2712, Vector((16, -416, 7)), 200, 6), (2724, Vector((9, -418, 0.55)), 175, 0),
        (2750, Vector((2.0, -416.0, 0.55)), 165, 0), (2772, Vector((-0.8, -415.2, 0.55)), 162, 0), (FEND, Vector((-1.1, -415.1, 0.55)), 162, 0)]
for f, p, yaw, bank in PATH:
    proot.location = p; proot.rotation_euler = (math.radians(bank), 0, math.radians(yaw)); proot.keyframe_insert('location', frame=f); proot.keyframe_insert('rotation_euler', frame=f)
key_vis([proot], 1, True); key_vis([proot], 2598, False)
prop_o = [o for o in pobjs if o.type == 'MESH' and any(t in o.name.lower() for t in ('prop', 'helice', 'blade'))]
print('PLANE parts', [o.name for o in pobjs if o.type == 'MESH'])
# touchdown spray
puff(Vector((9, -418, 0.05)), 2724, 40, 0.9, 1.4, 40, 0.06, 77)

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'film_devices.py')).read())
