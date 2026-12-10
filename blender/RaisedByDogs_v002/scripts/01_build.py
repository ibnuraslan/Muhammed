"""RaisedByDogs v001 stage A: sets, characters (one model each), the pack, props, look.
blender -b --python 01_build.py -- <glb_dir> <out.blend>

Layout (metres, Z up; rigs stay at the world origin and move by their root bone, dogs move by their armature object):
  KENNEL COMPOUND  the shed (kennel) centred at (0, 2.0), door on its -Y face (door hole x 0.34..1.06 of the shed, open).
                   The dog run: chain-link fence x -5..5, y -5..0.6, gate gap on the front at x 1.4..3.2.
                   Flat walkable snow inside the run (z = 0); drifts outside. Pines behind (y 7..14), the season tree at (-6.5, 4).
                   The van parks outside the gate at (3.5, -8.2) facing +X, its left (driver) side toward -Y.
  ROOM             island at x = 60: teal walls, window, table + two chairs, plate, milk, logo mug.
"""
import bpy, bmesh, sys, math, random, os, json
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "lib_build.py")).read())
a = sys.argv[sys.argv.index("--") + 1:]
GLB, OUT = a[0], a[1]
PKG = os.path.dirname(HERE)
random.seed(5)
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
sc = bpy.context.scene
BEATS = json.load(open(os.path.join(PKG, "beats.json")))
END = BEATS["end"]
sc.render.fps = 60
sc.frame_start, sc.frame_end = 1, END
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
LOGO_W = "/home/user/Muhammed/blender/assets/brand/DaKrasFilms_logo_white.png"
LOGO_D = "/home/user/Muhammed/blender/assets/brand/DaKrasFilms_logo_dark.png"
RX = 60.0
SHED = Vector((0.0, 2.0, 0.0))

