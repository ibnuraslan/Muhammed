"""C25 CantBlink v201: NEXT-LEVEL eye-region macro (built on eye_base.py from v101).
10x real scale (eyeball radius 0.12 m), the face looks toward -Y, everything parented to EyeRoot.
Upgrades over v101: photoreal skin (pores, SSS, crease redness, wet lid margin), a clean CUTAWAY WINDOW (no x-ray:
the skin is cut in an ellipse with a bevelled cut wall, revealing the anatomy beneath), and the film's colour code:
  pink  = the MISSING muscle (dashed slot outline + empty recess), cyan ghost of the absent levator (D1, dissolves upward)
  lime  = the SLING (curve that grows: bevel_factor_end, travelling chevrons when it pulls)
  cyan  = the FRONTALIS (eyebrow muscle) glow
Controls (keyframe these):
  EyeRoot.location/rotation        whole model
  EyeLidUpper.rotation_euler.x     open=-0.56, droop=-0.07 (the ptosis rest), closed=+0.37
  BrowCtl.location.z               0 rest .. 0.05 raised (drives the skin + muscle shape keys; brow hair follows)
  material values: WINDOW (skin 'EyeSkin'), SLOT, GHOST, MUSCLE, SLING, CHEV (sling chevron phase)
  SlingCurve.data.bevel_factor_end 0..1
"""
import bpy, bmesh, math, sys, os
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eye_base as EB
from eye_base import R, RL, face_y, value_node, build_skin, add_brow_key, drive_key, eyeball, lid, lashes, brow_hair

WIN_C = (0.0, 0.140)          # window centre (x, z) in EyeRoot space
WIN_R = (0.160, 0.074)        # window radii at WINDOW = 1

PINK = (1.0, 0.16, 0.52); LIME = (0.22, 1.0, 0.02); CYAN = (0.0, 0.70, 1.0)


def _root_coords(N, root):
    tc = N.new('ShaderNodeTexCoord'); tc.object = root
    return tc.outputs['Object']


def window_mask(N, L, root, win_val):
    """returns (inside 0/1 socket, rim emission factor socket, wall factor socket) from the ellipse distance."""
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(_root_coords(N, root), sep.inputs[0])
    dx = N.new('ShaderNodeMath'); dx.operation = 'SUBTRACT'; L.new(sep.outputs['X'], dx.inputs[0]); dx.inputs[1].default_value = WIN_C[0]
    dz = N.new('ShaderNodeMath'); dz.operation = 'SUBTRACT'; L.new(sep.outputs['Z'], dz.inputs[0]); dz.inputs[1].default_value = WIN_C[1]
    # radii scale with WINDOW
    rx = N.new('ShaderNodeMath'); rx.operation = 'MULTIPLY'; L.new(win_val, rx.inputs[0]); rx.inputs[1].default_value = WIN_R[0]
    rz = N.new('ShaderNodeMath'); rz.operation = 'MULTIPLY'; L.new(win_val, rz.inputs[0]); rz.inputs[1].default_value = WIN_R[1]
    ex = N.new('ShaderNodeMath'); ex.operation = 'DIVIDE'; L.new(dx.outputs[0], ex.inputs[0]); L.new(rx.outputs[0], ex.inputs[1])
    ez = N.new('ShaderNodeMath'); ez.operation = 'DIVIDE'; L.new(dz.outputs[0], ez.inputs[0]); L.new(rz.outputs[0], ez.inputs[1])
    cv = N.new('ShaderNodeCombineXYZ'); L.new(ex.outputs[0], cv.inputs[0]); L.new(ez.outputs[0], cv.inputs[1])
    ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L.new(cv.outputs[0], ln.inputs[0])
    d = ln.outputs['Value']
    inside = N.new('ShaderNodeMath'); inside.operation = 'LESS_THAN'; L.new(d, inside.inputs[0]); inside.inputs[1].default_value = 0.93
    rimb = N.new('ShaderNodeMapRange'); L.new(d, rimb.inputs['Value']); rimb.inputs[1].default_value = 0.93; rimb.inputs[2].default_value = 1.03
    pp = N.new('ShaderNodeMath'); pp.operation = 'PINGPONG'; pp.inputs[1].default_value = 0.5; L.new(rimb.outputs[0], pp.inputs[0])
    rim2 = N.new('ShaderNodeMath'); rim2.operation = 'MULTIPLY'; rim2.inputs[1].default_value = 2.0; rim2.use_clamp = True; L.new(pp.outputs[0], rim2.inputs[0])
    # no rim when the window is closed
    on = N.new('ShaderNodeMath'); on.operation = 'GREATER_THAN'; L.new(win_val, on.inputs[0]); on.inputs[1].default_value = 0.02
    rim3 = N.new('ShaderNodeMath'); rim3.operation = 'MULTIPLY'; L.new(rim2.outputs[0], rim3.inputs[0]); L.new(on.outputs[0], rim3.inputs[1])
    ins2 = N.new('ShaderNodeMath'); ins2.operation = 'MULTIPLY'; L.new(inside.outputs[0], ins2.inputs[0]); L.new(on.outputs[0], ins2.inputs[1])
    return ins2.outputs[0], rim3.outputs[0]


