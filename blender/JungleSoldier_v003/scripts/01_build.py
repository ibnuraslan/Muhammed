"""JungleSoldier v003 stage A (from scratch): island, jungle clearing, two characters (one model each), props, planes, leaflets, look.
blender -b --factory-startup --python 01_build.py -- <glb_dir> <out.blend>

Layout (metres, Z up; every rig stays at the world origin and moves by its root bone):
  CLEARING  flat jungle floor around the origin (r < 9 m). THE TREE (a big buttressed jungle tree) at (0, 7).
            His hideout (a palm-thatch lean-to) at (-3.6, 4.6) with the stolen-rice crate (logo) and rice sacks.
            The coconut rock at (-1.3, 1.2). The path the commander walks in on comes from +x (8, -2).
  ISLAND    a 1.4 km island (hills to 70 m) in a turquoise sea; palms instanced over it for the aerial beats.
  SKY       the leaflet drop plane crosses at z 42 along +x at the start; the fighters fly at z 120-180 m."""
import bpy, bmesh, sys, math, random, os
from mathutils import Vector, Matrix, Euler
from mathutils.noise import noise as pnoise
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "lib_build.py")).read())
a = sys.argv[sys.argv.index("--") + 1:]
GLB, OUT = a[0], a[1]
PKG = os.path.dirname(HERE); TEX = os.path.join(PKG, "assets/tex")
random.seed(18)
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
sc = bpy.context.scene
sc.render.fps = 60
sc.frame_start, sc.frame_end = 1, 3392
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920