def col(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in sc.collection.children: sc.collection.children.link(c)
    return c
C_CHAR, C_DOG, C_SET, C_ROOM, C_PROP = col("CHAR"), col("DOGS"), col("KENNEL"), col("ROOM"), col("PROPS")
def to_col(o, c):
    for cc in list(o.users_collection): cc.objects.unlink(o)
    c.objects.link(o)
    return o

# ================================================================== characters
def flatten_chest(rig, body, keep=0.0):
    me = body.data
    gi = {body.vertex_groups[n].index for n in ("breast.L", "breast.R") if n in body.vertex_groups}
    mids = [v for v in me.vertices if abs(v.co.x) < 0.012 and 0.8 < v.co.z < 1.45 and v.co.y < 0.0 and v.normal.y < -0.5]
    if not mids: return
    def ster(z):
        near = sorted(mids, key=lambda v: abs(v.co.z - z))[:4]
        return sum(v.co.y for v in near) / max(1, len(near))
    for v in me.vertices:
        w = max([g.weight for g in v.groups if g.group in gi] or [0.0])
        if w <= 0.02 or v.co.y > 0.02: continue
        lim = ster(v.co.z) + 0.10 * v.co.x * v.co.x / 0.04 * 0.25
        if v.co.y < lim:
            u = min(1.0, w * 2.5); v.co.y = v.co.y + (lim + (v.co.y - lim) * keep - v.co.y) * u
    me.update()

GIRL, GB = human("Girl", 0.0, 0.19, {"caucasian": 0.9, "asian": 0.05, "african": 0.05}, "ponytail01/ponytail01.mhclo",
                 "young_caucasian_female/young_caucasian_female.mhmat", "eyebrow010/eyebrow010.mhclo", height=0.45, weight=0.45,
                 muscle=0.45, prop=0.55, clothes=["male_casualsuit05/male_casualsuit05.mhclo", "female_elegantsuit01/female_elegantsuit01.mhclo",
                                                   "shoes01/shoes01.mhclo"])
R1, R1B = human("Resc1", 1.0, 0.45, {"african": 0.75, "caucasian": 0.2, "asian": 0.05}, "short01/short01.mhclo",
                "young_african_male/young_african_male.mhmat", "eyebrow002/eyebrow002.mhclo", height=0.58, weight=0.55, muscle=0.6,
                clothes=["male_casualsuit05/male_casualsuit05.mhclo", "shoes03/shoes03.mhclo"])
R2, R2B = human("Resc2", 0.0, 0.42, {"asian": 0.7, "caucasian": 0.3, "african": 0.0}, "bob02/bob02.mhclo",
                "young_asian_female/young_asian_female.mhmat", "eyebrow011/eyebrow011.mhclo", height=0.5, weight=0.5, muscle=0.5,
                clothes=["male_casualsuit05/male_casualsuit05.mhclo", "shoes02/shoes02.mhclo"])
# second hair for the clean room (ponytail), fitted by MPFB to the same body
from bl_ext.user_default.mpfb.services.assetservice import AssetService
# (one hairstyle for the whole film: the ponytail keeps her face clear in every head-down pose)
for r, b in ((GIRL, GB), (R1, R1B), (R2, R2B)):
    bake_keys(b); eye_fix(r)
flatten_chest(R1, R1B)
eye_group_fix()
EG = bpy.data.node_groups.get("EnhancedEye")
for n in (EG.nodes if EG else []):          # clearer cornea so the iris colour reads (EscapeArtist v011)
    if n.type == 'MATH' and abs(n.inputs[1].default_value - 0.92) < 1e-4: n.inputs[1].default_value = 0.97

def parts(rig, key):
    return [c for c in rig.children if c.type == 'MESH' and key in c.name.lower()]
print("GIRL parts", [c.name for c in GIRL.children])

# --- per-garment region attribute (rest z above the waist = jacket) for two-tone tints
def region_attr(o, zcut, name="upper"):
    me = o.data
    at = me.color_attributes.get(name) or me.color_attributes.new(name, 'FLOAT_COLOR', 'POINT')
    for i, v in enumerate(me.vertices):
        u = 1.0 if v.co.z > zcut else 0.0
        at.data[i].color = (u, u, u, 1)
def tint_region(m, upper_mult, lower_mult, stripes=False):
    """multiply the diffuse texture by upper_mult above the waist, lower_mult below; optional reflective stripes on the upper part"""
    nt = m.node_tree
    for nd in list(nt.nodes):
        if nd.type == 'TEX_IMAGE' and nd.image and "diffuse" in nd.image.name.lower():
            for lk in list(nd.outputs['Color'].links):
                at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = "upper"; at.attribute_type = 'GEOMETRY'
                mu = nt.nodes.new('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.inputs['A'].default_value = (*lower_mult, 1); mu.inputs['B'].default_value = (*upper_mult, 1)
                nt.links.new(at.outputs['Fac'], mu.inputs['Factor'])
                mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
                nt.links.new(nd.outputs['Color'], mx.inputs['A']); nt.links.new(mu.outputs['Result'], mx.inputs['B'])
                out = mx.outputs['Result']
                if stripes:
                    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ')
                    nt.links.new(tc.outputs['Object'], sp.inputs['Vector'])
                    mm = nt.nodes.new('ShaderNodeMath'); mm.operation = 'PINGPONG'; mm.inputs[1].default_value = 0.09
                    nt.links.new(sp.outputs['Z'], mm.inputs[0])
                    gt = nt.nodes.new('ShaderNodeMath'); gt.operation = 'LESS_THAN'; gt.inputs[1].default_value = 0.012
                    nt.links.new(mm.outputs[0], gt.inputs[0])
                    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
                    nt.links.new(gt.outputs[0], mul.inputs[0]); nt.links.new(at.outputs['Fac'], mul.inputs[1])
                    ms = nt.nodes.new('ShaderNodeMix'); ms.data_type = 'RGBA'; ms.inputs['B'].default_value = (0.85, 0.88, 0.9, 1)
                    nt.links.new(mul.outputs[0], ms.inputs['Factor']); nt.links.new(out, ms.inputs['A']); out = ms.outputs['Result']
                nt.links.new(out, lk.to_socket)
                return mu
    return None

def hivis_region(m, lower_mult, z0, H):
    """round 3: a generic hi-vis jacket. Above the waist: solid saturated orange (base #FF6A00, the cloth texture only
    shades it a little), emission-free, with two reflective grey bands (chest and waist) and grey cuffs;
    below the waist: the jeans texture as before."""
    nt = m.node_tree
    P = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    P.inputs["Emission Strength"].default_value = 0.0
    for nd in list(nt.nodes):
        if nd.type == 'TEX_IMAGE' and nd.image and "diffuse" in nd.image.name.lower():
            for lk in list(nd.outputs['Color'].links):
                at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = "upper"; at.attribute_type = 'GEOMETRY'
                lo = nt.nodes.new('ShaderNodeMix'); lo.data_type = 'RGBA'; lo.blend_type = 'MULTIPLY'; lo.inputs['Factor'].default_value = 1.0
                lo.inputs['B'].default_value = (*lower_mult, 1); nt.links.new(nd.outputs['Color'], lo.inputs['A'])
                orc = nt.nodes.new('ShaderNodeMix'); orc.data_type = 'RGBA'; orc.blend_type = 'MULTIPLY'; orc.inputs['Factor'].default_value = 0.25
                orc.inputs['A'].default_value = (1.0, 0.144, 0.0, 1); nt.links.new(nd.outputs['Color'], orc.inputs['B'])
                tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sp.inputs['Vector'])
                band = None
                for a, b in ((0.655, 0.685), (0.505, 0.530)):
                    lo_ = nt.nodes.new('ShaderNodeMath'); lo_.operation = 'GREATER_THAN'; lo_.inputs[1].default_value = z0 + H * a
                    hi_ = nt.nodes.new('ShaderNodeMath'); hi_.operation = 'LESS_THAN'; hi_.inputs[1].default_value = z0 + H * b
                    nt.links.new(sp.outputs['Z'], lo_.inputs[0]); nt.links.new(sp.outputs['Z'], hi_.inputs[0])
                    mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; nt.links.new(lo_.outputs[0], mu.inputs[0]); nt.links.new(hi_.outputs[0], mu.inputs[1])
                    if band is None: band = mu
                    else:
                        mx_ = nt.nodes.new('ShaderNodeMath'); mx_.operation = 'MAXIMUM'; nt.links.new(band.outputs[0], mx_.inputs[0]); nt.links.new(mu.outputs[0], mx_.inputs[1]); band = mx_
                gr = nt.nodes.new('ShaderNodeMix'); gr.data_type = 'RGBA'; gr.inputs['B'].default_value = (0.62, 0.64, 0.66, 1)
                nt.links.new(band.outputs[0], gr.inputs['Factor']); nt.links.new(orc.outputs['Result'], gr.inputs['A'])
                up = nt.nodes.new('ShaderNodeMix'); up.data_type = 'RGBA'
                nt.links.new(at.outputs['Fac'], up.inputs['Factor']); nt.links.new(lo.outputs['Result'], up.inputs['A']); nt.links.new(gr.outputs['Result'], up.inputs['B'])
                nt.links.new(up.outputs['Result'], lk.to_socket)
                # the grey bands are a little glossier (retro-reflective tape look, still no emission)
                rf = nt.nodes.new('ShaderNodeMapRange'); rf.inputs['To Min'].default_value = P.inputs["Roughness"].default_value; rf.inputs['To Max'].default_value = 0.25
                nt.links.new(band.outputs[0], rf.inputs['Value'])
                if not P.inputs["Roughness"].is_linked: nt.links.new(rf.outputs['Result'], P.inputs["Roughness"])
                return up
    return None

def solid_cloth(c):
    so = c.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.003; so.offset = 1.0; so.use_rim = True
    i = c.modifiers.find("solid")
    while i > c.modifiers.find("Armature") + 1:
        c.modifiers.move(i, i - 1); i -= 1

TINTS = {}
for rig, jacket, lower in ((GIRL, (0.55, 1.05, 0.75), (0.85, 0.95, 1.2)), (R1, (4.2, 1.35, 0.25), (0.7, 0.8, 1.1)), (R2, (4.2, 1.35, 0.25), (0.55, 0.6, 0.85))):
    for c in parts(rig, "casualsuit05"):
        zc = max(v.co.z for v in c.data.vertices) * 0.0 + 0.0
        # waist: MPFB rest pose, the jacket hem sits a little above the crotch; use the body pelvis height
        b = [x for x in rig.children if x.name.endswith(".body")][0]
        zs = sorted(v.co.z for v in b.data.vertices); H = zs[-1] - zs[0]
        region_attr(c, zs[0] + H * 0.475)
        c.data.materials[0] = c.data.materials[0].copy()
        if rig is GIRL: TINTS[rig.name] = tint_region(c.data.materials[0], jacket, lower)
        else: TINTS[rig.name] = hivis_region(c.data.materials[0], lower, zs[0], H)
        solid_cloth(c); to_col(c, C_CHAR)
    for c in parts(rig, "shoes") + parts(rig, "elegantsuit"):
        solid_cloth(c); to_col(c, C_CHAR)
for c in parts(GIRL, "elegantsuit"):
    for m in c.data.materials: tint(m, (0.55, 0.75, 1.25))
# hair colours, skin warmth, teeth
for rig, hc in ((GIRL, (0.80, 0.52, 0.32)), (R1, (0.05, 0.035, 0.03)), (R2, (0.04, 0.03, 0.03))):
    for c in rig.children:
        if c.type != 'MESH': continue
        nl = c.name.lower()
        if any(k in nl for k in ("braid01", "ponytail", "bob02", "short01", "eyebrow")):
            for m in c.data.materials: tint(m, hc)
        if "teeth" in nl:
            for m in c.data.materials: tint(m, (1.5, 1.45, 1.4))
        if c.name.endswith(".body"):
            for m in c.data.materials:
                tint(m, (1.0, 0.86, 0.74))
                for n in m.node_tree.nodes:      # round 3: more subsurface, a warmer mix-in
                    if n.type == 'GROUP' and "SSS strength" in n.inputs:
                        n.inputs["SSS strength"].default_value = 0.45; n.inputs["SSS radius scale"].default_value = 0.15
                        n.inputs["colorMixIn"].default_value = (1.0, 0.55, 0.38, 1); n.inputs["colorMixInStrength"].default_value = 0.10
        to_col(c, C_CHAR)
    to_col(rig, C_CHAR)
for rig in (GIRL, R1, R2):
    for m in [m for c in rig.children if c.type == 'MESH' and "high-poly" in c.name for m in c.data.materials]:
        for n in m.node_tree.nodes:
            if n.type == 'GROUP' and "IrisMajorColor" in n.inputs:
                ir = (0.22, 0.13, 0.05) if rig is GIRL else (0.13, 0.07, 0.03)
                n.inputs["IrisMajorColor"].default_value = (*ir, 1); n.inputs["IrisMinorColor"].default_value = (ir[0] * 0.4, ir[1] * 0.4, ir[2] * 0.4, 1)
# the girl's mask modifiers: each outfit's delete groups must only apply while that outfit is shown (keyed in 02)
GMASKS = [m.name for m in GB.modifiers if m.type == 'MASK']
print("GIRL masks", GMASKS, [m.name for m in GB.modifiers])
for rig in (GIRL, R1, R2):
    rig.location = (0, 0, 0)
GIRL.location = (0, -60, 0)  # parked off-set until 02 positions her
R1.location = (0, -64, 0); R2.location = (0, -68, 0)
GIRL.location = (0, 0, 0); R1.location = (0, 0, 0); R2.location = (0, 0, 0)

# ================================================================== the pack (one rigged model, four recoloured copies)
with bpy.data.libraries.load(os.path.join(GLB, "dog_lib.blend"), link=False) as (src, dst):
    dst.objects = [n for n in src.objects]
    dst.actions = [n for n in src.actions]
lib_objs = [o for o in dst.objects if o]
for o in lib_objs: C_DOG.objects.link(o)
D_ARM = bpy.data.objects["DogRig"]
bpy.context.view_layer.update()
for o in [D_ARM] + [c for c in D_ARM.children]:
    mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
for o in lib_objs:
    if o.name not in bpy.data.objects: continue
    if o.type == 'EMPTY': bpy.data.objects.remove(o, do_unlink=True)
for o in [o for o in C_DOG.objects if o.type == 'MESH']:
    o.parent = D_ARM; o.matrix_parent_inverse = D_ARM.matrix_world.inverted()
# metric scale: head top at 0.70 m
bpy.context.view_layer.update()
body = bpy.data.objects["DogBody"]
zs = [(body.matrix_world @ v.co).z for v in body.data.vertices]
k = 0.70 / (max(zs) - min(zs))
D_ARM.scale = D_ARM.scale * k
D_ARM.location = (0, 0, 0)
bpy.context.view_layer.update()
zs = [(body.matrix_world @ v.co).z for v in body.data.vertices]
D_ARM.location.z -= min(zs) + 0.004
for o in C_DOG.objects:
    if o.type == 'MESH':
        o.data.materials[0] = o.data.materials[0]
        for p in o.data.polygons: p.use_smooth = True
        if o.name == "DogBody":
            sd = o.modifiers.new("subd", 'SUBSURF'); sd.levels = 0; sd.render_levels = 1
print("DOG scale", D_ARM.scale[:], "loc", D_ARM.location[:])
DOG_COATS = {"DogBlack": (0.05, 0.05, 0.055), "DogFawn": (0.46, 0.25, 0.10), "DogBrindle": (0.19, 0.10, 0.05), "DogWhite": (0.24, 0.25, 0.28)}   # round 4: no pale coats against the snow
def coat_material(base_m, coat, name):
    m = base_m.copy(); m.name = name; nt = m.node_tree
    p = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    tex = [l.from_node for l in p.inputs["Base Color"].links][0] if p.inputs["Base Color"].is_linked else None
    if tex is None: return m
    bw = nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(tex.outputs['Color'], bw.inputs['Color'])
    ramp = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(bw.outputs['Val'], ramp.inputs['Fac'])
    ramp.color_ramp.elements[0].position = 0.18; ramp.color_ramp.elements[0].color = (*coat, 1)
    ramp.color_ramp.elements[1].position = 0.55; ramp.color_ramp.elements[1].color = (0.92, 0.90, 0.86, 1)
    if name.endswith("Brindle"):
        wv = nt.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 9.0; wv.inputs['Distortion'].default_value = 6.0
        tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], wv.inputs['Vector'])
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
        nt.links.new(wv.outputs['Fac'], mx.inputs['Factor']); nt.links.new(ramp.outputs['Color'], mx.inputs['A'])
        mx.inputs['B'].default_value = (0.35, 0.3, 0.28, 1); nt.links.new(mx.outputs['Result'], p.inputs["Base Color"])
    else:
        nt.links.new(ramp.outputs['Color'], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.55
    for n in nt.nodes:
        if n.type == 'NORMAL_MAP': n.inputs["Strength"].default_value = 0.35
    return m
DOGS = {}
dog_meshes = [o for o in C_DOG.objects if o.type == 'MESH']
BASE_DOG_M = bpy.data.objects["DogBody"].data.materials[0]
for i, (nm, coat) in enumerate(DOG_COATS.items()):
    if i == 0:
        arm = D_ARM; ms = dog_meshes
    else:
        arm = D_ARM.copy(); arm.data = D_ARM.data.copy(); C_DOG.objects.link(arm)
        ms = []
        for o in dog_meshes:
            c = o.copy(); c.data = o.data; C_DOG.objects.link(c); c.parent = arm
            bpy.context.view_layer.update()
            c.matrix_world = arm.matrix_world @ (D_ARM.matrix_world.inverted() @ o.matrix_world)
            for md in c.modifiers:
                if md.type == 'ARMATURE': md.object = arm
            ms.append(c)
    arm.name = nm
    arm.animation_data_create()
    for o in ms:
        base = o.name.split(".")[0]
        o.name = nm + "_" + base.replace("Dog", "")
        if base.endswith("Body"):
            o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = coat_material(BASE_DOG_M, coat, "M_" + nm)
    arm.location = (8 + 2 * i, -30, arm.location.z)
    DOGS[nm] = arm
print("DOGS", list(DOGS))

# ================================================================== look
def mat_img(name, path, rough=0.5, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path); t.extension = 'CLIP'
    nt.links.new(t.outputs["Color"], p.inputs["Base Color"]); nt.links.new(t.outputs["Alpha"], p.inputs["Alpha"])
    p.inputs["Roughness"].default_value = rough
    if emit:
        nt.links.new(t.outputs["Color"], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = emit
    return m

# --- the snow ground with a season blend (keyed in 02 on the node inputs: SNOW 0..1, GRASS colour)
bpy.ops.mesh.primitive_grid_add(x_subdivisions=160, y_subdivisions=160, size=80, location=(0, 0, 0))
G = bpy.context.active_object; G.name = "Ground"
for v in G.data.vertices:
    x, y = v.co.x, v.co.y
    dx = max(0.0, abs(x) - 5.4); dy = max(0.0, y - 1.0, -5.6 - y)
    d = math.hypot(dx, dy)
    if -10.6 < y < -6.2 and -3 < x < 16: d = 0.0          # the van track stays flat
    if -1.9 < x < 1.9 and 0.4 < y < 3.7: d = 0.0           # flat under the kennel: the straw floor shows
    w = min(1.0, d / 3.0)
    v.co.z = w * (0.35 * math.sin(x * 0.45 + 1.3) * math.cos(y * 0.37) + 0.25 + 0.12 * math.sin(x * 1.3 + y * 0.9))
for p in G.data.polygons: p.use_smooth = True
sd = G.modifiers.new("subd", 'SUBSURF'); sd.levels = 0; sd.render_levels = 1
m = bpy.data.materials.new("M_Ground"); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
tc = nt.nodes.new("ShaderNodeTexCoord")
nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.6; nz.inputs["Detail"].default_value = 3
nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
grass = nt.nodes.new("ShaderNodeMix"); grass.data_type = 'RGBA'; grass.name = "GRASS"
grass.inputs["A"].default_value = (0.10, 0.42, 0.06, 1); grass.inputs["B"].default_value = (0.20, 0.55, 0.08, 1)
nt.links.new(nz.outputs["Fac"], grass.inputs["Factor"])
snowc = nt.nodes.new("ShaderNodeMix"); snowc.data_type = 'RGBA'; snowc.inputs["B"].default_value = (0.92, 0.95, 1.0, 1)
nt.links.new(grass.outputs["Result"], snowc.inputs["A"])
# patchy melt: snow factor = clamp((SNOW - noise*0.5) * 4)
sn = nt.nodes.new("ShaderNodeValue"); sn.name = "SNOW"; sn.outputs[0].default_value = 1.0
mm = nt.nodes.new("ShaderNodeMath"); mm.operation = 'MULTIPLY_ADD'; mm.inputs[1].default_value = -0.6; mm.inputs[2].default_value = 0.3
nt.links.new(nz.outputs["Fac"], mm.inputs[0])
ad = nt.nodes.new("ShaderNodeMath"); ad.operation = 'ADD'; nt.links.new(sn.outputs[0], ad.inputs[0]); nt.links.new(mm.outputs[0], ad.inputs[1])
ml = nt.nodes.new("ShaderNodeMath"); ml.operation = 'MULTIPLY'; ml.use_clamp = True; ml.inputs[1].default_value = 3.0
nt.links.new(ad.outputs[0], ml.inputs[0])
sub = nt.nodes.new("ShaderNodeMath"); sub.operation = 'SUBTRACT'; sub.use_clamp = True; sub.inputs[0].default_value = 1.0
nt.links.new(ml.outputs[0], snowc.inputs["Factor"])
nt.links.new(snowc.outputs["Result"], p.inputs["Base Color"])
p.inputs["Roughness"].default_value = 0.55
p.inputs["Subsurface Weight"].default_value = 0.0
bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.25
nz2 = nt.nodes.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 18
nt.links.new(tc.outputs["Object"], nz2.inputs["Vector"]); nt.links.new(nz2.outputs["Fac"], bump.inputs["Height"])
nt.links.new(bump.outputs["Normal"], p.inputs["Normal"])
G.data.materials.append(m); to_col(G, C_SET)

# --- the kennel shed
def imp_glb(name, path, scale=None, target=None, axis=2):
    o = imp(path, name, target_dim=target, axis=axis)
    if scale: o.data.transform(Matrix.Scale(scale, 4))
    soften(o)
    return o
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=os.path.join(GLB, "shed.glb"))
new = [o for o in bpy.data.objects if o not in before]
root = [o for o in new if o.parent is None][0]; root.scale = (root.scale[0] * 0.01,) * 3
bpy.context.view_layer.update()
door = None; shed_parts = []
for o in new:
    if o.type != 'MESH': continue
    mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    shed_parts.append(o)
for o in new:
    if o.type != 'MESH': bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.object.select_all(action='DESELECT')
door_parts = [o for o in shed_parts if o.name.startswith("Door")]
body_parts = [o for o in shed_parts if not o.name.startswith("Door")]
for grp, nm in ((body_parts, "Shed"), (door_parts, "ShedDoor")):
    bpy.ops.object.select_all(action='DESELECT')
    for o in grp: o.select_set(True)
    bpy.context.view_layer.objects.active = grp[0]; bpy.ops.object.join(); j = bpy.context.active_object; j.name = nm
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    j.data.transform(Matrix.Translation(SHED)); soften(j, rough_min=0.5)
    for mt in j.data.materials:
        for n in mt.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED' and n.inputs["Base Color"].is_linked:
                mul = mt.node_tree.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
                mul.inputs['B'].default_value = (1.35, 0.95, 0.62, 1)
                src = n.inputs["Base Color"].links[0].from_socket
                mt.node_tree.links.new(src, mul.inputs['A']); mt.node_tree.links.new(mul.outputs['Result'], n.inputs["Base Color"])
    to_col(j, C_SET)
SHED_O = bpy.data.objects["Shed"]; DOOR = bpy.data.objects["ShedDoor"]
# hinge at the door +x edge; the door swings outward (-Y) and folds back against the front wall
hinge = Vector((SHED.x + 1.085, SHED.y - 1.335, 0))
DOOR.data.transform(Matrix.Translation(-hinge)); DOOR.location = hinge
DOOR.rotation_euler = (0, 0, math.radians(165))   # folded flat against the outside front wall, clear of the door lane
# the kennel has an open door hole: the door panel is removed so nothing can block the camera or her path
bpy.data.objects.remove(DOOR, do_unlink=True)
sc["DOOR_X"] = (SHED.x + 0.34, SHED.x + 1.06); sc["DOOR_Y"] = SHED.y - 1.335
# straw floor inside the kennel + loose straw tufts
bpy.ops.mesh.primitive_plane_add(size=1, location=(SHED.x, SHED.y, 0.012)); st_ = bpy.context.active_object; st_.name = "StrawFloor"
st_.scale = (3.0, 2.75, 1); bpy.ops.object.transform_apply(scale=True)
ms_ = mat("M_Straw", (0.85, 0.62, 0.22), rough=0.8)
nt = ms_.node_tree; p = nt.nodes["Principled BSDF"]
wv = nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 40; wv.inputs["Distortion"].default_value = 14
cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.55, 0.33, 0.08, 1); cr.color_ramp.elements[1].color = (0.98, 0.78, 0.32, 1)
nt.links.new(wv.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], p.inputs["Base Color"])
st_.data.materials.append(ms_); to_col(st_, C_SET)
straw_src = []
for i in range(140):
    a_ = random.uniform(0, 6.28); L = random.uniform(0.12, 0.3)
    x = SHED.x + random.uniform(-1.35, 1.35); y = SHED.y + random.uniform(-1.1, 1.2)
    if abs(x - (SHED.x + 0.7)) < 0.55 and y < SHED.y - 0.4: continue   # keep the door lane clear
    bpy.ops.mesh.primitive_cylinder_add(radius=0.0035, depth=L, vertices=5, location=(x, y, 0.02 + random.uniform(0, 0.04)),
                                        rotation=(math.radians(88 + random.uniform(-6, 6)), 0, a_))
    straw_src.append(bpy.context.active_object)