def skin_material(root, name='EyeSkin', windowed=True):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    p = N['Principled BSDF']; out = N['Material Output']
    p.inputs['Roughness'].default_value = 0.42
    p.inputs['Specular IOR Level'].default_value = 0.42
    p.inputs['Subsurface Weight'].default_value = 0.35
    p.inputs['Subsurface Radius'].default_value = (1.0, 0.38, 0.22)
    p.inputs['Subsurface Scale'].default_value = 0.035      # 10x scale
    p.inputs['Coat Weight'].default_value = 0.08; p.inputs['Coat Roughness'].default_value = 0.25
    co = _root_coords(N, root)
    # base tone (her skin: light warm) with mottling + crease redness near the eye
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 7; nz.inputs['Detail'].default_value = 8; L.new(co, nz.inputs['Vector'])
    ramp = N.new('ShaderNodeValToRGB'); E = ramp.color_ramp.elements
    E[0].position = 0.3; E[0].color = (0.62, 0.40, 0.31, 1); E[1].position = 0.75; E[1].color = (0.78, 0.56, 0.46, 1)
    L.new(nz.outputs['Fac'], ramp.inputs[0])
    ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L.new(co, ln.inputs[0])
    red = N.new('ShaderNodeMapRange'); L.new(ln.outputs['Value'], red.inputs['Value']); red.inputs[1].default_value = 0.13; red.inputs[2].default_value = 0.26
    red.inputs[3].default_value = 1.0; red.inputs[4].default_value = 0.0
    mixr = N.new('ShaderNodeMix'); mixr.data_type = 'RGBA'; mixr.blend_type = 'MULTIPLY'
    L.new(red.outputs[0], mixr.inputs['Factor']); L.new(ramp.outputs[0], mixr.inputs[6]); mixr.inputs[7].default_value = (1.0, 0.80, 0.78, 1)
    L.new(mixr.outputs[2], p.inputs['Base Color'])
    # pores + fine wrinkles bump
    vor = N.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 160; L.new(co, vor.inputs['Vector'])
    nz2 = N.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = 60; nz2.inputs['Detail'].default_value = 10; L.new(co, nz2.inputs['Vector'])
    add = N.new('ShaderNodeMath'); add.operation = 'MULTIPLY_ADD'; L.new(vor.outputs['Distance'], add.inputs[0]); add.inputs[1].default_value = 0.6; L.new(nz2.outputs['Fac'], add.inputs[2])
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.22; bump.inputs['Distance'].default_value = 0.002
    L.new(add.outputs[0], bump.inputs['Height']); L.new(bump.outputs[0], p.inputs['Normal'])
    rr = N.new('ShaderNodeMapRange'); L.new(nz2.outputs['Fac'], rr.inputs['Value']); rr.inputs[3].default_value = 0.34; rr.inputs[4].default_value = 0.55
    L.new(rr.outputs[0], p.inputs['Roughness'])
    shader = p.outputs[0]
    # far edge of the disc fades into the backdrop (the disc border is never framed, this is a safety)
    at = N.new('ShaderNodeAttribute'); at.attribute_name = 'edge'
    tr0 = N.new('ShaderNodeBsdfTransparent'); mfade = N.new('ShaderNodeMixShader')
    L.new(at.outputs['Fac'], mfade.inputs[0]); L.new(tr0.outputs[0], mfade.inputs[1]); L.new(shader, mfade.inputs[2])
    shader = mfade.outputs[0]
    if windowed:
        win = value_node(m, 'WINDOW', 0.0)
        inside, rim = window_mask(N, L, root, win.outputs[0])
        tr = N.new('ShaderNodeBsdfTransparent'); mcut = N.new('ShaderNodeMixShader')
        L.new(inside, mcut.inputs[0]); L.new(shader, mcut.inputs[1]); L.new(tr.outputs[0], mcut.inputs[2])
        # the cut wall: warm dermis/fat band + a thin cyan neon edge (D4)
        wall = N.new('ShaderNodeBsdfPrincipled'); wall.inputs['Base Color'].default_value = (0.05, 0.55, 0.75, 1)
        wall.inputs['Roughness'].default_value = 0.35; wall.inputs['Emission Color'].default_value = (*CYAN, 1); wall.inputs['Emission Strength'].default_value = 2.2
        mrim = N.new('ShaderNodeMixShader'); L.new(rim, mrim.inputs[0]); L.new(mcut.outputs[0], mrim.inputs[1]); L.new(wall.outputs[0], mrim.inputs[2])
        shader = mrim.outputs[0]
    L.new(shader, out.inputs['Surface'])
    return m