def col(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in sc.collection.children: sc.collection.children.link(c)
    return c
C_CHAR, C_SET, C_VEG, C_PROP, C_SKY, C_LIB = col("CHAR"), col("SET"), col("VEG"), col("PROPS"), col("SKY"), col("LIB")
def to_col(o, c):
    for cc in list(o.users_collection): cc.objects.unlink(o)
    c.objects.link(o)
    return o

# ================================================================== characters (ONE model each)
SOL, SOLB = human("Soldier", 1.0, 0.5, {"asian": 0.92, "caucasian": 0.08, "african": 0.0}, "short01/short01.mhclo",
                  "young_asian_male/young_asian_male.mhmat", "eyebrow001/eyebrow001.mhclo", height=0.45, weight=0.42,
                  muscle=0.55, clothes=["male_casualsuit01/male_casualsuit01.mhclo", "shoes03/shoes03.mhclo"])
COM, COMB = human("Commander", 1.0, 0.88, {"asian": 0.92, "caucasian": 0.08, "african": 0.0}, "short01/short01.mhclo",
                  "old_asian_male/old_asian_male.mhmat", "eyebrow002/eyebrow002.mhclo", height=0.45, weight=0.5,
                  muscle=0.45, clothes=["male_casualsuit05/male_casualsuit05.mhclo", "shoes03/shoes03.mhclo"])
for r, b in ((SOL, SOLB), (COM, COMB)):
    bake_keys(b); eye_fix(r)
eye_group_fix()
for r in (SOL, COM):
    for c in r.children:
        if c.type != 'MESH': continue
        nl = c.name.lower()
        if "teeth" in nl:
            for m in c.data.materials: tint(m, (1.45, 1.4, 1.35))
        if c.name.endswith(".body"):
            for m in c.data.materials: tint(m, (1.0, 0.88, 0.76))
        if "suit" in nl or "shoes" in nl:
            so = c.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.003; so.offset = 1.0; so.use_rim = True
            i = c.modifiers.find("solid")
            while i > c.modifiers.find("Armature") + 1:
                c.modifiers.move(i, i - 1); i -= 1
        to_col(c, C_CHAR)
    to_col(r, C_CHAR)
    for m in [m for c in r.children if c.type == 'MESH' and "high-poly" in c.name for m in c.data.materials]:
        for n in m.node_tree.nodes:
            if n.type == 'GROUP' and "IrisMajorColor" in n.inputs:
                n.inputs["IrisMajorColor"].default_value = (0.10, 0.055, 0.025, 1); n.inputs["IrisMinorColor"].default_value = (0.04, 0.025, 0.01, 1)

def swap_diffuse(obj, path, name):
    im = bpy.data.images.load(path); im.name = name
    for m in obj.data.materials:
        for nd in m.node_tree.nodes:
            if nd.type == 'TEX_IMAGE' and nd.image and "diffuse" in nd.image.name.lower(): nd.image = im
            if nd.type == 'NORMAL_MAP': nd.inputs["Strength"].default_value = 0.4
    return im
S_CL = [c for c in SOL.children if c.type == 'MESH' and "casualsuit01" in c.name][0]; S_CL.name = "Soldier.uniform"
C_CL = [c for c in COM.children if c.type == 'MESH' and "casualsuit05" in c.name][0]; C_CL.name = "Commander.uniform"
swap_diffuse(C_CL, os.path.join(TEX, "commander_uniform_diffuse.png"), "commander_uniform_diffuse")
# soldier uniform: fresh olive -> faded, patched olive over the decades (AGE_MIX keyed in stage B)
swap_diffuse(S_CL, os.path.join(TEX, "soldier_uniform_diffuse.png"), "soldier_uniform_diffuse")
old_im = bpy.data.images.load(os.path.join(TEX, "soldier_uniform_old_diffuse.png")); old_im.name = "soldier_uniform_old_diffuse"
AGE_MATS = []
def age_mix(m, b_color=None, b_image=None, grey_strands=False):
    nt = m.node_tree
    p = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    bc = p.inputs["Base Color"]
    if not bc.is_linked: return
    src = bc.links[0].from_socket
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MIX'; mx.name = "AGE_MIX"
    mx.inputs['Factor'].default_value = 0.0
    nt.links.new(src, mx.inputs['A'])
    if b_image is not None:
        tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = b_image
        uv = [n for n in nt.nodes if n.type == 'TEX_IMAGE' and n is not tn and n.inputs['Vector'].is_linked]
        if uv: nt.links.new(uv[0].inputs['Vector'].links[0].from_socket, tn.inputs['Vector'])
        nt.links.new(tn.outputs['Color'], mx.inputs['B'])
    elif not grey_strands:
        mx.inputs['B'].default_value = (*b_color, 1)
    else:
        ml = nt.nodes.new('ShaderNodeMix'); ml.data_type = 'RGBA'; ml.blend_type = 'MULTIPLY'; ml.inputs['Factor'].default_value = 1.0
        # keep the strand shading: grey * luminance of the original
        tx_ = [n for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image and 'diffuse' in n.image.name.lower()]
        bw = nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(tx_[0].outputs['Color'] if tx_ else src, bw.inputs[0])     # the raw strand texture
        mm = nt.nodes.new('ShaderNodeMapRange'); mm.inputs['From Min'].default_value = 0.0; mm.inputs['From Max'].default_value = 0.35
        mm.inputs['To Min'].default_value = 0.50; mm.inputs['To Max'].default_value = 1.30; nt.links.new(bw.outputs[0], mm.inputs['Value'])
        cmb = nt.nodes.new('ShaderNodeCombineColor')
        for i in range(3): nt.links.new(mm.outputs[0], cmb.inputs[i])
        ml.inputs['A'].default_value = (*b_color, 1); nt.links.new(cmb.outputs[0], ml.inputs['B'])
        nt.links.new(ml.outputs['Result'], mx.inputs['B'])
    nt.links.new(mx.outputs['Result'], bc)
    AGE_MATS.append(m.name)
for m in S_CL.data.materials: age_mix(m, b_image=old_im)
for c in SOL.children:
    nl = c.name.lower()
    if c.type == 'MESH' and any(k in nl for k in ("short01", "eyebrow")):
        for m in c.data.materials:
            tint(m, (0.20, 0.14, 0.09))
            age_mix(m, b_color=(0.62, 0.61, 0.59), grey_strands=True)     # grey strands (texture kept), not a flat cap
for c in COM.children:
    if c.type == 'MESH' and any(k in c.name.lower() for k in ("short01", "eyebrow")):
        for m in c.data.materials:
            tint(m, (0.42, 0.41, 0.40)); age_mix(m, b_color=(0.66, 0.65, 0.63), grey_strands=True)
            for n_ in m.node_tree.nodes:
                if n_.name.startswith("AGE_MIX"): n_.name = "GREY_FIX"; n_.inputs['Factor'].default_value = 0.85
# the soldier's face ages: the MPFB old-skin texture blends into his skin (AGE_MIX)
old_skin = "/root/.config/blender/5.2/extensions/.user/user_default/mpfb/data/skins/old_asian_male"
osk = [f for f in os.listdir(old_skin) if f.endswith(".png") and "diffuse" in f.lower()] if os.path.isdir(old_skin) else []
if osk:
    osi = bpy.data.images.load(os.path.join(old_skin, osk[0])); osi.name = "soldier_old_skin"
    trees = [m.node_tree for m in SOLB.data.materials] + [n.node_tree for m in SOLB.data.materials for n in m.node_tree.nodes if n.type == 'GROUP' and n.node_tree]
    for nt in trees:
        class _M: pass
        m = _M(); m.name = nt.name
        tx = [n for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image and "diffuse" in n.image.name.lower()]
        if tx:
            t0 = tx[0]; tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = osi
            if t0.inputs['Vector'].is_linked: nt.links.new(t0.inputs['Vector'].links[0].from_socket, tn.inputs['Vector'])
            mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.name = "AGE_MIX"; mx.inputs['Factor'].default_value = 0.0
            outs = list(t0.outputs['Color'].links)
            nt.links.new(t0.outputs['Color'], mx.inputs['A']); nt.links.new(tn.outputs['Color'], mx.inputs['B'])
            for lk in outs: nt.links.new(mx.outputs['Result'], lk.to_socket)
            AGE_MATS.append(m.name)
# a grey beard grows over the decades: a thin shell over his jaw, chin and cheeks (a copy of the body surface,
# same skin weights, 2.5 mm out); its alpha is a stubble mask x the AGE factor (keyed in stage B)
def beard_region(co):
    x, y, z = abs(co.x), co.y, co.z
    if y > -0.035 or z < 1.372 or z > 1.468: return False
    if x < 0.030 and 1.429 < z < 1.468: return False          # lips and the mouth corners stay clear (moustache below)
    if x < 0.045 and z > 1.458: return False
    if z > 1.448 and x < 0.06: return False                    # under the nose / the cheek bones stay skin
    if z < 1.388 and y > -0.07: return False                   # throat
    return True
BRD = SOLB.copy(); BRD.data = SOLB.data.copy(); BRD.name = "Soldier.beard"; BRD.data.name = "Soldier.beard"
C_CHAR.objects.link(BRD); BRD.parent = SOL; BRD.matrix_world = SOLB.matrix_world.copy()
hg_ = BRD.vertex_groups["HelperGeometry"].index; jc_ = BRD.vertex_groups["JointCubes"].index
bm = bmesh.new(); bm.from_mesh(BRD.data); dl = bm.verts.layers.deform.active
kill = [v for v in bm.verts if v[dl].get(hg_, 0) > 0.5 or v[dl].get(jc_, 0) > 0.5 or not beard_region(v.co)]
bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(BRD.data); bm.free()
for m_ in list(BRD.modifiers):
    if m_.type not in ('ARMATURE',): BRD.modifiers.remove(m_)
BRD.data.materials.clear()
M_BEARD = bpy.data.materials.new("M_Beard"); M_BEARD.use_nodes = True; nt = M_BEARD.node_tree
pb_ = nt.nodes["Principled BSDF"]; pb_.inputs["Base Color"].default_value = (0.34, 0.33, 0.31, 1); pb_.inputs["Roughness"].default_value = 0.7
tc_ = nt.nodes.new("ShaderNodeTexCoord"); nz_ = nt.nodes.new("ShaderNodeTexNoise"); nz_.inputs["Scale"].default_value = 1400; nz_.inputs["Detail"].default_value = 2
nt.links.new(tc_.outputs["Object"], nz_.inputs["Vector"])
cr_ = nt.nodes.new("ShaderNodeValToRGB"); cr_.color_ramp.elements[0].position = 0.47; cr_.color_ramp.elements[1].position = 0.56
nt.links.new(nz_.outputs["Fac"], cr_.inputs["Fac"])
ag_ = nt.nodes.new("ShaderNodeMix"); ag_.data_type = 'FLOAT'; ag_.name = "AGE_MIX_beard"; ag_.inputs[2].default_value = 0.0; ag_.inputs[3].default_value = 1.0
ag_.inputs['Factor'].default_value = 0.0
mu_ = nt.nodes.new("ShaderNodeMath"); mu_.operation = 'MULTIPLY'
nt.links.new(cr_.outputs["Color"], mu_.inputs[0]); nt.links.new(ag_.outputs[0], mu_.inputs[1])
nt.links.new(mu_.outputs[0], pb_.inputs["Alpha"])
BRD.data.materials.append(M_BEARD)
d_ = BRD.modifiers.new("out", 'DISPLACE'); d_.strength = 0.0025; d_.mid_level = 0.0; d_.direction = 'NORMAL'
for pp in BRD.data.polygons: pp.use_smooth = True
# v003 round 2: the noise-alpha beard shell is dropped (its object-space stubble noise swam over the moving face and
# read as a brown blotch on the chin in the full-res final close-up); the grey hair and the old skin carry the ageing
bpy.data.objects.remove(BRD, do_unlink=True); bpy.data.materials.remove(M_BEARD)
# v003 round 2: real strand hair over the short01 caps (the cap alone read as a helmet / beanie in every close-up)
exec(open(os.path.join(HERE, "lib_hair.py")).read())
M_HS = hair_strand_material("M_HairStrands_Soldier", (0.012, 0.010, 0.009), (0.60, 0.59, 0.57))           # greys via AGE_MIX_strands
M_HC = hair_strand_material("M_HairStrands_Commander", (0.010, 0.008, 0.007), (0.64, 0.63, 0.61), grey_factor=0.92)
HAIR_KW = dict(count=65000, length=(0.008, 0.015), lift=0.18, bend=0.32, r_root=0.00030, r_tip=0.00009)      # 65k: f2700 stays under the 120 s budget
for r_, m_, sd_ in ((SOL, M_HS, 18), (COM, M_HC, 7)):
    cap_ = [c for c in r_.children if c.type == 'MESH' and "short01" in c.name.lower()][0]
    ho_ = add_strand_hair(cap_, m_, comb_anchor(r_, r_.name + ".comb"), seed=sd_, **HAIR_KW)
    to_col(ho_, C_CHAR); print("HAIR strands", ho_.name, "on", cap_.name)
print("AGE mats", AGE_MATS)
sc["AGE_MATS"] = AGE_MATS

# ================================================================== materials
def noise_mat(name, c1, c2, scale=4.0, rough=0.7, bump=0.25, detail=6.0, c3=None, s3=1.5):
    m = mat(name, c1, rough=rough); nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = detail
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (*c1, 1); cr.color_ramp.elements[1].color = (*c2, 1)
    cr.color_ramp.elements[0].position = 0.35; cr.color_ramp.elements[1].position = 0.65
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"]); nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
    out = cr.outputs["Color"]
    if c3 is not None:
        n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = s3
        c2r = nt.nodes.new("ShaderNodeValToRGB"); c2r.color_ramp.elements[0].position = 0.5; c2r.color_ramp.elements[1].position = 0.62
        nt.links.new(tc.outputs["Object"], n2.inputs["Vector"]); nt.links.new(n2.outputs["Fac"], c2r.inputs["Fac"])
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.inputs['B'].default_value = (*c3, 1)
        nt.links.new(c2r.outputs["Color"], mx.inputs['Factor']); nt.links.new(out, mx.inputs['A']); out = mx.outputs['Result']
    nt.links.new(out, p.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    return m
M_SOIL = noise_mat("M_Soil", (0.30, 0.13, 0.05), (0.42, 0.20, 0.07), scale=3.0, rough=0.85, bump=0.3, c3=(0.22, 0.20, 0.06), s3=0.6)
M_ISLAND = noise_mat("M_Island", (0.03, 0.20, 0.03), (0.10, 0.38, 0.06), scale=0.05, rough=0.8, bump=0.4, c3=(0.45, 0.32, 0.14), s3=0.02)
M_SAND = noise_mat("M_Sand", (0.85, 0.70, 0.45), (0.95, 0.82, 0.55), scale=0.2, rough=0.8, bump=0.1)
M_SEA = mat("M_Sea", (0.0, 0.42, 0.55), rough=0.08); M_SEA.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.25
M_BAMBOO = noise_mat("M_Bamboo", (0.55, 0.42, 0.16), (0.68, 0.55, 0.22), scale=30, rough=0.5, bump=0.15)
M_THATCH = mat("M_Thatch", (0.55, 0.42, 0.18), rough=0.8)
M_CLOUD = mat("M_Cloud", (1.0, 1.0, 1.0), rough=1.0, emit=((1.0, 0.99, 0.97), 1.25))
M_METAL = mat("M_RifleMetal", (0.08, 0.08, 0.09), rough=0.35, metal=0.8)

# ================================================================== terrain: the clearing ground + the island + the sea
def grid(name, size, n, hfunc, material, loc=(0, 0, 0)):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=n, y_subdivisions=n, size=size, location=loc)
    o = bpy.context.active_object; o.name = name
    for v in o.data.vertices:
        v.co.z = hfunc(v.co.x + loc[0], v.co.y + loc[1])
    o.data.materials.append(material)
    for p in o.data.polygons: p.use_smooth = True
    return o
def ground_h(x, y):
    r = math.hypot(x, y)
    hill = 0.0
    return pnoise(Vector((x * 0.08, y * 0.08, 0.3))) * 0.18 * min(1.0, max(0.0, (r - 10.0) / 5.0)) + min(hill, 6.0)
GROUND = grid("Ground", 120, 240, ground_h, M_SOIL); to_col(GROUND, C_SET)
def island_h(x, y):
    r = math.hypot(x, y * 1.15)
    base = 70 * math.exp(-((x - 260) ** 2 + (y - 340) ** 2) / (2 * 180 ** 2)) + 40 * math.exp(-((x + 300) ** 2 + (y - 120) ** 2) / (2 * 160 ** 2))
    coast = 700 + 60 * pnoise(Vector((x * 0.004, y * 0.004, 1.0)))
    fall = max(0.0, min(1.0, (coast - r) / 120))
    h = (base + 14 + 10 * pnoise(Vector((x * 0.01, y * 0.01, 2.0)))) * fall - 6 * (1 - fall)
    ramp = max(0.0, min(1.0, (r - 62.0) / 160.0)); ramp = ramp * ramp * (3 - 2 * ramp)
    h = h * ramp - 0.4 * (1 - ramp)
    return h
ISL = grid("Island", 1800, 300, island_h, M_ISLAND); to_col(ISL, C_SET)
bpy.ops.mesh.primitive_plane_add(size=6000, location=(0, 0, -1.2)); SEA = bpy.context.active_object; SEA.name = "Sea"
SEA.data.materials.append(M_SEA); to_col(SEA, C_SET)

# ================================================================== vegetation (real CC-BY plants, linked duplicates)
def lib_asset(fname, name, target, axis=2, keep=None, rot=None):
    o = imp(os.path.join(GLB, fname), name, target_dim=target, axis=axis, keep=keep)
    if rot is not None:
        o.data.transform(Matrix.Rotation(rot[1], 4, rot[0]))
    soften(o, rough_min=0.45)
    to_col(o, C_LIB); return o
L_PALM = lib_asset("palm.glb", "LIB_Palm", 11.0)
L_PALM2 = lib_asset("palm2.glb", "LIB_Palm2", 9.5)
L_BAN = lib_asset("banana.glb", "LIB_Banana", 3.2)
L_MON = lib_asset("monstera.glb", "LIB_Monstera", 1.4)
L_TP2 = lib_asset("tplant2.glb", "LIB_TPlant", 1.6)
L_FERN = lib_asset("fern.glb", "LIB_Fern", 0.9)
L_TREE = lib_asset("jtree.glb", "LIB_JTree", 20.0)
def _big_rock(o):
    return o.name.endswith("defaultMaterial.001") or o.name == "defaultMaterial.001"
L_ROCK = lib_asset("rock.glb", "LIB_Rock", 2.0, axis=0)
# split the pack: keep the biggest connected piece
bm_ = bmesh.new(); bm_.from_mesh(L_ROCK.data); bm_.verts.ensure_lookup_table()
seen_ = set(); comps_ = []
for v in bm_.verts:
    if v in seen_: continue
    st_ = [v]; comp_ = []; seen_.add(v)
    while st_:
        x_ = st_.pop(); comp_.append(x_)
        for e_ in x_.link_edges:
            y_ = e_.other_vert(x_)
            if y_ not in seen_: seen_.add(y_); st_.append(y_)
    comps_.append(comp_)
comps_.sort(key=len, reverse=True)
for c_ in comps_[1:]: bmesh.ops.delete(bm_, geom=c_, context='VERTS')
bm_.to_mesh(L_ROCK.data); bm_.free()
vv = [v.co for v in L_ROCK.data.vertices]; mn_ = Vector([min(v[i] for v in vv) for i in range(3)]); mx2 = Vector([max(v[i] for v in vv) for i in range(3)])
L_ROCK.data.transform(Matrix.Scale(1.0 / max(mx2 - mn_), 4) @ Matrix.Translation(-Vector(((mn_.x + mx2.x) / 2, (mn_.y + mx2.y) / 2, mn_.z))))
print("ROCK piece dims", [round(x, 3) for x in (mx2 - mn_) / max(mx2 - mn_)])
for o in (L_PALM, L_PALM2, L_BAN, L_MON, L_TP2, L_FERN, L_TREE, L_ROCK):
    for m in o.data.materials:
        if not m or not m.use_nodes: continue
        for n in m.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED':
                n.inputs["Specular IOR Level"].default_value = min(0.3, n.inputs["Specular IOR Level"].default_value)
# material repairs: the fern's vertex-colour shader renders black, the palm2 is shadeless emission, the moss is grey
M_FERN = noise_mat("M_Fern", (0.05, 0.30, 0.04), (0.14, 0.48, 0.08), scale=8, rough=0.6, bump=0.1)
for i in range(len(L_FERN.data.materials)): L_FERN.data.materials[i] = M_FERN
for i, m in enumerate(L_PALM2.data.materials):
    tx = [n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE']
    nm_ = mat("M_Palm2_%d" % i, (0.2, 0.4, 0.1), rough=0.6); nt_ = nm_.node_tree; pr = nt_.nodes["Principled BSDF"]
    if tx:
        t2 = nt_.nodes.new("ShaderNodeTexImage"); t2.image = tx[0].image
        nt_.links.new(t2.outputs["Color"], pr.inputs["Base Color"]); nt_.links.new(t2.outputs["Alpha"], pr.inputs["Alpha"])
    L_PALM2.data.materials[i] = nm_
moss_idx = [i for i, m in enumerate(L_TREE.data.materials) if m and "mousse" in m.name.lower()]
bm_t = bmesh.new(); bm_t.from_mesh(L_TREE.data)
bmesh.ops.delete(bm_t, geom=[f_ for f_ in bm_t.faces if f_.material_index in moss_idx], context='FACES')
bm_t.to_mesh(L_TREE.data); bm_t.free(); print("MOSS removed slots", moss_idx)
for m in L_TREE.data.materials:
    if m and "mousse" in m.name.lower(): tint(m, (0.55, 1.1, 0.45))
    if m and m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type == 'TEX_IMAGE' and "mousse" in m.name.lower(): pass
M_BURLAP = noise_mat("M_Burlap", (0.42, 0.28, 0.12), (0.55, 0.38, 0.17), scale=60, rough=0.85, bump=0.25)
for o in (L_PALM,):
    for m in o.data.materials:
        for n in m.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED' and n.inputs["Base Color"].is_linked:
                src = n.inputs["Base Color"].links[0].from_socket
                hs = m.node_tree.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 1.6; hs.inputs["Value"].default_value = 0.9
                m.node_tree.links.new(src, hs.inputs["Color"]); m.node_tree.links.new(hs.outputs["Color"], n.inputs["Base Color"])
C_LIB.hide_render = True; C_LIB.hide_viewport = True
sc.view_layers[0].layer_collection.children["LIB"].exclude = True

def place(lib, name, loc, s=1.0, rz=None, c=C_VEG, sink=0.0):
    o = bpy.data.objects.new(name, lib.data); c.objects.link(o)
    z = ground_h(loc[0], loc[1]) - sink
    o.location = (loc[0], loc[1], z); o.rotation_euler = (0, 0, random.uniform(0, 6.283) if rz is None else rz)
    o.scale = (s, s, s); return o
# THE TREE: his tree for thirty years, roots sunk into the floor
TREE = place(L_TREE, "TheTree", (0.0, 8.0), s=0.72, rz=0.4, sink=2.6)
# ring of jungle round the clearing; keep the camera corridors open (the -y side and the +x path)
def free(x, y):
    if math.hypot(x, y) < 7.0: return False
    if -6 < x < 6 and -16 < y < -2: return False           # camera side
    if x > 4 and -4.5 < y < 0.5: return False              # the commander's path
    if abs(x - 0) < 3.0 and abs(y - 8.0) < 3.0: return False
    return True
cands = []
for i in range(2600):
    r = 6.5 + 45 * random.random() ** 1.6; th = random.uniform(0, 6.283)
    x, y = r * math.cos(th), r * math.sin(th)
    if free(x, y): cands.append((x, y, r))
for i, (x, y, r) in enumerate(cands[:1100]):
    u = random.random()
    if r > 12 and u < 0.30: place(L_PALM if u < 0.17 else L_PALM2, "Palm_%d" % i, (x, y), s=random.uniform(0.8, 1.35))
    elif u < 0.45: place(L_BAN, "Ban_%d" % i, (x, y), s=random.uniform(0.8, 1.4))
    elif u < 0.62: place(L_MON, "Mon_%d" % i, (x, y), s=random.uniform(0.9, 1.8))
    elif u < 0.80: place(L_TP2, "TP_%d" % i, (x, y), s=random.uniform(0.9, 1.7))
    elif u < 0.96 and r > 16: place(L_FERN, "Fern_%d" % i, (x, y), s=random.uniform(1.0, 1.9))
    elif r > 14: place(L_TREE, "JTree_%d" % i, (x, y), s=random.uniform(0.6, 0.9), sink=2.5)
# the floor of the clearing: low ferns and plants (kept off his paths)
for i in range(90):
    x, y = random.uniform(-7, 7), random.uniform(-2, 7)
    if math.hypot(x - (-1.3), y - 1.2) < 1.6 or math.hypot(x + 3.6, y - 4.6) < 2.2 or (abs(x) < 1.8 and y < 6.5) or (x > 0.5 and y < 2.5):
        continue
    if math.hypot(x + 1.2, y - 2.0) < 1.8 or math.hypot(x - 0.5, y - 0.5) < 1.6 or math.hypot(x + 2.2, y - 1.5) < 1.6: continue
    if 1.5 < x < 6 and -3 < y < 3.5: continue          # the commander's way in and the two-shot background
    place(L_MON if i % 2 else L_TP2, "Floor_%d" % i, (x, y), s=random.uniform(0.6, 1.0))
# rocks
ROCK = place(L_ROCK, "CoconutRock", (-1.3, 1.25), s=0.95, rz=0.3, c=C_SET, sink=0.04); ROCK.scale.z = 0.95 * 2.4
for i in range(14):
    th = random.uniform(0, 6.283); r = random.uniform(8, 20); place(L_ROCK, "Rock_%d" % i, (r * math.cos(th), r * math.sin(th)), s=random.uniform(0.8, 2.2), sink=0.2)
# island cover: palms instanced by a particle system (far from the clearing)
vg = ISL.vertex_groups.new(name="veg")
for v in ISL.data.vertices:
    r = math.hypot(v.co.x, v.co.y)
    if v.co.z > 0.8 and r > 55: vg.add([v.index], 1.0, 'REPLACE')
ps_mod = ISL.modifiers.new("veg", 'PARTICLE_SYSTEM'); ps = ISL.particle_systems[0]; pst = ps.settings
pst.type = 'HAIR'; pst.use_advanced_hair = True; pst.count = 26000; pst.hair_length = 1.0
pst.render_type = 'COLLECTION'
VEGLIB = bpy.data.collections.new("ISL_VEG")
for o in (L_PALM2, L_PALM, L_TREE, L_BAN): VEGLIB.objects.link(o)
pst.instance_collection = VEGLIB; pst.use_collection_pick_random = True
pst.particle_size = 1.0; pst.size_random = 0.4; pst.use_rotations = True; pst.rotation_mode = 'NONE'
pst.use_rotation_instance = True; pst.phase_factor_random = 2.0
ps.vertex_group_density = "veg"; ps.seed = 7
pst.display_percentage = 2
# sand ring at the coast
SAND = grid("Beach", 1800, 150, lambda x, y: (island_h(x, y) + 0.05) if -3 < island_h(x, y) < 1.2 else -9, M_SAND); to_col(SAND, C_SET)

# ================================================================== the hideout: a palm-thatch lean-to, the stolen rice, the logo crate
HX, HY = -3.6, 4.6
parts = []
for dx in (-1.1, 1.1):
    parts.append(cyl("H_PostF", 0.05, 1.7, (HX + dx, HY - 0.9, 0.85), M_BAMBOO, verts=12))
    parts.append(cyl("H_PostB", 0.05, 0.9, (HX + dx, HY + 0.9, 0.45), M_BAMBOO, verts=12))
parts.append(cyl("H_Ridge", 0.05, 2.5, (HX, HY - 0.9, 1.68), M_BAMBOO, rot=(0, R_(90), 0), verts=12))
HUT = None
for o in parts[1:]: o.select_set(True)
bpy.ops.object.select_all(action='DESELECT')
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join(); HUT = bpy.context.active_object; HUT.name = "Hideout_Frame"; to_col(HUT, C_SET)
# thatch roof: overlapping palm-leaf strips (displaced), sloping back
bpy.ops.mesh.primitive_grid_add(x_subdivisions=40, y_subdivisions=24, size=1, location=(0, 0, 0))
ROOF = bpy.context.active_object; ROOF.name = "Hideout_Thatch"; ROOF.scale = (2.6, 2.1, 1); bpy.ops.object.transform_apply(scale=True)
for v in ROOF.data.vertices:
    v.co.z += 0.03 * math.sin(v.co.y * 60) + 0.015 * pnoise(v.co * 9)
ROOF.location = (HX, HY, 1.3); ROOF.rotation_euler = (R_(-21), 0, 0)
mt = mat("M_ThatchLeaf", (0.40, 0.32, 0.12), rough=0.8); nt = mt.node_tree; p = nt.nodes["Principled BSDF"]
wv = nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 9; wv.inputs["Distortion"].default_value = 6
cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.30, 0.24, 0.08, 1); cr.color_ramp.elements[1].color = (0.62, 0.52, 0.22, 1)
nt.links.new(wv.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], p.inputs["Base Color"])
ROOF.data.materials.append(mt); so = ROOF.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.06
for pp in ROOF.data.polygons: pp.use_smooth = True
to_col(ROOF, C_SET)
# the crate (stencilled logo on its front, facing the clearing) + rice sacks
crate_im = bpy.data.images.load(os.path.join(TEX, "crate_logo.png")); crate_im.name = "crate_logo"
M_CRATE = mat("M_Crate", (0.25, 0.32, 0.15), rough=0.6)
M_LOGO = mat("M_CrateLogo", (1, 1, 1), rough=0.55); nt = M_LOGO.node_tree; tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = crate_im
nt.links.new(tn.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
CRATE = box("Crate", (0.95, 0.6, 0.6), (-3.25, 3.40, 0.30), M_CRATE, bevel=0.015)
to_col(CRATE, C_SET)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); LP = bpy.context.active_object; LP.name = "Crate_LogoFace"
LP.scale = (0.9, 0.5625, 1); bpy.ops.object.transform_apply(scale=True)
LP.rotation_euler = (R_(90), 0, 0); LP.data.materials.append(M_LOGO)
to_col(LP, C_SET)
L_RB = lib_asset("ricebag.glb", "RiceBags", 0.62)
RB = bpy.data.objects.new("RicePile", L_RB.data); C_SET.objects.link(RB); RB.location = (HX - 0.4, HY + 0.2, 0); RB.scale = (1.5, 1.5, 1.5)
L_SACK = lib_asset("sack.glb", "LIB_Sack", 0.55)
for i in range(len(L_SACK.data.materials)): L_SACK.data.materials[i] = M_BURLAP
SACK = bpy.data.objects.new("RiceSack", L_SACK.data); C_PROP.objects.link(SACK); SACK.location = (-2.0, 0.9, 0)
# ================================================================== props
def _rifle_part(o):
    if o.name.startswith("Cube"): return False
    ps = [o.matrix_world @ v.co for v in o.data.vertices]; cz = sum(p.z for p in ps) / len(ps)
    return cz < 0.12