bpy.ops.object.select_all(action='DESELECT')
for o in straw_src: o.select_set(True)
bpy.context.view_layer.objects.active = straw_src[0]; bpy.ops.object.join(); ST = bpy.context.active_object; ST.name = "StrawTufts"
ST.data.materials.append(ms_); to_col(ST, C_SET)

# --- chain-link run fence (asset segments 14.24 x 6 -> scaled to 1.6 m high)
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=os.path.join(GLB, "fence.glb"))
new = [o for o in bpy.data.objects if o not in before]; fm = [o for o in new if o.type == 'MESH']
for o in fm:
    mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
for o in new:
    if o.type != 'MESH': bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.object.select_all(action='DESELECT')
for o in fm: o.select_set(True)
bpy.context.view_layer.objects.active = fm[0]; bpy.ops.object.join(); FEN = bpy.context.active_object; FEN.name = "FenceSeg"
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
FEN.data.transform(Matrix.Scale(1.6 / 6.0, 4))     # 3.80 m wide, 1.6 m high, centred on x
for mt in FEN.data.materials:
    if mt and mt.use_nodes:
        mt.blend_method = 'HASHED' if hasattr(mt, "blend_method") else None
        for n in mt.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED':
                n.inputs["Roughness"].default_value = 0.45; n.inputs["Metallic"].default_value = 0.6