def emissive(name, col, strength, label, base_alpha=0.0):
    """emission material driven by a value node; invisible at 0 (base_alpha>0 keeps a dim solid base)."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    p = N['Principled BSDF']; p.inputs['Base Color'].default_value = (*col, 1); p.inputs['Emission Color'].default_value = (*col, 1)
    p.inputs['Roughness'].default_value = 0.3
    v = value_node(m, label, 0.0)
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = strength
    L.new(v.outputs[0], mul.inputs[0]); L.new(mul.outputs[0], p.inputs['Emission Strength'])
    tr = N.new('ShaderNodeBsdfTransparent'); mix = N.new('ShaderNodeMixShader')
    cl = N.new('ShaderNodeMath'); cl.operation = 'MULTIPLY_ADD'; cl.inputs[1].default_value = 3.0; cl.inputs[2].default_value = base_alpha; cl.use_clamp = True
    L.new(v.outputs[0], cl.inputs[0])
    L.new(cl.outputs[0], mix.inputs[0]); L.new(tr.outputs[0], mix.inputs[1]); L.new(p.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], N['Material Output'].inputs['Surface'])
    return m


def tissue_material(name='Tissue', col=(0.85, 0.55, 0.36)):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; p = N['Principled BSDF']
    vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 40
    ramp = N.new('ShaderNodeValToRGB'); E = ramp.color_ramp.elements
    E[0].color = (col[0] * 0.75, col[1] * 0.7, col[2] * 0.6, 1); E[1].color = (*col, 1)
    L.new(vo.outputs['Distance'], ramp.inputs[0]); L.new(ramp.outputs[0], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = 0.22; p.inputs['Coat Weight'].default_value = 0.5
    p.inputs['Subsurface Weight'].default_value = 0.3; p.inputs['Subsurface Radius'].default_value = (1, 0.4, 0.2); p.inputs['Subsurface Scale'].default_value = 0.02
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.4; L.new(vo.outputs['Distance'], bp.inputs['Height']); L.new(bp.outputs[0], p.inputs['Normal'])
    L.new(ramp.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = 0.35   # never a black hole inside the cut
    return m


def frontalis_material():
    """red fibre muscle; MUSCLE value lights it cyan (the eyebrow muscle firing)."""
    m = bpy.data.materials.new('Frontalis'); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; p = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord')
    wave = N.new('ShaderNodeTexWave'); wave.wave_type = 'BANDS'; wave.bands_direction = 'X'
    wave.inputs['Scale'].default_value = 26; wave.inputs['Distortion'].default_value = 2.5; wave.inputs['Detail'].default_value = 4
    L.new(tc.outputs['Object'], wave.inputs['Vector'])
    ramp = N.new('ShaderNodeValToRGB'); E = ramp.color_ramp.elements
    E[0].color = (0.40, 0.04, 0.04, 1); E[1].color = (0.92, 0.25, 0.20, 1)
    L.new(wave.outputs['Fac'], ramp.inputs[0])
    p.inputs['Roughness'].default_value = 0.25; p.inputs['Coat Weight'].default_value = 0.7
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.5; L.new(wave.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs[0], p.inputs['Normal'])
    p.inputs['Emission Color'].default_value = (*CYAN, 1)
    v = value_node(m, 'MUSCLE', 0.0)
    fib = N.new('ShaderNodeMath'); fib.operation = 'MULTIPLY'; L.new(wave.outputs['Fac'], fib.inputs[0]); L.new(v.outputs[0], fib.inputs[1])
    tint = N.new('ShaderNodeMix'); tint.data_type = 'RGBA'; L.new(v.outputs[0], tint.inputs['Factor'])
    L.new(ramp.outputs[0], tint.inputs[6]); tint.inputs[7].default_value = (0.0, 0.55, 0.85, 1); L.new(tint.outputs[2], p.inputs['Base Color'])
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 0.9; L.new(fib.outputs[0], mul.inputs[0])
    L.new(mul.outputs[0], p.inputs['Emission Strength'])
    return m


_SKIN_BVH = [None]
def _surface_pt(x, z, depth):
    """point `depth` below the real skin surface at (x, z) (ray-cast from the camera side), so nothing pokes through."""
    b = _SKIN_BVH[0]
    if b is not None:
        hit = b.ray_cast(Vector((x, -1.0, z)), Vector((0, 1, 0)))
        if hit[0] is not None: return Vector((x, hit[0].y + depth, z))
    return Vector((x, face_y(x, z) + depth, z))


def slot_band(root, slotm, ghostm, recessm):
    """the empty place of the levator: a rounded band between the lid plate top and the brow, behind the skin.
    Outline = pink dashes; recess = dark hollow; ghost = cyan muscle fill (dissolves upward on GHOST)."""
    x0, x1, z0, z1, dep = -0.080, 0.080, 0.118, 0.172, 0.030
    def outline(n=64):
        pts = []
        for i in range(n):
            t = i / n * 2 * math.pi
            x = 0.5 * (x0 + x1) + 0.5 * (x1 - x0) * (abs(math.cos(t)) ** 0.5) * (1 if math.cos(t) >= 0 else -1)
            z = 0.5 * (z0 + z1) + 0.5 * (z1 - z0) * (abs(math.sin(t)) ** 0.5) * (1 if math.sin(t) >= 0 else -1)
            pts.append(_surface_pt(x, z, dep - 0.004))
        return pts
    pts = outline()
    bm = bmesh.new()
    for k in range(0, len(pts), 2):
        a, b = pts[k], pts[(k + 1) % len(pts)]
        d = b - a
        mt = Matrix.Translation((a + b) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.0042, radius2=0.0042, depth=d.length * 0.85, matrix=mt)
    me = bpy.data.meshes.new('Slot'); bm.to_mesh(me); bm.free()
    slot = bpy.data.objects.new('MissingMuscleSlot', me); bpy.context.collection.objects.link(slot); slot.parent = root
    me.materials.append(slotm)
    # recess + ghost: a filled grid inside the outline
    def filled(name, depth, mat):
        bm = bmesh.new(); nx, nz = 24, 12; grid = []
        for j in range(nz + 1):
            row = []
            for i in range(nx + 1):
                u, w = i / nx, j / nz
                x = x0 + (x1 - x0) * u; z = z0 + (z1 - z0) * w
                # round the corners by pulling them in
                cx = 1 - (2 * u - 1) ** 6; cz = 1 - (2 * w - 1) ** 6
                x = 0.5 * (x0 + x1) + (x - 0.5 * (x0 + x1)) * (0.9 + 0.1 * cz)
                row.append(bm.verts.new(_surface_pt(x, z, depth + 0.012 * cx * cz)))
            grid.append(row)
        for j in range(nz):
            for i in range(nx):
                bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        for pg in me.polygons: pg.use_smooth = True
        o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.parent = root; me.materials.append(mat)
        return o
    recess = filled('SlotRecess', dep + 0.004, recessm)
    ghost = filled('GhostLevator', dep - 0.002, ghostm)
    return slot, recess, ghost


def ghost_material():
    """D1 ghost of the absent muscle: cyan fresnel fill + fibres, dissolves upward with GHOST 1 -> 0 (noise mask by height)."""
    m = bpy.data.materials.new('GhostLevator'); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N):
        if n.type != 'OUTPUT_MATERIAL': N.remove(n)
    out = N['Material Output']
    v = value_node(m, 'GHOST', 0.0)
    em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (*CYAN, 1)
    tc = N.new('ShaderNodeTexCoord')
    wave = N.new('ShaderNodeTexWave'); wave.wave_type = 'BANDS'; wave.bands_direction = 'Z'; wave.inputs['Scale'].default_value = 40
    L.new(tc.outputs['Object'], wave.inputs['Vector'])
    st = N.new('ShaderNodeMath'); st.operation = 'MULTIPLY_ADD'; L.new(wave.outputs['Fac'], st.inputs[0]); st.inputs[1].default_value = 3.0; st.inputs[2].default_value = 2.0
    L.new(st.outputs[0], em.inputs[1])
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 30; L.new(tc.outputs['Object'], nz.inputs['Vector'])
    # dissolve threshold: visible where (z_norm*0.6 + noise*0.4) < GHOST
    zn = N.new('ShaderNodeMapRange'); L.new(sep.outputs['Z'], zn.inputs['Value']); zn.inputs[1].default_value = 0.12; zn.inputs[2].default_value = 0.22
    mix = N.new('ShaderNodeMath'); mix.operation = 'MULTIPLY_ADD'; L.new(zn.outputs[0], mix.inputs[0]); mix.inputs[1].default_value = 0.6
    nz4 = N.new('ShaderNodeMath'); nz4.operation = 'MULTIPLY'; L.new(nz.outputs['Fac'], nz4.inputs[0]); nz4.inputs[1].default_value = 0.4
    L.new(nz4.outputs[0], mix.inputs[2])
    vis = N.new('ShaderNodeMath'); vis.operation = 'LESS_THAN'; L.new(mix.outputs[0], vis.inputs[0]); L.new(v.outputs[0], vis.inputs[1])
    a = N.new('ShaderNodeMath'); a.operation = 'MULTIPLY'; L.new(vis.outputs[0], a.inputs[0]); a.inputs[1].default_value = 0.55
    tr = N.new('ShaderNodeBsdfTransparent'); ms = N.new('ShaderNodeMixShader')
    L.new(a.outputs[0], ms.inputs[0]); L.new(tr.outputs[0], ms.inputs[1]); L.new(em.outputs[0], ms.inputs[2])
    L.new(ms.outputs[0], out.inputs['Surface'])
    return m


def sling_material():
    """lime sling with travelling chevron bright bands (CHEV phase keyed while it pulls)."""
    m = emissive('SlingGlow', LIME, 2.4, 'SLING')
    N = m.node_tree.nodes; L = m.node_tree.links; p = N['Principled BSDF']
    ch = value_node(m, 'CHEV', 0.0)
    tc = N.new('ShaderNodeTexCoord')   # UV of a curve with bevel: U runs along the curve
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['UV'], sep.inputs[0])
    add = N.new('ShaderNodeMath'); add.operation = 'SUBTRACT'; L.new(sep.outputs['X'], add.inputs[0]); L.new(ch.outputs[0], add.inputs[1])
    sc = N.new('ShaderNodeMath'); sc.operation = 'MULTIPLY'; sc.inputs[1].default_value = 14.0; L.new(add.outputs[0], sc.inputs[0])
    fr = N.new('ShaderNodeMath'); fr.operation = 'FRACT'; L.new(sc.outputs[0], fr.inputs[0])
    pk = N.new('ShaderNodeMapRange'); L.new(fr.outputs[0], pk.inputs['Value']); pk.inputs[1].default_value = 0.75; pk.inputs[2].default_value = 1.0
    pk.inputs[3].default_value = 1.0; pk.inputs[4].default_value = 2.6
    # base emission strength (SLING*9) x chevron gain
    em_in = p.inputs['Emission Strength']; src = em_in.links[0].from_socket
    g = N.new('ShaderNodeMath'); g.operation = 'MULTIPLY'; L.new(src, g.inputs[0]); L.new(pk.outputs[0], g.inputs[1])
    L.new(g.outputs[0], em_in)
    return m


def sling_curve(root, lid_ob, ctl, mat):
    """two anchors on the lid plate (inside the window), up under the skin to the frontalis, a loop across the brow muscle."""
    cu = bpy.data.curves.new('Sling', 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = 0.0036; cu.bevel_resolution = 4; cu.use_fill_caps = True
    sp = cu.splines.new('BEZIER')
    def lidpt(ph_deg, th_deg=40):
        th = math.radians(th_deg); ph = math.radians(ph_deg); r = RL + 0.016
        return Vector((r * math.cos(th) * math.sin(ph), -r * math.cos(th) * math.cos(ph), r * math.sin(th)))
    pts = [_surface_pt(-0.10, 0.205, 0.020), _surface_pt(-0.08, 0.150, 0.022), lidpt(-26), lidpt(26), _surface_pt(0.08, 0.150, 0.022),
           _surface_pt(0.10, 0.205, 0.020), _surface_pt(0.0, 0.212, 0.020), _surface_pt(-0.10, 0.205, 0.020)]
    kinds = ['brow', 'mid', 'lid', 'lid', 'mid', 'brow', 'brow', 'brow']
    sp.bezier_points.add(len(pts) - 1)
    for bp, p_ in zip(sp.bezier_points, pts):
        bp.co = p_; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    ob = bpy.data.objects.new('SlingCurve', cu); bpy.context.collection.objects.link(ob); ob.parent = root
    cu.materials.append(mat)
    cu.bevel_factor_mapping_end = 'SPLINE'; cu.bevel_factor_end = 0.0
    bpy.context.view_layer.update()
    for tgt, kind, w in ((lid_ob, 'lid', 1.0), (ctl, 'brow', 1.0), (ctl, 'mid', 0.5)):
        h = ob.modifiers.new('hook_' + kind, 'HOOK'); h.object = tgt; h.strength = w
        idx = []
        for i, k in enumerate(kinds):
            if k == kind: idx += [i * 3, i * 3 + 1, i * 3 + 2]
        h.vertex_indices_set(idx)
        h.matrix_inverse = tgt.matrix_world.inverted() @ ob.matrix_world
    return ob


def ring_device(root, name, col, center, radius, strength=10.0, label='RING'):
    """D8 glowing ring (torus) on a point of the face; RING value 0..1 scales + lights it."""
    bpy.ops.mesh.primitive_torus_add(major_radius=radius, minor_radius=radius * 0.035, major_segments=96, minor_segments=10)
    o = bpy.context.active_object; o.name = name; o.parent = root
    o.location = center; o.rotation_euler = (math.radians(90), 0, 0)
    o.data.materials.append(emissive(name + '_m', col, strength, label))
    bpy.ops.object.shade_smooth()
    return o


def wet_lid_margin(root, lid_ob, lo_ob):
    """thin glossy tear line along both lid margins."""
    m = bpy.data.materials.new('TearLine'); m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (0.9, 0.55, 0.5, 1)
    p.inputs['Roughness'].default_value = 0.02; p.inputs['Coat Weight'].default_value = 1.0; p.inputs['Transmission Weight'].default_value = 0.6
    obs = []
    for nm, par, th in (('TearUpper', lid_ob, -4.0), ('TearLower', lo_ob, -24.0)):
        cu = bpy.data.curves.new(nm, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.0028; cu.bevel_resolution = 3
        sp = cu.splines.new('POLY'); n = 40; sp.points.add(n - 1)
        for i in range(n):
            ph = math.radians(-60 + 120 * i / (n - 1)); t = math.radians(th); r = RL + 0.002
            sp.points[i].co = (r * math.cos(t) * math.sin(ph), -r * math.cos(t) * math.cos(ph), r * math.sin(t), 1)
        o = bpy.data.objects.new(nm, cu); bpy.context.collection.objects.link(o); o.parent = par; cu.materials.append(m); obs.append(o)
    return obs


def window_hair(m, root, skinm):
    """brow hairs vanish inside the cutaway (they sit on the cut skin); shares the skin's WINDOW value via a driver."""
    N = m.node_tree.nodes; L = m.node_tree.links; out = N['Material Output']
    src = out.inputs['Surface'].links[0].from_socket
    win = value_node(m, 'WINDOW', 0.0)
    fc = win.outputs[0].driver_add('default_value'); d = fc.driver; d.type = 'AVERAGE'
    v = d.variables.new(); v.type = 'SINGLE_PROP'; v.targets[0].id_type = 'MATERIAL'; v.targets[0].id = skinm
    v.targets[0].data_path = 'node_tree.nodes["WINDOW"].outputs[0].default_value'
    inside, rim = window_mask(N, L, root, win.outputs[0])
    tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
    L.new(inside, mx.inputs[0]); L.new(src, mx.inputs[1]); L.new(tr.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs['Surface'])


