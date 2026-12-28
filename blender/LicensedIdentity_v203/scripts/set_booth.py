"""SET A: the capture booth. A dark studio: black epoxy floor with reflections, black drapes, an overhead truss grid,
a two-ring aluminium box-truss capture rig with 28 DSLRs + speedlights aimed at the sitter's head, four LED ring lights,
two strip softboxes, a cine camera on a tripod, flight cases (DA KRAS FILMS logo), cable runs, a monitor cart.
Sitter head target H = origin + (0, 0, 1.24) (seated on the stool at the origin, facing +X)."""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix, Euler
from hlib import coll, srgb, mat_basic, emit_mat, pbr, bevel_all, link_to
import assets as A

R = random.Random(11)
HEAD_Z = 1.36     # seated eye-line height (stool seat 0.66, measured on the posed rig)

def _tube_curve(name, pts_list, radius, mat, coll_, cyclic=False, res=6):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = radius; cu.bevel_resolution = 2
    cu.resolution_u = res; cu.use_fill_caps = True
    for pts in pts_list:
        sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
        for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
        sp.use_cyclic_u = cyclic
    ob = bpy.data.objects.new(name, cu); coll_.objects.link(ob); ob.data.materials.append(mat)
    return ob

def truss_ring(name, O, radius, z, mat, coll_, w=0.29, segs=64, arc=(0, 360)):
    """box truss bent into a ring (4 chords + zig-zag lacing on all faces)."""
    a0, a1 = [math.radians(a) for a in arc]; full = abs(arc[1] - arc[0]) >= 359.9
    n = segs if full else segs + 1
    ch = []
    for dr, dz in ((-w / 2, -w / 2), (w / 2, -w / 2), (w / 2, w / 2), (-w / 2, w / 2)):
        ch.append([(O.x + (radius + dr) * math.cos(a0 + (a1 - a0) * i / segs), O.y + (radius + dr) * math.sin(a0 + (a1 - a0) * i / segs), O.z + z + dz) for i in range(n)])
    chords = _tube_curve(name + '_chords', ch, 0.024, mat, coll_, cyclic=full, res=2)
    lace = []
    for f in range(4):
        A_, B_ = ch[f], ch[(f + 1) % 4]
        zz = []
        for i in range(n):
            zz.append(A_[i] if i % 2 == 0 else B_[i])
        lace.append(zz)
    lacing = _tube_curve(name + '_lace', lace, 0.009, mat, coll_, cyclic=False, res=2)
    return chords, lacing

def truss_post(name, base, top_z, mat, coll_, w=0.29):
    pts = [[(base.x + dx, base.y + dy, base.z), (base.x + dx, base.y + dy, base.z + top_z)] for dx, dy in ((-w/2, -w/2), (w/2, -w/2), (w/2, w/2), (-w/2, w/2))]
    a = _tube_curve(name + '_ch', pts, 0.024, mat, coll_)
    lace = []
    step = w
    for f, (p, q) in enumerate((((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1)))):
        zz = []; k = 0; z = 0.0
        while z <= top_z:
            s = p if k % 2 == 0 else q
            zz.append((base.x + s[0] * w / 2, base.y + s[1] * w / 2, base.z + z)); z += step; k += 1
        lace.append(zz)
    b = _tube_curve(name + '_la', lace, 0.009, mat, coll_)
    # base plate
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.32, depth=0.03, location=(base.x, base.y, base.z + 0.015))
    plate = bpy.context.active_object; plate.name = name + '_plate'; link_to(plate, coll_); plate.data.materials.append(mat); bevel_all(plate, 0.006)
    return a, b, plate

def drape(name, loc, width, height, rot_z, mat, coll_, folds=14):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    nx, nz = 120, 12
    vs = [[bm.verts.new(((i / nx - 0.5) * width, 0.06 * math.sin(i / nx * folds * 2 * math.pi) + 0.02 * math.sin(i / nx * folds * 5.3 * math.pi), j / nz * height)) for j in range(nz + 1)] for i in range(nx + 1)]
    for i in range(nx):
        for j in range(nz): bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); coll_.objects.link(ob); ob.location = loc; ob.rotation_euler = (0, 0, math.radians(rot_z))
    for p in me.polygons: p.use_smooth = True
    me.materials.append(mat); return ob

