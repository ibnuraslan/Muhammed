"""Real 3D eyes for a static Tripo character whose eyes are painted on the face surface.
  blender -b char_static.blend --python blender/look/eyes3d.py -- out.blend
(after tripo_static.prepare, before hair_curves.build)

* Each eye opening is measured from the <P>_EyeSurface faces (an ellipse in the face frame).
  The two openings are made symmetric (mean size, mirrored centre) so both eyes match.
* The painted eye faces are deleted, so the opening is a real hole in the face.
* An eyeball (UV sphere, radius from the opening width, 11.5-12.5 mm) sits behind the hole: its
  front is 0.6 mm behind the opening plane, looking along the face forward axis.
  Material = zack_look's procedural eyeball (off-white sclera with faint veins, brown/hazel
  fibrous iris, dark pupil, limbal ring).
* Cornea: a separate shell (x1.012, 0.8 mm bulge over the iris) with the wet-film shader
  (Fresnel IOR 1.376 mix of transparent + sharp glossy: true refraction blacks out the iris in
  Cycles with caustics off, LESSONS_LEARNED section 3).
* Socket: a dark, slightly larger sphere behind each eyeball hides any gap at the corners.
The opening ellipses are stored in scene['zack_eyes'] for the lashes.
"""
import bpy, sys, os, math
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zack_look as ZL

EYE = dict(iris_color=(0.11, 0.055, 0.022), sclera=(0.66, 0.61, 0.57), pass_index=7, radius_min=0.0108, radius_max=0.0115, behind=0.0005, rim=0.0, hole=0.85, hole_top=0.62, hole_bot=0.90,
           cornea_shell=1.006, cornea_bulge=0.0004, socket_scale=1.05, lift=0.0020, veins=0.10, wide=1.08)

def log(*a): print('[eyes3d]', *a, flush=True)

def _sphere(name, radius, segs=48, rings=32):
    import bmesh
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=radius)
    for f in bm.faces: f.smooth = True
    bm.to_mesh(me); bm.free()
    return me

