"""Zack-look material upgrade for ANY Tripo cast character (cast v2 rig layout).

Turns the flat Tripo bake (one albedo atlas + normal + rough/metal on every part) into
layered CG shading:
  * skin  - partially de-lit albedo, Random-Walk (Skin) SSS, T-zone/cheek roughness map,
            procedural pores + micro detail over the Tripo normal, coat sheen, redness masks
  * eyes  - rebuilt eyeball (off-white sclera with faint veins, fibrous iris, pupil) under a
            separate glossy cornea shell (IOR 1.376) that bulges over the iris
  * hair  - Tripo hair mesh with anisotropic spec, dark roots -> lighter tips, plus thin
            flyaway curves around the silhouette (rigid on the Head bone)
  * cloth - shirt/trousers as fabric: sheen, high roughness, fine knit bump (keeps ShirtSwap)

Everything that depends on the face is located from the rig itself (eye objects, the
Head vertex group, the mesh), so no per-character numbers are needed. All masks are
driven from the `rest_position` attribute, so they never swim when the face keys or the
armature deform the mesh.

Usage (headless):
  blender -b char_rigged.blend --python blender/look/zack_look.py -- out.blend [--prefix Main]
         [--no-delight] [--no-flyaways] [--delight 0.35]
Or as a library:  import zack_look; zack_look.upgrade(prefix="Main")
Every number lives in LOOK (below) and is documented in blender/look/LOOK_RECIPE.md.
"""
import bpy, bmesh, math, random, sys
import numpy as np
from mathutils import Vector, Matrix

LOOK = dict(
    # skin
    # skin v2 (Dec 18 21:40, client: soft clean Zack/Zohraiz skin, satin sheen, fine pores, Tripo albedo untinted)
    sss_weight=0.13, sss_radius=(1.0, 0.42, 0.25), sss_scale=0.003, sss_ior=1.40, sss_aniso=0.0,
    rough_tzone=0.50, rough_cheek=0.54, rough_body=0.52, rough_tripo_mix=0.25,
    spec_level=0.45, spec_breakup=0.30, coat_weight=0.0, coat_rough=0.30, coat_ior=1.45,
    pore_scale=1000.0, pore_strength=0.35, micro_scale=2600.0, micro_strength=0.05,
    stubble=0.12, stubble_dots=0.45, stubble_scale=2200.0,
    bump_distance=0.00025, tripo_normal_strength=0.9,
    red_color=(0.80, 0.30, 0.26), red_nose=0.05, red_cheek=0.0, red_ear=0.07,
    skin_sat=0.97, skin_value=1.0, lid_desat=0.20, skin_pass_index=7,   # v3: skin excluded from the global sat 1.2
    delight_strength=0.0,   # OFF: UV-atlas de-lighting made island patches (tested)
    delight_grid=64,
    # eyes
    cornea_ior=1.376, cornea_rough=0.015, cornea_shell=1.012, cornea_bulge=0.0006,
    sclera=(0.82, 0.78, 0.74), vein=(0.62, 0.20, 0.18), vein_amount=0.35, eye_rough=0.35,
    # hair
    hair_root=0.72, hair_tip=1.15, hair_aniso=0.2, hair_rough=0.60, hair_sheen=0.30, hair_spec=0.15,
    hair_bump=0.30, hair_bump_scale=1100.0, brow_soften=0.18, brow_color=(0.16, 0.09, 0.05), brow_rough=0.72,
    flyaways=46, flyaway_radius=0.00007, flyaway_len=(0.025, 0.07),
    # cloth
    cloth_sheen=0.30, cloth_sheen_rough=0.45, cloth_rough_min=0.72, cloth_spec=0.30,
    knit_scale=520.0, knit_strength=0.12,
)

def log(*a): print('[zack_look]', *a)

# ---------------------------------------------------------------- helpers
def _ensure_rest(o):
    try: o.add_rest_position_attribute = True
    except AttributeError: pass

def _node(nt, ty, loc=(0, 0), **inputs):
    n = nt.nodes.new(ty); n.location = loc
    for k, v in inputs.items():
        if k in n.inputs: n.inputs[k].default_value = v
    return n

def _math(nt, op, a, b=None, c=None, loc=(0, 0), clamp=False):
    if isinstance(c, tuple): loc, c = c, None          # old call style _math(nt, op, a, b, (x, y))
    n = nt.nodes.new('ShaderNodeMath'); n.operation = op; n.location = loc; n.use_clamp = clamp
    for i, v in enumerate((a, b, c)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: nt.links.new(v, n.inputs[i])
    return n.outputs[0]

def _vmath(nt, op, a, b=None, loc=(0, 0)):
    n = nt.nodes.new('ShaderNodeVectorMath'); n.operation = op; n.location = loc
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (tuple, list, Vector)): n.inputs[i].default_value = tuple(v)
        else: nt.links.new(v, n.inputs[i])
    return n.outputs['Value'] if op in ('DOT_PRODUCT', 'LENGTH', 'DISTANCE') else n.outputs['Vector']

def _rest(nt, loc=(-1400, 0)):
    a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'rest_position'; a.location = loc
    return a.outputs['Vector']

def _smooth_mask(nt, d, inner, outer):
    """1 inside `inner`, 0 beyond `outer` (smoothstep)."""
    n = nt.nodes.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'
    nt.links.new(d, n.inputs['Value'])
    n.inputs['From Min'].default_value = inner; n.inputs['From Max'].default_value = outer
    n.inputs['To Min'].default_value = 1.0; n.inputs['To Max'].default_value = 0.0
    return n.outputs['Result']

