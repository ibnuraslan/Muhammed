"""Prepare a raw (unrigged) Tripo GLB for the Zack look: one mesh + one atlas in, separate
parts out (<P>_Body skin, <P>_Hair, <P>_Shirt, <P>_Trousers, <P>_Footwear, eye regions as
<P>_Eye material) so zack_look.upgrade() can shade it like a rigged cast character.

Parts are classified per face from the albedo texel under the face (hue / saturation /
lightness) plus height on the body, then cleaned by one vertex-vote smoothing pass.
Eyes are found as the two clusters of white sclera texels on the front of the head.

  import tripo_static; P = tripo_static.prepare('model.glb', prefix='Hero', height=1.80)
"""
import bpy, math, colorsys
import numpy as np
from mathutils import Vector

CLASSES = ['skin', 'hair', 'shirt', 'trousers', 'footwear', 'eye']

def log(*a): print('[tripo_static]', *a)

def _img_array(img):
    w, h = img.size
    a = np.empty(w * h * 4, np.float32); img.pixels.foreach_get(a)
    return a.reshape(h, w, 4)[..., :3]

def prepare(glb, prefix='Hero', height=1.80):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    bpy.ops.import_scene.gltf(filepath=glb)
    ob = [o for o in bpy.data.objects if o.type == 'MESH'][0]
    s = height / ob.dimensions.z
    ob.scale = (s, s, s); bpy.context.view_layer.update()
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    me = ob.data
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    co[:, 2] -= co[:, 2].min(); me.vertices.foreach_set('co', co.ravel()); me.update()
    src = me.materials[0]; nt = src.node_tree
    tex = [n for n in nt.nodes if n.type == 'TEX_IMAGE']
    col = next(n for n in tex if 'basecolor' in n.image.name or 'color' in n.image.name.lower())
    col.name = 'TEX_color'
    for n in tex:
        if n.image.name.endswith('_rm') or '_rm' in n.image.name: n.name = 'TEX_rm'
        if 'normal' in n.image.name: n.name = 'TEX_normal'
    for n in nt.nodes:
        if n.type == 'SEPARATE_COLOR': n.name = 'Separate Color'
        if n.type == 'NORMAL_MAP': n.name = 'Normal Map'
        if n.type == 'BSDF_PRINCIPLED': n.name = 'Principled BSDF'
    # ---- per-face texel colour
    A = _img_array(col.image); H, W = A.shape[:2]
    nf = len(me.polygons); nl = len(me.loops)
    uv = np.empty(nl * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
    ls = np.empty(nf, np.int64); me.polygons.foreach_get('loop_start', ls)
    lt = np.empty(nf, np.int64); me.polygons.foreach_get('loop_total', lt)
    fuv = np.add.reduceat(uv, ls) / lt[:, None]
    px = np.clip((fuv[:, 0] % 1) * W, 0, W - 1).astype(int); py = np.clip((fuv[:, 1] % 1) * H, 0, H - 1).astype(int)
    rgb = A[py, px]
    fc = np.empty(nf * 3); me.polygons.foreach_get('center', fc); fc = fc.reshape(-1, 3)
    mx = rgb.max(1); mn = rgb.min(1); L = (mx + mn) / 2; sat = (mx - mn) / np.maximum(mx, 1e-4)
    r, g, b = rgb.T
    hue = (np.degrees(np.arctan2(np.sqrt(3) * (g - b), 2 * r - g - b)) + 360) % 360
    z = fc[:, 2]; Hh = height
    head = z > 0.835 * Hh
    # body x/y frame: the model faces +X (Tripo export) -- check by the nose: most forward head point
    hx = fc[head, 0]; front_sign = 1.0 if np.percentile(hx, 99.5) - hx.mean() > hx.mean() - np.percentile(hx, 0.5) else -1.0
    cls = np.zeros(nf, np.int8)                     # skin by default
    dark = mx < 0.20
    cls[(z > 0.86 * Hh) & dark] = 1                 # hair (and brows: fine with the hair shader)
    shirtish = (sat > 0.60) & (hue > 18) & (hue < 60) & (mx > 0.45) & (z > 0.45 * Hh) & (z < 0.84 * Hh)
    cls[shirtish] = 2
    greyish = (sat < 0.18) & (z < 0.60 * Hh) & (z > 0.04 * Hh)
    cls[greyish] = 3
    cls[(z < 0.06 * Hh) & ~((hue < 40) & (sat > 0.2) & (sat < 0.6) & (mx > 0.35))] = 4
    # sleeves/shirt that is not saturated enough (shade): neighbours decide below
    # ---- eyes: white texels on the front of the head
    fwd = (fc[:, 0] - fc[head, 0].mean()) * front_sign
    white = head & (L > 0.55) & (sat < 0.22) & (fwd > 0.06) & (z < 0.95 * Hh)
    ymid = np.median(fc[head, 1])
    eyes = []
    for thr_L, thr_s in ((0.55, 0.22), (0.45, 0.30), (0.38, 0.35)):
        white = head & (L > thr_L) & (sat < thr_s) & (fwd > 0.06) & (z < 0.95 * Hh) & (z > 0.88 * Hh)
        eyes = []
        for sgn in (1, -1):
            sel = white & ((fc[:, 1] - ymid) * sgn > 0.012) & ((fc[:, 1] - ymid) * sgn < 0.06)
            if sel.sum() < 20: break
            eyes.append(np.median(fc[sel], axis=0))
        if len(eyes) == 2: break
    if len(eyes) != 2:
        # geometric fallback: eye line at 0.916 H, +-3.2 cm from the face centre, on the front surface
        ze = 0.916 * Hh; band = head & (np.abs(z - ze) < 0.012)
        eyes = []
        for sgn in (1, -1):
            sel = band & (np.abs((fc[:, 1] - ymid) - sgn * 0.032) < 0.008)
            c = fc[sel][np.argmax(fwd[sel])].copy(); c[0] -= 0.004 * front_sign
            eyes.append(c)
        log('eyes: no sclera cluster found, using the geometric fallback')
    if len(eyes) == 2:
        for c in eyes:
            d = np.linalg.norm(fc - c, axis=1)
            near = d < 0.0115
            eyeface = near & ~((hue < 40) & (sat > 0.18) & (sat < 0.62) & (L > 0.30))
            cls[eyeface] = 5
        log('eyes at', [np.round(e, 3).tolist() for e in eyes])
    # ---- one vertex-vote smoothing pass (skip eyes)
    vi = np.empty(nl, np.int64); me.loops.foreach_get('vertex_index', vi)
    face_of_loop = np.repeat(np.arange(nf), lt)
    votes = np.zeros((len(me.vertices), len(CLASSES)), np.float32)
    np.add.at(votes, (vi, cls[face_of_loop]), 1.0)
    fv = np.zeros((nf, len(CLASSES)), np.float32)
    np.add.at(fv, face_of_loop, votes[vi])
    sm = fv.argmax(1).astype(np.int8)
    sm[cls == 5] = 5; sm[(sm == 5) & (cls != 5)] = cls[(sm == 5) & (cls != 5)]
    cls = sm
    log('class counts', {CLASSES[i]: int((cls == i).sum()) for i in range(len(CLASSES))})
    # ---- materials
    P = prefix
    mats = {}
    names = {'skin': f'{P}_Skin', 'hair': f'{P}_Hair', 'shirt': f'{P}_Shirt', 'trousers': f'{P}_Trousers',
             'footwear': f'{P}_Footwear', 'eye': f'{P}_EyeSurface'}
    me.materials.clear()
    for c in CLASSES:
        m = src.copy(); m.name = names[c]; mats[c] = m; me.materials.append(m)
    me.polygons.foreach_set('material_index', cls.astype(np.int32))
    me.update()
    # ---- split into objects
    ob.name = f'{P}_Body'; me.name = f'{P}_Body'
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT')
    for c in ('hair', 'shirt', 'trousers', 'footwear'):
        ob.active_material_index = CLASSES.index(c)
        bpy.ops.object.material_slot_select()
        bpy.ops.mesh.separate(type='SELECTED')
        bpy.ops.mesh.select_all(action='DESELECT')
    bpy.ops.object.mode_set(mode='OBJECT')
    for o in bpy.data.objects:
        if o.type != 'MESH' or o == ob: continue
        used = {o.data.materials[p.material_index].name for p in o.data.polygons[:2000]} if o.data.polygons else set()
        for c in ('hair', 'shirt', 'trousers', 'footwear'):
            if names[c] in used: o.name = names[c]; o.data.name = names[c]
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.material_slot_remove_unused()
    bpy.context.scene['tripo_static_eyes'] = [list(map(float, e)) for e in eyes]
    bpy.context.scene['tripo_static_front'] = front_sign
    return P, [Vector(e) for e in eyes], front_sign