def build(prefix=None):
    P = prefix or ZL.detect_prefix()
    fr = ZL.face_frame(P)
    body = bpy.data.objects[f'{P}_Body']; me = body.data
    names = [m.name for m in me.materials]
    if f'{P}_EyeSurface' not in names: log('no eye faces; nothing to do'); return
    ei = names.index(f'{P}_EyeSurface')
    mi = np.empty(len(me.polygons), np.int64); me.polygons.foreach_get('material_index', mi)
    c = np.empty(len(me.polygons) * 3); me.polygons.foreach_get('center', c); c = c.reshape(-1, 3)
    E = np.array(fr['E']); S = np.array(fr['S']); U = np.array(fr['U']); F = np.array(fr['F']); d = fr['d']
    rel = c - E; s = rel @ S / d; u = rel @ U / d; f = rel @ F / d
    eyes = {}
    for sg, key in ((1, 'L'), (-1, 'R')):
        m = (mi == ei) & (s * sg > 0.05)
        if m.sum() < 10: continue
        cs, cu = float(np.median(s[m])), float(np.median(u[m]))
        a = float(np.percentile(np.abs(s[m] - cs), 98)); b = float(np.percentile(np.abs(u[m] - cu), 98))
        eyes[key] = dict(cs=cs, cu=cu, a=a, b=b, cf=float(np.percentile(f[m], 90)))
    if len(eyes) != 2: log('could not measure both eyes'); return
    # symmetric openings: mean size, mirrored centres about the face midline
    a = max((eyes['L']['a'] + eyes['R']['a']) / 2, 0.18); b = max((eyes['L']['b'] + eyes['R']['b']) / 2, 0.07)
    # keep each eye's measured centre (mirroring moved the ellipse off one eye and cut its lid);
    # share only the size so both eyes and lash sets match
    for key in ('L', 'R'):
        eyes[key].update(a=a, b=b, a_cut=a * EYE['hole'], b_top=b * EYE['hole_top'], b_bot=b * EYE['hole_bot'])
    cs = (abs(eyes['L']['cs']) + abs(eyes['R']['cs'])) / 2; cu = eyes['L']['cu']
    bpy.context.scene['zack_eyes'] = {k: dict(v) for k, v in eyes.items()}
    log('opening (ipd units): half-width %.3f half-height %.3f, centre s=+-%.3f u=%.3f' % (a, b, cs, cu))
    # delete the painted eye faces (a real hole) -- grow by one ring of faces to clear the rim
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    # clean almond hole: every face whose centre is inside the measured ellipse (front of the head)
    inside = np.zeros(len(c), bool)
    for k in eyes.values():
        bb = np.where(u > k['cu'], k['b'] * EYE['hole_top'], k['b'] * EYE['hole_bot'])   # upper lid sits lower
        e = ((s - k['cs']) / (k['a'] * EYE['hole'])) ** 2 + ((u - k['cu']) / bb) ** 2
        inside |= (e < 1.0) & (f > k['cf'] - 0.5)
    kill = {bm.faces[i] for i in np.where(inside | (mi == ei))[0]}
    ring = set()
    for fc in kill:
        for v in fc.verts:
            for lf in v.link_faces:
                if lf not in kill:
                    cc = np.array(lf.calc_center_median()); rr = cc - E
                    ss, uu = rr @ S / d, rr @ U / d
                    for k in eyes.values():
                        if ((ss - k['cs']) / k['a']) ** 2 + ((uu - k['cu']) / k['b']) ** 2 < EYE['rim']: ring.add(lf)
    bmesh.ops.delete(bm, geom=list(kill | ring), context='FACES')
    bm.to_mesh(me); bm.free(); me.update()
    log('deleted painted eye faces:', len(kill), '+ rim', len(ring))
    # eyeballs
    ZL.LOOK['vein_amount'] = EYE['veins']      # faint: broad veins greyed the outer sclera (white-ring look)
    em = ZL._eye_material(P)
    nt_ = em.node_tree
    ramp = [n for n in nt_.nodes if n.type == 'VALTORGB'][0]
    ic = Vector(EYE['iris_color']); sc = Vector(EYE['sclera'])
    el = ramp.color_ramp.elements
    while len(el) > 2: el.remove(el[-1])
    stops = [(0.0, (0.004, 0.003, 0.003)), (0.14, (0.006, 0.005, 0.004)), (0.17, tuple(ic * 0.45)),
             (0.26, tuple(ic * 1.15)), (0.35, tuple(ic * 0.85)), (0.43, tuple(ic * 0.40)),
             (0.46, (0.03, 0.025, 0.022)), (0.51, tuple(sc)), (1.0, tuple(sc * Vector((0.93, 0.87, 0.84))))]
    el[0].position, el[0].color = stops[0][0], (*stops[0][1], 1)
    el[1].position, el[1].color = stops[-1][0], (*stops[-1][1], 1)
    for pos, c_ in stops[1:-1]:
        e = el.new(pos); e.color = (*c_, 1)
    for n in nt_.nodes:                                       # gentler fibres, iris band only
        if n.type == 'MATH' and n.operation == 'MULTIPLY' and abs(n.inputs[1].default_value - 0.85) < 1e-3:
            n.inputs[1].default_value = 0.35
        if n.type == 'MATH' and n.operation == 'GREATER_THAN' and abs(n.inputs[1].default_value - 0.62) < 1e-3:
            n.inputs[1].default_value = 0.50                  # veins start just outside the smaller iris
        if n.type == 'MATH' and n.operation == 'LESS_THAN' and abs(n.inputs[1].default_value - 0.56) < 1e-3:
            n.inputs[1].default_value = 0.44
    # lid / socket shading on the eyeball: ambient occlusion within 5 mm darkens the sclera near the lids
    bs = nt_.nodes['Principled BSDF']
    if bs.inputs['Base Color'].links and not any(n.type == 'AMBIENT_OCCLUSION' for n in nt_.nodes):
        src = bs.inputs['Base Color'].links[0].from_socket
        ao = nt_.nodes.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = 0.005; ao.samples = 8
        pw = nt_.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 1.6
        nt_.links.new(ao.outputs['AO'], pw.inputs[0])
        mm = nt_.nodes.new('ShaderNodeMix'); mm.data_type = 'RGBA'; mm.blend_type = 'MULTIPLY'; mm.inputs['Factor'].default_value = 1.0
        nt_.links.new(src, mm.inputs['A'])
        cc = nt_.nodes.new('ShaderNodeCombineColor')
        for i in range(3): nt_.links.new(pw.outputs[0], cc.inputs[i])
        nt_.links.new(cc.outputs[0], mm.inputs['B']); nt_.links.new(mm.outputs['Result'], bs.inputs['Base Color'])
    cm = ZL._cornea_material(P)
    sock = bpy.data.materials.get(f'{P}_EyeSocket') or bpy.data.materials.new(f'{P}_EyeSocket')
    sock.use_nodes = True; sb = sock.node_tree.nodes['Principled BSDF']
    sb.inputs['Base Color'].default_value = (0.42, 0.17, 0.15, 1); sb.inputs['Roughness'].default_value = 0.4   # caruncle pink, not a black gap
    R = float(np.clip(a * d * 0.88, EYE['radius_min'], EYE['radius_max']))
    rot = Matrix((Vector(F), Vector(S), Vector(U))).transposed().to_4x4()   # local +X = forward
    for key, k in eyes.items():
        front = Vector(E + S * k['cs'] * d + U * k['cu'] * d + F * k['cf'] * d)
        ctr = front - Vector(F) * (R + EYE['behind']) + Vector(U) * EYE['lift']   # upper lid tucks over the iris top
        for nm, rad, mat, scale in ((f'{P}_Eye_{key}', R, em, 1.0), (f'{P}_EyeSocket_{key}', R, sock, EYE['socket_scale'])):
            o = bpy.data.objects.new(nm, _sphere(nm, rad * scale)); body.users_collection[0].objects.link(o)
            o.matrix_world = Matrix.Translation(ctr) @ rot @ Matrix.Diagonal((1.0, EYE['wide'], 1.0, 1.0))   # fills the lid corners
            if nm.startswith(f'{P}_EyeSocket'): o.location = ctr - Vector(F) * R * 0.6   # stays behind the eyeball's equator
            o.data.materials.append(mat); o.pass_index = EYE['pass_index']   # keep global saturation off the eyes
        # cornea shell with a bulge over the iris (local +X)
        cmesh = _sphere(f'{P}_Cornea_{key}', R)
        v = np.empty(len(cmesh.vertices) * 3); cmesh.vertices.foreach_get('co', v); v = v.reshape(-1, 3)
        nrm = v / np.linalg.norm(v, axis=1, keepdims=True)
        bulge = EYE['cornea_bulge'] * np.clip((nrm[:, 0] - 0.80) / 0.2, 0, 1) ** 1.5
        v = v * EYE['cornea_shell'] + nrm * bulge[:, None]
        cmesh.vertices.foreach_set('co', v.ravel()); cmesh.update()
        co_ = bpy.data.objects.new(f'{P}_Cornea_{key}', cmesh); body.users_collection[0].objects.link(co_)
        co_.matrix_world = Matrix.Translation(ctr) @ rot @ Matrix.Diagonal((1.0, EYE['wide'], 1.0, 1.0)); cmesh.materials.append(cm); co_.visible_shadow = False
        co_.pass_index = EYE['pass_index']
    log('eyeballs R=%.4f m, front %.1f mm behind the opening' % (R, EYE['behind'] * 1000))
    paint_lids(P, fr, eyes)

