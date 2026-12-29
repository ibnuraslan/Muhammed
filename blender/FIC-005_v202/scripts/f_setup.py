# ---- stage 1: scene, sets, cast, props, world
from hlib import *
import assets as A, hairfix, char as CH, perf, cast, set_museum as SM, props_fic as PR
V = Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; vl = bpy.context.view_layer; OB = bpy.data.objects
FEND = 3570; sc.frame_start, sc.frame_end = 1, FEND; sc.render.fps = 60; sc.render.engine = 'CYCLES'
BRAND = os.path.join(HERE, '..', '..', 'assets', 'brand')
H = SM.build(UI, BRAND)
C_FX = coll('FX'); C_PROP = coll('PROPS')
# ---- cast
C_CH = coll('CHAR')
GROOT, RIGO, BODY = CH.append_grafter(os.path.join(RIGDIR, 'Main_rig.blend'), C_CH)
MAIN = bpy.data.collections['Grafter']
import darkhair; darkhair.apply()

def append_rig(fn, cname):
    with bpy.data.libraries.load(os.path.join(RIGDIR, fn), link=False) as (s, d):
        d.collections = [cname]
    c = bpy.data.collections[cname]; C_CH.children.link(c)
    rig = next(o for o in c.objects if o.type == 'ARMATURE'); body = OB[cname + '_Body']
    for o in c.objects:
        o.animation_data_clear()
    for o in list(c.objects):
        if o.type == 'EMPTY' and ('_IK_' in o.name or '_Pole_' in o.name): bpy.data.objects.remove(o)
    for pb in rig.pose.bones:
        for cn in list(pb.constraints):
            if cn.type == 'IK' or cn.name == 'HandRot': pb.constraints.remove(cn)
    vl.update()
    h = rig.matrix_world @ rig.pose.bones['mixamorig:Hips'].head
    rig.location.x -= h.x; rig.location.y -= h.y
    root = OB.new(cname + '_ROOT', None); C_CH.objects.link(root); off = rig.location.copy(); rig.parent = root; rig.location = off
    return root, rig, body, c

OROOT, ORIG, OBODY, C_OLD = append_rig('Older_rig.blend', 'Older')
SROOT, SRIG, SBODY, C_SEC = append_rig('Second_rig.blend', 'Second')
WROOT, WRIG, WBODY, C_WOM = append_rig('Woman_rig.blend', 'Woman')
# SECOND = paramedic: hoodie recoloured to a paramedic green
# supporting copies of MAIN (per-object looks) for the second paramedic and running visitors
C_SUPSRC, SUPSRC, SUPMP = cast.duplicate_rig(MAIN, 'Sup')
for o in SUPMP.values():
    if o.type == 'MESH':
        for s in o.material_slots:
            if s.material and not s.material.name.startswith('Sup_'):
                nm = 'Sup_' + s.material.name.split('_', 1)[-1]
                s.material = bpy.data.materials.get(nm) or s.material.copy(); s.material.name = nm
SUPM = cast.support_materials('Sup_')
cast.LOOKS.update({'medic': dict(shirt='#1C2C4C', pants='#1C2430', hairval=0.35, hairhue=0.5, shaven=1.0, skin='#D9B39A'),
                   'vis1': dict(shirt='#2F5DA8', pants='#2B2F38', hairval=2.4, hairhue=0.55, shaven=1.0, skin='#FFE3D2'),
                   'vis2': dict(shirt='#C2452D', pants='#3B4A62', hairval=0.3, hairhue=0.5, shaven=1.0, skin='#B98B70')})
def make_support(name, look):
    c, rig, mp = cast.duplicate_rig(C_SUPSRC, name); C_CH.children.link(c)
    root = OB.new(name + '_ROOT', None); C_CH.objects.link(root); off = rig.location.copy(); rig.parent = root; rig.location = off
    cast.set_look(list(mp.values()), **cast.LOOKS[look])
    body = next(o for o in mp.values() if o.name.endswith('_Body'))
    return root, rig, body, list(mp.values())
MED2 = make_support('Med2', 'medic'); RUN1 = make_support('Run1', 'vis1'); RUN2 = make_support('Run2', 'vis2')
ACT = {}
def mk_actor(key, root, rig, body):
    ikt = CH.add_ik(rig, C_CH)
    for s_ in ('R', 'L'): ikt[s_][2].pole_angle = 0.0
    ACT[key] = perf.Actor(key, root, rig, body, ikt, FEND); return ACT[key]