def _vg_mask(o, name, thr=0.5):
    vg = o.vertex_groups.get(name)
    if vg is None: return np.zeros(len(o.data.vertices), bool)
    w = np.zeros(len(o.data.vertices))
    for v in o.data.vertices:
        for g in v.groups:
            if g.group == vg.index: w[v.index] = g.weight
    return w > thr

def _co(o):
    a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', a); return a.reshape(-1, 3)

# ---------------------------------------------------------------- face frame
def face_frame(P):
    """Landmarks in <P>_Body object space, all from the rig: eye centres, axes, nose, ears."""
    body = bpy.data.objects[f'{P}_Body']; inv = body.matrix_world.inverted()
    eyes = []
    if f'{P}_Eye_L' in bpy.data.objects:
        for s in ('L', 'R'):
            e = bpy.data.objects[f'{P}_Eye_{s}']
            c = np.mean([tuple(inv @ (e.matrix_world @ v.co)) for v in e.data.vertices], axis=0)
            eyes.append(Vector(c))
    else:   # static Tripo mesh (tripo_static.prepare): sclera-cluster centres
        eyes = [Vector(e) for e in bpy.context.scene['tripo_static_eyes']]
        eyes.sort(key=lambda v: -v.y)
    E = (eyes[0] + eyes[1]) / 2; d = (eyes[0] - eyes[1]).length
    S = (eyes[0] - eyes[1]).normalized()            # towards character's left
    U = Vector((0, 0, 1)); U = (U - S * U.dot(S)).normalized()
    F = S.cross(U).normalized()
    co = _co(body); head = _vg_mask(body, 'mixamorig:Head', 0.5)
    if head.sum() <= 100:
        head = co[:, 2] > E.z - 2.6 * d
    hc = co[head]
    if (E - Vector(hc.mean(axis=0))).dot(F) < 0: F = -F          # eyes sit in front of the skull centre
    rel = hc - np.array(E)
    f = rel @ np.array(F)
    s = rel @ np.array(S); u = rel @ np.array(U)
    sel = (np.abs(s) < 0.35 * d) & (u < 0) & (u > -1.2 * d)
    nose = Vector(hc[sel][np.argmax(f[sel])]) if sel.any() else E + F * 0.5 * d - U * 0.6 * d
    ears = []
    for sign in (1, -1):
        sel = (np.abs(u + 0.25 * d) < 0.6 * d) & (f < 0.3 * d) & (f > -1.6 * d)
        ss = s[sel] * sign
        ears.append(Vector(hc[sel][np.argmax(ss)]) if sel.any() else E + S * sign * 1.2 * d)
    top = float(u.max())
    fr = dict(E=E, d=d, S=S, U=U, F=F, nose=nose, ears=ears, top=top,
              head_center=Vector(hc.mean(axis=0)))
    log('face frame: ipd %.4f  nose f=%.3f u=%.3f  ears s=%.3f/%.3f' % (
        d, (nose - E).dot(F) / d, (nose - E).dot(U) / d, (ears[0] - E).dot(S) / d, (ears[1] - E).dot(S) / d))
    return fr

def _face_coords(nt, fr, loc=(-1200, 0)):
    """returns (s,u,f) sockets in ipd units relative to the eye midpoint."""
    p = _rest(nt, (loc[0] - 200, loc[1]))
    rel = _vmath(nt, 'SUBTRACT', p, tuple(fr['E']), loc)
    sc = 1.0 / fr['d']
    out = []
    for i, ax in enumerate(('S', 'U', 'F')):
        dp = _vmath(nt, 'DOT_PRODUCT', rel, tuple(fr[ax]), (loc[0] + 200, loc[1] - 150 * i))
        out.append(_math(nt, 'MULTIPLY', dp, sc, (loc[0] + 400, loc[1] - 150 * i)))
    return out

def _ellipse(nt, s, u, cs, cu, rs, ru, soft=0.45):
    a = _math(nt, 'DIVIDE', _math(nt, 'SUBTRACT', s, cs), rs)
    b = _math(nt, 'DIVIDE', _math(nt, 'SUBTRACT', u, cu), ru)
    r = _math(nt, 'SQRT', _math(nt, 'ADD', _math(nt, 'MULTIPLY', a, a), _math(nt, 'MULTIPLY', b, b)))
    return _smooth_mask(nt, r, 1.0 - soft, 1.0)

def _sphere(nt, p_rest, c, r):
    dist = _vmath(nt, 'DISTANCE', p_rest, tuple(c))
    return _smooth_mask(nt, dist, r * 0.35, r)