SEGW = 3.80
def fence_run(p0, p1, gap=None):
    d = Vector(p1) - Vector(p0); L = d.length; n_ = max(1, round(L / SEGW)); ang = math.atan2(d.y, d.x)
    for i in range(n_):
        c = Vector(p0) + d * ((i + 0.5) / n_)
        if gap and gap[0] < c.x < gap[1] and abs(d.y) < 1e-6: continue
        o = FEN.copy(); C_SET.objects.link(o); o.location = (c.x, c.y, 0); o.rotation_euler = (0, 0, ang)
        o.scale = (L / n_ / SEGW, 1, 1)
fence_run((-5.7, -5.7), (5.7, -5.7), gap=(1.0, 3.6))
fence_run((-5.7, -5.7), (-5.7, 1.0)); fence_run((5.7, -5.7), (5.7, 1.0))
fence_run((-5.7, 1.0), (-1.7, 1.0)); fence_run((1.7, 1.0), (5.7, 1.0))
bpy.data.objects.remove(FEN, do_unlink=True)
sc["GATE"] = (1.9, -5.7)

# --- trees: pines behind, the season tree at the left
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=os.path.join(GLB, "pine.glb"))
new = [o for o in bpy.data.objects if o not in before]; pm = [o for o in new if o.type == 'MESH']
for o in pm:
    mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