RIFLE = imp(os.path.join(GLB, "rifle.glb"), "Rifle", target_dim=1.11, axis=0, keep=_rifle_part); soften(RIFLE, rough_min=0.4); to_col(RIFLE, C_PROP)
# origin to the balance point (grip area) for the hand-over: x = 0 (middle of the rifle), z = middle
mn = Vector([min(v.co[i] for v in RIFLE.data.vertices) for i in range(3)]); mx_ = Vector([max(v.co[i] for v in RIFLE.data.vertices) for i in range(3)])
RIFLE.data.transform(Matrix.Translation(Vector((0, 0, -(mn.z + mx_.z) / 2))))
print("RIFLE bbox", tuple(round(x, 3) for x in mn), tuple(round(x, 3) for x in mx_))
bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=1.0)
COCO = bpy.context.active_object; COCO.name = "Coconut"
for v in COCO.data.vertices:
    v.co.x *= 0.072; v.co.y *= 0.072; v.co.z *= 0.084
    v.co *= 1 + 0.04 * pnoise(v.co * 40)
for p_ in COCO.data.polygons: p_.use_smooth = True
COCO.data.materials.append(noise_mat("M_CocoHusk", (0.22, 0.11, 0.04), (0.42, 0.24, 0.10), scale=60, rough=0.8, bump=0.45, detail=8))
to_col(COCO, C_PROP)
# coconut halves for the crack (one instance at a time; the whole nut hides on the strike frame)
def half(src, name, sign):
    h = src.copy(); h.data = src.data.copy(); h.name = name; C_PROP.objects.link(h)
    bm = bmesh.new(); bm.from_mesh(h.data)
    cz = sum(v.co.z for v in bm.verts) / len(bm.verts)
    r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, cz), plane_no=(0, 0, sign), clear_outer=True)
    edges = [e for e in bm.edges if e.is_boundary]
    if edges:
        f = bmesh.ops.contextual_create(bm, geom=edges)
    bm.to_mesh(h.data); bm.free()
    mw_ = mat("M_CocoFlesh", (0.86, 0.80, 0.64), rough=0.5); h.data.materials.append(mw_)
    for p in h.data.polygons:
        if abs(p.normal.z) > 0.95 and abs(p.center.z - cz) < 0.004: p.material_index = len(h.data.materials) - 1
    return h