def velvet(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; P = m.node_tree.nodes['Principled BSDF']
    P.inputs['Base Color'].default_value = (0.010, 0.010, 0.012, 1); P.inputs['Roughness'].default_value = 0.9
    P.inputs['Sheen Weight'].default_value = 0.6; P.inputs['Sheen Tint'].default_value = (0.35, 0.4, 0.5, 1); P.inputs['Sheen Roughness'].default_value = 0.35
    return m

def flash_mat():
    """speedlight diffuser: emission strength = object['flash'] * 900 (keyed per instance)."""
    m = bpy.data.materials.new('FlashDiffuser'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    P = N['Principled BSDF']; P.inputs['Base Color'].default_value = (0.85, 0.85, 0.82, 1); P.inputs['Roughness'].default_value = 0.35
    P.inputs['Transmission Weight'].default_value = 0.0
    at = N.new('ShaderNodeAttribute'); at.attribute_type = 'OBJECT'; at.attribute_name = '["flash"]'
    mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 400.0
    L.new(at.outputs['Fac'], mu.inputs[0]); L.new(mu.outputs[0], P.inputs['Emission Strength'])
    P.inputs['Emission Color'].default_value = (1.0, 0.97, 0.92, 1)
    return m

def led_mat(name, col, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; P = m.node_tree.nodes['Principled BSDF']
    P.inputs['Base Color'].default_value = (0.9, 0.9, 0.9, 1); P.inputs['Emission Color'].default_value = (*srgb(col), 1)
    P.inputs['Emission Strength'].default_value = strength; P.inputs['Roughness'].default_value = 0.3
    return m

def logo_decal(name, img_path, w, h, coll_):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    v = [bm.verts.new((x * w / 2, y * h / 2, 0)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    f = bm.faces.new(v); uv = bm.loops.layers.uv.new()
    for l, (u, vv) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uv].uv = (u, vv)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); coll_.objects.link(ob)
    m = bpy.data.materials.new(name + '_m'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img_path, check_existing=True)
    L.new(t.outputs['Color'], P.inputs['Base Color']); P.inputs['Roughness'].default_value = 0.35
    gm = N.new('ShaderNodeNewGeometry'); inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
    L.new(gm.outputs['Backfacing'], inv.inputs[1]); mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    L.new(t.outputs['Alpha'], mul.inputs[0]); L.new(inv.outputs[0], mul.inputs[1]); L.new(mul.outputs[0], P.inputs['Alpha'])
    m.blend_method = 'HASHED' if hasattr(m, 'blend_method') else None
    me.materials.append(m); return ob

def build(O=Vector((0, 0, 0)), brand_dir=None):
    C = coll('SET_BOOTH')
    H = O + Vector((0, 0, HEAD_Z))
    alu = mat_basic('BrushedAlu', '#B9BDC2', rough=0.28, metal=1.0)
    truss = mat_basic('BlackTruss', '#1B1C1F', rough=0.3, metal=0.85)
    blackmetal = mat_basic('BlackPowder', '#141517', rough=0.42, metal=0.2)
    # floor: black epoxy with micro roughness variation (glossy reflections of every light)
    fl = A.PH and pbr('BoothFloor', os.path.join(A.PH, 'concrete_floor_02'), scale=0.35, tint='#1A1B1E', tint_fac=0.92, rough_mul=0.32, coord='Object')
    bpy.ops.mesh.primitive_plane_add(size=1, location=O); f_ = bpy.context.active_object; f_.name = 'BoothFloor'; f_.scale = (18, 18, 1)
    link_to(f_, C); f_.data.materials.append(fl)
    # drapes all round (dark velvet with sheen), radius ~5 m
    vel = velvet('Velvet')
    for k in range(10):
        a = k / 10 * 2 * math.pi
        drape(f'Drape{k}', O + Vector((5.4 * math.cos(a), 5.4 * math.sin(a), 0)), 3.6, 5.5, math.degrees(a) + 90, vel, C)
    # capture rig: two rings + overhead half-arc, 6 posts
    truss_ring('RingLow', O, 1.55, 0.92, truss, C)
    truss_ring('RingHigh', O, 1.55, 1.72, truss, C)
    truss_ring('ArcTop', O + Vector((0, 0, 0)), 1.55, 2.48, truss, C, segs=48)
    for k in range(6):
        a = math.radians(30 + 60 * k)
        truss_post(f'Post{k}', O + Vector((1.55 * math.cos(a), 1.55 * math.sin(a), 0)), 2.62, truss, C)
    # overhead studio grid (dark), with a few hanging fixtures
    for y in (-3.0, 0.0, 3.0):
        _tube_curve(f'Grid{y}', [[(O.x - 6, O.y + y, 4.6), (O.x + 6, O.y + y, 4.6)]], 0.03, blackmetal, C)
    for x in (-3.0, 0.0, 3.0):
        _tube_curve(f'GridX{x}', [[(O.x + x, O.y - 6, 4.62), (O.x + x, O.y + 6, 4.62)]], 0.03, blackmetal, C)
    # DSLRs + speedlights on the rings, all aimed at the head
    try: cam_src = A.glb('nikon', size=0.19, axis='max', decimate=14000)
    except Exception as e: print('dslr missing', e); cam_src = None
    fm = flash_mat()
    bpy.ops.mesh.primitive_cube_add(size=1); fh = bpy.context.active_object; fh.name = 'LIB_Speedlight'
    fh.scale = (0.065, 0.075, 0.045); bpy.ops.object.transform_apply(scale=True); link_to(fh, A.lib())
    fh.data.materials.append(blackmetal); bevel_all(fh, 0.006, 3)
    bpy.ops.mesh.primitive_cube_add(size=1); fd = bpy.context.active_object; fd.name = 'LIB_SpeedlightFront'
    fd.scale = (0.004, 0.068, 0.038); bpy.ops.object.transform_apply(scale=True); link_to(fd, A.lib()); fd.data.materials.append(fm); bevel_all(fd, 0.002)
    CAMS = []
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.004, segments=10, ring_count=6); tally = bpy.context.active_object; tally.name = 'LIB_Tally'
    link_to(tally, A.lib()); tally.data.materials.append(led_mat('TallyRed', '#FF2A1A', 40.0))
    for ring_z, n, off in ((0.92 + 0.16, 16, 0), (1.72 + 0.16, 16, 11.25), (2.48 - 0.2, 12, 5.0)):
        for i in range(n):
            a = math.radians(off + i * 360 / n)
            if abs(math.degrees(a) % 360 - 180) < 22: continue          # gap behind the sitter for the camera move-in
            p = O + Vector((1.55 * math.cos(a), 1.55 * math.sin(a), ring_z))
            piv = bpy.data.objects.new(f'CamMount{len(CAMS)}', None); C.objects.link(piv); piv.location = p
            d = (H - p); piv.rotation_euler = d.to_track_quat('X', 'Z').to_euler()
            if cam_src:
                c = A.place(cam_src, C, (0, 0, 0), name=f'DSLR{len(CAMS)}'); c.parent = piv
                c.rotation_euler = (0, 0, math.radians(-90)); c.location = (0, 0, -0.05)
            s1 = A.place(fh, C, (-0.02, 0, 0.09), name=f'Flash{len(CAMS)}'); s1.parent = piv
            s2 = A.place(fd, C, (0.013, 0, 0.09), name=f'FlashFront{len(CAMS)}'); s2.parent = piv; s2['flash'] = 0.0
            lt = bpy.data.objects.new(f'FlashLight{len(CAMS)}', bpy.data.lights.new(f'FlashLight{len(CAMS)}', 'AREA')); C.objects.link(lt)
            lt.parent = piv; lt.location = (0.03, 0, 0.09); lt.rotation_euler = (0, math.radians(-90), 0)
            lt.data.size = 0.07; lt.data.energy = 0.0; lt.data.color = (1.0, 0.97, 0.92); lt.data['spread_fix'] = 1
            tl = A.place(tally, C, (0.0, 0.05, 0.035), name=f'Tally{len(CAMS)}'); tl.parent = piv
            CAMS.append((piv, s2, lt))
    # LED ring lights on stands (4) + key/fill area lights that do the real work
    led = led_mat('LEDRing', '#FFF4E8', 6.0)
    try:
        rl = A.glb('ringlight', size=1.75, axis='z')
        for k, (a, d) in enumerate(((25, 2.3), (-28, 2.4), (150, 2.9), (-145, 3.0))):
            aa = math.radians(a); p = O + Vector((d * math.cos(aa), d * math.sin(aa), 0))
            o = A.place(rl, C, p, name=f'RingLightStand{k}'); o.rotation_euler = (0, 0, aa + math.radians(90))
    except Exception as e: print('ringlight missing', e)
    try:
        sb = A.glb('softbox', size=2.1, axis='z')
        for k, (a, d) in enumerate(((115, 3.2), (-110, 3.3))):
            aa = math.radians(a); p = O + Vector((d * math.cos(aa), d * math.sin(aa), 0))
            o = A.place(sb, C, p, name=f'Softbox{k}'); o.rotation_euler = (0, 0, aa + math.radians(180))
    except Exception as e: print('softbox missing', e)
    # real lights: key (ring light front-left), fill (front-right, low), two cool rims, practical glows
    def area(nm, loc, e, size, col, tgt=None, shape='DISK'):
        l = bpy.data.objects.new(nm, bpy.data.lights.new(nm, 'AREA')); C.objects.link(l); l.location = loc
        l.data.energy = e; l.data.size = size; l.data.color = srgb(col); l.data.shape = shape
        l.rotation_euler = (Vector(tgt or H) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return l
    area('BoothKey', O + Vector((0.7, 1.45, 1.70)), 75, 0.35, '#FFE6CF')          # side key (modelling), camera-left
    area('BoothFill', O + Vector((1.6, -1.2, 1.1)), 1.2, 1.2, '#D6E4FF')
    area('BoothRimL', O + Vector((-1.3, 1.3, 2.0)), 140, 0.5, '#6FE0FF')
    area('BoothRimR', O + Vector((-1.2, -1.4, 1.9)), 120, 0.5, '#6FE0FF')
    # LED ring key: an emissive torus 1.15 m in front of the face (ring catchlights in both eyes)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.24, minor_radius=0.012, major_segments=64, minor_segments=8)
    rk = bpy.context.active_object; rk.name = 'RingKeyLED'; link_to(rk, C); rk.data.materials.append(led_mat('RingKey', '#FFF2E4', 2.5))
    rk.location = H + Vector((1.15, 0.0, 0.08)); rk.rotation_euler = (0, math.radians(90), 0)
    rk.visible_camera = False                      # lights the face and shows in the eyes, never blocks the lens
    # cool wash on the drapes from floor spots (background never pure black)
    for k in range(6):
        a = math.radians(20 + 60 * k); p = O + Vector((4.6 * math.cos(a), 4.6 * math.sin(a), 0.15))
        sp = bpy.data.objects.new(f'DrapeWash{k}', bpy.data.lights.new(f'DrapeWash{k}', 'SPOT')); C.objects.link(sp)
        sp.location = p; sp.data.energy = 220; sp.data.spot_size = math.radians(55); sp.data.spot_blend = 0.8
        sp.data.color = srgb('#2FA6C8' if k % 2 else '#3B6FD0')
        sp.rotation_euler = (O + Vector((5.4 * math.cos(a), 5.4 * math.sin(a), 3.2)) - p).to_track_quat('-Z', 'Y').to_euler()
    # vertical LED bars on the inside of every post (cool), part of the capture rig
    bar = led_mat('LEDBar', '#E8F4FF', 9.0)
    for k in range(6):
        a = math.radians(30 + 60 * k)
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.018, depth=1.9, location=O + Vector((1.36 * math.cos(a), 1.36 * math.sin(a), 1.35)))
        b_ = bpy.context.active_object; b_.name = f'LEDBar{k}'; link_to(b_, C); b_.data.materials.append(bar)
    # flight cases with the logo
    case_mat = mat_basic('CaseBlack', '#1A1A1C', rough=0.55)
    try:
        fc = A.glb('flightcase', size=1.1, axis='z', decimate=60000)
        A.place(fc, C, O + Vector((2.6, 2.2, 0)), (0, 0, 205), name='FlightCaseA')
    except Exception as e: print('flightcase missing', e)
    cases = []
    for k, (p, rz, sz) in enumerate(((Vector((2.3, -1.9, 0)), 20, (0.9, 0.55, 0.5)), (Vector((2.35, -1.95, 0.5)), 14, (0.7, 0.45, 0.32)), (Vector((-2.4, 2.4, 0)), -35, (1.0, 0.6, 0.55)))):
        bpy.ops.mesh.primitive_cube_add(size=1, location=O + p + Vector((0, 0, sz[2] / 2))); b = bpy.context.active_object
        b.name = f'Case{k}'; b.scale = sz; b.rotation_euler = (0, 0, math.radians(rz)); link_to(b, C); b.data.materials.append(case_mat)
        bpy.ops.object.transform_apply(scale=True); bevel_all(b, 0.018, 3)
        # aluminium edge extrusions
        for ex in (-1, 1):
            for ey in (-1, 1):
                bpy.ops.mesh.primitive_cube_add(size=1); e_ = bpy.context.active_object; e_.name = f'CaseEdge{k}{ex}{ey}'
                e_.scale = (0.03, 0.03, sz[2] + 0.004); e_.parent = b; e_.location = (ex * sz[0] / 2, ey * sz[1] / 2, 0)
                link_to(e_, C); e_.data.materials.append(alu)
        cases.append(b)
    # DA KRAS FILMS logo on the front case lid (faces the hero camera at +X)
    logo = None
    if False and brand_dir:   # v203: client rule Dec 28 - no DA KRAS FILMS title anywhere in the film
        lp = os.path.join(brand_dir, 'DaKrasFilms_logo_white.png')
        if os.path.exists(lp):
            logo = logo_decal('BoothLogo', lp, 0.62, 0.62 * 0.36, C)
            b = cases[0]; logo.parent = b; logo.location = (0.0, 0.0, 0.2525); logo.rotation_euler = (0, 0, 0)
    # cable runs on the floor (rubber), snaking from the rig posts to the cases
    rub = mat_basic('Rubber', '#0C0C0D', rough=0.6)
    for k in range(9):
        a = math.radians(30 + 60 * (k % 6)); p0 = O + Vector((1.55 * math.cos(a), 1.55 * math.sin(a), 0.012))
        p3 = O + Vector((2.2 + R.uniform(-0.3, 0.3), R.choice((-1.9, 2.2)), 0.012))
        pts = [(p0.lerp(p3, t).x + 0.25 * math.sin(t * 7 + k), p0.lerp(p3, t).y + 0.2 * math.cos(t * 5 + k), 0.012) for t in [i / 12 for i in range(13)]]
        _tube_curve(f'Cable{k}', [pts], 0.011, rub, C, res=8)
    # monitor cart (behind-left, shows the face mesh assembling)
    try:
        tc = A.ph('tool_cart', size=1.0, axis='z'); A.place(tc, C, O + Vector((-0.6, 2.9, 0)), (0, 0, -20), name='MonitorCart')
        mon = A.glb('monitor', size=0.62, axis='max'); A.place(mon, C, O + Vector((-0.6, 2.9, 1.0)), (0, 0, -110), name='CartMonitor')
    except Exception as e: print('cart missing', e)
    try:
        tr = A.glb('camrig', size=1.65, axis='z'); A.place(tr, C, O + Vector((3.4, 0.7, 0)), (0, 0, 190), name='CineRig')
    except Exception as e: print('camrig missing', e)
    try:
        st = A.ph('metal_stool_01', size=0.66, axis='z'); A.place(st, C, O, (0, 0, 0), name='Stool')
    except Exception as e:
        print('stool missing', e)
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.2, depth=0.05, location=O + Vector((0, 0, 0.635)))
        s = bpy.context.active_object; s.name = 'StoolSeat'; link_to(s, C); s.data.materials.append(blackmetal); bevel_all(s, 0.01)
        for k in range(4):
            a = k * math.pi / 2 + math.pi / 4
            bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.014, depth=0.66, location=O + Vector((0.13 * math.cos(a), 0.13 * math.sin(a), 0.31)))
            l_ = bpy.context.active_object; l_.name = f'StoolLeg{k}'; l_.rotation_euler = (0.08 * math.sin(a), -0.08 * math.cos(a), 0); link_to(l_, C); l_.data.materials.append(alu)
    return C, CAMS, H