LEAD = mk_actor('lead', GROOT, RIGO, BODY)
CUR = mk_actor('cur', OROOT, ORIG, OBODY)
MED = mk_actor('med', SROOT, SRIG, SBODY)
M2 = mk_actor('med2', MED2[0], MED2[1], MED2[2])
R1 = mk_actor('run1', RUN1[0], RUN1[1], RUN1[2]); R2 = mk_actor('run2', RUN2[0], RUN2[1], RUN2[2])
# ---- baked visitors (static posed snapshots) for the famous / calm hall beats
C_EX = coll('EXTRAS')
def pose_idle(act, f, kind='sides'):
    for s_, sg in (('R', -1), ('L', 1)):
        if kind == 'sides': act.handL(s_, f, (0.06, sg * 0.24, 0.86), (0.05, 0, -1), (0, -sg, 0), pk='back')
        elif kind == 'front': act.handL(s_, f, (0.26, sg * 0.09, 1.0), (0.4, -sg * 0.6, -0.5), (0, -sg, 0.3), pk='low')
        act.grip(f, s_, 'relaxed')
def bake_extra(root, rig, meshes, name, x, y, yaw, kind='sides', head=0.0, lean=0.0, look=None):
    f = 1; act = mk_actor('tmp_' + name, root, rig, meshes[0] if not isinstance(meshes, list) else next(o for o in meshes if o.name.endswith('_Body')))
    root.location = (0, 0, 0); root.rotation_euler = (0, 0, 0)
    act.stance(f, 0, 0, 0, 0); pose_idle(act, f, kind); act.body(f, lean=lean, yaw=head); act.legs(f, 'stand')
    sc.frame_set(1)
    for pb in rig.pose.bones:
        if pb.name.endswith(('Spine', 'Spine1', 'Spine2', 'Neck', 'Head')):
            pass
    CH.key_pose(rig, f, act.BP[f]); vl.update(); sc.frame_set(1)
    ms = meshes if isinstance(meshes, list) else [o for o in meshes.objects if o.type == 'MESH']
    ob = cast.bake_pose(rig, ms, name, C_EX, decimate=0.35)
    if look: cast.set_look([ob], **look)
    ob.location = (x, y, 0); ob.rotation_euler = (0, 0, math.radians(yaw))
    for o in [rig] + list(act.ikt['R'][:2]) + list(act.ikt['L'][:2]):
        if o.animation_data: o.animation_data_clear()
    for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0)
    for s_ in ('R', 'L'):
        act.ikt[s_][2].influence = 0; act.ikt[s_][3].influence = 0
        for cn in (act.ikt[s_][2], act.ikt[s_][3]):
            pb_ = [p for p in rig.pose.bones if cn in list(p.constraints)]
            if pb_: pb_[0].constraints.remove(cn)
        for e in act.ikt[s_][:2]: bpy.data.objects.remove(e)
    del ACT['tmp_' + name]
    return ob
EXTRAS = []
VSPEC = [  # (src, x, y, yaw, kind, head, look)
    ('second', -8.6, 1.8, -50, 'front', 10, None), ('second', -5.3, -2.0, 140, 'sides', -10, None),
    ('sup', -5.6, 1.8, -130, 'sides', 0, 'vis1'), ('sup', -3.05, 2.05, 90, 'front', 0, 'vis2'),
    ('second', -2.2, -2.2, -100, 'sides', 15, None), ('sup', -4.0, -2.4, -80, 'sides', -5, 'vis2'),
    ('second', 0.6, 2.9, 90, 'sides', -10, None), ('sup', 1.4, -2.9, -110, 'front', 10, 'vis1'),
    ('second', 4.2, 2.8, 80, 'front', 0, None), ('sup', -9.8, 2.9, 95, 'sides', 5, 'vis2'),
    ('sup', -10.0, -2.8, -85, 'front', 0, 'vis1'), ('sup', 3.3, -2.9, -60, 'sides', 0, 'vis1')]
SRCS = {'woman': (WROOT, WRIG, [o for o in C_WOM.objects if o.type == 'MESH']),
        'second': (SROOT, SRIG, [o for o in C_SEC.objects if o.type == 'MESH']),
        'sup': (SUPSRC.parent if SUPSRC.parent else None, SUPSRC, [o for o in SUPMP.values() if o.type == 'MESH'])}