COCO_A = half(COCO, "CocoHalfA", 1); COCO_B = half(COCO, "CocoHalfB", -1)
# the leaflet (one hero copy for the hand; the rain is instanced by geometry nodes)
lf_im = bpy.data.images.load(os.path.join(TEX, "leaflet.png")); lf_im.name = "leaflet"
M_LEAF = mat("M_Leaflet", (1, 1, 1), rough=0.6); nt = M_LEAF.node_tree; tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = lf_im
nt.links.new(tn.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
p_ = nt.nodes["Principled BSDF"]; p_.inputs["Subsurface Weight"].default_value = 0.0
tl = nt.nodes.new("ShaderNodeBsdfTranslucent"); mxs = nt.nodes.new("ShaderNodeMixShader"); mxs.inputs[0].default_value = 0.25
nt.links.new(tn.outputs["Color"], tl.inputs["Color"])
out = nt.nodes["Material Output"]; nt.links.new(p_.outputs["BSDF"], mxs.inputs[1]); nt.links.new(tl.outputs["BSDF"], mxs.inputs[2]); nt.links.new(mxs.outputs[0], out.inputs["Surface"])
def leaflet_mesh(name, w=0.15, h=0.21, bend=0.012):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=6, y_subdivisions=8, size=1)
    o = bpy.context.active_object; o.name = name; o.scale = (w, h, 1); bpy.ops.object.transform_apply(scale=True)
    for v in o.data.vertices: v.co.z = bend * (v.co.x / w * 2) ** 2
    o.data.materials.append(M_LEAF)
    so = o.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.0008
    return o