for o in new:
    if o.type != 'MESH': bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.object.select_all(action='DESELECT')
for o in pm: o.select_set(True)
bpy.context.view_layer.objects.active = pm[0]; bpy.ops.object.join(); PINE = bpy.context.active_object; PINE.name = "Pine"
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bb = [v.co for v in PINE.data.vertices]; cx = sum(v.x for v in bb) / len(bb); cy = sum(v.y for v in bb) / len(bb)
PINE.data.transform(Matrix.Scale(9.0 / max(v.z for v in bb), 4) @ Matrix.Translation((-cx, -cy, 0)))
soften(PINE)
for mt in PINE.data.materials:
    if mt: tint(mt, (0.55, 1.0, 0.7))
PINES = []
for i, (x, y, s) in enumerate(((-9, 9, 1.0), (-4, 11, 1.2), (2, 12, 0.9), (7, 10, 1.1), (11, 13, 1.3), (-13, 13, 1.2), (15, 8, 0.9),
                               (-15, 4, 1.0), (14, 2, 1.15), (-8, 16, 1.4), (6, 17, 1.3), (18, -2, 1.0), (-18, -4, 1.1))):
    o = PINE if i == 0 else PINE.copy()
    if i: C_SET.objects.link(o)
    o.location = (x, y, 0); o.scale = (s, s, s * random.uniform(0.9, 1.1)); o.rotation_euler.z = random.uniform(0, 6.28)
    to_col(o, C_SET); PINES.append(o)
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=os.path.join(GLB, "trees.glb"))
new = [o for o in bpy.data.objects if o not in before]
tm = [o for o in new if o.type == 'MESH']
for o in tm:
    mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
for o in new:
    if o.type != 'MESH': bpy.data.objects.remove(o, do_unlink=True)
bpy.context.view_layer.update()
# keep the tree closest to the pack origin: pick the bark + leaves within its footprint
bark = [o for o in tm if "bark" in o.data.materials[0].name.lower()][0]
leaves = [o for o in tm if o is not bark]
for o in tm:
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
# split the bark mesh into loose trees, keep the first, and its leaves (nearest by xy)
bpy.ops.object.select_all(action='DESELECT'); bark.select_set(True); bpy.context.view_layer.objects.active = bark
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='LOOSE'); bpy.ops.object.mode_set(mode='OBJECT')
barks = [o for o in bpy.context.selected_objects]
barks.sort(key=lambda o: -len(o.data.vertices))
trunk = barks[0]
tb = [trunk.matrix_world @ v.co for v in trunk.data.vertices]
tcx = sum(v.x for v in tb) / len(tb); tcy = sum(v.y for v in tb) / len(tb); tH = max(v.z for v in tb)
for o in barks[1:]: bpy.data.objects.remove(o, do_unlink=True)
LEAVES = []
for o in leaves:
    bm = bmesh.new(); bm.from_mesh(o.data)
    kill = [v for v in bm.verts if math.hypot(v.co.x - tcx, v.co.y - tcy) > 3.0]
    bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(o.data); bm.free()
    if len(o.data.vertices) > 30: LEAVES.append(o)
    else: bpy.data.objects.remove(o, do_unlink=True)
TREE_POS = Vector((-7.2, 3.5, 0))
s_ = 7.5 / tH
for o in [trunk] + LEAVES:
    o.data.transform(Matrix.Translation(TREE_POS) @ Matrix.Scale(s_, 4) @ Matrix.Translation((-tcx, -tcy, 0)))
    soften(o); to_col(o, C_SET)
trunk.name = "SeasonTree"
# the trunk alone reads as a column in winter: the seasons are carried by the ground, the sky and the sun instead
for o in [trunk] + LEAVES: bpy.data.objects.remove(o, do_unlink=True)
LEAVES = []
for i, o in enumerate(LEAVES): o.name = "SeasonLeaves%d" % i
# leaf colour node (keyed in 02: green -> orange -> bare), the leaves scale about the crown for growth/fall
LEAF_M = []
for o in LEAVES:
    for mt in o.data.materials:
        if mt in LEAF_M: continue
        LEAF_M.append(mt); nt = mt.node_tree
        p = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
        if p.inputs["Base Color"].is_linked:
            srcs = p.inputs["Base Color"].links[0].from_socket
            mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.name = "LEAFTINT"; mx.inputs['Factor'].default_value = 1.0
            mx.inputs['B'].default_value = (0.9, 1.25, 0.5, 1)
            nt.links.new(srcs, mx.inputs['A']); nt.links.new(mx.outputs['Result'], p.inputs["Base Color"])
print("TREE removed")

# --- snow drifts against the shed and fence posts (low rounded mounds, no pop)
for i, (x, y, r) in enumerate(((-1.7, 0.6, 0.6), (1.75, 0.7, 0.5), (-5.4, -3, 0.7), (5.4, -1.0, 0.6), (-4.8, 0.6, 0.5), (4.5, -5.3, 0.55))):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(x, y, -r * 0.55), segments=24, ring_count=12)
    o = bpy.context.active_object; o.name = "Drift%d" % i; o.scale.z = 0.55
    o.data.materials.append(bpy.data.materials.get("M_Snow") or mat("M_Snow", (0.92, 0.95, 1.0), rough=0.55))
    bpy.ops.object.shade_smooth(); to_col(o, C_SET)