if SRCS['sup'][0] is None:
    r_ = OB.new('SupSrc_ROOT', None); C_CH.objects.link(r_); off_ = SUPSRC.location.copy(); SUPSRC.parent = r_; SUPSRC.location = off_
    SRCS['sup'] = (r_, SUPSRC, SRCS['sup'][2])
for i, (src, x, y, yaw, kind, head, look) in enumerate(VSPEC):
    root, rig, ms = SRCS[src]
    try:
        EXTRAS.append(bake_extra(root, rig, ms, f'Visitor{i:02d}', x, y, yaw, kind, head, look=cast.LOOKS[look] if look else None))
    except Exception as e:
        print('EXTRA FAIL', i, e)
for o in SUPMP.values(): o.hide_render = True; o.hide_viewport = True
for s in OB['Second_Shirt'].material_slots:
    s.material = s.material.copy()
    N_ = s.material.node_tree.nodes; L_ = s.material.node_tree.links; P_ = N_['Principled BSDF']
    src_ = P_.inputs['Base Color'].links[0].from_socket
    bw_ = N_.new('ShaderNodeRGBToBW'); L_.new(src_, bw_.inputs[0])
    mr_ = N_.new('ShaderNodeMapRange'); L_.new(bw_.outputs[0], mr_.inputs['Value']); mr_.inputs['From Max'].default_value = 0.45; mr_.inputs['To Min'].default_value = 0.55; mr_.inputs['To Max'].default_value = 1.15
    nv_ = N_.new('ShaderNodeMix'); nv_.data_type = 'RGBA'; nv_.blend_type = 'MULTIPLY'; nv_.inputs['Factor'].default_value = 1.0
    nv_.inputs[6].default_value = (*srgb('#1C2C4C'), 1); L_.new(mr_.outputs['Result'], nv_.inputs[7])
    tc_ = N_.new('ShaderNodeTexCoord'); sz_ = N_.new('ShaderNodeSeparateXYZ'); L_.new(tc_.outputs['Object'], sz_.inputs[0])
    b1 = N_.new('ShaderNodeMath'); b1.operation = 'COMPARE'; b1.inputs[1].default_value = 1.30; b1.inputs[2].default_value = 0.025; L_.new(sz_.outputs['Z'], b1.inputs[0])
    b2 = N_.new('ShaderNodeMath'); b2.operation = 'COMPARE'; b2.inputs[1].default_value = 1.12; b2.inputs[2].default_value = 0.02; L_.new(sz_.outputs['Z'], b2.inputs[0])
    bb = N_.new('ShaderNodeMath'); bb.operation = 'MAXIMUM'; L_.new(b1.outputs[0], bb.inputs[0]); L_.new(b2.outputs[0], bb.inputs[1])
    st_ = N_.new('ShaderNodeMix'); st_.data_type = 'RGBA'; L_.new(bb.outputs[0], st_.inputs['Factor']); L_.new(nv_.outputs[2], st_.inputs[6]); st_.inputs[7].default_value = (*srgb('#D8DDE2'), 1)
    L_.new(st_.outputs[2], P_.inputs['Base Color'])
    rgh = N_.new('ShaderNodeMix'); rgh.data_type = 'FLOAT'; L_.new(bb.outputs[0], rgh.inputs['Factor']); rgh.inputs[2].default_value = 0.8; rgh.inputs[3].default_value = 0.25
