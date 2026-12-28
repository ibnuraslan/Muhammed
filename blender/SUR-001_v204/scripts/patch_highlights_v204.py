"""v204 (client rules Dec 28, passed on by the director):
 1. HIGHLIGHTS: no circles or rings around anything. A highlighted subject's OWN outline glows neon (rim on its silhouette,
    original colours kept), only while the VO names it, fading in and out over ~0.3 s.
 2. STORY ORDER: nothing is shown before the VO introduces it -> SECOND (a doctor) is hidden until the VO says "Doctors" (f906).
Applied to the final (retimed, packaged) file, all frames are final film frames at 60 fps.
usage: blender -b --factory-startup IN.blend --python patch_highlights_v204.py -- OUT.blend PORTAL_DIR"""
import bpy, sys, os
from mathutils import Matrix
OUT, PDIR = sys.argv[-2], sys.argv[-1]
sc = bpy.context.scene; D = bpy.data
def fcs_of(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return []
    return [fc for l in ad.action.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
YEL = '#FFE23A'

# ---- 1a. remove every ring / circle / frame highlight
gone = []
for o in list(D.objects):
    n = o.name
    if n in ('Dev_EyeRingPop', 'Dev_ArteryRing0', 'Dev_ArteryRing1', 'Dev_AccessRing') or n.startswith('Dev_CutDot') \
            or any(n.startswith(p) for p in ('Dev_MonCyan', 'Dev_MonRed', 'Dev_MonGreen')):
        gone.append(n); D.objects.remove(o, do_unlink=True)
print('REMOVED', len(gone), sorted(gone))
# the artery's red FILL glow changed its colour -> off (its outline glows instead, below)
art = D.materials['Sec_Artery']; P = art.node_tree.nodes['Principled BSDF']
ad = art.node_tree.animation_data
if ad and ad.action:
    for l in ad.action.layers:
        for s in l.strips:
            for cb in s.channelbags:
                for fc in list(cb.fcurves):
                    if 'inputs[29]' in fc.data_path: cb.fcurves.remove(fc)
P.inputs['Emission Strength'].default_value = 0.0

# ---- 1b. outline glows on the subject's OWN silhouette (screen-space, in the compositor, before the grade):
# each subject has an object index; outline = dilate(mask x AMT) - mask, plus a soft halo outside the subject; the subject's
# own pixels are untouched (original colours kept). Keyed per subject to the VO word that names it, 0.3 s fades.
# (Inverted-hull shells were tried first: they fill open meshes such as the scanned knife, the gauze and the bisected flap.)
for n in ('Dev_KnifeHeadHull', 'Dev_KnifeFreeHull'):
    if n in D.objects: D.objects.remove(D.objects[n], do_unlink=True)
SUBJ = {1: ['Knife_Head', 'Knife_Free'], 2: ['GauzeRing', 'EyePad'], 3: ['Sec_Flap'], 4: ['Sec_ArteryMain', 'Sec_ArteryBr1', 'Sec_ArteryBr2']}
for i, names in SUBJ.items():
    for n in names: D.objects[n].pass_index = i
sc.view_layers[0].use_pass_object_index = True
def windows(words):
    """VO word spans (s) -> keys: 0.3 s fade in centred on the word start, hold to word end + 0.2 s, 0.3 s fade out."""
    k = [(1, 0.0)]
    for ws, we, *cut in words:
        f0 = round(ws * 60) + 1; f1 = round(we * 60) + 1; end = f1 + 30
        if cut: end = min(end, cut[0])
        k += [(f0 - 9, 0.0), (f0 + 9, 1.0), (max(f0 + 10, end - 18), 1.0), (end, 0.0)]
    return k
# words from timing/SUR-001_VO.words.json (s)
WIN = {1: [(0.22, 0.44), (11.96, 12.2), (34.1, 34.34), (44.9, 45.24)],   # "knife" x4 (head knife f1-763, free knife later)
       2: [(1.64, 2.18)],                                                # "right eye" (gauze ring + eye pad)
       3: [(28.12, 28.92)],                                              # "part of his skull" (the bone flap, C2 cross-section)
       4: [(25.18, 25.46, 1531), (31.22, 31.88, 1940)]}                  # "the artery open" (cut at 1531) / "blood vessels beside it" (dark before the portal still f1941)
ng = sc.compositing_node_group; N = ng.nodes; L = ng.links
rl = [n for n in N if n.bl_idname == 'CompositorNodeRLayers'][0]; hs = [n for n in N if n.bl_idname == 'CompositorNodeHueSat'][0]
def math(op, a, b=None, clamp=False):
    m = N.new('ShaderNodeMath'); m.operation = op; m.use_clamp = clamp
    (L.new(a, m.inputs[0]) if not isinstance(a, float) else setattr(m.inputs[0], 'default_value', a))
    if b is not None: (L.new(b, m.inputs[1]) if not isinstance(b, float) else setattr(m.inputs[1], 'default_value', b))
    return m.outputs[0]
wsum = None; msum = None
for i in SUBJ:
    idm = N.new('CompositorNodeIDMask'); idm.inputs['Index'].default_value = i; idm.inputs['Anti-Alias'].default_value = True
    L.new(rl.outputs['Object Index'], idm.inputs['ID value'])
    amt = N.new('ShaderNodeValue'); amt.name = f'GLOW_AMT_{i}'; amt.label = f'glow {SUBJ[i][0]}'
    for f, v in windows(WIN[i]): amt.outputs[0].default_value = v; amt.outputs[0].keyframe_insert('default_value', frame=f)
    w = math('MULTIPLY', idm.outputs['Alpha'], amt.outputs[0])
    wsum = w if wsum is None else math('ADD', wsum, w)
    msum = idm.outputs['Alpha'] if msum is None else math('ADD', msum, idm.outputs['Alpha'])
inv = math('SUBTRACT', 1.0, math('MINIMUM', msum, 1.0))                  # 1 outside the subjects
dil = N.new('CompositorNodeDilateErode'); dil.name = 'GLOW_DILATE'; L.new(wsum, dil.inputs['Mask'])
try: dil.inputs['Type'].default_value = 'Step'
except Exception: pass
edge = math('MULTIPLY', dil.outputs['Mask'], inv)                        # ring of pixels just outside the silhouette
b1 = N.new('CompositorNodeBlur'); b1.name = 'GLOW_CORE'; L.new(edge, b1.inputs['Image'])
b2 = N.new('CompositorNodeBlur'); b2.name = 'GLOW_HALO'; L.new(edge, b2.inputs['Image'])
halo = math('MULTIPLY', math('MULTIPLY', b2.outputs['Image'], 0.7), inv)
fac = math('MINIMUM', math('ADD', math('MULTIPLY', b1.outputs['Image'], 1.4), halo), 1.0)
col = N.new('CompositorNodeRGB'); col.outputs[0].default_value = (*[c * 3.0 for c in srgb(YEL)], 1)   # neon, survives AgX as bright yellow
mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MIX'; mx.name = 'GLOW_MIX'
L.new(fac, mx.inputs[0]); L.new(rl.outputs['Image'], mx.inputs[6]); L.new(col.outputs[0], mx.inputs[7])
L.new(mx.outputs[2], hs.inputs['Image'])                                 # glow -> HueSat -> BrightContrast -> out (grade unchanged)
# widths follow the render resolution: 3 px core at 1080 wide (2 px at 540), halo 3x
for node, sock, expr in ((dil, 'Size', 'max(1, round(3 * rx / 1080))'), (b1, 'Size', 'max(1, round(1 * rx / 1080))'), (b2, 'Size', 'max(2, round(7 * rx / 1080))')):
    s_ = node.inputs[sock]
    try:
        fc = s_.driver_add('default_value')
        fcs = fc if isinstance(fc, list) else [fc]
        for f_ in fcs:
            d = f_.driver; d.type = 'SCRIPTED'; v = d.variables.new(); v.name = 'rx'; v.type = 'SINGLE_PROP'
            v.targets[0].id_type = 'SCENE'; v.targets[0].id = sc; v.targets[0].data_path = 'render.resolution_x'; d.expression = expr
    except Exception as e:
        print('DRIVER_FAIL', node.name, sock, e)
print('GLOW_BUILT', {i: windows(WIN[i]) for i in SUBJ})

# ---- 2. story order: the doctors (SECOND and OLDER) stay hidden until the VO says "Doctors" (15.08 s = f906; the whip into the
# wide starts f904). Parts that are hidden in the original file (teeth, tongue, masks off) keep their own visibility.
SHOW = 904
for o in D.objects:
    if o.type == 'MESH' and o.parent and o.parent.name in ('Second_Rig', 'Older_Rig'):
        keep = []
        hk = [fc for fc in fcs_of(o) if fc.data_path == 'hide_render']
        if not hk and o.hide_render: continue                  # never rendered (e.g. teeth inside the closed mouth)
        if hk: keep = [(kp.co.x, kp.co.y) for kp in hk[0].keyframe_points if kp.co.x >= SHOW]
        if o.animation_data and o.animation_data.action:
            for l in o.animation_data.action.layers:
                for s in l.strips:
                    for cb in s.channelbags:
                        for fc in list(cb.fcurves):
                            if fc.data_path == 'hide_render': cb.fcurves.remove(fc)
        base = o.hide_render
        o.hide_render = True; o.keyframe_insert('hide_render', frame=1)
        o.hide_render = False if not keep else bool(hk[0].evaluate(SHOW)); o.keyframe_insert('hide_render', frame=SHOW)
        for x, y in keep:
            o.hide_render = bool(y); o.keyframe_insert('hide_render', frame=x)
        for fc in fcs_of(o):
            if fc.data_path == 'hide_render':
                for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'

# ---- portal_out still (Set C at f1941, shown on the boom monitor after the exit): re-render without the old artery fill glow.
# Compositing off: the still must be ungraded scene-linear (the grade runs once, on the final frame).
keep = (sc.render.resolution_x, sc.render.resolution_y, sc.cycles.samples, sc.render.image_settings.file_format,
        sc.render.image_settings.color_depth, sc.render.filepath, sc.render.use_compositing)
sc.render.resolution_x, sc.render.resolution_y, sc.cycles.samples = 540, 960, 64; sc.render.use_compositing = False
sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '16'
os.makedirs(PDIR, exist_ok=True); p = os.path.join(PDIR, 'portal_out.exr')
sc.frame_set(1941); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
im = D.images['portal_out']
if im.packed_file: im.unpack(method='REMOVE')
im.source = 'FILE'; im.filepath = p; im.reload(); im.colorspace_settings.name = 'Linear Rec.709'; im.pack()
(sc.render.resolution_x, sc.render.resolution_y, sc.cycles.samples, sc.render.image_settings.file_format,
 sc.render.image_settings.color_depth, sc.render.filepath, sc.render.use_compositing) = keep
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'; sc.render.image_settings.color_depth = '8'
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('V204_DONE')
