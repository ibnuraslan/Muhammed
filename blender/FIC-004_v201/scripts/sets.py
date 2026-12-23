"""FIC-004 sets (all in one file). Each build(O) returns (collection, dict of named points/objects).
Characters face +X at yaw 0.  Origins: S1 clinic (0,0) · S2 hospital (100,0) · S3 street (0,100) · S4 penthouse (100,100) · S5 dream (200,0)."""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix, Euler
from hlib import coll, srgb, mat_basic, emit_mat, pbr, bevel_all, link_to
import assets as A
V = Vector
R = random.Random(11)

# ------------------------------------------------------------------ helpers
def box(name, loc, size, mat, coll_, bev=0.006, rot=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); b = bpy.context.active_object; b.name = name
    b.scale = size; b.rotation_euler = (0, 0, math.radians(rot)); bpy.ops.object.transform_apply(scale=True)
    link_to(b, coll_); b.data.materials.append(mat)
    if bev: bevel_all(b, bev, 2)
    return b

def cyl(name, loc, r, h, mat, coll_, verts=48, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc, rotation=rot); o = bpy.context.active_object
    o.name = name; link_to(o, coll_); o.data.materials.append(mat); bpy.ops.object.shade_smooth(); return o

def glass_mat(name, tint='#E9F3F5', rough=0.02, alpha=0.12):
    """cheap glass: transparent + fresnel gloss (no refraction, fast, never a dark slab)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    out = N['Material Output']; N.remove(N['Principled BSDF'])
    tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (*srgb(tint), 1)
    gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = rough
    fr = N.new('ShaderNodeLayerWeight'); fr.inputs['Blend'].default_value = 0.12
    mx = N.new('ShaderNodeMixShader'); L.new(fr.outputs['Fresnel'], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(gl.outputs[0], mx.inputs[2])
    add = N.new('ShaderNodeMath'); add.operation = 'ADD'; add.use_clamp = True; add.inputs[1].default_value = alpha
    L.new(fr.outputs['Fresnel'], add.inputs[0]); L.new(add.outputs[0], mx.inputs[0])
    L.new(mx.outputs[0], out.inputs['Surface']); return m

def img_mat(name, path, emit=0.0, rough=0.3, alpha=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    t = N.new('ShaderNodeTexImage'); t.name = 'IMG'; t.image = bpy.data.images.load(path, check_existing=True)
    t.extension = 'CLIP'
    L.new(t.outputs['Color'], P.inputs['Base Color']); P.inputs['Roughness'].default_value = rough
    if emit:
        L.new(t.outputs['Color'], P.inputs['Emission Color']); P.inputs['Emission Strength'].default_value = emit
    if alpha: L.new(t.outputs['Alpha'], P.inputs['Alpha'])
    return m

def swap_img(m, path):
    m.node_tree.nodes['IMG'].image = bpy.data.images.load(path, check_existing=True)

def plane_uv(name, w, h, coll_):
    """vertical plane in local XZ, front = -Y (reads left-to-right seen from -Y)"""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    v = [bm.verts.new((x * w / 2, 0, z * h / 2)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    f = bm.faces.new(v); uv = bm.loops.layers.uv.new()
    for l, (u, vv) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uv].uv = (u, vv)
    bm.normal_update(); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); coll_.objects.link(o); return o

def face_dir(o, d):
    """rotate a plane_uv so its readable front faces direction d (world)"""
    d = V(d).normalized(); o.rotation_euler = (0, 0, math.atan2(d.x, -d.y)); return o

def screen(name, loc, front, w, h, img, coll_, emit=2.5, bezel=0.02, depth=0.04):
    fr = box(name + '_bez', (0, 0, 0), (w + 2 * bezel, depth, h + 2 * bezel), mat_basic('ScreenBezel', '#101215', rough=0.25, metal=0.4), coll_, 0.006)
    pl = plane_uv(name, w, h, coll_); m = img_mat(name + '_m', img, emit, rough=0.15); pl.data.materials.append(m)
    pl.parent = fr; pl.location = (0, -depth / 2 - 0.002, 0)
    fr.location = loc; face_dir(fr, front)
    return fr, pl, m

def star_mesh(name, coll_, r_out=0.045, r_in=0.02, depth=0.012, mat=None):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); vs = []
    for i in range(10):
        a = math.pi / 2 + i * math.pi / 5; r = r_out if i % 2 == 0 else r_in
        vs.append(bm.verts.new((r * math.cos(a), 0, r * math.sin(a))))
    f = bm.faces.new(vs)
    ex = bmesh.ops.extrude_face_region(bm, geom=[f]); nv = [g for g in ex['geom'] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=nv, vec=(0, depth, 0)); bmesh.ops.translate(bm, verts=bm.verts[:], vec=(0, -depth / 2, 0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); coll_.objects.link(o)
    b = o.modifiers.new('Bev', 'BEVEL'); b.width = 0.004; b.segments = 3; b.limit_method = 'ANGLE'
    if mat: me.materials.append(mat)
    return o

def outline(o, col, coll_, thick=0.006, strength=12.0, name=None):
    """inverted-hull emissive outline (a highlight device), hidden by default; key it with show_ranges."""
    oc = o.copy(); oc.data = o.data; oc.name = name or (o.name + '_OL'); coll_.objects.link(oc)
    oc.parent = o.parent; oc.matrix_world = o.matrix_world.copy()
    for md in list(oc.modifiers):
        if md.type not in ('BEVEL',): oc.modifiers.remove(md)
    s = oc.modifiers.new('OL', 'SOLIDIFY'); s.thickness = thick; s.offset = 1.0; s.use_flip_normals = True; s.material_offset = 1
    m = bpy.data.materials.new(oc.name + '_m'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    N.remove(N['Principled BSDF']); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*srgb(col), 1); e.inputs[1].default_value = strength
    tr = N.new('ShaderNodeBsdfTransparent'); gm = N.new('ShaderNodeNewGeometry'); mx = N.new('ShaderNodeMixShader')
    L.new(gm.outputs['Backfacing'], mx.inputs[0]); L.new(e.outputs[0], mx.inputs[2]); L.new(tr.outputs[0], mx.inputs[1])
    L.new(mx.outputs[0], N['Material Output'].inputs['Surface'])
    oc.data = o.data.copy(); oc.data.materials.clear(); oc.data.materials.append(m); oc.data.materials.append(m)
    oc.visible_shadow = False; oc.hide_render = True
    return oc

def frame_border(name, w, h, col, coll_, t=0.035, strength=8.0):
    """emissive rounded border (sticker panels, highlight boxes) in local XZ"""
    bpy.ops.mesh.primitive_plane_add(size=1); o = bpy.context.active_object; o.name = name; link_to(o, coll_)
    o.scale = (w + 2 * t, h + 2 * t, 1); bpy.ops.object.transform_apply(scale=True)
    bm = bmesh.new(); bm.from_mesh(o.data)
    res = bmesh.ops.inset_region(bm, faces=bm.faces[:], thickness=t); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f not in res['faces']], context='FACES')
    bm.to_mesh(o.data); bm.free()
    o.rotation_euler = (math.radians(90), 0, 0); bpy.ops.object.transform_apply(rotation=True)
    o.data.materials.append(emit_mat(name + '_m', col, strength)); o.visible_shadow = False
    return o

_DEC = set()
def _slim(src, maxf=120000):
    if src.name in _DEC or len(src.data.polygons) <= maxf: return src
    m = src.modifiers.new('Dec', 'DECIMATE'); m.ratio = maxf / len(src.data.polygons)
    bpy.context.view_layer.objects.active = src
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(src.evaluated_get(dg)); src.modifiers.remove(m)
    old = src.data; src.data = me; bpy.data.meshes.remove(old); _DEC.add(src.name); print('SLIM', src.name, len(me.polygons)); return src

def ph(C, aid, size, loc, rz=0, axis='max', rx=0, name=None, ry=0):
    try:
        return A.place(_slim(A.ph(aid, size=size, axis=axis)), C, loc, (rx, ry, rz), name=name or ('P_' + aid))
    except Exception as e:
        print('PROP FAIL', aid, e)

def glb(C, n, size, loc, rz=0, axis='max', name=None, dec=None, rx=0):
    try:
        return A.place(A.glb(n, size=size, axis=axis, decimate=dec), C, loc, (rx, 0, rz), name=name or ('G_' + n))
    except Exception as e:
        print('GLB FAIL', n, e)

def area(name, loc, target, energy, size, col, coll_, shape='RECTANGLE', sy=None):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, 'AREA')); coll_.objects.link(l)
    l.data.energy = energy; l.data.shape = shape; l.data.size = size; l.data.size_y = sy or size; l.data.color = srgb(col)[:3]
    l.location = loc; l.rotation_euler = (V(target) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); return l

def recolor(o, hexc, rough=None, metal=None):
    m = mat_basic(o.name + '_rc', hexc, rough=rough if rough is not None else 0.4, metal=metal or 0.0)
    o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(m); return m

def tint_all(o, hexc, fac=1.0):
    """multiply every material base colour of o (own copies) by hexc"""
    o.data = o.data.copy()
    for i, s in enumerate(o.data.materials):
        if not s or not s.use_nodes: continue
        m = s.copy(); o.data.materials[i] = m; N = m.node_tree.nodes; L = m.node_tree.links
        P = next((n for n in N if n.type == 'BSDF_PRINCIPLED'), None)
        if not P: continue
        if P.inputs['Base Color'].links:
            src = P.inputs['Base Color'].links[0].from_socket
            mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = fac
            L.new(src, mx.inputs[6]); mx.inputs[7].default_value = (*srgb(hexc), 1); L.new(mx.outputs[2], P.inputs['Base Color'])
        else:
            c = P.inputs['Base Color'].default_value; t = srgb(hexc)
            P.inputs['Base Color'].default_value = (c[0] * t[0], c[1] * t[1], c[2] * t[2], 1)

def yellow_pack(o):
    m = bpy.data.materials.get('PackYellow')
    if not m:
        m = mat_basic('PackYellow', '#FFC21A', rough=0.75); m.node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value = 0.4
    o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(m)

def room(C, O, x0, x1, y0, y1, zc, floor, wall, ceil, skip=()):
    def L(x, y, z=0.0): return O + V((x, y, z))
    box(C.name + '_Floor', L((x0 + x1) / 2, (y0 + y1) / 2, -0.05), (x1 - x0 + 0.4, y1 - y0 + 0.4, 0.1), floor, C, 0)
    box(C.name + '_Ceil', L((x0 + x1) / 2, (y0 + y1) / 2, zc + 0.05), (x1 - x0 + 0.4, y1 - y0 + 0.4, 0.1), ceil, C, 0)
    if 'x0' not in skip: box(C.name + '_Wx0', L(x0 - 0.1, (y0 + y1) / 2, zc / 2), (0.2, y1 - y0 + 0.4, zc), wall, C, 0)
    if 'x1' not in skip: box(C.name + '_Wx1', L(x1 + 0.1, (y0 + y1) / 2, zc / 2), (0.2, y1 - y0 + 0.4, zc), wall, C, 0)
    if 'y0' not in skip: box(C.name + '_Wy0', L((x0 + x1) / 2, y0 - 0.1, zc / 2), (x1 - x0 + 0.4, 0.2, zc), wall, C, 0)
    if 'y1' not in skip: box(C.name + '_Wy1', L((x0 + x1) / 2, y1 + 0.1, zc / 2), (x1 - x0 + 0.4, 0.2, zc), wall, C, 0)

def guilt_mat(name='GuiltUnit'):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    P = N['Principled BSDF']; nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 6; nz.inputs['Detail'].default_value = 4
    cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (*srgb('#FF2238'), 1); cr.color_ramp.elements[1].color = (*srgb('#FF9A3C'), 1)
    L.new(nz.outputs['Fac'], cr.inputs[0]); L.new(cr.outputs[0], P.inputs['Base Color']); L.new(cr.outputs[0], P.inputs['Emission Color'])
    P.inputs['Emission Strength'].default_value = 9.0; P.inputs['Roughness'].default_value = 0.2
    m['emit_node'] = P.name
    return m

def headset_ring(name, coll_, col='#3CE6FF'):
    """motorised halo headset: white torus band + cyan light strip + two temple pads + telescopic rod (all one object tree)"""
    bpy.ops.mesh.primitive_torus_add(major_radius=0.13, minor_radius=0.019, major_segments=64, minor_segments=16)
    ring = bpy.context.active_object; ring.name = name; link_to(ring, coll_); bpy.ops.object.shade_smooth()
    ring.data.materials.append(mat_basic('HeadsetWhite', '#F2F5F6', rough=0.25, coat=0.6))
    bpy.ops.mesh.primitive_torus_add(major_radius=0.132, minor_radius=0.006, major_segments=64, minor_segments=8, location=(0, 0, -0.016))
    strip = bpy.context.active_object; strip.name = name + '_strip'; link_to(strip, coll_); strip.parent = ring
    sm = emit_mat(name + '_stripM', col, 6.0); strip.data.materials.append(sm)
    rod = cyl(name + '_rod', (0, 0, 0.55), 0.018, 1.1, mat_basic('RodSteel', '#C9D0D4', rough=0.2, metal=1.0), coll_); rod.parent = ring
    cap = cyl(name + '_cap', (0, 0, 0.04), 0.05, 0.05, mat_basic('HeadsetWhite', '#F2F5F6'), coll_); cap.parent = ring
    for k in (-1, 1):
        a = cyl(name + f'_arm{k}', (0, k * 0.07, 0.04), 0.008, 0.15, mat_basic('HeadsetWhite', '#F2F5F6'), coll_, rot=(math.radians(90), 0, 0)); a.parent = ring
    return ring, sm

# ------------------------------------------------------------------ S1 LETHE clinic
def clinic(O, UI, FONT):
    C = coll('SET_CLINIC'); P = {}
    def L(x, y, z=0.0): return O + V((x, y, z))
    ZC = 3.2
    floor = pbr('ClinicFloor', os.path.join(A.PH, 'marble_tiles'), scale=0.35, coord='Object', tint='#E8F2F2', tint_fac=0.4, rough_mul=0.6)
    wall = pbr('ClinicWall', os.path.join(A.PH, 'painted_plaster_wall'), scale=0.5, coord='Object', tint='#8ED5D9', tint_fac=0.85)
    wallw = pbr('ClinicWallW', os.path.join(A.PH, 'painted_plaster_wall'), scale=0.5, coord='Object', tint='#F4F7F7', tint_fac=0.7)
    ceil = mat_basic('ClinicCeil', '#F3F6F6', rough=0.8)
    # lobby x[-7,0] y[-3.2,3.2]; procedure room x[0,7]
    room(C, O, -7, 7, -3.2, 3.2, ZC, floor, wall, ceil)
    # accent wall panels + oak slats in the lobby
    slat = pbr('ClinicOak', os.path.join(A.PH, 'black_oak_veneer'), scale=1.0, coord='Object', rough_mul=0.8, bright=1.4)
    for k in range(22):
        box(f'Slat{k}', L(-6.88, -2.6 + k * 0.12, ZC / 2), (0.05, 0.06, ZC), slat, C, 0.004)
    # glass partition x=0 with steel mullions; door gap y[-2.9,-1.9]
    gm = glass_mat('PartitionGlass', '#DDF4F5', 0.02, 0.06)
    for k, (ya, yb) in enumerate(((-1.9, 0.6), (0.6, 3.2))):
        g = box(f'Glass{k}', L(0, (ya + yb) / 2, ZC / 2), (0.02, yb - ya, ZC), gm, C, 0); g.visible_shadow = False
    steel = mat_basic('Mullion', '#D9DEE1', rough=0.25, metal=1.0)
    for y in (-2.9, -1.9, 0.6, 3.2): box(f'Mull{y}', L(0, y, ZC / 2), (0.06, 0.06, ZC), steel, C, 0.004)
    box('MullTop', L(0, 0, ZC - 0.03), (0.07, 6.4, 0.06), steel, C, 0.004)
    # frosted band with the suite sign on the glass
    sg = plane_uv('SuiteSign', 1.6, 0.23, C); sg.data.materials.append(img_mat('SuiteSignM', UI + '/suite_sign.png', 0.6)); sg.location = L(-0.02, 1.9, 2.35); face_dir(sg, (-1, 0, 0))
    # lobby ad screen hung on the glass (front -X), centre (−0.06, −0.6, 1.72)
    fr, pl, m = screen('AdScreen', L(-0.08, -0.55, 1.72), (-1, 0, 0), 1.6, 0.9, UI + '/ad_0.png', C, emit=3.0)
    P['ad'] = m; P['ad_c'] = L(-0.1, -0.55, 1.72)
    # kiosk wall (y=-3.2 side), x[-5.2,-2.4]
    kw = plane_uv('KioskWall', 1.6, 2.24, C); km = img_mat('KioskM', UI + '/kiosk_0.png', 0.8, 0.5); kw.data.materials.append(km); kw.location = L(-3.8, -3.17, 1.75); face_dir(kw, (0, 1, 0))
    P['kiosk'] = km; P['kiosk_c'] = L(-3.8, -3.15, 2.2)
    fr2, pl2, m2 = screen('Serving', L(-5.25, -3.12, 2.35), (0, 1, 0), 0.9, 0.3, UI + '/serving.png', C, emit=3.0); P['serving_c'] = L(-5.25, -3.1, 2.35)
    fr3, pl3, m3 = screen('PriceBoard', L(-2.3, -3.1, 2.45), (0, 1, 0), 1.4, 0.5, UI + '/price_0.png', C, emit=3.2); P['price'] = m3; P['price_c'] = L(-2.3, -3.06, 2.45)
    # counter in front of the kiosk wall, top z=1.02, front edge y=-2.35
    white = mat_basic('CounterWhite', '#F4F6F6', rough=0.3, coat=0.4); tealm = mat_basic('CounterTeal', '#2B9DA3', rough=0.35)
    box('Counter', L(-3.8, -2.75, 0.5), (2.4, 0.8, 1.0), white, C, 0.01); box('CounterBand', L(-3.8, -2.345, 0.5), (2.42, 0.02, 0.16), tealm, C, 0)
    box('CounterTop', L(-3.8, -2.75, 1.015), (2.46, 0.84, 0.03), mat_basic('CounterTopM', '#E9EEEF', rough=0.18, coat=0.6), C, 0.006)
    # ticket dispenser on the counter (left end), the ticket sits in its slot
    disp = box('Dispenser', L(-4.7, -2.75, 1.17), (0.22, 0.18, 0.28), tealm, C, 0.01)
    tk = plane_uv('Ticket', 0.045, 0.078, C); tk.data.materials.append(img_mat('TicketM', UI + '/ticket.png', 0.15, 0.6)); P['ticket'] = tk
    tk.location = L(-4.7, -2.655, 1.2); face_dir(tk, (0, 1, 0))
    # tablet on a stand (tilted 25°) + tethered stylus resting in a cradle (only the right hand touches it)
    tab = box('Tablet', V((0, 0, 0)), (0.3, 0.012, 0.4), mat_basic('TabletBlack', '#121417', rough=0.2, metal=0.3), C, 0.006)
    tp = plane_uv('TabletScreen', 0.28, 0.38, C); tm = img_mat('TabletM', UI + '/contract_0.png', 1.4, 0.15); tp.data.materials.append(tm); tp.parent = tab; tp.location = (0, -0.0075, 0)
    tab.location = L(-3.55, -2.6, 1.07); tab.rotation_euler = (math.radians(-65), 0, math.radians(0))
    # tablet faces the customer (+Y side, the -Y face of the plane is the screen) -> rotate 180 so the screen faces +Y and tilts up
    tab.rotation_euler = (math.radians(-65), 0, math.radians(180))
    P['tablet'] = tm; P['tablet_obj'] = tab
    # invoice paper on the counter (flat), left of the tablet
    inv = plane_uv('Invoice', 0.21, 0.297, C); P['invoice_m'] = img_mat('InvoiceM', UI + '/invoice.png', 0.12, 0.7); inv.data.materials.append(P['invoice_m'])
    inv.rotation_euler = (math.radians(-90), 0, math.radians(180 + 8)); inv.location = L(-4.05, -2.55, 1.032); P['invoice'] = inv
    sty = cyl('Stylus', V((0, 0, 0)), 0.0045, 0.14, mat_basic('StylusM', '#E9ECEE', rough=0.25), C, 16); P['stylus'] = sty
    sty.location = L(-3.25, -2.45, 1.04); sty.rotation_euler = (0, math.radians(90), math.radians(20))
    # lobby dressing: chairs row, plants, ceiling lights
    for k in range(4): ph(C, 'modern_arm_chair_01', 0.95, L(-6.2, -1.4 + k * 1.0, 0), 90, axis='z', name=f'LobbyChair{k}')
    ph(C, 'pachira_aquatica_01', 1.9, L(-6.3, 2.7, 0), 20, axis='z'); ph(C, 'potted_plant_04', 1.2, L(-1.0, -2.8, 0), 0, axis='z')
    ph(C, 'calathea_orbifolia_01', 0.9, L(-6.3, -2.6, 0), 0, axis='z'); ph(C, 'side_table_01', 0.5, L(-6.25, 1.1, 0), 0, axis='z')
    ph(C, 'decorative_book_set_01', 0.3, L(-6.25, 1.1, 0.5), 30)
    ls = plane_uv('LetheWallSign', 2.2, 0.41, C); ls.data.materials.append(img_mat('LetheWallSignM', UI + '/lethe_sign.png', 1.5)); ls.location = L(-6.86, 0.0, 2.5); face_dir(ls, (1, 0, 0))
    # ---- procedure room
    for nm, y, lab in (('SrcChair', 1.25, 'label_source'), ('RcpChair', -1.35, 'label_recipient_off')):
        ch = ph(C, 'BarberShopChair_01', 1.49, L(2.6, y, 0), 0, axis='z', name=nm)
        P[nm] = ch
        lb = plane_uv(nm + '_label', 0.5, 0.144, C); lm = img_mat(nm + '_labelM', UI + f'/{lab}.png', 2.5); lb.data.materials.append(lm)
        lb.location = L(3.55, y, 2.15); face_dir(lb, (-1, 0, 0)); P[nm + '_label'] = lm; P[nm + '_label_c'] = lb.location.copy()
        hs, hsm = headset_ring(nm + '_Headset', C); P[nm + '_headset'] = hs; P[nm + '_hsm'] = hsm
    # pedestal + glass canister with the guilt unit between the chairs
    cyl('Pedestal', L(3.1, -0.05, 0.45), 0.16, 0.9, white, C)
    cyl('CanBase', L(3.1, -0.05, 0.93), 0.1, 0.06, steel, C); cyl('CanTop', L(3.1, -0.05, 1.27), 0.1, 0.05, steel, C)
    can = cyl('Canister', L(3.1, -0.05, 1.1), 0.085, 0.29, glass_mat('CanGlass', '#F2FDFF', 0.03, 0.0), C); can.visible_shadow = False; P['canister'] = can
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.055, location=L(3.1, -0.05, 1.1)); u = bpy.context.active_object; u.name = 'GuiltUnit'; link_to(u, C)
    bpy.ops.object.shade_smooth(); gmat = guilt_mat(); u.data.materials.append(gmat); P['unit'] = u; P['unit_m'] = gmat
    cl = plane_uv('CanLabel', 0.12, 0.039, C); cl.data.materials.append(img_mat('CanLabelM', UI + '/canister_label.png', 0.5)); cl.location = L(3.0, -0.05, 0.75 + 0.06); face_dir(cl, (-1, 0, 0))
    cl.location = L(2.935, -0.05, 0.8)
    P['can_c'] = L(3.1, -0.05, 1.1)
    # monitor (client cards) on an arm, meter screen beside the source chair, console screen on the pedestal side
    fr4, pl4, m4 = screen('CardMonitor', L(1.4, 2.6, 1.55), (-0.5, -1, 0), 1.0, 0.625, UI + '/card_0.png', C, emit=2.6); P['cards'] = m4; P['cards_c'] = fr4.location.copy()
    cyl('MonPole', L(1.4, 2.65, 0.6), 0.03, 1.2, steel, C)
    fr5, pl5, m5 = screen('Meter', L(3.75, 2.25, 1.55), (-1, -0.3, 0), 0.36, 0.65, UI + '/meter_100.png', C, emit=2.8); P['meter'] = m5; P['meter_c'] = fr5.location.copy()
    fr6, pl6, m6 = screen('Console', L(2.55, -0.05, 1.02), (-1, 0, 0), 0.5, 0.3, UI + '/console_idle.png', C, emit=2.6); fr6.rotation_euler.x = 0
    fr6.rotation_euler = (math.radians(-25), 0, fr6.rotation_euler.z); P['console'] = m6; P['console_c'] = fr6.location.copy()
    box('ConsoleStand', L(2.6, -0.05, 0.47), (0.25, 0.4, 0.94), white, C, 0.01)
    fr7, pl7, m7 = screen('XferScreen', L(3.75, -2.35, 1.55), (-1, 0.3, 0), 0.8, 0.5, UI + '/transfer_0.png', C, emit=2.6); P['xfer'] = m7; P['xfer_c'] = fr7.location.copy()
    # cable from the canister base along the floor to the recipient chair (a curve with an emissive pulse dash)
    cu = bpy.data.curves.new('Cable', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.018; cu.bevel_resolution = 4; cu.use_fill_caps = True
    sp = cu.splines.new('BEZIER'); pts = [L(3.1, -0.05, 0.9), L(3.15, -0.25, 0.04), L(3.0, -0.8, 0.03), L(2.95, -1.2, 0.05), L(3.0, -1.35, 0.55)]
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts): bp.co = p - L(0, 0, 0); bp.handle_left_type = bp.handle_right_type = 'AUTO'
    cab = bpy.data.objects.new('Cable', cu); C.objects.link(cab); cab.location = L(0, 0, 0) - L(0, 0, 0)
    cm = bpy.data.materials.new('CableM'); cm.use_nodes = True; N = cm.node_tree.nodes; Lk = cm.node_tree.links; Pb = N['Principled BSDF']
    Pb.inputs['Base Color'].default_value = (*srgb('#2A3238'), 1); Pb.inputs['Roughness'].default_value = 0.3
    tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); Lk.new(tc.outputs['UV'], sx.inputs[0])
    off = N.new('ShaderNodeValue'); off.name = 'PULSE'; off.outputs[0].default_value = -1.0
    sub = N.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'; Lk.new(sx.outputs['X'], sub.inputs[0]); Lk.new(off.outputs[0], sub.inputs[1])
    ab = N.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; Lk.new(sub.outputs[0], ab.inputs[0])
    rg = N.new('ShaderNodeMapRange'); rg.inputs['From Min'].default_value = 0.0; rg.inputs['From Max'].default_value = 0.12; rg.inputs['To Min'].default_value = 1.0; rg.inputs['To Max'].default_value = 0.0
    Lk.new(ab.outputs[0], rg.inputs['Value']); mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 25.0
    Lk.new(rg.outputs['Result'], mu.inputs[0]); Lk.new(mu.outputs[0], Pb.inputs['Emission Strength']); Pb.inputs['Emission Color'].default_value = (*srgb('#FF3A40'), 1)
    pass
    cab.data.materials.append(cm); P['cable_pulse'] = off; P['cable'] = cab
    # back wall branding + equipment
    ls2 = plane_uv('LetheBack', 2.6, 0.48, C); ls2.data.materials.append(img_mat('LetheBackM', UI + '/lethe_sign.png', 1.6)); ls2.location = L(6.88, 0, 2.45); face_dir(ls2, (-1, 0, 0))
    ph(C, 'medical_box', 0.4, L(6.5, 2.5, 0.9), -90); ph(C, 'drawer_cabinet', 0.9, L(6.6, 2.4, 0), -90, axis='z')
    ph(C, 'industrial_microscope', 0.45, L(6.55, -2.2, 0.92), -100); ph(C, 'modern_wooden_cabinet', 0.92, L(6.6, -2.3, 0), -90, axis='z')
    ph(C, 'potted_plant_02', 1.1, L(6.4, 0.9, 0), 0, axis='z'); ph(C, 'clipboard', 0.32, L(6.5, -1.9, 0.94), 90)
    for k, y in enumerate((-2.4, 0.0, 2.4)):
        for xx in (-4.0, 3.5):
            pl_ = box(f'CeilPanel{k}_{xx}', L(xx, y, ZC - 0.02), (1.2, 0.6, 0.02), emit_mat('CeilLightM', '#F4FBFF', 6.0), C, 0)
    # lighting
    area('Clin_Key', L(-1.5, 2.5, 3.0), L(-2.3, 0, 1.5), 450, 2.5, '#FFF1E2', C)
    area('Clin_Fill', L(-4.5, -1.0, 2.9), L(-3.5, -2.5, 1.2), 300, 3.0, '#E8FAFF', C)
    area('Proc_Key', L(1.2, 0.0, 3.0), L(2.6, 0, 1.2), 500, 3.0, '#FFF4E6', C)
    area('Proc_Rim', L(5.5, 1.8, 2.6), L(2.6, 1.25, 1.2), 300, 1.5, '#7FE8FF', C)
    area('Proc_Rim2', L(5.5, -2.0, 2.6), L(2.6, -1.35, 1.2), 300, 1.5, '#7FE8FF', C)
    return C, P

# ------------------------------------------------------------------ S2 hospital room
def hospital(O, UI, FONT):
    C = coll('SET_HOSP'); P = {}
    def L(x, y, z=0.0): return O + V((x, y, z))
    ZC = 2.9
    floor = pbr('HospFloor', os.path.join(A.PH, 'laminate_floor_02'), scale=0.6, coord='Object', tint='#F3E9DA', tint_fac=0.5, rough_mul=0.8, bright=1.25)
    wall = pbr('HospWall', os.path.join(A.PH, 'painted_plaster_wall'), scale=0.5, coord='Object', tint='#9ED6D2', tint_fac=0.85)
    room(C, O, -3, 3, -2.6, 2.6, ZC, floor, wall, mat_basic('HospCeil', '#F2F4F3', rough=0.8), skip=('y0',))
    # window wall y=-2.6: wall with a big window x[-1.8,1.8] z[0.9,2.5] and a sky/garden backdrop outside
    for nm, cx, w in (('a', -2.45, 1.3), ('b', 2.45, 1.3)): box('HWin' + nm, L(cx, -2.7, ZC / 2), (w, 0.2, ZC), wall, C, 0)
    box('HWinLow', L(0, -2.7, 0.45), (3.8, 0.2, 0.9), wall, C, 0); box('HWinTop', L(0, -2.7, 2.7), (3.8, 0.2, 0.4), wall, C, 0)
    fm = mat_basic('HWinFrame', '#F4F4F2', rough=0.4)
    for nm, loc, sz in (('L', (-1.85, -2.62, 1.7), (0.06, 0.08, 1.6)), ('R', (1.85, -2.62, 1.7), (0.06, 0.08, 1.6)), ('M', (0, -2.62, 1.7), (0.05, 0.08, 1.6)),
                        ('B', (0, -2.62, 0.9), (3.76, 0.1, 0.06)), ('T', (0, -2.62, 2.5), (3.76, 0.08, 0.06))): box('HWF' + nm, L(*loc), sz, fm, C, 0.004)
    # garden outside: trees (decimated) + a sun
    for k, (x, y) in enumerate(((-3.5, -9), (2.0, -11), (6, -8), (-8, -12))):
        t = ph(C, 'tree_small_02', 5.0 + k * 0.5, L(x, y, 0), k * 70, axis='z', name=f'HTree{k}')
    box('HLawn', L(0, -12, -0.06), (40, 18, 0.1), mat_basic('Lawn', '#6FBF5A', rough=0.9), C, 0)
    sun = bpy.data.objects.new('HospSun', bpy.data.lights.new('HospSun', 'SUN')); C.objects.link(sun); sun.data.energy = 5.0; sun.data.angle = math.radians(2)
    sun.data.color = srgb('#FFE2B8')[:3]; sun.rotation_euler = (math.radians(55), 0, math.radians(200)); P['sun'] = sun
    # bed along X: foot at x=-1.25, head at x=+1.0 (behind the curtain), centre y=0.55
    bed = glb(C, 'hbed', 2.25, L(-0.1, 0.55, 0), 90, axis='max', name='HospBed', dec=40000); P['bed'] = bed
    # blanket mound (foot half), soft pastel quilt
    bpy.ops.mesh.primitive_cube_add(size=1, location=L(-0.45, 0.55, 0.78)); bl = bpy.context.active_object; bl.name = 'Blanket'; link_to(bl, C)
    bl.scale = (1.3, 0.95, 0.16); bpy.ops.object.transform_apply(scale=True)
    sd = bl.modifiers.new('S', 'SUBSURF'); sd.levels = 3; sd.render_levels = 3; bevel_all(bl, 0.05, 3)
    bm_ = mat_basic('Quilt', '#F6C3D0', rough=0.85); bm_.node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value = 0.5; bl.data.materials.append(bm_)
    bpy.ops.object.shade_smooth()
    # curtain hiding the head end (rail + folded cloth), cross-wise at x=+0.35
    cm_ = pbr('Curtain', os.path.join(A.PH, 'wool_boucle'), scale=2.5, coord='Object', tint='#CFEDEA', tint_fac=0.9)
    me = bpy.data.meshes.new('Curtain'); bm = bmesh.new(); nx, nz = 60, 12
    for j in range(nz + 1):
        for i in range(nx + 1):
            y = -0.6 + 2.6 * i / nx; x = 0.06 * math.sin(i / nx * math.pi * 14); bm.verts.new((x, y, 0.15 + 2.45 * j / nz))
    bm.verts.ensure_lookup_table()
    for j in range(nz):
        for i in range(nx):
            a = j * (nx + 1) + i; bm.faces.new((bm.verts[a], bm.verts[a + 1], bm.verts[a + nx + 2], bm.verts[a + nx + 1]))
    bm.to_mesh(me); bm.free(); cur = bpy.data.objects.new('Curtain', me); C.objects.link(cur); cur.location = L(0.35, 0, 0); me.materials.append(cm_)
    for p_ in me.polygons: p_.use_smooth = True
    so = cur.modifiers.new('Sol', 'SOLIDIFY'); so.thickness = 0.01
    cyl('CurtainRail', L(0.35, 0.7, 2.62), 0.015, 2.8, mat_basic('RailSteel', '#D0D5D8', rough=0.2, metal=1.0), C, rot=(math.radians(90), 0, 0))
    glb(C, 'ivstand', 1.9, L(1.3, -0.7, 0), 0, axis='z', name='IVStand')
    # the backpack hangs on the side rail near the foot, facing the chair (-Y); recoloured yellow
    bp = glb(C, 'frogpack', 0.42, L(-0.85, -0.02, 0.30), 0, axis='z', name='Backpack'); P['backpack'] = bp
    if bp: yellow_pack(bp); bp.rotation_euler = (0, 0, math.radians(180))
    # star keychain: ring + short chain + gold star, pivot at the ring (Empty) so it can rock
    piv = bpy.data.objects.new('StarPivot', None); C.objects.link(piv); piv.location = L(-0.85, -0.205, 0.58); P['star_pivot'] = piv
    gold = mat_basic('StarGold', '#FFC21E', rough=0.18, metal=1.0, coat=0.6)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.012, minor_radius=0.0018, location=(0, 0, 0), rotation=(math.radians(90), 0, 0)); rg = bpy.context.active_object; rg.name = 'StarRing'; link_to(rg, C)
    rg.data.materials.append(mat_basic('RingSteel', '#DADFE2', rough=0.15, metal=1.0)); rg.parent = piv; rg.location = (0, 0, 0)
    ch_ = cyl('StarChain', (0, 0, -0.035), 0.0016, 0.05, mat_basic('RingSteel', '#DADFE2', rough=0.15, metal=1.0), C, 8); ch_.parent = piv; ch_.location = (0, 0, -0.035)
    st = star_mesh('Star', C, 0.045, 0.02, 0.012, gold); st.parent = piv; st.location = (0, 0, -0.1); P['star'] = st
    P['star_c'] = L(-0.85, -0.205, 0.48)
    # drawing 'DAD' taped on the foot board, the MIA wristband on the rail, clipboard invoice on the bed foot
    dr = plane_uv('DrawingDad', 0.3, 0.233, C); dr.data.materials.append(img_mat('DrawingM', UI + '/drawing_dad.png', 0.15, 0.7)); dr.location = L(-1.235, 0.3, 0.74); face_dir(dr, (-1, 0, 0)); P['drawing'] = dr
    wb = plane_uv('BandMia', 0.2, 0.02, C); wb.data.materials.append(img_mat('BandMiaM', UI + '/band_mia.png', 0.2, 0.5)); wb.location = L(-0.5, 0.02, 0.70); face_dir(wb, (0, -1, 0))
    cb = ph(C, 'clipboard', 0.33, L(-1.0, 0.75, 0.88), 90, rx=0, name='HospClipboard')
    ip = plane_uv('ClipInvoice', 0.2, 0.28, C); P['clip_m'] = img_mat('ClipInvM', UI + '/invoice.png', 0.15, 0.7); ip.data.materials.append(P['clip_m'])
    ip.rotation_euler = (math.radians(-90 + 8), 0, math.radians(90)); ip.location = L(-1.0, 0.75, 0.905); P['clip'] = ip; P['clip_c'] = ip.location.copy()
    # bedside chair (MAIN sits here), facing +Y toward the bed; seat centre (−0.55, −1.15)
    ch = ph(C, 'modern_arm_chair_01', 0.95, L(-0.55, -1.2, 0), 90, axis='z', name='BedsideChair'); P['chair'] = ch
    # dressing
    ph(C, 'side_table_tall_01', 0.76, L(0.6, -0.9, 0), 0, axis='z'); ph(C, 'jug_01', 0.22, L(0.6, -0.9, 0.76), 0)
    ph(C, 'potted_plant_01', 0.9, L(-2.6, -2.2, 0), 0, axis='z'); ph(C, 'wall_clock', 0.35, L(-2.97, 0.6, 2.1), 90, rx=90)
    ph(C, 'medical_box', 0.35, L(2.6, 2.3, 0.95), 180); ph(C, 'drawer_cabinet', 0.95, L(2.6, 2.3, 0), 180, axis='z')
    ph(C, 'hanging_picture_frame_02', 0.6, L(-1.0, 2.57, 1.7), 180, rx=90)
    area('Hosp_Fill', L(-1.5, -1.8, 2.6), L(-0.6, -0.6, 1.0), 260, 2.5, '#FFF2E4', C)
    area('Hosp_Bounce', L(1.5, 1.8, 2.5), L(-0.6, -0.8, 1.0), 160, 2.0, '#CFF5F2', C)
    return C, P

# ------------------------------------------------------------------ S3 street + glass tower
def street(O, UI, FONT):
    C = coll('SET_STREET'); P = {}
    def L(x, y, z=0.0): return O + V((x, y, z))
    asph = pbr('Asphalt', os.path.join(A.PH, 'clean_asphalt'), scale=0.25, coord='Object', bright=1.15)
    pave = pbr('Pavement', os.path.join(A.PH, 'concrete_pavement'), scale=0.4, coord='Object', bright=1.2)
    curb = pbr('Curb', os.path.join(A.PH, 'granite_tile'), scale=0.6, coord='Object', bright=1.2)
    box('Road', L(10, 0, -0.05), (90, 8, 0.1), asph, C, 0)
    for s in (-1, 1):
        box(f'Walk{s}', L(10, s * 6.5, 0.07), (90, 5, 0.14), pave, C, 0); box(f'Curb{s}', L(10, s * 4.05, 0.07), (90, 0.2, 0.16), curb, C, 0.01)
    wm = mat_basic('Paint', '#F5F5F0', rough=0.5)
    for k in range(8): box(f'Zebra{k}', L(0, -3.5 + k * 1.0, 0.003), (3.0, 0.5, 0.01), wm, C, 0)
    for k in range(18): box(f'Lane{k}', L(-38 + k * 6, 0, 0.003), (3.0, 0.14, 0.01), wm, C, 0) if abs(-38 + k * 6) > 3 else None
    # facades both sides, trees, lamps, hydrant
    for s, yy in ((1, 12.4), (-1, -12.4)):
        for k, xx in enumerate((-40, 11.5)):
            f = ph(C, 'modular_urban_apartments_facade', 51.5, L(xx, yy, 0), 0 if s > 0 else 180, name=f'Facade{s}_{k}')
    for k, x in enumerate((-30, -18, -7, 7, 30, 42)):
        for s in (-1, 1):
            if s == 1 and 14 < x < 34: continue
            ph(C, 'tree_small_02', 4.6, L(x, s * 7.6, 0.14), k * 50, axis='z', name=f'StTree{k}{s}')
    ph(C, 'fire_hydrant', 0.8, L(-4.5, 5.0, 0.14), 0, axis='z'); ph(C, 'metal_trash_can', 0.95, L(3.8, -5.0, 0.14), 0, axis='z')
    ph(C, 'modular_street_seating', 2.0, L(-12, 8.3, 0.14), 180); ph(C, 'utility_box_01', 1.2, L(9, -8.6, 0.14), 0, axis='z')
    # traffic light + walk signal on the near corner (+Y side), facing the car (-X) and the crossing
    tl = glb(C, 'trafficlight', 4.0, L(-2.2, 4.6, 0.14), 90, axis='z', name='TrafficLight')
    fr, pl, m = screen('WalkSignal', L(-2.0, 4.4, 2.6), (-1, -0.2, 0), 0.28, 0.28, UI + '/walk.png', C, emit=6.0); P['walk_c'] = fr.location.copy()
    glb(C, 'crossing', 2.8, L(2.4, -4.5, 0.14), -90, axis='z', name='CrossSign')
    # the CROWE 1 car (black), drives +X along y=-1.8 and stops with its bumper at x=-2.6
    car = glb(C, 'car', 5.2, L(-14, -1.9, 0), 0, axis='max', name='CroweCar', dec=60000)
    if car:
        tint_all(car, '#2A2D33', 1.0)
    P['car'] = car
    plate = plane_uv('Plate', 0.52, 0.11, C); plate.data.materials.append(img_mat('PlateM', UI + '/plate.png', 0.6, 0.3)); P['plate'] = plate
    # backpack lying on the zebra stripes + its own star keychain lying beside it (separate copies, never on screen with the hospital ones)
    bp = glb(C, 'frogpack', 0.42, L(0.4, -1.4, 0.0), 0, axis='z', name='RoadBackpack')
    if bp: yellow_pack(bp); bp.rotation_euler = (math.radians(-90), 0, math.radians(35)); bp.location = L(0.75, -1.15, 0.17)
    P['road_bp'] = bp
    gold = bpy.data.materials.get('StarGold') or mat_basic('StarGold', '#FFC21E', rough=0.18, metal=1.0, coat=0.6)
    piv = bpy.data.objects.new('RoadStarPivot', None); C.objects.link(piv); piv.location = L(0.25, -1.55, 0.13); P['road_star_pivot'] = piv
    st = star_mesh('RoadStar', C, 0.045, 0.02, 0.012, gold); st.parent = piv; st.location = (0, -0.05, 0); st.rotation_euler = (math.radians(80), 0, 0); P['road_star'] = st
    # the glass tower (x 14..34, facade at y=+9.2) with a door at x=24
    gm = glass_mat('TowerGlass', '#BDEAF0', 0.03, 0.25)
    sk = mat_basic('TowerSteel', '#C6CDD1', rough=0.25, metal=1.0)
    box('TowerBack', L(24, 14.5, 15), (20, 10, 30), mat_basic('TowerInner', '#7FA9B3', rough=0.4), C, 0)
    tg = box('TowerFace', L(24, 9.25, 15), (20, 0.05, 30), gm, C, 0); tg.visible_shadow = False
    for k in range(21): box(f'TMull{k}', L(14 + k, 9.2, 15), (0.08, 0.12, 30), sk, C, 0.004)
    for k in range(11): box(f'TBand{k}', L(24, 9.2, k * 3), (20, 0.12, 0.12), sk, C, 0.004)
    box('TowerCanopy', L(24, 8.4, 3.2), (5, 1.8, 0.15), sk, C, 0.01)
    ls = plane_uv('TowerSign', 3.0, 0.56, C); ls.data.materials.append(img_mat('TowerSignM', UI + '/lethe_sign.png', 1.6)); ls.location = L(24, 7.48, 3.55); face_dir(ls, (0, -1, 0))
    door = box('TowerDoor', L(24, 9.15, 1.2), (1.6, 0.04, 2.4), gm, C, 0); door.visible_shadow = False; P['door'] = door
    bar = box('DoorBar', L(24, 9.08, 1.05), (1.0, 0.04, 0.04), sk, C, 0.005); bar.parent = door; bar.matrix_parent_inverse = door.matrix_world.inverted()
    P['door_bar'] = L(24, 9.06, 1.05)
    # parked CROWE 1 copy at the tower kerb (shot 14)
    if car:
        pc = car.copy(); pc.name = 'CroweCarParked'; C.objects.link(pc); pc.location = L(20.5, 3.0, 0); pc.rotation_euler = (0, 0, 0); P['car_parked'] = pc
    sun = bpy.data.objects.new('StreetSun', bpy.data.lights.new('StreetSun', 'SUN')); C.objects.link(sun); sun.data.energy = 4.5; sun.data.angle = math.radians(1.5)
    sun.data.color = srgb('#FFEBD0')[:3]; sun.rotation_euler = (math.radians(50), 0, math.radians(140)); P['sun'] = sun
    return C, P

# ------------------------------------------------------------------ S4 penthouse
def penthouse(O, UI, FONT, BRAND):
    C = coll('SET_PENT'); P = {}
    def L(x, y, z=0.0): return O + V((x, y, z))
    ZC = 3.4
    floor = pbr('PentFloor', os.path.join(A.PH, 'marble_01'), scale=0.3, coord='Object', rough_mul=0.4, bright=1.1)
    wall = pbr('PentWall', os.path.join(A.PH, 'black_oak_veneer'), scale=0.8, coord='Object', bright=1.3)
    room(C, O, -5, 5, -4, 4, ZC, floor, wall, mat_basic('PentCeil', '#EDEBE6', rough=0.8), skip=('y1', 'y0'))
    gm = glass_mat('PentGlass', '#DFF5F7', 0.02, 0.05)
    g = box('WindowWall', L(0, 4.05, ZC / 2), (10.4, 0.03, ZC), gm, C, 0); g.visible_shadow = False
    mm = mat_basic('PentMullion', '#1C1E21', rough=0.3, metal=0.6)
    for k in range(7): box(f'PMull{k}', L(-5 + k * 10 / 6, 4.03, ZC / 2), (0.07, 0.08, ZC), mm, C, 0.004)
    # back wall y=-4: glass with a door gap x[-0.7,0.7]; display panel on the right, DA KRAS FILMS etched on the left
    for nm, (xa, xb) in (('a', (-5, -0.7)), ('b', (0.7, 5))):
        gg = box('BackGlass' + nm, L((xa + xb) / 2, -4.05, ZC / 2), (xb - xa, 0.03, ZC), glass_mat('PentBackGlass', '#E4F2F4', 0.03, 0.18), C, 0); gg.visible_shadow = False
    for x in (-5, -0.7, 0.7, 5): box(f'BMull{x}', L(x, -4.03, ZC / 2), (0.08, 0.08, ZC), mm, C, 0.004)
    box('BackTransom', L(0, -4.03, 2.5), (1.5, 0.08, 0.08), mm, C, 0.004)
    door = box('PentDoor', L(0, -4.05, 1.25), (1.38, 0.03, 2.5), glass_mat('PentDoorGlass', '#E4F2F4', 0.03, 0.2), C, 0); door.visible_shadow = False; P['door'] = door
    # corridor beyond the door (so the door view is never empty)
    box('CorrFloor', L(0, -7, -0.05), (6, 6, 0.1), floor, C, 0); box('CorrWall', L(0, -9.5, ZC / 2), (6, 0.2, ZC), mat_basic('CorrWallM', '#9FCFD3', rough=0.6), C, 0)
    fr, pl, m = screen('PentDisplay', L(-2.3, -3.98, 2.05), (0, 1, 0), 1.6, 1.0, UI + '/display_0.png', C, emit=3.0); P['display'] = m; P['display_c'] = fr.location.copy()
    lg = plane_uv('DaKrasEtch', 1.3, 0.37, C)
    lm = img_mat('DaKrasEtchM', os.path.join(BRAND, 'DaKrasFilms_logo_white.png'), 1.2, alpha=True); lm.blend_method = 'BLEND' if hasattr(lm, 'blend_method') else None
    lg.data.materials.append(lm); lg.location = L(2.0, -3.99, 2.75); face_dir(lg, (0, 1, 0)); P['logo'] = lg
    # floor ring (inlaid, unlit until shot 16) at (0, -0.9)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.62, minor_radius=0.025, major_segments=96, minor_segments=8, location=L(0, -0.9, 0.0)); rg = bpy.context.active_object
    rg.name = 'FloorRing'; link_to(rg, C); rg.scale = (1, 1, 0.3)
    rm = bpy.data.materials.new('FloorRingM'); rm.use_nodes = True; Pb = rm.node_tree.nodes['Principled BSDF']; Pb.inputs['Base Color'].default_value = (*srgb('#8FA4AA'), 1)
    Pb.inputs['Metallic'].default_value = 1.0; Pb.inputs['Roughness'].default_value = 0.2; Pb.inputs['Emission Color'].default_value = (*srgb('#3CE6FF'), 1); Pb.inputs['Emission Strength'].default_value = 0.0
    rg.data.materials.append(rm); P['ring'] = rg; P['ring_m'] = rm; P['ring_c'] = L(0, -0.9, 0)
    bpy.ops.mesh.primitive_circle_add(vertices=96, radius=0.6, fill_type='NGON', location=L(0, -0.9, 0.002)); disc = bpy.context.active_object; disc.name = 'RingDisc'; link_to(disc, C)
    dm = bpy.data.materials.new('RingDiscM'); dm.use_nodes = True; Pd = dm.node_tree.nodes['Principled BSDF']; Pd.inputs['Base Color'].default_value = (*srgb('#DDE7E8'), 1)
    Pd.inputs['Roughness'].default_value = 0.15; Pd.inputs['Emission Color'].default_value = (*srgb('#FF3040'), 1); Pd.inputs['Emission Strength'].default_value = 0.0
    disc.data.materials.append(dm); P['disc_m'] = dm
    # Victor's swivel chair by the window (seat centre (0.4, 2.5)), desk behind, lounge set left, art, bar
    ch = glb(C, 'officechair', 1.05, L(0.4, 2.5, 0), 0, axis='z', name='VictorChair'); P['chair'] = ch
    if ch: tint_all(ch, '#6B4A33', 1.0)
    glb(C, 'desk', 1.6, L(1.6, 3.2, 0), 180, axis='max', name='VictorDesk')
    ph(C, 'sofa_03', 2.7, L(-3.2, 0.6, 0), 90, name='PentSofa'); ph(C, 'modern_coffee_table_01', 1.2, L(-2.1, 0.6, 0), 90)
    ph(C, 'wine_bottles_01', 0.35, L(-2.1, 0.4, 0.4), 0); ph(C, 'brass_goblets', 0.2, L(-2.0, 0.85, 0.4), 30)
    ph(C, 'marble_bust_01', 0.6, L(4.4, 1.2, 1.0), -120); box('Plinth', L(4.4, 1.2, 0.5), (0.45, 0.45, 1.0), mat_basic('PlinthM', '#F1EEEA', rough=0.3), C, 0.01)
    ph(C, 'Chandelier_01', 0.9, L(-2.2, 0.6, ZC - 0.9), 0); ph(C, 'pachira_aquatica_01', 2.2, L(4.3, 3.4, 0), 0, axis='z'); ph(C, 'potted_plant_04', 1.4, L(-4.4, 3.3, 0), 0, axis='z')
    ph(C, 'fancy_picture_frame_01', 1.2, L(-4.95, -1.5, 1.7), -90, rx=90); ph(C, 'ceramic_vase_03', 0.5, L(-4.4, -3.2, 0), 0)
    rug = pbr('PentRug', os.path.join(A.PH, 'wool_boucle'), scale=2.0, coord='Object', tint='#2E5E66', tint_fac=0.7)
    box('PentRugM', L(-2.4, 0.6, 0.006), (3.2, 2.6, 0.012), rug, C, 0.004)
    area('Pent_Key', L(-1.5, 1.5, 3.2), L(0, -0.9, 1.4), 420, 2.5, '#FFF0DE', C)
    area('Pent_Win', L(0.4, 3.8, 2.4), L(0.4, 2.0, 1.2), 300, 3.0, '#DDF6FF', C)
    area('Pent_Back', L(1.5, -3.4, 2.8), L(0.3, 2.4, 1.3), 220, 2.0, '#FFE6CF', C)
    return C, P

# ------------------------------------------------------------------ S5 dream void
def dream(O, UI, FONT):
    C = coll('SET_DREAM'); P = {}
    def L(x, y, z=0.0): return O + V((x, y, z))
    # bright cyan gradient dome
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=25, location=L(0, 0, 0)); dome = bpy.context.active_object; dome.name = 'DreamDome'; link_to(dome, C)
    m = bpy.data.materials.new('DreamDomeM'); m.use_nodes = True; N = m.node_tree.nodes; Lk = m.node_tree.links; N.remove(N['Principled BSDF'])
    tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); Lk.new(tc.outputs['Object'], sx.inputs[0])
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -6; mr.inputs['From Max'].default_value = 20; Lk.new(sx.outputs['Z'], mr.inputs['Value'])
    cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (*srgb('#8EE9F2'), 1); cr.color_ramp.elements[1].color = (*srgb('#0E7FA8'), 1)
    Lk.new(mr.outputs['Result'], cr.inputs[0]); e = N.new('ShaderNodeEmission'); e.inputs[1].default_value = 1.4; Lk.new(cr.outputs[0], e.inputs[0])
    Lk.new(e.outputs[0], N['Material Output'].inputs['Surface']); dome.data.materials.append(m); dome.visible_shadow = False
    # glossy pale floor disc
    bpy.ops.mesh.primitive_circle_add(vertices=96, radius=6, fill_type='NGON', location=L(0, 0, 0)); fl = bpy.context.active_object; fl.name = 'DreamFloor'; link_to(fl, C)
    fl.data.materials.append(mat_basic('DreamFloorM', '#9FD9E3', rough=0.15, coat=0.8))
    # bokeh discs (soft emissive spheres), ≤ 36
    bk = emit_mat('Bokeh', '#E6FDFF', 4.0)
    for k in range(34):
        a = R.uniform(0, 6.28); r = R.uniform(7, 14)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=R.uniform(0.12, 0.35), segments=16, ring_count=8, location=L(r * math.cos(a), r * math.sin(a), R.uniform(0.5, 6))); s = bpy.context.active_object
        s.name = f'Bokeh{k}'; link_to(s, C); s.data.materials.append(bk); s.visible_shadow = False
    # crime panels: framed diorama boxes (open back), each on its own empty for drifting
    def panel(name, w, h, d, col):
        root = bpy.data.objects.new(name, None); C.objects.link(root)
        bx = box(name + '_box', (0, 0, 0), (w, d, h), mat_basic(name + '_boxM', '#F7FAFA', rough=0.6), C, 0.01); bx.parent = root
        bd = frame_border(name + '_bd', w, h, col, C, 0.04, 10.0); bd.parent = root; bd.location = (0, -d / 2 - 0.01, 0)
        return root, bx
    # (a) cash register spilling banknotes
    ra, _ = panel('PanelCash', 1.2, 0.9, 0.5, '#FF3A48')
    cr_ = ph(C, 'CashRegister_01', 0.55, (0, 0, 0), 180, name='DreamRegister')
    if cr_: cr_.parent = ra; cr_.location = (0, 0.0, -0.45 + 0.03)
    nm = mat_basic('Banknote', '#7FD08A', rough=0.6)
    for k in range(9):
        b = box(f'Note{k}', (0, 0, 0), (0.15, 0.07, 0.002), nm, C, 0); b.parent = ra; b.location = (R.uniform(-0.45, 0.45), R.uniform(-0.25, 0.0), -0.44 + R.uniform(0, 0.3)); b.rotation_euler = (R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(0, 3))
    P['panel_cash'] = ra
    # (b) forged will with a glowing red signature
    rb, _ = panel('PanelWill', 0.9, 1.1, 0.4, '#FF3A48')
    fw = plane_uv('ForgedWill', 0.6, 0.75, C); fw.data.materials.append(img_mat('ForgedM', UI + '/forged.png', 0.8)); fw.parent = rb; fw.location = (0, -0.18, 0)
    P['panel_will'] = rb
    # (c) shattered jewellery window + crowbar
    rc, _ = panel('PanelShop', 1.2, 1.0, 0.5, '#FF3A48')
    ss = plane_uv('ShopSign', 1.0, 0.25, C); ss.data.materials.append(img_mat('ShopSignM', UI + '/shopsign.png', 1.0)); ss.parent = rc; ss.location = (0, -0.24, 0.32)
    for k in range(7):
        sh = plane_uv(f'Shard{k}', R.uniform(0.08, 0.2), R.uniform(0.08, 0.2), C); sh.data.materials.append(bpy.data.materials.get('PartitionGlass') or glass_mat('ShardGlass'))
        sh.parent = rc; sh.location = (R.uniform(-0.4, 0.4), R.uniform(-0.2, 0.1), R.uniform(-0.45, 0.1)); sh.rotation_euler = (R.uniform(0, 3), R.uniform(0, 3), R.uniform(0, 3))
    cb = ph(C, 'crowbar_01', 0.6, (0, 0, 0), 30, name='DreamCrowbar')
    if cb: cb.parent = rc; cb.location = (0.1, -0.05, -0.47); cb.rotation_euler = (0, math.radians(90), math.radians(20))
    P['panel_shop'] = rc
    # (d) the crosswalk memory panel (a flat screen with a render of the street laid in by the film script) + its card states
    rd = bpy.data.objects.new('PanelMemory', None); C.objects.link(rd)
    mp = plane_uv('MemoryImage', 1.4, 0.9, C); P['mem_m'] = img_mat('MemoryImageM', UI + '/dcard_0.png', 1.6); mp.data.materials.append(P['mem_m']); mp.parent = rd
    bd = frame_border('PanelMemory_bd', 1.4, 0.9, '#AAFF28', C, 0.045, 0.0); bd.parent = rd; bd.location = (0, -0.005, 0); P['mem_border'] = bd.data.materials[0]
    P['panel_mem'] = rd; P['mem_plane'] = mp
    area('Dream_Key', L(-2, -3, 4), L(0, 0, 1.3), 500, 3.0, '#FFF6EA', C)
    area('Dream_Rim', L(3, 3, 3), L(0, 0, 1.4), 400, 2.0, '#7FF0FF', C)
    return C, P