# --- the van (white, DA KRAS FILMS on the driver door)
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=os.path.join(GLB, "van.glb"))
new = [o for o in bpy.data.objects if o not in before]
VAN = bpy.data.objects.new("Van", None); C_SET.objects.link(VAN)
vroots = [o for o in new if o.parent is None]
for o in vroots: o.parent = VAN
for o in new:
    to_col(o, C_SET)
    if o.type == 'MESH':
        for mt in o.data.materials:
            if not mt or not mt.use_nodes: continue
            nl = mt.name.lower()
            for n in mt.node_tree.nodes:
                if n.type == 'BSDF_PRINCIPLED' and ("body" in nl or "paint" in nl):
                    n.inputs["Base Color"].default_value = (0.92, 0.93, 0.95, 1)
                    for l in list(n.inputs["Base Color"].links): mt.node_tree.links.remove(l)
                    n.inputs["Roughness"].default_value = 0.45; n.inputs["Coat Weight"].default_value = 0.0
print("VAN mats", sorted({m.name for o in new if o.type == 'MESH' for m in o.data.materials if m}))
# van: imported length along Y (front at -Y). Turn it to face +X, left side (-Y after turn) toward the run
VAN.rotation_euler = (0, 0, math.radians(90))
VAN.location = (4.0, -8.4, 0)
bpy.context.view_layer.update()
vb = [o.matrix_world @ Vector(c) for o in new if o.type == 'MESH' for c in o.bound_box]
vmin = Vector([min(p[i] for p in vb) for i in range(3)]); vmax = Vector([max(p[i] for p in vb) for i in range(3)])
print("VAN bbox", vmin, vmax)
sc["VAN_SIDE_Y"] = vmax.y
# logo plate on the side facing the run (+Y side of the van), on the cab door area
bpy.ops.mesh.primitive_plane_add(size=1); LV = bpy.context.active_object; LV.name = "LogoVan"
LV.scale = (0.92, 0.394, 1); bpy.ops.object.transform_apply(scale=True)
LV.rotation_euler = (math.radians(90), 0, math.radians(180))
cab_x = vmax.x - 1.15
LV.location = (cab_x, vmax.y + 0.012, 1.25)
LV.data.materials.append(mat_img("M_LogoVan", LOGO_D, rough=0.35)); to_col(LV, C_SET)
LV.visible_shadow = False   # an alpha card casts a ghost-logo shadow on the door
sc["LOGO_VAN"] = (cab_x, vmax.y, 1.25)
# headlights (keyed on in 02)
for s_, dy in (("L", -0.62), ("R", 0.62)):
    bpy.ops.object.light_add(type='SPOT', location=(vmin.x - 0.05, 0, 0))
    hl = bpy.context.active_object; hl.name = "Headlight" + s_; hl.data.energy = 0; hl.data.spot_size = math.radians(55)
    hl.data.color = (1.0, 0.93, 0.8); hl.data.shadow_soft_size = 0.08
    hl.location = (vmax.x + 0.03, (vmin.y + vmax.y) / 2 + dy, 0.85); hl.rotation_euler = (math.radians(90), 0, math.radians(-90))
    hl.parent = VAN; hl.matrix_parent_inverse = VAN.matrix_world.inverted(); to_col(hl, C_SET)

# --- props
def imp_prop(name, fn, target, axis=None):
    o = imp(os.path.join(GLB, fn), name, target_dim=target, axis=axis); soften(o); to_col(o, C_PROP); return o
BOWL1 = imp_prop("Bowl1", "bowl.glb", 0.24, axis=0); BOWL2 = imp_prop("Bowl2", "bowl.glb", 0.24, axis=0)
BOWL1.location = (-1.1, -2.6, 0.0); BOWL2.location = (-0.62, -2.5, 0.0)
# kibble in the bowls (some are keyed to scatter in 02)
kib_m = mat("M_Kibble", (0.42, 0.20, 0.07), rough=0.6)
KIB = []
for bw in (BOWL1, BOWL2):
    for i in range(46):
        r_ = 0.075 * math.sqrt(random.random()); a_ = random.uniform(0, 6.28)
        bpy.ops.mesh.primitive_ico_sphere_add(radius=0.009, subdivisions=1, location=(bw.location.x + r_ * math.cos(a_), bw.location.y + r_ * math.sin(a_), 0.032 + random.uniform(0, 0.02)))
        k_ = bpy.context.active_object; k_.scale = (1.2, 1.0, 0.7); k_.data.materials.append(kib_m); k_.name = "Kib_%s_%02d" % (bw.name, i)
        to_col(k_, C_PROP); KIB.append(k_)
MEAT = imp_prop("Meat", "meat.glb", 0.26, axis=1); MEAT.location = (0, -40, 0)
FL1 = imp_prop("Flashlight1", "flashlight.glb", 0.24, axis=0); FL2 = imp_prop("Flashlight2", "flashlight.glb", 0.24, axis=0)
for fl in (FL1, FL2):
    fl.location = (0, -40, 0)
    bpy.ops.object.light_add(type='SPOT'); sp = bpy.context.active_object; sp.name = fl.name + "_Beam"
    sp.data.energy = 0; sp.data.spot_size = math.radians(28); sp.data.spot_blend = 0.35; sp.data.color = (1.0, 0.95, 0.82); sp.data.shadow_soft_size = 0.02
    sp.parent = fl; sp.location = (0.13, 0, 0); sp.rotation_euler = (0, math.radians(90), 0)
    to_col(sp, C_PROP)
# the blanket (folded over Rescuer 1's forearm, attached in 02)
bpy.ops.mesh.primitive_plane_add(size=1); BL = bpy.context.active_object; BL.name = "Blanket"
BL.scale = (0.5, 0.36, 1); bpy.ops.object.transform_apply(scale=True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=12); bpy.ops.object.mode_set(mode='OBJECT')
for v in BL.data.vertices:
    v.co.z = -0.22 * (1 - math.cos(min(1.0, abs(v.co.x) / 0.25) * math.pi / 2)) - 0.01 * math.sin(v.co.y * 40)
so = BL.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.012
BL.data.materials.append(stripes("M_Blanket", (0.70, 0.08, 0.10), (0.95, 0.80, 0.30), scale=14))
bpy.ops.object.shade_smooth(); to_col(BL, C_PROP); BL.location = (0, -40, 0)

# ================================================================== the clean room (x = 60)
RM = Vector((RX, 0, 0))
wall_m = mat("M_RoomWall", (0.05, 0.42, 0.44), rough=0.7)
floor_m = mat("M_RoomFloor", (0.55, 0.30, 0.15), rough=0.45)
nt = floor_m.node_tree; p = nt.nodes["Principled BSDF"]
wv = nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 3.0; wv.bands_direction = 'X'
cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.40, 0.20, 0.08, 1); cr.color_ramp.elements[1].color = (0.70, 0.40, 0.18, 1)
nt.links.new(wv.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], p.inputs["Base Color"])
box("RoomFloor", (8, 8, 0.1), (RX, 0, -0.05), floor_m, bevel=0)
box("RoomWallBack", (8, 0.12, 3.2), (RX, 2.6, 1.6), wall_m, bevel=0)
box("RoomWallLeft", (0.12, 8, 3.2), (RX - 3.2, 0, 1.6), wall_m, bevel=0)
box("RoomWallRight", (0.12, 8, 3.2), (RX + 3.2, 0, 1.6), wall_m, bevel=0)
# window in the back wall (bright sky, frame)
win_m = mat("M_WindowSky", (0.55, 0.85, 1.0), emit=((0.55, 0.85, 1.0), 3.0))
box("RoomWindow", (1.4, 0.02, 1.1), (RX + 1.2, 2.53, 1.65), win_m, bevel=0)
frame_m = mat("M_WinFrame", (0.95, 0.93, 0.88), rough=0.4)
for (sx, sz, lx, lz) in ((1.55, 0.07, 0, 0.58), (1.55, 0.07, 0, -0.58), (0.07, 1.2, 0.74, 0), (0.07, 1.2, -0.74, 0), (0.05, 1.1, 0, 0)):
    box("WinFrame", (sx, 0.06, sz), (RX + 1.2 + lx, 2.51, 1.65 + lz), frame_m, bevel=0.005)
