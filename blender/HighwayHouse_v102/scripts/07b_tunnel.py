"""Tunnel dressing after the cast pass (director review of the cutaway, Dec 18):
- proper portals on both headwalls: projecting lintel over the opening, coping cap, flared tapering wing walls, lamp
- soil-strata material on the cutaway Cutter, so the cut face of the embankment reads as layered earth
blender -b film.blend --python 07b_tunnel.py -- OUT.blend"""
import bpy, bmesh, sys, math
from mathutils import Vector
OUT = sys.argv[sys.argv.index('--') + 1]
C = bpy.context.scene.collection
CON = bpy.data.materials.get('MAT_concrete_v102')

def box(name, x0, x1, y0, y1, z0, z1, mat=CON):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(x1 - x0, y1 - y0, z1 - z0), verts=bm.verts)
    bmesh.ops.translate(bm, vec=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), verts=bm.verts)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); C.objects.link(o)
    if mat: o.data.materials.append(mat)
    return o

def wing(name, p0, p1, h0, h1, t, mat=CON):
    """tapering wall from p0 (height h0) to p1 (height h1), thickness t, on the ground"""
    p0, p1 = Vector((*p0, 0)), Vector((*p1, 0)); d = (p1 - p0).normalized(); n = Vector((-d.y, d.x, 0)) * (t / 2)
    vs = [p0 - n, p1 - n, p1 + n, p0 + n]
    top = [v + Vector((0, 0, h)) for v, h in zip(vs, (h0, h1, h1, h0))]
    bm = bmesh.new(); V = [bm.verts.new(v) for v in vs + top]
    for f in ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
        bm.faces.new([V[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); C.objects.link(o); o.data.materials.append(mat)
    return o

def portal(tag, xf, s):
    """xf: x of the outward face of the headwall; s: +1 if the outside is +x, -1 if -x"""
    H = 3.44
    box(f'PORTAL_{tag}_lintel', *sorted((xf, xf + s * 0.32)), -2.1, 2.1, 2.55, 3.15)         # beam over the 3.0 x 2.6 opening
    box(f'PORTAL_{tag}_coping', *sorted((xf - s * 2.6, xf + s * 0.18)), -5.35, 5.35, H, H + 0.16)
    for side in (-1, 1):
        y0 = side * 5.0
        ang = math.radians(35)
        p1 = (xf + s * 3.6 * math.cos(ang), y0 + side * 3.6 * math.sin(ang))
        wing(f'PORTAL_{tag}_wing{side:+d}', (xf, y0), p1, H, 0.55, 0.38)
        box(f'PORTAL_{tag}_pier{side:+d}', *sorted((xf, xf + s * 0.22)), side * 1.5 - 0.2, side * 1.5 + 0.2, 0.0, 2.55)   # jamb piers
    # lamp over the opening (emissive cap + small point light)
    lm = bpy.data.materials.get('MAT_portal_lamp') or bpy.data.materials.new('MAT_portal_lamp')
    lm.use_nodes = True; e = lm.node_tree.nodes.get('Emission') or lm.node_tree.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = (1.0, 0.85, 0.6, 1); e.inputs['Strength'].default_value = 6.0
    lm.node_tree.links.new(e.outputs[0], lm.node_tree.nodes['Material Output'].inputs['Surface'])
    box(f'PORTAL_{tag}_lamp', *sorted((xf + s * 0.32, xf + s * 0.44)), -0.25, 0.25, 2.62, 2.72, lm)
    L = bpy.data.objects.new(f'PORTAL_{tag}_light', bpy.data.lights.new(f'PORTAL_{tag}_light', 'POINT'))
    L.data.energy = 60; L.data.color = (1.0, 0.85, 0.6); L.data.shadow_soft_size = 0.3
    L.location = (xf + s * 0.6, 0, 2.5); C.objects.link(L)

hi = bpy.data.objects['TUN_head_in']; ho = bpy.data.objects['TUN_head_out']
portal('in', 12.73, -1)    # house side: outward face at x=12.73, outside is -x
portal('out', 42.87, +1)

# soil strata on the cut face: banded browns along z with noise
m = bpy.data.materials.new('MAT_soil_strata'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes
P = N['Principled BSDF']; P.inputs['Roughness'].default_value = 0.95
tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sx.inputs[0])
nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0; nz.inputs['Detail'].default_value = 6
nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
mx = N.new('ShaderNodeMath'); mx.operation = 'MULTIPLY_ADD'; mx.inputs[1].default_value = 1.0
nt.links.new(sx.outputs['Z'], mx.inputs[0]); nm = N.new('ShaderNodeMath'); nm.operation = 'MULTIPLY'; nm.inputs[1].default_value = 0.25
nt.links.new(nz.outputs['Fac'], nm.inputs[0]); nt.links.new(nm.outputs[0], mx.inputs[2])
band = N.new('ShaderNodeMath'); band.operation = 'FRACT'; sc_ = N.new('ShaderNodeMath'); sc_.operation = 'MULTIPLY'; sc_.inputs[1].default_value = 1.6
nt.links.new(mx.outputs[0], sc_.inputs[0]); nt.links.new(sc_.outputs[0], band.inputs[0])
ramp = N.new('ShaderNodeValToRGB'); el = ramp.color_ramp.elements
el[0].position = 0.0; el[0].color = (0.33, 0.19, 0.09, 1); el[1].position = 0.55; el[1].color = (0.52, 0.33, 0.17, 1)
e3 = el.new(0.8); e3.color = (0.42, 0.27, 0.14, 1)
nt.links.new(band.outputs[0], ramp.inputs[0]); nt.links.new(ramp.outputs[0], P.inputs['Base Color'])
cut = bpy.data.objects['Cutter']; cut.data.materials.clear(); cut.data.materials.append(m)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('TUNNEL_OK')