def build(location=(0, 0, 1.5)):
    root = bpy.data.objects.new('EyeRoot', None); bpy.context.collection.objects.link(root); root.location = location
    ctl = bpy.data.objects.new('BrowCtl', None); bpy.context.collection.objects.link(ctl); ctl.parent = root
    bpy.context.view_layer.update()
    skinm = skin_material(root, 'EyeSkin', True)
    lidm = skin_material(root, 'EyeLidSkin', False)
    skin = build_skin(root, skinm, extent=0.62, name='EyeSkin', nang=224, nring=88)
    k = add_brow_key(skin); drive_key(k, ctl)
    from mathutils.bvhtree import BVHTree
    _SKIN_BVH[0] = BVHTree.FromPolygons([v.co.copy() for v in skin.data.vertices], [tuple(p_.vertices) for p_ in skin.data.polygons])
    # deep tissue bed (seen only through the window), then the frontalis above it
    bed = build_skin(root, tissue_material(), extent=0.40, offset=0.060, name='TissueBed', nang=128, nring=40, zmin=-0.02, zmax=0.42, xmax=0.30)
    mus = build_skin(root, frontalis_material(), extent=0.40, offset=0.022, name='Frontalis', nang=128, nring=40, zmin=0.160, zmax=0.46, xmax=0.30)
    mk = add_brow_key(mus); drive_key(mk, ctl)
    ball = eyeball(root)
    EB.socket(root)
    up = lid(root, 'EyeLidUpper', 80, -4, lidm)
    lo = lid(root, 'EyeLidLower', -24, -75, lidm); lo.modifiers['thick'].offset = 1.0
    lashes(up, -4, True, 130, 'LashesUpper'); lashes(lo, -24, False, 70, 'LashesLower')
    brow_hair(root, ctl, n=3400)
    wet_lid_margin(root, up, lo)
    slotm = emissive('SlotGlow', PINK, 4.0, 'SLOT')
    recm = emissive('SlotRecess', (0.10, 0.01, 0.03), 0.0, 'RECESS', base_alpha=0.0)
    slot, recess, ghost = slot_band(root, slotm, ghost_material(), recm)
    slm = sling_material()
    sl = sling_curve(root, up, ctl, slm)
    ring_lid = ring_device(root, 'RingLid', LIME, (0.0, -0.14, 0.0), 0.11, 10.0, 'RING')
    ring_brow = ring_device(root, 'RingBrow', LIME, (0.0, -0.15, 0.235), 0.15, 10.0, 'RING')
    ring_alarm = ring_device(root, 'RingAlarm', PINK, (0.0, -0.14, 0.0), 0.13, 10.0, 'RING')
    return dict(root=root, ctl=ctl, skin=skin, bed=bed, muscle=mus, ball=ball, lid=up, lidlo=lo, slot=slot, recess=recess, ghost=ghost,
                sling=sl, skinm=skinm, slotm=slotm, recm=recm, slm=slm, ring_lid=ring_lid, ring_brow=ring_brow, ring_alarm=ring_alarm)