LEAF = leaflet_mesh("Leaflet_Hero"); LEAF.data.transform(Matrix.Translation((0, 0.105, 0))); to_col(LEAF, C_PROP)   # origin on the pinched edge
LEAF_INST = leaflet_mesh("Leaflet_Inst"); to_col(LEAF_INST, C_LIB)
BALL = None
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.028)
BALL = bpy.context.active_object; BALL.name = "Leaflet_Crumpled"
for v in BALL.data.vertices: v.co *= 1.0 + 0.35 * pnoise(v.co * 70)
BALL.data.materials.append(mat("M_PaperBall", (0.93, 0.91, 0.84), rough=0.7)); bpy.ops.object.shade_flat(); to_col(BALL, C_PROP)

# ================================================================== aircraft (no national markings anywhere: flat paint)
def aircraft(fname, name, length_axis, length, paint, keep=None):
    o = imp(os.path.join(GLB, fname), name, keep=keep)
    bpy.context.view_layer.update(); d = Vector([max(v.co[i] for v in o.data.vertices) - min(v.co[i] for v in o.data.vertices) for i in range(3)]); s = length / d[length_axis]; o.data.transform(Matrix.Scale(s, 4))
    mb = o.data.materials
    for i, m in enumerate(mb):
        if not m: continue
        nl = m.name.lower()
        if any(k in nl for k in ("glas", "glass", "canopy", "window")):
            mb[i] = mat("M_%s_Glass" % name, (0.15, 0.25, 0.35), rough=0.05, metal=0.3)
        elif "emission" in nl:
            continue
        else:
            mb[i] = paint
    to_col(o, C_SKY); return o