# skirting, a picture frame (blank colour art), a shelf with plants
box("Skirting", (8, 0.03, 0.12), (RX, 2.53, 0.06), frame_m, bevel=0.003)
art_m = mat("M_Art", (0.95, 0.55, 0.15), rough=0.5)
box("ArtFrame", (0.7, 0.03, 0.5), (RX - 1.3, 2.52, 1.75), frame_m, bevel=0.005)
box("ArtPaint", (0.6, 0.01, 0.4), (RX - 1.3, 2.50, 1.75), art_m, bevel=0)
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=os.path.join(GLB, "tablechair.glb"))
new = [o for o in bpy.data.objects if o not in before]
tc_ = [o for o in new if o.type == 'MESH']
for o in tc_:
    mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
for o in new:
    if o.type != 'MESH': bpy.data.objects.remove(o, do_unlink=True)
for o in tc_:
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); soften(o)
    o.data.transform(Matrix.Translation(RM) @ Matrix.Scale(0.74 / 0.5426, 4)); to_col(o, C_ROOM)
    o.name = "Table" if "table" in o.name else ("ChairA" if o.name.startswith("chair_") else "ChairB")
TABLE = bpy.data.objects["Table"]
tb = [v.co for v in TABLE.data.vertices]
TT = max(v.z for v in tb)
sc["TABLE_TOP"] = TT; sc["TABLE_BB"] = (min(v.x for v in tb), max(v.x for v in tb), min(v.y for v in tb), max(v.y for v in tb))
for nm in ("ChairA", "ChairB"):
    o = bpy.data.objects[nm]; vs = [v.co for v in o.data.vertices]
    sc[nm + "_BB"] = (min(v.x for v in vs), max(v.x for v in vs), min(v.y for v in vs), max(v.y for v in vs), max(v.z for v in vs))
    print("CHAIR", nm, sc[nm + "_BB"])
print("TABLE", TT, sc["TABLE_BB"])
# tableware
plate_m = mat("M_Plate", (0.96, 0.96, 0.94), rough=0.25, coat=0.4)
PL = cyl("Plate", 0.12, 0.018, (RX, 0, TT + 0.009), plate_m, verts=48, bevel=0.004)
food_m = mat("M_Food", (0.95, 0.62, 0.15), rough=0.5)
for i, (dx, dy) in enumerate(((0.03, 0.02), (-0.04, 0.0), (0.0, -0.04))):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.035, location=(RX + dx, dy, TT + 0.03)); o = bpy.context.active_object
    o.scale.z = 0.55; o.name = "Food%d" % i; o.data.materials.append(food_m if i < 2 else mat("M_Peas", (0.25, 0.65, 0.12), rough=0.5)); bpy.ops.object.shade_smooth(); to_col(o, C_ROOM)
glass_m = mat("M_Glass", (0.9, 0.95, 1.0), rough=0.05); glass_m.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.0
glass_m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.35
milk_m = mat("M_Milk", (0.97, 0.97, 0.95), rough=0.3, sss=0.2)
cyl("Milk", 0.032, 0.11, (RX + 0.2, 0.12, TT + 0.055), milk_m, verts=32)
cyl("Glass", 0.036, 0.13, (RX + 0.2, 0.12, TT + 0.065), glass_m, verts=32)
mug_m = mat("M_Mug", (0.90, 0.20, 0.12), rough=0.3, coat=0.3)
MUG = cyl("Mug", 0.045, 0.10, (RX - 0.24, 0.14, TT + 0.05), mug_m, verts=40, bevel=0.003)
bpy.ops.mesh.primitive_torus_add(major_radius=0.03, minor_radius=0.008, location=(RX - 0.24 + 0.05, 0.14, TT + 0.05), rotation=(math.radians(90), 0, 0))
h_ = bpy.context.active_object; h_.name = "MugHandle"; h_.data.materials.append(mug_m); to_col(h_, C_ROOM)
for o in ("Plate", "Milk", "Glass", "Mug"):
    to_col(bpy.data.objects[o], C_ROOM)
# mug logo (white logo on the red mug), a curved decal
bpy.ops.mesh.primitive_cylinder_add(radius=0.0462, depth=0.045, vertices=64, location=(RX - 0.24, 0.14, TT + 0.052), end_fill_type='NOTHING')
ML = bpy.context.active_object; ML.name = "LogoMug"
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.cylinder_project(direction='ALIGN_TO_OBJECT', scale_to_bounds=True); bpy.ops.object.mode_set(mode='OBJECT')
lm = mat_img("M_LogoMug", LOGO_W, rough=0.3)
lm.blend_method = 'HASHED' if hasattr(lm, "blend_method") else None
ML.data.materials.append(lm); to_col(ML, C_ROOM)
ML.visible_shadow = False
# keep only the front half of the decal (faces looking toward -Y) so the logo reads once, facing the girl's camera side
bm = bmesh.new(); bm.from_mesh(ML.data)
kill = [f for f in bm.faces if f.calc_center_median().y > -0.0 + 0.0 and (f.calc_center_median().y - 0.14) > -0.02]
bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(ML.data); bm.free()
# vase + flowers on a side cabinet
cab_m = mat("M_Cabinet", (0.95, 0.88, 0.70), rough=0.45)
box("Cabinet", (1.0, 0.45, 0.8), (RX - 2.4, 2.2, 0.4), cab_m, bevel=0.01)
cyl("Vase", 0.07, 0.25, (RX - 2.4, 2.2, 0.925), mat("M_Vase", (0.95, 0.75, 0.10), rough=0.25, coat=0.4), verts=32)
for i in range(7):
    a_ = i * 0.9
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.045, location=(RX - 2.4 + 0.08 * math.cos(a_), 2.2 + 0.08 * math.sin(a_), 1.13 + 0.05 * (i % 3)))
    o = bpy.context.active_object; o.name = "Flower%d" % i; o.data.materials.append(mat("M_Flower%d" % (i % 3), ((0.95, 0.2, 0.45), (1.0, 0.85, 0.1), (0.6, 0.25, 0.9))[i % 3], rough=0.5))
    bpy.ops.object.shade_smooth(); to_col(o, C_ROOM)
for o in list(C_ROOM.objects) + [bpy.data.objects[n] for n in ("RoomFloor", "RoomWallBack", "RoomWallLeft", "RoomWallRight", "RoomWindow")]:
    to_col(o, C_ROOM)
for o in [o for o in bpy.data.objects if o.name.startswith(("WinFrame", "Skirting", "ArtFrame", "ArtPaint", "Cabinet", "Vase"))]:
    to_col(o, C_ROOM)