WOM = mk_actor('wom', WROOT, WRIG, WBODY)   # the opening / 'Nobody knows' visitor (story order: Leo only from 'One employee')
# ---- props
P = {}
P['tee_ex'] = PR.folded_tee('TeeExhibit', os.path.join(UI, 'tee_fold.png'), C_PROP)       # the exhibit (burned)
P['tee_fin'] = PR.folded_tee('TeeFinal', os.path.join(UI, 'tee_fold.png'), C_PROP)        # the one the curator places
P['tee_cut'] = PR.bunched_tee('TeeCut', C_PROP, os.path.join(UI, 'tee_fold.png'))           # drawn out by the paramedic
P['board'] = SM.box('DisplayBoard', (0, 0, 0), (0.34, 0.42, 0.015), SM.M['plinth'], C_PROP, bevel=0.004)
P['lighter'] = A.place(A.ph('vintage_lighter', size=0.06), C_PROP, (0, 0, 0))
P['crate'] = A.place(A.ph('wooden_crate_01', size=0.75), H['C'], (5.75, -0.75, 0.12), rot=(0, 0, 20))
SM.box('Dolly', (5.75, -0.75, 0.06), (0.8, 0.6, 0.05), SM.M['steel'], H['C'], bevel=0.01)
STR = PR.stretcher((8.0, 1.9, 0), C_PROP)
BLK = PR.foil_blanket((8.46, 1.9, 1.16), (1.10, 0.78), C_PROP)      # v202: legs + waist only, so the cut-away shirt and the wound show
DECAL = PR.chest_decal(OB['Main_Shirt'], UI, [(1, 0.0), (2930, 0.0), (2960, 1.0)])
# v202: white undershirt + gauze pad (revealed when the paramedic cuts the bloody tee away), trauma shears
vl.update()
UNDER = PR.undershirt(OB['Main_Shirt']); PAD = PR.gauze_pad(RIGO, 'mixamorig:Spine', C_PROP); SHEARS = PR.shears(C_PROP)
# v202 continuity: a plain olive tee until Thursday (time-lapse cut, f1981); the mustard LEO shirt from Thursday on
_sm = OB['Main_Shirt'].material_slots[0].material; _N = _sm.node_tree.nodes; _L = _sm.node_tree.links; _P = _N['Principled BSDF']
_src = _P.inputs['Base Color'].links[0].from_socket
_hs = _N.new('ShaderNodeHueSaturation'); _hs.name = 'TuesdayTee'
_hs.inputs['Hue'].default_value = 0.575; _hs.inputs['Saturation'].default_value = 0.62; _hs.inputs['Value'].default_value = 0.62
_L.new(_src, _hs.inputs['Color']); _L.new(_hs.outputs['Color'], _P.inputs['Base Color'])
for _f, _v in ((1, 1.0), (1980, 1.0), (1981, 0.0)):
    _hs.inputs['Fac'].default_value = _v; _hs.inputs['Fac'].keyframe_insert('default_value', frame=_f)
for _fc in iter_fcurves(_sm.node_tree.animation_data.action):
    for _k in _fc.keyframe_points: _k.interpolation = 'CONSTANT'
# ---- world: sky HDRI (back lot + window views), keyed rotation for the Thursday time-lapse
w = bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True; N = w.node_tree.nodes; L = w.node_tree.links
t = N.new('ShaderNodeTexEnvironment'); t.image = bpy.data.images.load(os.path.join(A.PH, 'hdri', 'kloofendal_48d_partly_cloudy_puresky_2k.hdr'))
mp_ = N.new('ShaderNodeMapping'); tc = N.new('ShaderNodeTexCoord'); L.new(tc.outputs['Generated'], mp_.inputs['Vector']); L.new(mp_.outputs[0], t.inputs[0])
L.new(t.outputs[0], N['Background'].inputs[0]); N['Background'].inputs[1].default_value = 1.0
# director rule: the sky the camera sees is a clean aqua gradient, no clouds (the HDRI still lights the scene)
lp_ = N.new('ShaderNodeLightPath'); gz = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], gz.inputs[0])
rp = N.new('ShaderNodeValToRGB'); L.new(gz.outputs['Z'], rp.inputs['Fac'])
rp.color_ramp.elements[0].position = 0.5; rp.color_ramp.elements[0].color = (*srgb('#B8D8E0'), 1)   # glow (MASTER CHECKLIST)
rp.color_ramp.elements[1].position = 0.8; rp.color_ramp.elements[1].color = (*srgb('#2CD3D9'), 1)   # aqua edges
bg2 = N.new('ShaderNodeBackground'); L.new(rp.outputs['Color'], bg2.inputs['Color']); bg2.inputs['Strength'].default_value = 1.0
msk = N.new('ShaderNodeMixShader'); L.new(lp_.outputs['Is Camera Ray'], msk.inputs[0]); L.new(N['Background'].outputs[0], msk.inputs[1]); L.new(bg2.outputs[0], msk.inputs[2])
L.new(msk.outputs[0], N['World Output'].inputs['Surface'])
WROT = mp_.inputs['Rotation']
for o in bpy.data.collections['LIB'].all_objects:   # asset-library masters (instances are placed copies)
    o.hide_render = True; o.hide_viewport = True; o.location = (0, 0, -200)
print('SETUP_DONE', len(EXTRAS), 'visitors')
