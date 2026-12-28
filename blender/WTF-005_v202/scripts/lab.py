"""WTF-005 lab set (bright teal lab, bench, microscope, monitor, glassware). Origin: MAIN stands at (0,0,0) facing +X."""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix, Euler
from slib import *

V = Vector
SF = None

def raycast_down(objs, x, y, z0=3.0):
    dg = bpy.context.evaluated_depsgraph_get(); best = None
    for o in objs:
        mw = o.matrix_world; inv = mw.inverted()
        ok, loc, nor, idx = o.evaluated_get(dg).ray_cast(inv @ V((x, y, z0)), (inv.to_3x3() @ V((0, 0, -1))).normalized())
        if ok:
            w = mw @ loc
            if best is None or w.z > best: best = w.z
    return best

def box(name, size, loc, mat, coll_, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.name = name
    o.scale = size; bpy.ops.object.transform_apply(scale=True); o.data.materials.append(mat); link_to(o, coll_)
    if bevel: bevel_all(o, bevel, 2)
    return o

def terrazzo(name, base='#cfd8dc', chips=('#8aa4ad', '#f2f2ee', '#5f8a93'), scale=40.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); vor = N.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = scale
    L.new(tc.outputs['Object'], vor.inputs['Vector'])
    ramp = N.new('ShaderNodeValToRGB'); L.new(vor.outputs['Distance'], ramp.inputs[0])
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (*srgb(chips[0]), 1)
    ramp.color_ramp.elements[1].position = 0.18; ramp.color_ramp.elements[1].color = (*srgb(base), 1)
    L.new(ramp.outputs[0], P.inputs['Base Color']); P.inputs['Roughness'].default_value = 0.32
    return m

def build_lab(AS, C):
    SF = os.path.join(AS, 'sf')
    walls = mat_basic('Lab_WallTeal', '#1597a6', rough=0.6)
    walls2 = mat_basic('Lab_WallMint', '#3fc2bd', rough=0.6)
    floor = terrazzo('Lab_Floor')
    ceil = mat_basic('Lab_Ceil', '#eef3f3', rough=0.8)
    # room 7 x 6 m
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0.3, 0, 0)); fl = bpy.context.object; fl.name = 'Lab_Floor'; fl.scale = (8, 7, 1)
    fl.data.materials.append(floor); link_to(fl, C)
    box('Lab_WallBack', (0.1, 7, 3.2), (2.15, 0, 1.6), walls, C)
    box('Lab_WallFront', (0.1, 7, 3.2), (-2.0, 0, 1.6), walls, C)
    box('Lab_WallR', (8, 0.1, 3.2), (0.3, -2.6, 1.6), walls2, C)
    box('Lab_WallL', (8, 0.1, 3.2), (0.3, 2.6, 1.6), walls2, C)
    box('Lab_Ceil', (8, 7, 0.05), (0.3, 0, 3.2), ceil, C)
    # skirting + a white dado stripe (detail)
    wht = mat_basic('Lab_White', '#f4f6f5', rough=0.35)
    for n, s, l in (('Lab_SkirtB', (0.04, 7, 0.12), (2.09, 0, 0.06)), ('Lab_SkirtF', (0.04, 7, 0.12), (-1.94, 0, 0.06)),
                    ('Lab_StripeB', (0.03, 7, 0.06), (2.09, 0, 1.25)), ('Lab_StripeF', (0.03, 7, 0.06), (-1.94, 0, 1.25))):
        box(n, s, l, wht, C)
    # ceiling light panels (emissive, out of most frames)
    pm = emit_mat('Lab_Panel', '#fffaf0', 2.5)
    for i, (x, y) in enumerate([(-0.7, 0), (-0.7, -1.6), (-0.7, 1.6), (1.6, 1.8)]):
        box(f'Lab_Panel{i}', (0.6, 1.2, 0.02), (x, y, 3.17), pm, C)

    # ---- our own clean bench in front of MAIN: front edge x=0.40, worktop 0.92 m (open sight lines from the bench side)
    top = 1.00
    topm = mat_basic('Bench_Top', '#f2f4f2', rough=0.28, coat=0.3)
    cabm = mat_basic('Bench_Cab', '#1f8fa0', rough=0.45)
    handle = mat_basic('Bench_Handle', '#c9d0d3', rough=0.25, metal=0.9)
    box('Bench_Top', (0.78, 2.6, 0.04), (0.79, -0.2, top - 0.02), topm, C, bevel=0.008)
    box('Bench_Cab', (0.70, 2.5, top - 0.14), (0.83, -0.2, (top - 0.14) / 2 + 0.1), cabm, C, bevel=0.01)
    box('Bench_Toe', (0.64, 2.5, 0.1), (0.86, -0.2, 0.05), mat_basic('Bench_Toe', '#20343a', rough=0.6), C)
    for i in range(5):
        y = -1.3 + i * 0.55
        box(f'Bench_Door{i}', (0.01, 0.5, top - 0.2), (0.475, y, (top - 0.14) / 2 + 0.1), cabm, C, bevel=0.006)
        box(f'Bench_Handle{i}', (0.02, 0.12, 0.015), (0.465, y, top - 0.2), handle, C, bevel=0.004)
    # wall shelf above the back of the bench (low enough to stay behind the monitor, never between camera and MAIN)
    box('Lab_Shelf', (0.25, 2.4, 0.03), (2.0, -0.2, 1.75), topm, C)
    # second bench against the wall behind MAIN (seen in reverse shots)
    root2, ms2 = import_glb(os.path.join(SF, 'bench.glb'), C, 'Bench2')
    root2.rotation_euler = (0, 0, math.radians(-90)); bpy.context.view_layer.update()
    pts = [o.matrix_world @ V(c) for o in ms2 for c in o.bound_box]
    root2.location.x += -1.93 - min(p.x for p in pts); root2.location.y += 0.6 - (min(p.y for p in pts) + max(p.y for p in pts)) / 2
    # glass cabinets
    for nm, loc, rz in (('CabinetA', (-1.75, -1.75), -90), ('CabinetB', (1.9, 1.85), 90), ('CabinetC', (1.9, -1.95), 90)):
        r, cms = import_glb(os.path.join(SF, 'cabinet.glb'), C, nm, target_size=1.95, axis='z')
        r.rotation_euler = (0, 0, math.radians(rz)); r.location.x, r.location.y = loc
    bpy.context.view_layer.update()
    return top