def val(mat_name, label):
    return bpy.data.materials[mat_name].node_tree.nodes[label].outputs[0]


def key_val(mat_name, label, f, v):
    s = val(mat_name, label); s.default_value = v; s.keyframe_insert('default_value', frame=f)


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    d = build((0, 0, 0))
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = 540, 960
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.17, 0.66, 0.70, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.6
    cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.lens = 100; cam.data.dof.use_dof = False
    key = bpy.data.objects.new('Key', bpy.data.lights.new('Key', 'AREA')); sc.collection.objects.link(key)
    key.data.energy = 140; key.data.size = 0.8; key.location = (-0.6, -1.2, 0.8)
    key.rotation_euler = (Vector((0, 0, 0)) - key.location).to_track_quat('-Z', 'Y').to_euler()
    fil = bpy.data.objects.new('Fill', bpy.data.lights.new('Fill', 'AREA')); sc.collection.objects.link(fil)
    fil.data.energy = 40; fil.data.size = 1.5; fil.location = (0.9, -1.0, -0.2)
    fil.rotation_euler = (Vector((0, 0, 0)) - fil.location).to_track_quat('-Z', 'Y').to_euler()
    out = sys.argv[sys.argv.index('--') + 1]
    tests = [('droop', -0.07, 0.0, 0, 0, 0, 0), ('open', -0.56, 0.05, 0, 0, 0, 0), ('closed', 0.37, 0.0, 0, 0, 0, 0),
             ('window_slot', -0.07, 0.0, 1, 1, 0.8, 0), ('window_sling', -0.45, 0.04, 1, 0, 0, 1)]
    for nm, lr, bz, win, slot, ghost, sling in tests:
        d['lid'].rotation_euler.x = lr; d['ctl'].location.z = bz
        val('EyeSkin', 'WINDOW').default_value = win
        val('SlotGlow', 'SLOT').default_value = slot; val('SlotRecess', 'RECESS').default_value = slot
        val('GhostLevator', 'GHOST').default_value = ghost
        val('Frontalis', 'MUSCLE').default_value = sling
        val('SlingGlow', 'SLING').default_value = sling; d['sling'].data.bevel_factor_end = sling
        cl = (0.0, -1.55, 0.10)
        cam.location = cl; cam.rotation_euler = (Vector((0, 0, 0.09)) - Vector(cl)).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = out + '/eye_' + nm + '.png'
        bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=out + '/eye_test.blend')