M_C47 = mat("M_C47", (0.32, 0.36, 0.24), rough=0.45, metal=0.2)
M_FIGHTER = mat("M_Fighter", (0.30, 0.38, 0.22), rough=0.4, metal=0.3)
M_JET = mat("M_Jet", (0.62, 0.66, 0.70), rough=0.25, metal=0.7)
C47 = aircraft("c47.glb", "DropPlane", 0, 19.4, M_C47)
FTR = aircraft("prop.glb", "Fighter", 1, 9.0, M_FIGHTER)
JET = aircraft("jet.glb", "Jet", 1, 12.5, M_JET)
print("PLANES dims", [tuple(round(x, 2) for x in o.dimensions) for o in (C47, FTR, JET)])
# spinning prop discs (motion-blur look without motion blur)
M_PROPDISC = mat("M_PropDisc", (0.1, 0.1, 0.1), rough=0.5, alpha=1.0)
nt = M_PROPDISC.node_tree; tp = nt.nodes.new("ShaderNodeBsdfTransparent"); ms = nt.nodes.new("ShaderNodeMixShader"); ms.inputs[0].default_value = 0.82
nt.links.new(nt.nodes["Principled BSDF"].outputs["BSDF"], ms.inputs[1]); nt.links.new(tp.outputs["BSDF"], ms.inputs[2]); nt.links.new(ms.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
# clouds: soft lumpy puffs
def cloud(name, loc, s):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1, location=loc)
    o = bpy.context.active_object; o.name = name
    for v in o.data.vertices:
        v.co *= 1 + 0.45 * pnoise(v.co * 1.7 + Vector(loc) * 0.01)
        v.co.z *= 0.45
    o.scale = (s * 1.6, s, s); o.data.materials.append(M_CLOUD); bpy.ops.object.shade_smooth()
    return to_col(o, C_SKY)
CLOUDS = []
for i in range(46):
    th = random.uniform(0, 6.283); r = random.uniform(80, 900)
    for j in range(random.randint(2, 5)):
        CLOUDS.append(cloud("Cloud_%d_%d" % (i, j), (r * math.cos(th) + random.uniform(-25, 25), r * math.sin(th) + random.uniform(-25, 25), random.uniform(150, 230)), random.uniform(14, 30)))