def build_bench_props(AS, C, top, scope_xy, scope_rz):
    SF = os.path.join(AS, 'sf')
    # microscope
    r, ms = import_glb(os.path.join(SF, 'microscope.glb'), C, 'Microscope', target_size=0.46, axis='z')
    r.rotation_euler = (0, 0, math.radians(scope_rz)); r.location = (scope_xy[0], scope_xy[1], top)
    bpy.context.view_layer.update()
    glassware(C, top)
    # petri dishes beside the microscope
    r3, ms3 = import_glb(os.path.join(SF, 'petri.glb'), C, 'Petri', target_size=0.22)
    r3.location = (0.62, 0.30, top + 0.001); r3.rotation_euler = (0, 0, math.radians(30))
    bpy.context.view_layer.update()
    return r, ms

def build_monitor(C, center, yaw_deg, top, img_paths):
    """Our own clean monitor: bezel, screen planes (one per image, card-flip), stand. Faces local -X (toward MAIN)."""
    W, H = 0.70, 0.42
    piv = bpy.data.objects.new('Monitor', None); C.objects.link(piv)
    piv.location = (center[0], center[1], top); piv.rotation_euler = (0, 0, math.radians(yaw_deg))
    blk = mat_basic('Mon_Bezel', '#1d2226', rough=0.35)
    wh = mat_basic('Mon_Stand', '#d9dee0', rough=0.3, metal=0.6)
    def add(o):
        link_to(o, C); o.parent = piv
    b = box('Mon_Body', (0.035, W + 0.03, H + 0.03), (0.02, 0, 0.18 + H / 2), blk, C, bevel=0.006); add(b)
    s = box('Mon_Neck', (0.03, 0.06, 0.20), (0.06, 0, 0.10), wh, C); add(s)
    f = box('Mon_Foot', (0.20, 0.26, 0.012), (0.05, 0, 0.006), wh, C, bevel=0.004); add(f)
    screens = []
    for i, p in enumerate(img_paths):
        m = bpy.data.materials.new(f'Mon_Screen{i}'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
        for n in list(N):
            if n.type == 'BSDF_PRINCIPLED': N.remove(n)
        e = N.new('ShaderNodeEmission'); e.inputs['Strength'].default_value = 1.6
        if p and os.path.exists(p):
            t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p); t.extension = 'CLIP'; L.new(t.outputs[0], e.inputs[0])
        else:
            e.inputs['Color'].default_value = (*srgb('#3fc6c0'), 1)
        gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.08
        fr = N.new('ShaderNodeFresnel'); fr.inputs['IOR'].default_value = 1.5
        ad = N.new('ShaderNodeMixShader'); L.new(fr.outputs[0], ad.inputs[0]); L.new(e.outputs[0], ad.inputs[1]); L.new(gl.outputs[0], ad.inputs[2])
        L.new(ad.outputs[0], N['Material Output'].inputs[0])
        bpy.ops.mesh.primitive_plane_add(size=1); sp = bpy.context.object; sp.name = f'Mon_Screen{i}'
        sp.scale = (W, H, 1); bpy.ops.object.transform_apply(scale=True)
        sp.rotation_euler = (math.radians(90), 0, math.radians(-90))     # plane normal -> -X
        sp.location = (-0.0, 0, 0.18 + H / 2); sp.data.materials.append(m); add(sp)
        # each screen has its own flip pivot so a card flip turns about the vertical centre
        screens.append(sp)
    bpy.context.view_layer.update()
    return piv, screens

