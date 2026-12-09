"""FloatingCrosswalk v001 stage A2: the three people (MPFB, real MakeHuman garments), the paint rollers, the smoke puffs.
blender -b set.blend --python 02_chars.py -- out.blend"""
import bpy, sys, os, math
from mathutils import Vector, Matrix
D = os.path.dirname(os.path.abspath(__file__))
for f in ("lib_build.py", "design.py", "lib_set.py"):
    exec(open(os.path.join(D, f)).read())
out = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
cH = coll("People"); bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children["People"]

def flatten_chest(rig, body):
    me = body.data
    gi = {body.vertex_groups[n].index for n in ("breast.L", "breast.R") if n in body.vertex_groups}
    mids = [v for v in me.vertices if abs(v.co.x) < 0.012 and 1.0 < v.co.z < 1.45 and v.co.y < 0.0 and v.normal.y < -0.5]
    if not mids: return
    def ster(z):
        near = sorted(mids, key=lambda v: abs(v.co.z - z))[:4]
        return sum(v.co.y for v in near) / max(1, len(near))
    for v in me.vertices:
        w = max([g.weight for g in v.groups if g.group in gi] or [0.0])
        if w <= 0.02 or v.co.y > 0.02: continue
        lim = ster(v.co.z) + 0.10 * v.co.x * v.co.x / 0.04 * 0.25
        if v.co.y < lim:
            u = min(1.0, w * 2.5); v.co.y = v.co.y + (lim - v.co.y) * u
    me.update()

def recolour(m, col, desat=True):
    """MakeHuman garment texture -> desaturated and multiplied with a solid colour (keeps the folds/seams shading)"""
    nt = m.node_tree
    for nd in list(nt.nodes):
        if nd.type == 'TEX_IMAGE' and nd.image and "diffuse" in nd.image.name.lower():
            for lk in list(nd.outputs['Color'].links):
                hs = nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 0.0 if desat else 1.0
                hs.inputs['Value'].default_value = 1.35
                mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
                mx.inputs['B'].default_value = (*col, 1)
                nt.links.new(nd.outputs['Color'], hs.inputs['Color']); nt.links.new(hs.outputs['Color'], mx.inputs['A'])
                nt.links.new(mx.outputs['Result'], lk.to_socket)

PEOPLE = [  # name, gender, age, race, hair, skin, eyebrow, height, weight, clothes, hair colour, skin tint
    ("W1", 1.0, 0.55, {"caucasian": 0.35, "african": 0.15, "asian": 0.50}, "short02/short02.mhclo", "middleage_asian_male/middleage_asian_male.mhmat",
     "eyebrow002/eyebrow002.mhclo", 0.55, 0.55, ["male_worksuit01/male_worksuit01.mhclo", "shoes03/shoes03.mhclo"], (0.05, 0.04, 0.03), (1.0, 0.88, 0.76)),
    ("W2", 1.0, 0.45, {"african": 0.80, "caucasian": 0.15, "asian": 0.05}, "short01/short01.mhclo", "young_african_male/young_african_male.mhmat",
     "eyebrow003/eyebrow003.mhclo", 0.60, 0.5, ["male_worksuit01/male_worksuit01.mhclo", "shoes03/shoes03.mhclo"], (0.04, 0.03, 0.02), (1.0, 0.92, 0.84)),
    ("Driver", 1.0, 0.42, {"caucasian": 0.85, "asian": 0.05, "african": 0.10}, "short04/short04.mhclo", "young_caucasian_male/young_caucasian_male.mhmat",
     "eyebrow001/eyebrow001.mhclo", 0.52, 0.5, ["male_casualsuit01/male_casualsuit01.mhclo", "shoes02/shoes02.mhclo"], (0.30, 0.17, 0.08), (1.0, 0.86, 0.74)),
    ("Driver1", 1.0, 0.50, {"african": 0.55, "caucasian": 0.35, "asian": 0.10}, "short01/short01.mhclo", "middleage_african_male/middleage_african_male.mhmat",
     "eyebrow002/eyebrow002.mhclo", 0.55, 0.5, ["male_casualsuit05/male_casualsuit05.mhclo", "shoes02/shoes02.mhclo"], (0.04, 0.03, 0.02), (1.0, 0.9, 0.82)),
]
for nm, g, ag, rc, hr, sk, eb, ht, wt, cl, hcol, stint in PEOPLE:
    rig, body = human(nm, g, ag, rc, hr, sk, eb, height=ht, weight=wt, muscle=0.55, clothes=cl)
    bake_keys(body); eye_fix(rig); flatten_chest(rig, body)
    for c in rig.children:
        if c.type != 'MESH': continue
        nl = c.name.lower()
        if any(k in nl for k in ("short", "eyebrow")):
            for m in c.data.materials: tint(m, hcol)
        if c.name.endswith(".body"):
            for m in c.data.materials: tint(m, stint)
        if "teeth" in nl:
            for m in c.data.materials: tint(m, (1.5, 1.45, 1.4))
        if "worksuit" in nl:
            c.name = nm + ".clothes"
            for m in c.data.materials: recolour(m, (1.0, 0.42, 0.05))       # high-vis orange overalls (the tee stays light)
        if "casualsuit" in nl:
            c.name = nm + ".clothes"
            for m in c.data.materials: tint(m, (0.85, 0.95, 1.2))
        if "suit" in nl or "shoes" in nl:
            so = c.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.003; so.offset = 1.0; so.use_rim = True
            i = c.modifiers.find("solid")
            while i > c.modifiers.find("Armature") + 1:
                c.modifiers.move(i, i - 1); i -= 1
        link_to(c, cH)
    link_to(rig, cH)
    for m in [m for c in rig.children if c.type == 'MESH' and "high-poly" in c.name for m in c.data.materials]:
        for n in m.node_tree.nodes:
            if n.type == 'GROUP' and "IrisMajorColor" in n.inputs:
                n.inputs["IrisMajorColor"].default_value = (0.13, 0.07, 0.03, 1); n.inputs["IrisMinorColor"].default_value = (0.05, 0.03, 0.01, 1)