# ================================================================== the leaflet rain: geometry nodes, driven by a keyed time input T (s)
def leaflet_rain():
    host = bpy.data.meshes.new("LeafletRain"); o = bpy.data.objects.new("LeafletRain", host); C_SKY.objects.link(o)
    ng = bpy.data.node_groups.new("LeafletRainGN", 'GeometryNodeTree')
    ng.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
    N = ng.nodes; Lk = ng.links.new
    gi = N.new("NodeGroupInput"); go = N.new("NodeGroupOutput")
    def node(t, **kw):
        n = N.new(t)
        for k, v in kw.items(): setattr(n, k, v)
        return n
    def math_(op, a_, b_=None, c_=None):
        n = node("ShaderNodeMath", operation=op)
        for i, v in enumerate((a_, b_, c_)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: Lk(v, n.inputs[i])
        return n.outputs[0]
    def rnd(lo, hi, seed):
        n = node("FunctionNodeRandomValue", data_type='FLOAT'); n.inputs["Min"].default_value = lo; n.inputs["Max"].default_value = hi
        n.inputs["Seed"].default_value = seed; return n.outputs[0]
    pts = node("GeometryNodePoints"); pts.inputs["Count"].default_value = 7900
    clk = bpy.data.objects.new("RainClock", None); C_SKY.objects.link(clk)
    ck = node("GeometryNodeObjectInfo"); ck.inputs["Object"].default_value = clk; ck.transform_space = 'ORIGINAL'
    sx = node("ShaderNodeSeparateXYZ"); Lk(ck.outputs["Location"], sx.inputs[0]); T = sx.outputs[0]
    # two populations by index: 0..2999 drop from the plane's door (t0 in -1..3.2 s), the rest rain from above the canopy
    idx = node("GeometryNodeInputIndex").outputs[0]
    is_plane = math_('LESS_THAN', idx, 3000.0)
    t0p = rnd(-1.0, 3.2, 3); t0r = math_('ADD', math_('MULTIPLY', rnd(-9.0, 16.0, 4), math_('SUBTRACT', 1.0, math_('GREATER_THAN', idx, 6999.5))), math_('MULTIPLY', rnd(-9.0, 3.0, 33), math_('GREATER_THAN', idx, 6999.5)))
    t0 = node("ShaderNodeMix", data_type='FLOAT'); Lk(is_plane, t0.inputs[0]); Lk(t0r, t0.inputs[2]); Lk(t0p, t0.inputs[3])
    t0 = t0.outputs[0]
    dt = math_('MAXIMUM', math_('SUBTRACT', T, t0), 0.0)
    # plane door path: x = -10 + 38*t, y = 3, z = 40 (matches the DropPlane keys in stage B)
    doorx = math_('ADD', -10.0, math_('MULTIPLY', t0, 38.0))
    x0p = math_('ADD', doorx, rnd(-3, 3, 5)); y0p = rnd(-2.0, 8.0, 6); z0p = rnd(37.0, 40.0, 7)
    is_near = math_('GREATER_THAN', idx, 6999.5)
    x0r = math_('ADD', math_('MULTIPLY', rnd(-30, 30, 8), math_('SUBTRACT', 1.0, is_near)), math_('MULTIPLY', rnd(-2.5, 3.5, 30), is_near))
    y0r = math_('ADD', math_('MULTIPLY', rnd(-14, 26, 9), math_('SUBTRACT', 1.0, is_near)), math_('MULTIPLY', rnd(1.4, 4.5, 31), is_near))
    z0r = math_('ADD', math_('MULTIPLY', rnd(30.0, 40.0, 10), math_('SUBTRACT', 1.0, is_near)), math_('MULTIPLY', rnd(9.0, 16.0, 32), is_near))
    def sel(a_, b_):
        m = node("ShaderNodeMix", data_type='FLOAT'); Lk(is_plane, m.inputs[0]); Lk(b_, m.inputs[2]); Lk(a_, m.inputs[3]); return m.outputs[0]
    x0 = sel(x0p, x0r); y0 = sel(y0p, y0r); z0 = sel(z0p, z0r)
    # burst: the slipstream throws the plane's leaflets sideways and back (decays), then they drift
    burst = math_('MULTIPLY', math_('SUBTRACT', 1.0, math_('EXPONENT', math_('MULTIPLY', dt, -1.2))), 1.0)
    bx = math_('MULTIPLY', burst, math_('MULTIPLY', rnd(-22, 6, 11), is_plane))
    by = math_('MULTIPLY', burst, math_('MULTIPLY', rnd(-12, 12, 12), is_plane))
    v = rnd(2.6, 5.2, 13); ph = rnd(0, 6.28, 14); fr = rnd(1.2, 2.6, 15); amp = rnd(0.25, 0.8, 16)
    sw = math_('MULTIPLY', math_('SINE', math_('ADD', math_('MULTIPLY', dt, fr), ph)), amp)
    sw2 = math_('MULTIPLY', math_('COSINE', math_('ADD', math_('MULTIPLY', dt, math_('MULTIPLY', fr, 0.7)), ph)), amp)
    zf = math_('SUBTRACT', z0, math_('MULTIPLY', v, dt))
    landed = math_('LESS_THAN', zf, 0.02)
    z = math_('MAXIMUM', zf, 0.02)
    # freeze the drift once landed: use the drift at landing time
    tl = math_('DIVIDE', math_('SUBTRACT', z0, 0.02), v)
    dte = math_('MINIMUM', dt, tl)
    sw = math_('MULTIPLY', math_('SINE', math_('ADD', math_('MULTIPLY', dte, fr), ph)), amp)
    sw2 = math_('MULTIPLY', math_('COSINE', math_('ADD', math_('MULTIPLY', dte, math_('MULTIPLY', fr, 0.7)), ph)), amp)
    burst = math_('SUBTRACT', 1.0, math_('EXPONENT', math_('MULTIPLY', dte, -1.2)))
    bx = math_('MULTIPLY', burst, math_('MULTIPLY', rnd(-22, 6, 11), is_plane))
    by = math_('MULTIPLY', burst, math_('MULTIPLY', rnd(-12, 12, 12), is_plane))
    x = math_('ADD', math_('ADD', x0, bx), sw); y = math_('ADD', math_('ADD', y0, by), sw2)
    cx = node("ShaderNodeCombineXYZ"); Lk(x, cx.inputs[0]); Lk(y, cx.inputs[1]); Lk(z, cx.inputs[2])
    setp = node("GeometryNodeSetPosition"); Lk(pts.outputs[0], setp.inputs["Geometry"]); Lk(cx.outputs[0], setp.inputs["Position"])
    # alive: released (T > t0); the plane's leaflets also need the plane to have passed
    alive = math_('GREATER_THAN', T, t0)
    # tumbling rotation while falling, flat once landed
    rx = math_('MULTIPLY', math_('ADD', math_('MULTIPLY', dte, rnd(2, 6, 17)), ph), math_('SUBTRACT', 1.0, landed))
    ry = math_('MULTIPLY', math_('ADD', math_('MULTIPLY', dte, rnd(1, 4, 18)), rnd(0, 6.28, 19)), math_('SUBTRACT', 1.0, landed))
    rz = math_('ADD', math_('MULTIPLY', dte, rnd(-2, 2, 20)), rnd(0, 6.28, 21))
    cr_ = node("ShaderNodeCombineXYZ"); Lk(rx, cr_.inputs[0]); Lk(ry, cr_.inputs[1]); Lk(rz, cr_.inputs[2])
    oi = node("GeometryNodeObjectInfo"); oi.inputs["Object"].default_value = LEAF_INST; oi.transform_space = 'ORIGINAL'
    # no leaflet passes through the soldier: points inside a 0.5 m column round him (LeafShield rides his spine) are removed
    shd = bpy.data.objects.new("LeafShield", None); C_SKY.objects.link(shd)
    so_ = node("GeometryNodeObjectInfo"); so_.inputs["Object"].default_value = shd; so_.transform_space = 'ORIGINAL'
    ssep = node("ShaderNodeSeparateXYZ"); Lk(so_.outputs["Location"], ssep.inputs[0])
    psep = node("ShaderNodeSeparateXYZ"); Lk(node("GeometryNodeInputPosition").outputs[0], psep.inputs[0])
    ddx = math_('SUBTRACT', psep.outputs[0], ssep.outputs[0]); ddy = math_('SUBTRACT', psep.outputs[1], ssep.outputs[1])
    r2 = math_('ADD', math_('MULTIPLY', ddx, ddx), math_('MULTIPLY', ddy, ddy))
    inside = math_('MULTIPLY', math_('LESS_THAN', r2, 0.81), math_('LESS_THAN', psep.outputs[2], 2.3))
    inside = math_('MULTIPLY', inside, math_('GREATER_THAN', psep.outputs[2], 0.06))
    dele = node("GeometryNodeDeleteGeometry"); Lk(setp.outputs[0], dele.inputs["Geometry"]); Lk(inside, dele.inputs["Selection"])
    inst = node("GeometryNodeInstanceOnPoints"); Lk(dele.outputs[0], inst.inputs["Points"]); Lk(oi.outputs["Geometry"], inst.inputs["Instance"])
    Lk(cr_.outputs[0], inst.inputs["Rotation"])
    scl = math_('MULTIPLY', alive, rnd(0.9, 1.15, 22))
    Lk(scl, inst.inputs["Scale"]); Lk(alive, inst.inputs["Selection"])
    Lk(inst.outputs[0], go.inputs[0])
    md = o.modifiers.new("Rain", 'NODES'); md.node_group = ng
    return o
RAIN = leaflet_rain(); RAIN.cycles.use_motion_blur = False      # instance count changes per frame: no blur (it dropped the carpet on some frames)

# ================================================================== look, light and fast render settings
sc.view_settings.view_transform = 'AgX'
for lk_ in ('AgX - Punchy', 'Punchy'):
    try: sc.view_settings.look = lk_; break
    except Exception: pass
sc.render.engine = 'CYCLES'
cy = sc.cycles
cy.samples = 28; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.05; cy.adaptive_min_samples = 8; cy.use_denoising = True
try: cy.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transmission_bounces = 6; cy.transparent_max_bounces = 12
cy.volume_bounces = 0; cy.caustics_reflective = False; cy.caustics_refractive = False
sc.render.use_persistent_data = True
sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 1; cy.texture_limit_render = '2048'
# world: a clear cyan sky gradient for the camera, soft blue light for the scene
w = bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True; nt = w.node_tree
bg = nt.nodes["Background"]; bg.inputs["Strength"].default_value = 1.6
sc.view_settings.exposure = 0.35
tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sep.inputs[0])
cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = 0.0; cr.color_ramp.elements[0].color = (0.80, 0.93, 1.0, 1)
cr.color_ramp.elements[1].position = 0.45; cr.color_ramp.elements[1].color = (0.10, 0.48, 0.95, 1)
nt.links.new(sep.outputs["Z"], cr.inputs[0])
lp = nt.nodes.new("ShaderNodeLightPath"); mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'
mx.inputs['A'].default_value = (0.50, 0.68, 1.0, 1)
nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs['Factor']); nt.links.new(cr.outputs["Color"], mx.inputs['B'])
nt.links.new(mx.outputs['Result'], bg.inputs["Color"])
w["SKY_RAMP"] = "ColorRamp"
sun = bpy.data.lights.new("Sun", 'SUN'); sun.energy = 5.0; sun.color = (1.0, 0.93, 0.80); sun.angle = R_(3)
SUN = bpy.data.objects.new("Sun", sun); C_SET.objects.link(SUN); SUN.rotation_euler = (R_(38), R_(8), R_(205))
# face fill for the clearing (soft, cool, from camera side)
fl = bpy.data.lights.new("FaceFill", 'AREA'); fl.energy = 2500; fl.size = 8; fl.color = (0.85, 0.92, 1.0)
FILL = bpy.data.objects.new("FaceFill", fl); C_SET.objects.link(FILL); FILL.location = (0, -7, 5)
FILL.rotation_euler = (Vector((0, 4, 1.2)) - FILL.location).to_track_quat('-Z', 'Y').to_euler()
# sun shafts through the canopy: a thin local volume over the clearing only
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 2, 7)); VOL = bpy.context.active_object; VOL.name = "ShaftVolume"
VOL.scale = (26, 26, 14); bpy.ops.object.transform_apply(scale=True)
mv = bpy.data.materials.new("M_ShaftVolume"); mv.use_nodes = True; nt = mv.node_tree
for n_ in list(nt.nodes):
    if n_.type == 'BSDF_PRINCIPLED': nt.nodes.remove(n_)