def glass_mat():
    m = bpy.data.materials.get('Glass') or bpy.data.materials.new('Glass'); m.use_nodes = True; P = m.node_tree.nodes['Principled BSDF']
    P.inputs['Base Color'].default_value = (0.95, 1, 1, 1); P.inputs['Roughness'].default_value = 0.04
    P.inputs['Transmission Weight'].default_value = 1.0; P.inputs['IOR'].default_value = 1.45
    return m

def liquid(name, hexc):
    m = mat_basic(name, hexc, rough=0.15); m.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (*srgb(hexc), 1)
    m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.25
    return m

def cyl(name, r, h, loc, mat, C, verts=24, r2=None):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r if r2 is None else r2, depth=h, location=(loc[0], loc[1], loc[2] + h / 2))
    o = bpy.context.object; o.name = name; o.data.materials.append(mat); link_to(o, C)
    bpy.ops.object.shade_smooth(); return o

def glassware(C, top):
    g = glass_mat(); rack = mat_basic('Rack', '#e8eef0', rough=0.4)
    cols = ['#e8334a', '#f6c319', '#2fc4d8', '#c13fd0', '#3fd06a', '#ff8a1f']
    # test-tube rack (left of the microscope)
    x0, y0 = 0.78, 0.48
    box('TubeRack', (0.07, 0.32, 0.05), (x0, y0, top + 0.06), rack, C, bevel=0.005)
    for i in range(6):
        y = y0 - 0.13 + i * 0.052
        cyl(f'Tube{i}', 0.011, 0.15, (x0, y, top + 0.005), g, C, 16)
        cyl(f'TubeLiq{i}', 0.0095, 0.07 + 0.012 * (i % 3), (x0, y, top + 0.007), liquid(f'Liq{i}', cols[i]), C, 16)
    # flasks on the back of the bench
    for i, (x, y, r, h, c) in enumerate([(1.02, 0.25, 0.06, 0.20, '#2fc4d8'), (1.05, 0.62, 0.05, 0.17, '#e8334a'),
                                         (1.04, 1.12, 0.06, 0.2, '#f6c319'), (1.0, 1.32, 0.045, 0.15, '#3fd06a')]):
        cyl(f'Flask{i}', r, h * 0.62, (x, y, top), g, C, 24, r2=r * 0.32)
        cyl(f'FlaskNeck{i}', r * 0.3, h * 0.38, (x, y, top + h * 0.62), g, C, 16)
        cyl(f'FlaskLiq{i}', r * 0.92, h * 0.3, (x, y, top + 0.003), liquid(f'FLiq{i}', c), C, 24, r2=r * 0.62)
    # bottles on the wall shelf
    for i in range(9):
        y = -1.2 + i * 0.26
        c = cols[i % len(cols)]
        cyl(f'ShelfBottle{i}', 0.045, 0.16, (2.0, y, 1.765), g, C, 20)
        cyl(f'ShelfLiq{i}', 0.042, 0.10, (2.0, y, 1.767), liquid(f'SLiq{i}', c), C, 20)
        cyl(f'ShelfCap{i}', 0.025, 0.03, (2.0, y, 1.925), mat_basic('Cap', '#1d4fd8', rough=0.4), C, 16)