eye_group_fix()

# ---------------------------------------------------------------- the rollers on extension poles (local: +Y along the pole
# from the handle end toward the roller, origin = the handle end; the roller sleeve axis is local X)
cP = coll("Props"); bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children["Props"]
POLE_L = 1.55
def roller(name, sleeve_col):
    parts = []
    pole_m = mat("PoleMetal", (0.75, 0.77, 0.80), rough=0.3, metal=0.8)
    grip_m = mat("PoleGrip", (0.95, 0.75, 0.05), rough=0.6)
    cyl(name + "_pole", 0.0135, POLE_L, (0, POLE_L / 2, 0), pole_m, rot=(math.radians(90), 0, 0), verts=24); parts.append(bpy.context.active_object)
    cyl(name + "_grip", 0.0175, 0.30, (0, 0.16, 0), grip_m, rot=(math.radians(90), 0, 0), verts=24); parts.append(bpy.context.active_object)
    # frame: a bent wire from the pole tip to the sleeve axle
    import bmesh as _bm
    pts = [Vector((0, POLE_L, 0)), Vector((0, POLE_L + 0.10, 0.0)), Vector((0.0, POLE_L + 0.16, 0.07)), Vector((-0.13, POLE_L + 0.16, 0.10)), Vector((-0.13, POLE_L + 0.20, 0.10))]
    cu = bpy.data.curves.new(name + "_frame", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.0045; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
    fo = bpy.data.objects.new(name + "_frame", cu); bpy.context.collection.objects.link(fo); cu.materials.append(pole_m)
    bpy.context.view_layer.objects.active = fo; fo.select_set(True); bpy.ops.object.convert(target='MESH'); parts.append(bpy.context.active_object)
    sl = mat(name + "_Sleeve", sleeve_col, rough=0.85, sheen=0.4)
    cyl(name + "_sleeve", 0.035, 0.25, (0.0, POLE_L + 0.20, 0.10), sl, rot=(0, math.radians(90), 0), verts=32, bevel=0.006); parts.append(bpy.context.active_object)
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts: o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join(); o = bpy.context.active_object; o.name = name
    o["sleeve_local"] = (0.0, POLE_L + 0.20, 0.10); o["sleeve_r"] = 0.035
    return o
R1 = roller("Roller1", (0.92, 0.92, 0.90))
R2 = roller("Roller2", (0.06, 0.06, 0.07))
for o in (R1, R2): o.location = (0, 0, -20)

# ---------------------------------------------------------------- paint trays (the paint being used), set on the road later
tray_m = mat("TrayPlastic", (0.10, 0.35, 0.85), rough=0.5)
for nm_, pc in (("Tray1", (0.88, 0.88, 0.86)), ("Tray2", (0.04, 0.04, 0.045))):
    t = box(nm_, (0.36, 0.30, 0.07), (0, 0, -20), tray_m, bevel=0.012)
    p = box(nm_ + "_paint", (0.31, 0.25, 0.01), (0, 0, -20 + 0.026), mat(nm_ + "_Paint", pc, rough=0.25), bevel=0.0)
    p.parent = t; p.matrix_parent_inverse = t.matrix_world.inverted()

# ---------------------------------------------------------------- tyre smoke puffs (hand-keyed later; no volumes)
cS_ = coll("Smoke"); bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children["Smoke"]
sm = bpy.data.materials.new("TyreSmoke"); sm.use_nodes = True; nt = sm.node_tree; p = nt.nodes["Principled BSDF"]
p.inputs["Base Color"].default_value = (0.92, 0.92, 0.94, 1); p.inputs["Roughness"].default_value = 1.0
lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.45
inv = nt.nodes.new("ShaderNodeMath"); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
nt.links.new(lw.outputs["Facing"], inv.inputs[1])
op = nt.nodes.new("ShaderNodeAttribute"); op.attribute_type = 'OBJECT'; op.attribute_name = "opacity"
mul = nt.nodes.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'
nt.links.new(inv.outputs[0], mul.inputs[0]); nt.links.new(op.outputs["Fac"], mul.inputs[1])
tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
nt.links.new(mul.outputs[0], mx.inputs["Fac"]); nt.links.new(tr.outputs["BSDF"], mx.inputs[1]); nt.links.new(p.outputs["BSDF"], mx.inputs[2])
nt.links.new(mx.outputs["Shader"], nt.nodes["Material Output"].inputs["Surface"])
for i in range(14):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.5, location=(0, 0, -30))
    o = bpy.context.active_object; o.name = "Puff%02d" % i; o.data.materials.append(sm); o["opacity"] = 0.0
    tex = bpy.data.textures.new("PuffNoise%d" % i, 'CLOUDS'); tex.noise_scale = 0.35
    d = o.modifiers.new("lumps", 'DISPLACE'); d.texture = tex; d.strength = 0.25; d.texture_coords = 'OBJECT'
    bpy.ops.object.shade_smooth()

bpy.ops.wm.save_as_mainfile(filepath=out)
print("CHARS_SAVED", out)