# room lights: window key + warm fill
bpy.ops.object.light_add(type='AREA', location=(RX + 1.2, 2.2, 1.7)); L1 = bpy.context.active_object; L1.name = "RoomWindowLight"
L1.data.energy = 900; L1.data.size = 1.6; L1.rotation_euler = (math.radians(-90), 0, 0); L1.data.color = (0.85, 0.93, 1.0); to_col(L1, C_ROOM)
bpy.ops.object.light_add(type='AREA', location=(RX - 1.2, -2.2, 2.6)); L2 = bpy.context.active_object; L2.name = "RoomFill"
L2.data.energy = 500; L2.data.size = 2.5; L2.rotation_euler = (math.radians(40), 0, math.radians(-25)); L2.data.color = (1.0, 0.88, 0.72); to_col(L2, C_ROOM)

# ================================================================== world + sun/moon (keyed in 02)
W = bpy.data.worlds.new("World"); sc.world = W; W.use_nodes = True; nt = W.node_tree
bg = nt.nodes["Background"]; lp = nt.nodes.new("ShaderNodeLightPath")
grad_tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
nt.links.new(grad_tc.outputs["Generated"], sep.inputs["Vector"])
sky = nt.nodes.new("ShaderNodeValToRGB"); sky.name = "SKY"
sky.color_ramp.elements[0].position = 0.5; sky.color_ramp.elements[0].color = (0.75, 0.9, 1.0, 1)
sky.color_ramp.elements[1].position = 0.85; sky.color_ramp.elements[1].color = (0.12, 0.45, 0.95, 1)
nt.links.new(sep.outputs["Z"], sky.inputs["Fac"])
skys = nt.nodes.new("ShaderNodeBackground"); skys.name = "SKYBG"; skys.inputs["Strength"].default_value = 1.0
nt.links.new(sky.outputs["Color"], skys.inputs["Color"])
amb = nt.nodes.new("ShaderNodeBackground"); amb.name = "AMB"; amb.inputs["Color"].default_value = (0.6, 0.75, 1.0, 1); amb.inputs["Strength"].default_value = 0.6
mix = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs["Fac"])
nt.links.new(amb.outputs["Background"], mix.inputs[1]); nt.links.new(skys.outputs["Background"], mix.inputs[2])
nt.links.new(mix.outputs["Shader"], nt.nodes["World Output"].inputs["Surface"])
# camera-only sky dome (so the gradient sits on the horizon in vertical frames)
bpy.ops.mesh.primitive_uv_sphere_add(radius=120, location=(0, 0, 0), segments=48, ring_count=24)
DOME = bpy.context.active_object; DOME.name = "SkyDome"
dm = bpy.data.materials.new("M_SkyDome"); dm.use_nodes = True; nt = dm.node_tree; nt.nodes.remove(nt.nodes["Principled BSDF"])
tcd = nt.nodes.new("ShaderNodeTexCoord"); sp_ = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tcd.outputs["Object"], sp_.inputs["Vector"])
mp = nt.nodes.new("ShaderNodeMapRange"); mp.inputs["From Min"].default_value = -5; mp.inputs["From Max"].default_value = 60
nt.links.new(sp_.outputs["Z"], mp.inputs["Value"])
dr = nt.nodes.new("ShaderNodeValToRGB"); dr.name = "DOMERAMP"
dr.color_ramp.elements[0].position = 0.0; dr.color_ramp.elements[0].color = (0.80, 0.93, 1.0, 1)
dr.color_ramp.elements[1].position = 0.7; dr.color_ramp.elements[1].color = (0.10, 0.50, 0.98, 1)
nt.links.new(mp.outputs["Result"], dr.inputs["Fac"])
em = nt.nodes.new("ShaderNodeEmission"); em.name = "DOMEEM"; em.inputs["Strength"].default_value = 1.0; nt.links.new(dr.outputs["Color"], em.inputs["Color"])
nt.links.new(em.outputs["Emission"], nt.nodes["Material Output"].inputs["Surface"])
DOME.data.materials.append(dm); bpy.ops.object.shade_smooth()
DOME.visible_diffuse = DOME.visible_glossy = DOME.visible_shadow = DOME.visible_transmission = False
to_col(DOME, C_SET)
bpy.ops.object.light_add(type='SUN', location=(0, 0, 20)); SUN = bpy.context.active_object; SUN.name = "Sun"
SUN.data.energy = 3.5; SUN.data.angle = math.radians(2.0); SUN.rotation_euler = (math.radians(50), 0, math.radians(-30)); to_col(SUN, C_SET)
bpy.ops.object.light_add(type='SUN', location=(0, 0, 20)); MOON = bpy.context.active_object; MOON.name = "Moon"
MOON.data.energy = 0.0; MOON.data.color = (0.55, 0.7, 1.0); MOON.rotation_euler = (math.radians(55), 0, math.radians(140)); to_col(MOON, C_SET)
# inside-the-kennel fill (warm, low) and a face key that 02 parents to the camera
bpy.ops.object.light_add(type='POINT', location=(SHED.x - 0.6, SHED.y + 0.6, 1.4)); KF = bpy.context.active_object; KF.name = "KennelFill"
KF.data.energy = 25; KF.data.color = (1.0, 0.75, 0.45); KF.data.shadow_soft_size = 0.5; to_col(KF, C_SET)
bpy.ops.object.light_add(type='AREA', location=(0, -3, 1.5)); FK = bpy.context.active_object; FK.name = "FaceKey"
FK.data.energy = 0.0; FK.data.size = 0.8; FK.data.color = (1.0, 0.92, 0.85); to_col(FK, C_SET)

# --- falling snow (one emitter that 02 keys on/off and moves with the camera)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -2, 6)); SE = bpy.context.active_object; SE.name = "SnowEmitter"
SE.scale = (16, 16, 1); bpy.ops.object.transform_apply(scale=True)
bpy.ops.mesh.primitive_ico_sphere_add(radius=0.012, subdivisions=1, location=(0, -50, -5)); FL_ = bpy.context.active_object; FL_.name = "SnowFlake"
FL_.data.materials.append(mat("M_Flake", (1, 1, 1), rough=0.4, emit=((0.9, 0.95, 1.0), 0.6))); to_col(FL_, C_PROP)
ps = SE.modifiers.new("snow", 'PARTICLE_SYSTEM').particle_system; st = ps.settings
st.count = 12000; st.frame_start = -480; st.frame_end = END; st.lifetime = 480; st.emit_from = 'FACE'
st.normal_factor = 0.0; st.object_align_factor = (0.15, 0.1, -1.0); st.factor_random = 0.3
st.effector_weights.gravity = 0.0; st.render_type = 'OBJECT'; st.instance_object = FL_; st.particle_size = 1.0; st.size_random = 0.6
st.use_rotations = True; st.brownian_factor = 0.4
SE.show_instancer_for_render = False; to_col(SE, C_SET)
FL_.hide_render = False

# ================================================================== render settings (fast, zero-error)
sc.render.engine = 'CYCLES'
cy = sc.cycles; cy.samples = 64; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.04
cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transmission_bounces = 6; cy.transparent_max_bounces = 12
cy.caustics_reflective = False; cy.caustics_refractive = False
sc.render.use_persistent_data = True
sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 2; cy.texture_limit_render = '2048'
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception: sc.view_settings.look = 'Punchy'
sc.render.image_settings.file_format = 'PNG'
sc.render.filepath = "//render/RaisedByDogs_"
sc["GLB"] = GLB
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("BUILD_OK", OUT)