# ---------------------------------------------------------------- de-light
def delight_image(img, body_objs, strength, grid):
    """Flatten the baked-in low-frequency light of the skin texels (normalized convolution
    on a coarse grid, weighted by skin-coloured texels), keep mean brightness."""
    w, h = img.size
    px = np.empty(w * h * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(h, w, 4)
    rgb = px[..., :3]
    L = rgb @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    mx = rgb.max(-1); mn = rgb.min(-1); sat = (mx - mn) / np.maximum(mx, 1e-4)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    skin = ((r > g) & (g > b * 0.9) & (sat > 0.12) & (sat < 0.62) & (L > 0.08) & (L < 0.9)).astype(np.float32)
    gh, gw = h // grid, w // grid
    def pool(a): return a[:gh * grid, :gw * grid].reshape(gh, grid, gw, grid).sum((1, 3))
    ws = pool(skin); ls = pool(skin * L)
    Lg = np.where(ws > grid * grid * 0.05, ls / np.maximum(ws, 1e-6), np.nan)
    m = np.nanmean(Lg)
    Lg = np.where(np.isnan(Lg), m, Lg)
    # 3x3 smoothing of the grid
    pad = np.pad(Lg, 1, mode='edge')
    Lg = sum(pad[i:i + gh, j:j + gw] for i in range(3) for j in range(3)) / 9.0
    ys = (np.arange(h) + 0.5) / grid - 0.5; xs = (np.arange(w) + 0.5) / grid - 0.5
    y0 = np.clip(np.floor(ys).astype(int), 0, gh - 1); y1 = np.clip(y0 + 1, 0, gh - 1); fy = np.clip(ys - y0, 0, 1)[:, None]
    x0 = np.clip(np.floor(xs).astype(int), 0, gw - 1); x1 = np.clip(x0 + 1, 0, gw - 1); fx = np.clip(xs - x0, 0, 1)[None, :]
    up = (Lg[y0][:, x0] * (1 - fx) + Lg[y0][:, x1] * fx) * (1 - fy) + (Lg[y1][:, x0] * (1 - fx) + Lg[y1][:, x1] * fx) * fy
    ratio = np.clip((m / np.maximum(up, 1e-4)) ** strength, 0.8, 1.3).astype(np.float32)
    out = px.copy(); out[..., :3] = rgb * ratio[..., None]   # whole atlas: only skin faces use this copy
    new = bpy.data.images.new(img.name.replace('.png', '') + '_delit', w, h, alpha=True)
    new.colorspace_settings.name = img.colorspace_settings.name
    new.pixels.foreach_set(out.ravel())
    # pack via a temp PNG (packing a generated image aborts headless: it needs a GPU context)
    import tempfile, os
    tmp = os.path.join(tempfile.mkdtemp(), new.name + '.png')
    new.filepath_raw = tmp; new.file_format = 'PNG'; new.save()
    bpy.data.images.remove(new)
    new = bpy.data.images.load(tmp); new.name = img.name.replace('.png', '') + '_delit'
    new.colorspace_settings.name = img.colorspace_settings.name; new.pack()
    log('delight: skin texels %.1f%%  ratio range %.2f..%.2f' % (skin.mean() * 100, ratio.min(), ratio.max()))
    return new

# ---------------------------------------------------------------- skin
def upgrade_skin(P, fr, delight=True):
    body = bpy.data.objects[f'{P}_Body']; _ensure_rest(body)
    mat = bpy.data.materials[f'{P}_Skin']; nt = mat.node_tree
    tex = nt.nodes['TEX_color']; img = tex.image
    if delight and LOOK['delight_strength'] > 0:
        tex.image = delight_image(img, [body], LOOK['delight_strength'], LOOK['delight_grid'])
    bsdf = nt.nodes['Principled BSDF']
    s, u, f = _face_coords(nt, fr)
    front = _smooth_mask(nt, _math(nt, 'MULTIPLY', f, -1.0), 0.2, 0.9)   # 1 on the face, 0 behind
    # ---- masks (ipd units; eye midpoint = 0)
    n = fr['nose'] - fr['E']; ns, nu = n.dot(fr['S']) / fr['d'], n.dot(fr['U']) / fr['d']
    forehead = _ellipse(nt, s, u, 0.0, 1.05, 0.85, 0.75, 0.5)
    noseband = _ellipse(nt, s, u, ns, nu * 0.55, 0.28, abs(nu) * 0.75 + 0.2, 0.5)
    chin = _ellipse(nt, s, u, 0.0, nu * 2.15, 0.35, 0.3, 0.6)
    tz = _math(nt, 'MINIMUM', _math(nt, 'ADD', _math(nt, 'ADD', forehead, noseband), chin), 1.0)
    tz = _math(nt, 'MULTIPLY', tz, front)
    cheekL = _ellipse(nt, s, u, 0.62, nu * 0.75, 0.42, 0.45, 0.7)
    cheekR = _ellipse(nt, s, u, -0.62, nu * 0.75, 0.42, 0.45, 0.7)
    cheeks = _math(nt, 'MULTIPLY', _math(nt, 'ADD', cheekL, cheekR), front)
    nosetip = _math(nt, 'MULTIPLY', _ellipse(nt, s, u, ns, nu * 0.9, 0.3, 0.35, 0.6), front)
    pr = _rest(nt, (-1600, -900))
    ears = _math(nt, 'ADD', _sphere(nt, pr, fr['ears'][0], 0.55 * fr['d']), _sphere(nt, pr, fr['ears'][1], 0.55 * fr['d']))
    # ---- base colour: de-lit albedo, slight sat lift, redness masks
    hsv = _node(nt, 'ShaderNodeHueSaturation', (-300, 400))
    hsv.inputs['Value'].default_value = LOOK['skin_value']
    lids = _math(nt, 'MULTIPLY', _math(nt, 'ADD', _ellipse(nt, s, u, 0.5, 0.05, 0.36, 0.26, 0.6), _ellipse(nt, s, u, -0.5, 0.05, 0.36, 0.26, 0.6)), front)
    nt.links.new(_math(nt, 'SUBTRACT', LOOK['skin_sat'], _math(nt, 'MULTIPLY', lids, LOOK['lid_desat'])), hsv.inputs['Saturation'])
    nt.links.new(tex.outputs['Color'], hsv.inputs['Color'])
    red = _math(nt, 'ADD', _math(nt, 'MULTIPLY', nosetip, LOOK['red_nose']),
                _math(nt, 'ADD', _math(nt, 'MULTIPLY', cheeks, LOOK['red_cheek']), _math(nt, 'MULTIPLY', ears, LOOK['red_ear'])))
    mix = _node(nt, 'ShaderNodeMix', (-100, 400)); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
    mix.inputs['B'].default_value = (*LOOK['red_color'], 1)
    nt.links.new(red, mix.inputs['Factor']); nt.links.new(hsv.outputs[0], mix.inputs['A'])
    # a multiply by a mid red darkens; compensate luminance so redness never darkens the skin
    lift = _node(nt, 'ShaderNodeMix', (100, 400)); lift.data_type = 'RGBA'; lift.blend_type = 'SCREEN'
    nt.links.new(_math(nt, 'MULTIPLY', red, 0.55), lift.inputs['Factor'])
    nt.links.new(mix.outputs['Result'], lift.inputs['A']); lift.inputs['B'].default_value = (0.55, 0.22, 0.18, 1)
    # short stubble: lower face below the nose (lips excluded), slight shadow + fine dark dots
    lowface = _math(nt, 'MULTIPLY', _ellipse(nt, s, u, 0.0, nu * 1.85, 1.05, abs(nu) * 1.0, 0.5), front)
    lips = _ellipse(nt, s, u, 0.0, nu * 1.45, 0.42, 0.11, 0.5)
    stub = _math(nt, 'MULTIPLY', lowface, _math(nt, 'SUBTRACT', 1.0, lips), clamp=True)
    pst = _rest(nt, (-1600, 700))
    dv = _node(nt, 'ShaderNodeTexVoronoi', (-1200, 700)); dv.inputs['Scale'].default_value = LOOK['stubble_scale']
    nt.links.new(pst, dv.inputs['Vector'])
    dots = _smooth_mask(nt, dv.outputs['Distance'], 0.08, 0.22)
    dark = _math(nt, 'ADD', LOOK['stubble'], _math(nt, 'MULTIPLY', dots, LOOK['stubble_dots']))
    sm = _node(nt, 'ShaderNodeMix', (300, 400)); sm.data_type = 'RGBA'; sm.blend_type = 'MULTIPLY'
    nt.links.new(_math(nt, 'MULTIPLY', stub, dark), sm.inputs['Factor'])
    nt.links.new(lift.outputs['Result'], sm.inputs['A']); sm.inputs['B'].default_value = (0.32, 0.26, 0.24, 1)
    nt.links.new(sm.outputs['Result'], bsdf.inputs['Base Color'])
    # ---- roughness map
    r0 = LOOK['rough_body']
    rmap = _math(nt, 'ADD', r0, _math(nt, 'MULTIPLY', tz, LOOK['rough_tzone'] - r0))
    rmap = _math(nt, 'ADD', rmap, _math(nt, 'MULTIPLY', cheeks, LOOK['rough_cheek'] - r0))
    tr = nt.nodes['Separate Color'].outputs['Green']
    rmap = _math(nt, 'ADD', _math(nt, 'MULTIPLY', rmap, 1 - LOOK['rough_tripo_mix']), _math(nt, 'MULTIPLY', tr, LOOK['rough_tripo_mix']))
    for l in list(bsdf.inputs['Metallic'].links): nt.links.remove(l)
    bsdf.inputs['Metallic'].default_value = 0.0
    # micro variation of roughness from the pore noise
    pr2 = _rest(nt, (-1600, -1300))
    vor = _node(nt, 'ShaderNodeTexVoronoi', (-1200, -1300)); vor.feature = 'F1'
    vor.inputs['Scale'].default_value = LOOK['pore_scale']; nt.links.new(pr2, vor.inputs['Vector'])
    noi = _node(nt, 'ShaderNodeTexNoise', (-1200, -1550)); noi.inputs['Scale'].default_value = LOOK['micro_scale']
    noi.inputs['Detail'].default_value = 4.0; nt.links.new(pr2, noi.inputs['Vector'])
    rmap = _math(nt, 'ADD', rmap, _math(nt, 'MULTIPLY', _math(nt, 'SUBTRACT', noi.outputs['Fac'], 0.5), 0.08))
    nt.links.new(rmap, bsdf.inputs['Roughness'])
    # ---- normal: Tripo normal map -> pores bump -> micro bump
    nm = nt.nodes['Normal Map']
    for l in list(nm.inputs['Strength'].links): nt.links.remove(l)
    arm = [n for n in nt.nodes if n.type == 'ATTRIBUTE' and n.attribute_name == 'armskin']
    st = LOOK['tripo_normal_strength']
    if arm: nt.links.new(_math(nt, 'MULTIPLY', _math(nt, 'MULTIPLY_ADD', arm[0].outputs['Fac'], -0.85, 1.0), st), nm.inputs['Strength'])
    else: nm.inputs['Strength'].default_value = st
    # pores = small round pits at the Voronoi cell centres (not a leathery cell grid)
    pores = _math(nt, 'SUBTRACT', 1.0, _smooth_mask(nt, vor.outputs['Distance'], 0.0, 0.30))
    b1 = _node(nt, 'ShaderNodeBump', (200, -700)); b1.inputs['Distance'].default_value = LOOK['bump_distance']
    nt.links.new(_math(nt, 'MULTIPLY', _math(nt, 'MULTIPLY_ADD', front, 0.6, 0.4), LOOK['pore_strength']), b1.inputs['Strength'])  # finer on hands
    nt.links.new(pores, b1.inputs['Height']); nt.links.new(nm.outputs['Normal'], b1.inputs['Normal'])
    b2 = _node(nt, 'ShaderNodeBump', (400, -700)); b2.inputs['Distance'].default_value = LOOK['bump_distance'] * 0.5
    b2.inputs['Strength'].default_value = LOOK['micro_strength']
    nt.links.new(noi.outputs['Fac'], b2.inputs['Height']); nt.links.new(b1.outputs['Normal'], b2.inputs['Normal'])
    nt.links.new(b2.outputs['Normal'], bsdf.inputs['Normal'])
    # ---- SSS / spec / coat
    bsdf.subsurface_method = 'RANDOM_WALK_SKIN'
    bsdf.inputs['Subsurface Weight'].default_value = LOOK['sss_weight']
    bsdf.inputs['Subsurface Radius'].default_value = LOOK['sss_radius']
    bsdf.inputs['Subsurface Scale'].default_value = LOOK['sss_scale']
    bsdf.inputs['Subsurface IOR'].default_value = LOOK['sss_ior']
    sb = _node(nt, 'ShaderNodeTexNoise', (-1200, -1800)); sb.inputs['Scale'].default_value = 300.0
    nt.links.new(pr2, sb.inputs['Vector'])
    k = LOOK['spec_breakup']
    nt.links.new(_math(nt, 'MULTIPLY', _math(nt, 'MULTIPLY_ADD', sb.outputs['Fac'], 2 * k, 1 - k), LOOK['spec_level']), bsdf.inputs['Specular IOR Level'])
    bsdf.inputs['IOR'].default_value = 1.4
    bsdf.inputs['Coat Weight'].default_value = LOOK['coat_weight']
    bsdf.inputs['Coat Roughness'].default_value = LOOK['coat_rough']
    bsdf.inputs['Coat IOR'].default_value = LOOK['coat_ior']
    nt.links.new(b1.outputs['Normal'], bsdf.inputs['Coat Normal'])
    log('skin upgraded:', mat.name)

# ---------------------------------------------------------------- eyes
def _eye_material(P):
    name = f'{P}_Eye_Zack'
    if name in bpy.data.materials: return bpy.data.materials[name]
    old = bpy.data.materials.get(f'{P}_Eye')
    ramp_src = old.node_tree.nodes.get('Color Ramp') if old else None
    iris_col = (0.15, 0.085, 0.035)
    if ramp_src:
        iris_col = tuple(max(ramp_src.color_ramp.elements, key=lambda e: sum(e.color[:3]) if e.position < 0.55 else -1).color[:3])
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']
    gen = _node(nt, 'ShaderNodeTexCoord', (-1600, 0)).outputs['Generated']
    c = _vmath(nt, 'MULTIPLY_ADD', gen, (2, 2, 2)); c.node.inputs[2].default_value = (-1, -1, -1)
    sx = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(c, sx.inputs[0])
    r = _math(nt, 'SQRT', _math(nt, 'ADD', _math(nt, 'MULTIPLY', sx.outputs['Y'], sx.outputs['Y']), _math(nt, 'MULTIPLY', sx.outputs['Z'], sx.outputs['Z'])))
    front = _math(nt, 'GREATER_THAN', sx.outputs['X'], 0.0)
    r = _math(nt, 'ADD', _math(nt, 'MULTIPLY', r, front), _math(nt, 'MULTIPLY', _math(nt, 'SUBTRACT', 1.0, front), 1.0))
    ang = _math(nt, 'ARCTAN2', sx.outputs['Z'], sx.outputs['Y'])
    # iris fibres: noise stretched along the radius
    cxyz = nt.nodes.new('ShaderNodeCombineXYZ')
    nt.links.new(_math(nt, 'MULTIPLY', ang, 6.0), cxyz.inputs['X']); nt.links.new(_math(nt, 'MULTIPLY', r, 1.5), cxyz.inputs['Y'])
    fib = _node(nt, 'ShaderNodeTexNoise', (-600, 300)); fib.inputs['Scale'].default_value = 9.0
    fib.inputs['Detail'].default_value = 6.0; nt.links.new(cxyz.outputs[0], fib.inputs['Vector'])
    ic = Vector(iris_col)
    ramp = _node(nt, 'ShaderNodeValToRGB', (-300, 0)); el = ramp.color_ramp.elements
    el[0].position = 0.0; el[0].color = (0.004, 0.003, 0.003, 1)
    el[1].position = 0.17; el[1].color = (0.006, 0.005, 0.004, 1)
    for p, k in ((0.21, 0.55), (0.30, 1.35), (0.44, 0.95), (0.52, 0.45)):
        e = el.new(p); e.color = (*(ic * k), 1)
    e = el.new(0.565); e.color = (0.025, 0.02, 0.018, 1)
    e = el.new(0.62); e.color = (*LOOK['sclera'], 1)
    e = el.new(1.0); e.color = (*(Vector(LOOK['sclera']) * Vector((0.93, 0.86, 0.82))), 1)
    nt.links.new(r, ramp.inputs['Fac'])
    # fibre modulation inside the iris band only
    iris_band = _math(nt, 'MULTIPLY', _math(nt, 'GREATER_THAN', r, 0.19), _math(nt, 'LESS_THAN', r, 0.56))
    fmix = _node(nt, 'ShaderNodeMix', (0, 0)); fmix.data_type = 'RGBA'; fmix.blend_type = 'OVERLAY'
    nt.links.new(_math(nt, 'MULTIPLY', iris_band, 0.85), fmix.inputs['Factor'])
    nt.links.new(ramp.outputs['Color'], fmix.inputs['A']); nt.links.new(fib.outputs['Color'], fmix.inputs['B'])
    # faint veins toward the sclera edge
    vn = _node(nt, 'ShaderNodeTexNoise', (-600, -300)); vn.inputs['Scale'].default_value = 4.0; vn.inputs['Detail'].default_value = 8.0
    nt.links.new(gen, vn.inputs['Vector'])
    vv = _node(nt, 'ShaderNodeTexVoronoi', (-400, -300)); vv.feature = 'DISTANCE_TO_EDGE'; vv.inputs['Scale'].default_value = 7.0
    nt.links.new(vn.outputs['Color'], vv.inputs['Vector'])
    vein = _smooth_mask(nt, vv.outputs['Distance'], 0.004, 0.03)
    edge = _math(nt, 'MULTIPLY', _smooth_mask(nt, _math(nt, 'MULTIPLY', r, -1.0), -1.0, -0.72), _math(nt, 'GREATER_THAN', r, 0.62))
    vmix = _node(nt, 'ShaderNodeMix', (200, 0)); vmix.data_type = 'RGBA'
    nt.links.new(_math(nt, 'MULTIPLY', _math(nt, 'MULTIPLY', vein, edge), LOOK['vein_amount']), vmix.inputs['Factor'])
    nt.links.new(fmix.outputs['Result'], vmix.inputs['A']); vmix.inputs['B'].default_value = (*LOOK['vein'], 1)
    nt.links.new(vmix.outputs['Result'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = LOOK['eye_rough']
    bsdf.subsurface_method = 'RANDOM_WALK'
    bsdf.inputs['Subsurface Weight'].default_value = 0.15
    bsdf.inputs['Subsurface Radius'].default_value = (1.0, 0.5, 0.4); bsdf.inputs['Subsurface Scale'].default_value = 0.001
    bsdf.inputs['Coat Weight'].default_value = 0.0
    return m

def _cornea_material(P):
    name = f'{P}_Cornea'
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
    out = nt.nodes['Material Output']
    tr = _node(nt, 'ShaderNodeBsdfTransparent', (-300, 100))
    gl = _node(nt, 'ShaderNodeBsdfGlossy', (-300, -100)); gl.distribution = 'GGX'
    gl.inputs['Roughness'].default_value = LOOK['cornea_rough']
    fr = _node(nt, 'ShaderNodeFresnel', (-300, 300)); fr.inputs['IOR'].default_value = LOOK['cornea_ior']
    mx = _node(nt, 'ShaderNodeMixShader', (0, 0))
    # wet film: Fresnel-weighted mirror spec over a fully transparent shell. True refraction
    # (transmission) blacks out the iris in Cycles with caustics off (LESSONS_LEARNED 3).
    nt.links.new(_math(nt, 'ADD', fr.outputs[0], 0.02), mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
    m.blend_method = 'HASHED' if hasattr(m, 'blend_method') else None
    return m

def upgrade_eye_surface(P):
    """Static Tripo mesh: the eyes are painted on the head surface. The eye faces get their own
    wet material: Tripo texture under a clear coat at the cornea IOR (gloss + catchlight)."""
    m = bpy.data.materials.get(f'{P}_EyeSurface')
    if not m: return
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    for l in list(b.inputs['Roughness'].links) + list(b.inputs['Metallic'].links): nt.links.remove(l)
    b.inputs['Roughness'].default_value = 0.25; b.inputs['Metallic'].default_value = 0.0
    b.inputs['Coat Weight'].default_value = 1.0; b.inputs['Coat Roughness'].default_value = LOOK['cornea_rough']
    b.inputs['Coat IOR'].default_value = LOOK['cornea_ior']; b.inputs['Specular IOR Level'].default_value = 0.5
    hsv = nt.nodes.new('ShaderNodeHueSaturation'); hsv.inputs['Value'].default_value = 1.08
    nt.links.new(nt.nodes['TEX_color'].outputs['Color'], hsv.inputs['Color']); nt.links.new(hsv.outputs[0], b.inputs['Base Color'])
    log('eye surface upgraded')

def upgrade_eyes(P):
    if f'{P}_Eye_L' not in bpy.data.objects:
        return upgrade_eye_surface(P)
    em = _eye_material(P); cm = _cornea_material(P)
    for s in ('L', 'R'):
        e = bpy.data.objects[f'{P}_Eye_{s}']
        e.data.materials.clear(); e.data.materials.append(em)
        cn = f'{P}_Cornea_{s}'
        if cn in bpy.data.objects: continue
        c = e.copy(); c.data = e.data.copy(); c.name = cn; c.data.name = cn
        for col in e.users_collection: col.objects.link(c)
        co = _co(c); ctr = co.mean(0); rad = np.linalg.norm(co - ctr, axis=1).mean()
        # forward axis of the eye = the Generated +X (the eyeball was built facing local +X of its bbox)
        bb = np.array([tuple(v) for v in c.bound_box]); fwd = np.array([1.0, 0, 0])
        rel = co - ctr; nrm = rel / np.linalg.norm(rel, axis=1, keepdims=True)
        cosang = nrm @ fwd
        bulge = LOOK['cornea_bulge'] * np.clip((cosang - 0.80) / 0.2, 0, 1) ** 1.5
        new = ctr + rel * LOOK['cornea_shell'] + nrm * bulge[:, None]
        c.data.vertices.foreach_set('co', new.ravel()); c.data.update()
        c.data.materials.clear(); c.data.materials.append(cm)
        c.visible_shadow = False
        log('cornea', cn, 'radius %.4f' % rad)

# ---------------------------------------------------------------- hair
def upgrade_hair(P, fr, flyaways=True):
    hair = bpy.data.objects.get(f'{P}_Hair')
    if not hair or bpy.context.scene.get('zack_hair_curves'): return   # real strands: shell is a dark under-layer
    _ensure_rest(hair)
    mat = bpy.data.materials.get(f'{P}_Hair') or hair.data.materials[0]; nt = mat.node_tree; bsdf = nt.nodes['Principled BSDF']
    co = _co(hair); hc = np.array(fr['head_center'])
    dist = np.linalg.norm(co - hc, axis=1); r_in, r_out = np.percentile(dist, 8), np.percentile(dist, 97)
    p = _rest(nt, (-1400, 400))
    dd = _vmath(nt, 'DISTANCE', p, tuple(hc))
    mr = nt.nodes.new('ShaderNodeMapRange'); nt.links.new(dd, mr.inputs['Value'])
    mr.inputs['From Min'].default_value = r_in; mr.inputs['From Max'].default_value = r_out
    mr.inputs['To Min'].default_value = LOOK['hair_root']; mr.inputs['To Max'].default_value = LOOK['hair_tip']
    tex = nt.nodes['TEX_color']
    mul = _node(nt, 'ShaderNodeMix', (-200, 400)); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'
    mul.inputs['Factor'].default_value = 1.0
    cm = nt.nodes.new('ShaderNodeCombineColor'); [nt.links.new(mr.outputs[0], cm.inputs[i]) for i in range(3)]
    nt.links.new(tex.outputs['Color'], mul.inputs['A']); nt.links.new(cm.outputs[0], mul.inputs['B'])
    nt.links.new(mul.outputs['Result'], bsdf.inputs['Base Color'])
    for l in list(bsdf.inputs['Roughness'].links) + list(bsdf.inputs['Metallic'].links): nt.links.remove(l)
    bsdf.inputs['Metallic'].default_value = 0.0; bsdf.inputs['Roughness'].default_value = LOOK['hair_rough']
    bsdf.inputs['Anisotropic'].default_value = LOOK['hair_aniso']
    tg = nt.nodes.new('ShaderNodeTangent'); tg.direction_type = 'RADIAL'; tg.axis = 'Z'
    nt.links.new(tg.outputs[0], bsdf.inputs['Tangent'])
    bsdf.inputs['Sheen Weight'].default_value = LOOK['hair_sheen']; bsdf.inputs['Sheen Roughness'].default_value = 0.35
    bsdf.inputs['Specular IOR Level'].default_value = LOOK['hair_spec']
    bsdf.inputs['Coat Weight'].default_value = 0.0
    # strand break-up: fine noise bump over the Tripo normal
    hn = _node(nt, 'ShaderNodeTexNoise', (-900, -600)); hn.inputs['Scale'].default_value = LOOK['hair_bump_scale']
    hn.inputs['Detail'].default_value = 8.0; nt.links.new(p, hn.inputs['Vector'])
    hb = _node(nt, 'ShaderNodeBump', (-300, -600)); hb.inputs['Strength'].default_value = LOOK['hair_bump']
    hb.inputs['Distance'].default_value = 0.0004; nt.links.new(hn.outputs['Fac'], hb.inputs['Height'])
    nm = nt.nodes.get('Normal Map')
    if nm: nt.links.new(nm.outputs['Normal'], hb.inputs['Normal'])
    nt.links.new(hb.outputs['Normal'], bsdf.inputs['Normal'])
    # eyebrows (on a static Tripo mesh they sit in the hair part): lower contrast, rougher
    s_, u_, f_ = _face_coords(nt, fr)
    brow = _math(nt, 'MULTIPLY', _ellipse(nt, s_, u_, 0.0, 0.55, 1.35, 0.32, 0.5), _smooth_mask(nt, _math(nt, 'MULTIPLY', f_, -1.0), -0.1, 0.4))
    bm = _node(nt, 'ShaderNodeMix', (0, 400)); bm.data_type = 'RGBA'
    nt.links.new(_math(nt, 'MULTIPLY', brow, LOOK['brow_soften']), bm.inputs['Factor'])
    nt.links.new(mul.outputs['Result'], bm.inputs['A']); bm.inputs['B'].default_value = (*LOOK['brow_color'], 1)
    nt.links.new(bm.outputs['Result'], bsdf.inputs['Base Color'])
    nt.links.new(_math(nt, 'ADD', LOOK['hair_rough'], _math(nt, 'MULTIPLY', brow, LOOK['brow_rough'] - LOOK['hair_rough'])), bsdf.inputs['Roughness'])
    if flyaways: _flyaways(P, hair, co, hc, r_out, mat)
    log('hair upgraded, root/tip radius %.3f/%.3f' % (r_in, r_out))

def _flyaways(P, hair, co, hc, r_out, mat):
    name = f'{P}_Flyaways'
    if name in bpy.data.objects: return
    rig = bpy.data.objects.get(f'{P}_Rig')
    rnd = random.Random(7)
    dist = np.linalg.norm(co - hc, axis=1)
    outer = np.where(dist > np.percentile(dist, 85))[0]
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = LOOK['flyaway_radius']; cu.bevel_resolution = 0
    for _ in range(LOOK['flyaways']):
        i = int(outer[rnd.randrange(len(outer))]); p0 = Vector(co[i])
        out = (p0 - Vector(hc)).normalized()
        if out.z < -0.3: continue
        side = out.cross(Vector((0, 0, 1)))
        if side.length < 1e-3: side = Vector((1, 0, 0))
        side.normalize()
        L = rnd.uniform(*LOOK['flyaway_len']); n = 6
        sp = cu.splines.new('BEZIER'); sp.bezier_points.add(n - 1)
        curl = rnd.uniform(-1, 1); lift = rnd.uniform(0.0, 0.6)
        pts = []
        for k in range(n):
            t = k / (n - 1)
            d = (out * (0.35 + 0.65 * t) + side * curl * math.sin(t * 2.4) * 0.6 + Vector((0, 0, lift * t))).normalized()
            pts.append(p0 - out * 0.004 + d * L * t + Vector((0, 0, -0.25 * L * t * t)))
        for k, bp in enumerate(sp.bezier_points):
            bp.co = pts[k]; bp.handle_left_type = bp.handle_right_type = 'AUTO'
            bp.radius = 1.0 - 0.85 * (k / (n - 1))
    ob = bpy.data.objects.new(name, cu)
    for col in hair.users_collection: col.objects.link(ob)
    cu.materials.append(mat)
    if rig is None:
        log('flyaways', len(cu.splines), '(static)'); return
    # rigid on the Head bone, keeping the current world placement
    ob.parent = rig; ob.parent_type = 'BONE'; ob.parent_bone = 'mixamorig:Head'
    pb = rig.data.bones['mixamorig:Head']
    ob.matrix_parent_inverse = (rig.matrix_world @ Matrix.Translation(pb.tail_local) @ pb.matrix_local.to_3x3().to_4x4()).inverted()
    log('flyaways', len(cu.splines))

# ---------------------------------------------------------------- cloth
def upgrade_cloth(P):
    for part, knit in ((f'{P}_Shirt', 1.0), (f'{P}_Trousers', 0.6)):
        o = bpy.data.objects.get(part)
        if not o: continue
        _ensure_rest(o)
        for mat in [m for m in o.data.materials if m and (m.name == part or len(o.data.materials) == 1)]:
            nt = mat.node_tree; bsdf = nt.nodes.get('Principled BSDF')
            if not bsdf or mat.get('zack_cloth'): continue
            mat['zack_cloth'] = 1
            for l in list(bsdf.inputs['Metallic'].links): nt.links.remove(l)
            bsdf.inputs['Metallic'].default_value = 0.0
            src = bsdf.inputs['Roughness'].links[0].from_socket if bsdf.inputs['Roughness'].links else None
            r = _math(nt, 'MAXIMUM', src if src else 0.8, LOOK['cloth_rough_min'])
            nt.links.new(r, bsdf.inputs['Roughness'])
            bsdf.inputs['Sheen Weight'].default_value = LOOK['cloth_sheen']
            bsdf.inputs['Sheen Roughness'].default_value = LOOK['cloth_sheen_rough']
            bsdf.inputs['Specular IOR Level'].default_value = LOOK['cloth_spec']
            bsdf.inputs['Coat Weight'].default_value = 0.0
            # knit: fine wale rows (wave) x stitch loops (voronoi) in rest space
            p = _rest(nt, (-1400, -900))
            wv = _node(nt, 'ShaderNodeTexWave', (-1100, -900)); wv.wave_type = 'BANDS'; wv.bands_direction = 'Z'
            wv.inputs['Scale'].default_value = LOOK['knit_scale'] * 0.5; wv.inputs['Distortion'].default_value = 2.0
            wv.inputs['Detail'].default_value = 1.0; nt.links.new(p, wv.inputs['Vector'])
            vo = _node(nt, 'ShaderNodeTexVoronoi', (-1100, -1150)); vo.inputs['Scale'].default_value = LOOK['knit_scale']
            nt.links.new(p, vo.inputs['Vector'])
            h = _math(nt, 'MULTIPLY', wv.outputs['Fac'], vo.outputs['Distance'])
            bp = _node(nt, 'ShaderNodeBump', (-300, -900)); bp.inputs['Strength'].default_value = LOOK['knit_strength'] * knit
            bp.inputs['Distance'].default_value = 0.0003
            nt.links.new(h, bp.inputs['Height'])
            nmap = nt.nodes.get('Normal Map')
            if nmap: nt.links.new(nmap.outputs['Normal'], bp.inputs['Normal'])
            nt.links.new(bp.outputs['Normal'], bsdf.inputs['Normal'])
            log('cloth upgraded:', mat.name)

# ---------------------------------------------------------------- entry
def detect_prefix():
    for o in bpy.data.objects:
        if o.name.endswith('_Body') and f"{o.name[:-5]}_Eye_L" in bpy.data.objects: return o.name[:-5]
    for o in bpy.data.objects:
        if o.name.endswith('_Body') and 'tripo_static_eyes' in bpy.context.scene: return o.name[:-5]
    raise RuntimeError('no <P>_Body with <P>_Eye_L found')

def upgrade(prefix=None, delight=True, flyaways=True):
    P = prefix or detect_prefix()
    if bpy.context.scene.get('zack_hair_curves'):     # real strands exist: no painted stubble, no flyaways
        LOOK['stubble'] = 0.0; LOOK['stubble_dots'] = 0.0; flyaways = False
    fr = face_frame(P)
    upgrade_skin(P, fr, delight)
    upgrade_eyes(P)
    upgrade_hair(P, fr, flyaways)
    upgrade_cloth(P)
    skin = bpy.data.materials.get(f'{P}_Skin')
    for o in bpy.data.objects:               # every object wearing the skin (body, split brow strip, ...)
        if o.type == 'MESH' and skin and skin.name in [m.name for m in o.data.materials if m]:
            o.pass_index = LOOK['skin_pass_index']   # compositor keeps the global saturation off the skin
    bpy.context.scene['zack_look'] = 'v3'
    return P

if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    out = argv[0] if argv and not argv[0].startswith('--') else None
    def opt(k, d):
        return type(d)(argv[argv.index(k) + 1]) if k in argv else d
    LOOK['delight_strength'] = opt('--delight', LOOK['delight_strength'])
    P = upgrade(opt('--prefix', None) or None, '--no-delight' not in argv, '--no-flyaways' not in argv)
    if out:
        bpy.ops.file.pack_all()
        bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
        log('saved', out)