def paint_lids(P, fr, eyes, reach=1.7):
    """Repaint painted sclera (white) and eyeliner/lash (very dark) texels on the skin around
    each opening to the surrounding lid tone, so only the 3D eye and strand lashes remain."""
    import hair_curves as HC
    body = bpy.data.objects[f'{P}_Body']; me = body.data
    skin = bpy.data.materials[f'{P}_Skin']; tex = skin.node_tree.nodes['TEX_color']; img = tex.image
    W, H = img.size
    px = np.empty(W * H * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(H, W, 4)
    co, tris, tpoly, tloops, mi = HC.mesh_arrays(body)
    uv = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2) % 1.0
    cen = co[tris].mean(1); s, u, f = HC.face_coords(fr, cen)
    tuv = uv[tloops]; c = tuv.mean(1)
    rgb = px[np.clip((c[:, 1] * H).astype(int), 0, H - 1), np.clip((c[:, 0] * W).astype(int), 0, W - 1), :3]
    mx = rgb.max(1); mn = rgb.min(1); L = (mx + mn) / 2; sat = (mx - mn) / np.maximum(mx, 1e-4)
    si = [m.name for m in me.materials].index(skin.name)
    bad = np.zeros(len(tris), bool); ring = np.zeros(len(tris), bool)
    for k in eyes.values():
        e = np.sqrt(((s - k['cs']) / k['a']) ** 2 + ((u - k['cu']) / k['b']) ** 2)
        near = (mi[tpoly] == si) & (f > -1.0)
        bad |= near & (e < reach) & (((L > 0.50) & (sat < 0.30)) | (mx < 0.20))
        ring |= near & (e > reach) & (e < reach + 0.8)
    good = ring & ~(((L > 0.50) & (sat < 0.30)) | (mx < 0.20))
    if bad.sum() == 0 or good.sum() == 0: return
    tone = np.median(rgb[good], axis=0)
    m = HC._box_blur(HC._raster_mask(tuv[bad], W, H, scale=2), 3)
    out = px.copy(); out[..., :3] = px[..., :3] * (1 - m[..., None]) + tone[None, None, :] * m[..., None]
    new = bpy.data.images.new(img.name.replace('.png', '') + '_lids', W, H, alpha=True); new.pixels.foreach_set(out.ravel())
    import tempfile
    tmp = os.path.join(tempfile.mkdtemp(), new.name + '.png'); new.filepath_raw = tmp; new.file_format = 'PNG'; new.save()
    bpy.data.images.remove(new); new = bpy.data.images.load(tmp); new.colorspace_settings.name = img.colorspace_settings.name; new.pack()
    tex.image = new
    log('lids: repainted %d painted-eye/eyeliner triangles to lid tone %s' % (int(bad.sum()), np.round(tone, 3).tolist()))

if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    build()
    if argv:
        bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=argv[0], compress=True); log('saved', argv[0])