pv = nt.nodes.new("ShaderNodeVolumePrincipled"); pv.inputs["Density"].default_value = 0.002; pv.inputs["Anisotropy"].default_value = 0.6
pv.inputs["Color"].default_value = (1.0, 0.95, 0.85, 1)
nt.links.new(pv.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
VOL.data.materials.append(mv); to_col(VOL, C_SET)
VOL.visible_shadow = False
sc.cycles.volume_bounces = 0; sc.cycles.volume_step_rate = 4.0
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.15
# camera
cd = bpy.data.cameras.new("CAM"); CAM = bpy.data.objects.new("CAM", cd); sc.collection.objects.link(CAM); sc.camera = CAM
cd.lens = 32; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24 * 16 / 9 * 0 + 36; cd.clip_start = 0.05; cd.clip_end = 6000
cd.dof.use_dof = False
# saturation push on plain M_ materials
import colorsys
for m_ in bpy.data.materials:
    if not m_.use_nodes or not m_.name.startswith("M_"): continue
    for n_ in m_.node_tree.nodes:
        if n_.type == 'BSDF_PRINCIPLED' and not n_.inputs["Base Color"].is_linked:
            r_, g_, b_, a_ = n_.inputs["Base Color"].default_value
            h_, l_, s__ = colorsys.rgb_to_hls(r_, g_, b_)
            if s__ > 0.05: n_.inputs["Base Color"].default_value = (*colorsys.hls_to_rgb(h_, l_, min(1.0, s__ * 1.2)), a_)
# the logo face on the crate front (world box of the crate mesh)
bpy.context.view_layer.update()
cv = [CRATE.matrix_world @ v.co for v in CRATE.data.vertices]
cx = (min(v.x for v in cv) + max(v.x for v in cv)) / 2; cz = (min(v.z for v in cv) + max(v.z for v in cv)) / 2
LP.parent = None; LP.location = (cx, min(v.y for v in cv) - 0.004, cz); LP.rotation_euler = (R_(90), 0, 0)
print("CRATE box", round(cx, 3), round(min(v.y for v in cv), 3), round(cz, 3))
# a soft sky fill over the clearing (the canopy shades the floor)
sf = bpy.data.lights.new("SkyFill", 'AREA'); sf.energy = 6000; sf.size = 18; sf.color = (0.80, 0.90, 1.0)
SF = bpy.data.objects.new("SkyFill", sf); C_SET.objects.link(SF); SF.location = (0, 2, 14)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("BUILD_OK", OUT)
for r in (SOL, COM):
    print("BONES", r.name, {n: tuple(round(x, 3) for x in r.data.bones[n].head_local) for n in ("root", "head", "eye.L", "foot.L", "wrist.L", "upperarm01.L")})
