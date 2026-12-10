"""BulletInBrain v001 stage A (from scratch): sets, characters (one model each), props, look.
blender -b --factory-startup --python 01_build.py -- <glb_dir> <out.blend>

Layout (metres, Z up; every rig stays at the world origin and moves by its root bone):
  FOREST   night pine forest round the origin. The soldier walks from y=-4 north (+Y) to the tent door at y=6.
           Explosions behind him (y -18..-30). Moon (blue sun) + orange fire light.
  TENT     field hospital, x -2.2..2.2, y 6..12, walls 1.7 m, ridge 3.0 m, open door (1.8 x 2.2 m) in the front wall (y=6).
           Inside: lightbox + x-ray film (east wall), two doctors, a seat crate, the logo crate, a cot, lanterns, a tray.
  XRAY     island at x=-60: the skull + brain cutaway (cranium cap removed), eyeballs, the bullet, an x-ray-blue dome.
  HOME     island at x=+60: teal living room, red armchair, side table, window (time-lapse light)."""
import bpy, bmesh, sys, math, random, os
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "lib_build.py")).read())
a = sys.argv[sys.argv.index("--") + 1:]
GLB, OUT = a[0], a[1]
PKG = os.path.dirname(HERE)
random.seed(11)
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
sc = bpy.context.scene
sc.render.fps = 60
END = 2550
sc.frame_start, sc.frame_end = 1, END
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
LOGO_W = "/home/user/Muhammed/blender/assets/brand/DaKrasFilms_logo_white.png"
XX = -60.0      # x-ray island
HX = 60.0       # home island
SKZ = 1.55      # skull base height on the island

def col(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in sc.collection.children: sc.collection.children.link(c)
    return c
C_CHAR, C_FOREST, C_TENT, C_XRAY, C_HOME, C_FX = col("CHAR"), col("FOREST"), col("TENT"), col("XRAY"), col("HOME"), col("FX")
def to_col(o, c):
    for cc in list(o.users_collection): cc.objects.unlink(o)
    c.objects.link(o)
    return o

def recolor(m, rgb, val=1.6):
    """replace a garment's printed colour with `rgb`, keeping the texture's folds and seams as brightness"""
    if not m or not m.use_nodes: return
    nt = m.node_tree
    for nd in list(nt.nodes):
        if nd.type == 'TEX_IMAGE' and nd.image and "diffuse" in nd.image.name.lower():
            for lk in list(nd.outputs['Color'].links):
                hs = nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 0.0; hs.inputs['Value'].default_value = val
                mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
                mx.inputs['B'].default_value = (*rgb, 1)
                nt.links.new(nd.outputs['Color'], hs.inputs['Color']); nt.links.new(hs.outputs['Color'], mx.inputs['A'])
                nt.links.new(mx.outputs['Result'], lk.to_socket)

def solid_garments(rig):
    for c in rig.children:
        if c.type == 'MESH' and any(k in c.name.lower() for k in ("suit", "shoes")):
            so = c.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.003; so.offset = 1.0; so.use_rim = True
            i = c.modifiers.find("solid")
            while i > c.modifiers.find("Armature") + 1:
                c.modifiers.move(i, i - 1); i -= 1

def flatten_chest(rig, body, keep=0.0):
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
            u = min(1.0, w * 2.5); v.co.y = v.co.y + (lim + (v.co.y - lim) * keep - v.co.y) * u
    me.update()

# ================================================================== characters (ONE model each)
SOL, SB = human("Sol", 1.0, 0.5, {"asian": 0.03, "caucasian": 0.92, "african": 0.05}, "short02/short02.mhclo",
                "young_caucasian_male/young_caucasian_male.mhmat", "eyebrow001/eyebrow001.mhclo", height=0.55, weight=0.45,
                muscle=0.55, clothes=["male_casualsuit05/male_casualsuit05.mhclo", "shoes03/shoes03.mhclo"])
D1, D1B = human("Doc1", 1.0, 0.72, {"asian": 0.05, "caucasian": 0.90, "african": 0.05}, "short04/short04.mhclo",
                "middleage_caucasian_male/middleage_caucasian_male.mhmat", "eyebrow002/eyebrow002.mhclo", height=0.5, weight=0.55,
                muscle=0.5, clothes=["male_casualsuit01/male_casualsuit01.mhclo", "shoes02/shoes02.mhclo"])
D2, D2B = human("Doc2", 1.0, 0.62, {"asian": 0.05, "caucasian": 0.20, "african": 0.75}, "short01/short01.mhclo",
                "middleage_african_male/middleage_african_male.mhmat", "eyebrow003/eyebrow003.mhclo", height=0.6, weight=0.55,
                muscle=0.55, clothes=["male_elegantsuit01/male_elegantsuit01.mhclo", "shoes03/shoes03.mhclo"])
# the old-age outfit for the soldier (same model): a separate garment set fitted to the same body, swapped behind a flash
before = set(bpy.data.objects)
from bl_ext.user_default.mpfb.services.humanservice import HumanService
try:
    from bl_ext.user_default.mpfb.services.clothesservice import ClothesService
    from bl_ext.user_default.mpfb.services.locationservice import LocationService
    mhclo = "/root/.config/blender/5.2/extensions/.user/user_default/mpfb/data/clothes/male_casualsuit03/male_casualsuit03.mhclo"
    HumanService.add_mhclo_asset(mhclo, SB, asset_type="Clothes", subdiv_levels=1, material_type="MAKESKIN")
except Exception as e:
    print("OLD OUTFIT add failed:", e)
newc = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']
print("OLD OUTFIT objects", [o.name for o in newc])
for rig, body in ((SOL, SB), (D1, D1B), (D2, D2B)):
    bake_keys(body); eye_fix(rig); flatten_chest(rig, body); solid_garments(rig)
eye_group_fix()
for rig in (SOL, D1, D2):
    for c in rig.children:
        to_col(c, C_CHAR)
        nl = c.name.lower()
        if "teeth" in nl:
            for m in c.data.materials: tint(m, (1.5, 1.45, 1.4))
    to_col(rig, C_CHAR)
    for m in [m for c in rig.children if c.type == 'MESH' and "high-poly" in c.name for m in c.data.materials]:
        for n in m.node_tree.nodes:
            if n.type == 'GROUP' and "IrisMajorColor" in n.inputs:
                n.inputs["IrisMajorColor"].default_value = (0.10, 0.22, 0.42, 1); n.inputs["IrisMinorColor"].default_value = (0.04, 0.08, 0.16, 1)
def ch(rig, key):
    r = [c for c in rig.children if c.type == 'MESH' and key in c.name.lower()]
    return r[0] if r else None
# soldier: deep navy wool jacket + dark trousers (casualsuit05 recoloured), dark-brown hair
S_JK = ch(SOL, "casualsuit05"); S_JK.name = "Sol.uniform"
for m in S_JK.data.materials:
    for nd in m.node_tree.nodes:
        if nd.type == 'TEX_IMAGE' and nd.image and "diffuse" in nd.image.name.lower():
            im_ = bpy.data.images.load(os.path.join(PKG, "assets/tex/sol_uniform_diffuse.png")); im_.name = "sol_uniform_diffuse"; nd.image = im_
S_OLD = ch(SOL, "casualsuit03")
if S_OLD:
    S_OLD.name = "Sol.oldclothes"
    for m in S_OLD.data.materials:
        for nd in m.node_tree.nodes:
            if nd.type == 'TEX_IMAGE' and nd.image and "diffuse" in nd.image.name.lower():
                im_ = bpy.data.images.load(os.path.join(PKG, "assets/tex/old_clothes_diffuse.png")); im_.name = "old_clothes_diffuse"; nd.image = im_
    so = S_OLD.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.003; so.offset = 1.0; so.use_rim = True
    S_OLD.hide_render = True; S_OLD.hide_viewport = True
for c in SOL.children:
    if c.type == 'MESH' and any(k in c.name.lower() for k in ("short02", "eyebrow")):
        for m in c.data.materials: tint(m, (0.20, 0.11, 0.06))
for m in SB.data.materials: tint(m, (1.0, 0.86, 0.74))
# doctor 1: a cream-white shirt and dark trousers; doctor 2: a dark plum frock-style suit
D1_CL = ch(D1, "casualsuit01"); D1_CL.name = "Doc1.clothes"
for m in D1_CL.data.materials:
    for nd in m.node_tree.nodes:
        if nd.type == 'TEX_IMAGE' and nd.image and "diffuse" in nd.image.name.lower():
            im_ = bpy.data.images.load(os.path.join(PKG, "assets/tex/doc1_clothes_diffuse.png")); im_.name = "doc1_clothes_diffuse"; nd.image = im_
D2_CL = ch(D2, "elegantsuit01"); D2_CL.name = "Doc2.clothes"
for m in D2_CL.data.materials: tint(m, (0.75, 0.62, 0.55))
for c in D1.children:
    if c.type == 'MESH' and any(k in c.name.lower() for k in ("short04", "eyebrow")):
        for m in c.data.materials: tint(m, (0.55, 0.50, 0.46))
for m in D1B.data.materials: tint(m, (1.0, 0.86, 0.76))
for m in D2B.data.materials: tint(m, (1.0, 0.88, 0.80))
# the soldier ages (stage B keys AGE_MIX): hair and brows grey via a mix after their tint
for c in SOL.children:
    if c.type == 'MESH' and any(k in c.name.lower() for k in ("short02", "eyebrow")):
        for m in c.data.materials:
            for nd in list(m.node_tree.nodes):
                if nd.type == 'MIX' and nd.data_type == 'RGBA' and nd.blend_type == 'MULTIPLY':
                    mx = m.node_tree.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MIX'
                    mx.inputs['B'].default_value = (0.70, 0.68, 0.66, 1); mx.inputs['Factor'].default_value = 0.0
                    out = list(nd.outputs['Result'].links)
                    m.node_tree.links.new(nd.outputs['Result'], mx.inputs['A'])
                    for lk in out: m.node_tree.links.new(mx.outputs['Result'], lk.to_socket)
                    mx.name = "AGE_MIX"

# the MakeHuman jeans have ripped-knee holes in the mesh: fill every small boundary loop with plain wool
def fill_small_holes(ob, rgb, max_len=0.35):
    bm = bmesh.new(); bm.from_mesh(ob.data); bnd = [e for e in bm.edges if e.is_boundary]
    seen = set(); loops = []
    for e in bnd:
        if e in seen: continue
        stack = [e]; comp = []; seen.add(e)
        while stack:
            x = stack.pop(); comp.append(x)
            for v in x.verts:
                for y in v.link_edges:
                    if y.is_boundary and y not in seen: seen.add(y); stack.append(y)
        L = sum(x.calc_length() for x in comp)
        if L < max_len: loops.append(comp)
    ob.data.materials.append(fabric(ob.name + "_patch", rgb, scale=600, bump=0.2)); mi = len(ob.data.materials) - 1
    nf = 0
    for comp in loops:
        r = bmesh.ops.holes_fill(bm, edges=comp, sides=1000)
        for f in r["faces"]: f.material_index = mi; f.smooth = True; nf += 1
    bm.to_mesh(ob.data); bm.free(); print("HOLES filled", ob.name, len(loops), "loops", nf, "faces")
fill_small_holes(S_JK, (0.42, 0.56, 0.76))
if S_OLD: fill_small_holes(S_OLD, (0.26, 0.16, 0.09))
# the bent knees push body skin through the trouser cloth: hide the leg skin under the trousers (feet stay)
_i2n = {vg.index: vg.name for vg in SB.vertex_groups if vg.name in bone_names(SOL)}
legs = set()
for v in SB.data.vertices:
    bn = dom_bone(((g.group, g.weight) for g in v.groups), _i2n)
    if bn and (bn.startswith("upperleg") or bn.startswith("lowerleg")) and v.co.z > 0.14: legs.add(v.index)
hide_under(SB, legs, name="hide_legs", rings=1)
print("LEG skin hidden", len(legs))
# the garment normal/AO maps carry denim seams, worn knees and fading: flatten them on the soldier's and old man's outfits
for g_ in [o for o in (S_JK, S_OLD) if o]:
    for m in g_.data.materials:
        for nd in list(m.node_tree.nodes):
            if nd.type == 'NORMAL_MAP': nd.inputs["Strength"].default_value = 0.12
            if nd.type == 'TEX_IMAGE' and nd.image and ("_ao" in nd.image.name.lower() or "normal" in nd.image.name.lower()):
                if "_ao" in nd.image.name.lower():
                    for lk in list(nd.outputs["Color"].links): m.node_tree.links.remove(lk)
# ---- the kepi (generic 1860s forage cap, no insignia), fitted to his hair, Child Of the head bone
hair_ = [c for c in SOL.children if c.type == 'MESH' and "short02" in c.name.lower()][0]
hv = [hair_.matrix_world @ v.co for v in hair_.data.vertices]
ezz = SOL.data.bones["eye.L"].head_local.z
band = [v for v in hv if ezz + 0.035 < v.z < ezz + 0.055]
cx = (min(v.x for v in band) + max(v.x for v in band)) / 2; cy = (min(v.y for v in band) + max(v.y for v in band)) / 2
rx = (max(v.x for v in band) - min(v.x for v in band)) / 2 + 0.004; ry = (max(v.y for v in band) - min(v.y for v in band)) / 2 + 0.004
htop = max(v.z for v in hv); z0 = ezz + 0.035
print("KEPI base", round(cx, 3), round(cy, 3), round(rx, 3), round(ry, 3), "hair top", round(htop, 3))
bmk = bmesh.new(); N = 48; rings = []
for j, (u, sc_, fwd, dz) in enumerate(((0.0, 1.00, 0.0, 0.0), (0.25, 1.00, 0.0, 0.0), (0.6, 0.95, -0.014, 0.0), (1.0, 0.86, -0.030, 0.0))):
    z = z0 + u * 0.080
    ring = []
    for i in range(N):
        a_ = 2 * math.pi * i / N; x = math.sin(a_); y = -math.cos(a_)           # y<0 = front
        zt = z + (0.0 if u < 0.99 else -0.032 * (-y + 1) / 2)                      # the top slopes down to the front
        ring.append(bmk.verts.new((cx + rx * sc_ * x, cy + ry * sc_ * y + fwd, zt)))
    rings.append(ring)
for j in range(len(rings) - 1):
    for i in range(N):
        bmk.faces.new((rings[j][i], rings[j][(i + 1) % N], rings[j + 1][(i + 1) % N], rings[j + 1][i]))
ctr_ = bmk.verts.new(sum((v.co for v in rings[-1]), Vector()) / len(rings[-1]) + Vector((0, 0, 0.004)))
for i in range(N): bmk.faces.new((rings[-1][i], rings[-1][(i + 1) % N], ctr_))       # a closed crown (fan), no open n-gon
mek = bpy.data.meshes.new("Sol.kepi"); bmk.to_mesh(mek); bmk.free()
KEPI = bpy.data.objects.new("Sol.kepi", mek); sc.collection.objects.link(KEPI)
mek.materials.append(fabric("K_Kepi", (0.012, 0.018, 0.075), scale=700, bump=0.2))
so = KEPI.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.004; so.offset = 1.0
sdk = KEPI.modifiers.new("subd", 'SUBSURF'); sdk.levels = 1; sdk.render_levels = 2
for p in mek.polygons: p.use_smooth = True
# visor (black leather) and chin strap band
bpy.ops.mesh.primitive_cylinder_add(radius=1.0, depth=0.004, vertices=32, location=(0, 0, 0))
VIS = bpy.context.active_object; VIS.name = "Sol.kepiVisor"
bmv = bmesh.new(); bmv.from_mesh(VIS.data)
bmesh.ops.delete(bmv, geom=[v for v in bmv.verts if v.co.y > -0.25], context='VERTS'); bmv.to_mesh(VIS.data); bmv.free()
VIS.scale = (rx * 0.95, 0.055, 1); VIS.location = (cx, cy - ry + 0.045, z0 + 0.004); VIS.rotation_euler = (R_(-16), 0, 0)
VIS.data.materials.append(mat("M_Visor", (0.01, 0.01, 0.012), rough=0.25, coat=0.6))
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bpy.ops.mesh.primitive_cylinder_add(radius=1.0, depth=0.012, vertices=48, location=(cx, cy, z0 + 0.008))
BAND = bpy.context.active_object; BAND.name = "Sol.kepiBand"; BAND.scale = (rx + 0.003, ry + 0.003, 1); bpy.ops.object.transform_apply(scale=True)
BAND.data.materials.append(mat("M_KepiBand", (0.02, 0.02, 0.025), rough=0.4))
bpy.ops.object.select_all(action='DESELECT')
for o_ in (KEPI, VIS, BAND): o_.select_set(True)
bpy.context.view_layer.objects.active = KEPI; bpy.ops.object.join(); KEPI = bpy.context.active_object; KEPI.name = "Sol.kepi"
ck = KEPI.constraints.new('CHILD_OF'); ck.target = SOL; ck.subtarget = "head"
bpy.context.view_layer.update(); ck.inverse_matrix = (SOL.matrix_world @ SOL.pose.bones["head"].matrix).inverted()
to_col(KEPI, C_CHAR)
# the hair under the cap is masked while he wears it (the old man has his full hair; stage B keys the mask off)
hvg = hair_.vertex_groups.new(name="under_kepi")
hvg.add([v.index for v in hair_.data.vertices if (hair_.matrix_world @ v.co).z > z0 + 0.012], 1.0, 'REPLACE')
hm = hair_.modifiers.new("kepi_mask", 'MASK'); hm.vertex_group = "under_kepi"; hm.invert_vertex_group = True

# ---- bruises on the soldier's skin (a colour attribute painted from the eye positions; plum, clean, no wound)
me = SB.data
eL = SOL.data.bones["eye.L"].head_local; eR = SOL.data.bones["eye.R"].head_local
att = me.color_attributes.new("bruise", 'FLOAT_COLOR', 'POINT')
for v in me.vertices:
    co = v.co
    def w_(e, rx, rz, front):
        if co.y > e.y + 0.03: return 0.0
        dx = (co.x - e.x) / rx; dz = (co.z - e.z - 0.002) / rz
        d = math.sqrt(dx * dx + dz * dz)
        return max(0.0, min(1.0, (1.0 - d) * 2.2)) * front
    wr = w_(eR, 0.030, 0.024, 1.0)          # the lost (right) eye: full bruise
    wl = w_(eL, 0.022, 0.017, 0.35)         # the swollen (left) eye
    att.data[v.index].color = (wr, wl, 0.0, 1.0)
gnode = [n for n in SB.data.materials[0].node_tree.nodes if n.type == 'GROUP'][0]; gt = gnode.node_tree
dt = gt.nodes["DiffuseTexture"]
an = gt.nodes.new("ShaderNodeAttribute"); an.attribute_name = "bruise"; an.attribute_type = 'GEOMETRY'
sp = gt.nodes.new("ShaderNodeSeparateColor")
gt.links.new(an.outputs["Color"], sp.inputs["Color"])
addn = gt.nodes.new("ShaderNodeMath"); addn.operation = 'ADD'; addn.use_clamp = True
gt.links.new(sp.outputs["Red"], addn.inputs[0]); gt.links.new(sp.outputs["Green"], addn.inputs[1])
amt = gt.nodes.new("ShaderNodeMath"); amt.operation = 'MULTIPLY'; amt.name = "BRUISE_AMT"; amt.inputs[1].default_value = 0.85
gt.links.new(addn.outputs[0], amt.inputs[0])
bm_ = gt.nodes.new("ShaderNodeMix"); bm_.data_type = 'RGBA'; bm_.blend_type = 'MULTIPLY'; bm_.name = "BRUISE_MIX"
bm_.inputs["B"].default_value = (0.55, 0.22, 0.42, 1)
outs = list(dt.outputs["Color"].links)
gt.links.new(dt.outputs["Color"], bm_.inputs["A"]); gt.links.new(amt.outputs[0], bm_.inputs["Factor"])
for lk in outs: gt.links.new(bm_.outputs["Result"], lk.to_socket)

# ---- the forehead scar decal (healed, bullet-shaped, tasteful): a small oval plane conformed to the forehead, bone-parented
hd_ = SOL.data.bones["head"]
ez = (eL.z + eR.z) / 2
bpy.ops.mesh.primitive_grid_add(x_subdivisions=10, y_subdivisions=10, size=1, location=(0, 0, 0), rotation=(R_(90), 0, 0))
SC_ = bpy.context.active_object; SC_.name = "Sol.scar"
SC_.scale = (0.016, 0.024, 1); bpy.ops.object.transform_apply(scale=True)
SC_.location = (0.0, -0.3, ez + 0.043)
bpy.ops.object.transform_apply(location=True)
bvh_src = [SB]
from mathutils.bvhtree import BVHTree
dg = bpy.context.evaluated_depsgraph_get()
bme = bmesh.new(); bme.from_mesh(SB.data); bvh = BVHTree.FromBMesh(bme)
for v in SC_.data.vertices:
    hit = bvh.ray_cast(Vector((v.co.x, -0.3, v.co.z)), Vector((0, 1, 0)), 1.0)
    if hit[0] is not None: v.co = hit[0] + hit[1] * 0.0007
bme.free()
ms = bpy.data.materials.new("M_Scar"); ms.use_nodes = True; nt = ms.node_tree
p_ = nt.nodes["Principled BSDF"]
tc = nt.nodes.new("ShaderNodeTexCoord"); gr = nt.nodes.new("ShaderNodeTexGradient"); gr.gradient_type = 'SPHERICAL'
mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Location"].default_value = (-0.5, -0.5, 0); mp.inputs["Scale"].default_value = (2.0, 2.0, 1)
nt.links.new(tc.outputs["UV"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], gr.inputs["Vector"])
cr = nt.nodes.new("ShaderNodeValToRGB")
cr.color_ramp.elements[0].position = 0.0; cr.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 0.0)
cr.color_ramp.elements[1].position = 1.0; cr.color_ramp.elements[1].color = (0.10, 0.02, 0.03, 1.0)
e_ = cr.color_ramp.elements.new(0.30); e_.color = (0.80, 0.42, 0.40, 1.0)
e_ = cr.color_ramp.elements.new(0.62); e_.color = (0.62, 0.22, 0.24, 1.0)
e_ = cr.color_ramp.elements.new(0.12); e_.color = (0.85, 0.55, 0.50, 0.0)
nt.links.new(gr.outputs["Fac"], cr.inputs["Fac"])
nt.links.new(cr.outputs["Color"], p_.inputs["Base Color"]); nt.links.new(cr.outputs["Alpha"], p_.inputs["Alpha"])
p_.inputs["Roughness"].default_value = 0.45
bpn = nt.nodes.new("ShaderNodeBump"); bpn.inputs["Strength"].default_value = 0.6; bpn.invert = True
nt.links.new(gr.outputs["Fac"], bpn.inputs["Height"]); nt.links.new(bpn.outputs["Normal"], p_.inputs["Normal"])
SC_.data.materials.append(ms)
for p in SC_.data.polygons: p.use_smooth = True
cst = SC_.constraints.new('CHILD_OF'); cst.target = SOL; cst.subtarget = "head"
bpy.context.view_layer.update()
cst.inverse_matrix = (SOL.matrix_world @ SOL.pose.bones["head"].matrix).inverted()
to_col(SC_, C_CHAR)
SC_.hide_render = True; SC_.hide_viewport = True     # shown in stage B for the ending only
SC_.visible_shadow = False

# ================================================================== shared materials
M_BONE = mat("M_Bone", (0.95, 0.86, 0.66), rough=0.38, coat=0.4, sss=0.05)
M_BONECUT = mat("M_BoneCut", (0.92, 0.70, 0.52), rough=0.6)
M_BRAIN = mat("M_Brain", (0.95, 0.42, 0.50), rough=0.35, coat=0.5, sss=0.1)
M_BRAINCUT = noisy("M_BrainCut", (0.86, 0.36, 0.42), (0.95, 0.62, 0.62), scale=45, rough=0.35, bump=0.2)
_nt = M_BRAINCUT.node_tree; _p = _nt.nodes["Principled BSDF"]; _src = _p.inputs["Base Color"].links[0].from_socket
_tc = _nt.nodes.new("ShaderNodeTexCoord"); _wv = _nt.nodes.new("ShaderNodeTexWave"); _wv.wave_type = 'RINGS'
_wv.inputs["Scale"].default_value = 18.0; _wv.inputs["Distortion"].default_value = 14.0; _wv.inputs["Detail"].default_value = 3.0
_nt.links.new(_tc.outputs["Object"], _wv.inputs["Vector"])
_cr = _nt.nodes.new("ShaderNodeValToRGB"); _cr.color_ramp.elements[0].position = 0.62; _cr.color_ramp.elements[1].position = 0.80
_mx = _nt.nodes.new("ShaderNodeMix"); _mx.data_type = 'RGBA'; _mx.inputs["B"].default_value = (0.70, 0.30, 0.38, 1)
_nt.links.new(_wv.outputs["Fac"], _cr.inputs["Fac"]); _nt.links.new(_cr.outputs["Color"], _mx.inputs["Factor"])
_nt.links.new(_src, _mx.inputs["A"]); _nt.links.new(_mx.outputs["Result"], _p.inputs["Base Color"])
M_LEAD = mat("M_Lead", (0.42, 0.44, 0.50), rough=0.28, metal=1.0)
M_SCLERA = mat("M_Sclera", (0.95, 0.95, 0.96), rough=0.15, coat=1.0)
M_HOT = emis("M_Hot", (1.0, 0.30, 0.05), 0.0)
M_CRACK = emis("M_Crack", (1.0, 0.45, 0.08), 0.0)
M_TRACK = emis("M_Track", (1.0, 0.06, 0.03), 0.0)
M_CANVAS = fabric("M_Canvas", (0.78, 0.55, 0.26), scale=600, bump=0.3)
M_CANVAS_IN = fabric("M_CanvasIn", (0.85, 0.52, 0.20), scale=600, bump=0.3)
M_WOOD = woodmat("M_Wood", (0.42, 0.20, 0.07), (0.28, 0.12, 0.04))
M_CRATE = woodmat("M_CrateGreen", (0.05, 0.26, 0.12), (0.03, 0.18, 0.08), scale=4.0, rough=0.6)
M_IRON = mat("M_Iron", (0.05, 0.05, 0.06), rough=0.35, metal=1.0)
M_STEEL = mat("M_Steel", (0.78, 0.80, 0.84), rough=0.22, metal=1.0)
M_GROUND = noisy("M_Ground", (0.04, 0.10, 0.03), (0.10, 0.08, 0.04), scale=3.0, rough=0.9, bump=0.4)
M_LAMP = emis("M_LampGlow", (1.0, 0.70, 0.35), 18.0)

# ================================================================== the bullet (Minie ball, lathe), local +Y = flight direction
def minie(name, s=1.0):
    prof = [(0.0, 0.0), (0.0045, 0.0), (0.0072, 0.0004), (0.0073, 0.0025), (0.0066, 0.0031), (0.0073, 0.0037), (0.0073, 0.0057),
            (0.0066, 0.0063), (0.0073, 0.0069), (0.0073, 0.0089), (0.0066, 0.0095), (0.0072, 0.0101), (0.0071, 0.0125),
            (0.0064, 0.0160), (0.0050, 0.0195), (0.0030, 0.0222), (0.0010, 0.0236), (0.0, 0.0239)]
    bm = bmesh.new(); N = 40; rings = []
    for i in range(N):
        a_ = 2 * math.pi * i / N
        rings.append([bm.verts.new((r * math.cos(a_) * s, z * s, r * math.sin(a_) * s)) for r, z in prof])
    for i in range(N):
        A, B = rings[i], rings[(i + 1) % N]
        for j in range(len(prof) - 1):
            try: bm.faces.new((A[j], B[j], B[j + 1], A[j + 1]))
            except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    for p in me.polygons: p.use_smooth = True
    me.materials.append(M_LEAD)
    o.data.transform(Matrix.Translation((0, -0.012 * s, 0)))      # origin at the bullet's centre
    return o

# ================================================================== XRAY island: skull + brain cutaway, eyes, bullet, dome
def imp_join(path, name, keep=None):
    ms_ = imp_raw(path)
    if keep:
        drop = [o for o in ms_ if not keep(o)]; ms_ = [o for o in ms_ if keep(o)]
        for o in drop: bpy.data.objects.remove(o, do_unlink=True)
    o = join(ms_, name); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return o
SKULL = imp_join(os.path.join(GLB, "skull.glb"), "XR_Skull")
SKULL.data.transform(Matrix.Scale(0.0113, 4))
SKULL.data.materials.clear(); SKULL.data.materials.append(M_BONE)
for p in SKULL.data.polygons: p.use_smooth = True
mn, mx_ = vbb(SKULL); print("SKULL bbox", tuple(round(x, 3) for x in mn), tuple(round(x, 3) for x in mx_))
CUTZ = 0.088      # the cutaway plane (skull-local, above the brow ridge)
# skull: probe the front surface, then remove the cap (bisect), then solidify inward for bone thickness with a cut-bone rim
bmp = bmesh.new(); bmp.from_mesh(SKULL.data); bmesh.ops.triangulate(bmp, faces=bmp.faces[:]); bvp = BVHTree.FromBMesh(bmp)
for z in (0.10, 0.08, 0.06, 0.05, 0.04, 0.03, 0.02, 0.01, 0.0, -0.01, -0.03):
    row = []
    for x in (-0.06, -0.05, -0.04, -0.032, -0.02, 0.0):
        h = bvp.ray_cast(Vector((x, -0.4, z)), Vector((0, 1, 0)), 1.0); row.append(round(h[0].y, 3) if h[0] is not None else None)
    print("PROBE z", z, row)
bmp.free()
bm = bmesh.new(); bm.from_mesh(SKULL.data)
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=Vector((0, 0, CUTZ)), plane_no=Vector((0, 0, 1)), dist=1e-6, clear_outer=True)
bm.to_mesh(SKULL.data); bm.free()
SKULL.data.materials.append(M_BONECUT)
# a flat cut-bone rim: extrude the cut edge 5 mm inward (toward the skull's vertical axis) on the cut plane
bm = bmesh.new(); bm.from_mesh(SKULL.data)
bnd = [e for e in bm.edges if e.is_boundary and all(abs(v.co.z - CUTZ) < 1e-4 for v in e.verts)]
ext = bmesh.ops.extrude_edge_only(bm, edges=bnd)
for v in [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]:
    d = Vector((-v.co.x, 0.01 - v.co.y, 0)); 
    if d.length > 1e-6: v.co += d.normalized() * 0.005
for f in [g for g in ext["geom"] if isinstance(g, bmesh.types.BMFace)]: f.material_index = 1
print("SKULL rim edges", len(bnd))
bm.to_mesh(SKULL.data); bm.free()
bpy.context.view_layer.objects.active = SKULL

# brain: the cortex + cerebellum + stem, scaled into the cranial cavity, cut on the same plane
BRAIN = imp_join(os.path.join(GLB, "brain.glb"), "XR_Brain", keep=lambda o: any(k in o.name for k in ("BRAIN_LOW", "cerebellum", "BRAIN_STEM")))
bmn, bmx = vbb(BRAIN); bc = (bmn + bmx) / 2; bd = bmx - bmn
print("BRAIN raw bbox", tuple(round(x, 4) for x in bd))
BRAIN.data.transform(Matrix.Translation(-bc))
# fit: width 0.118, the long axis front-back
long_ax = max(range(3), key=lambda i: bd[i])
if long_ax == 0: BRAIN.data.transform(Matrix.Rotation(R_(90), 4, 'Z'))
bmn, bmx = vbb(BRAIN); bd = bmx - bmn
BRAIN.data.transform(Matrix.Scale(0.118 / bd.x, 4))
bmn, bmx = vbb(BRAIN); print("BRAIN fitted", tuple(round(x, 3) for x in (bmx - bmn)))
BRAIN.location = (0, 0.010, CUTZ - 0.035)
bpy.ops.object.select_all(action='DESELECT'); BRAIN.select_set(True); bpy.context.view_layer.objects.active = BRAIN
bpy.ops.object.transform_apply(location=True)
BRAIN.data.materials.clear(); BRAIN.data.materials.append(M_BRAIN)
rm = BRAIN.modifiers.new("remesh", 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = 0.0009; rm.adaptivity = 0.0
bpy.context.view_layer.objects.active = BRAIN; bpy.ops.object.modifier_apply(modifier="remesh")
print("BRAIN remeshed faces", len(BRAIN.data.polygons))
BRAIN.data.materials.clear(); BRAIN.data.materials.append(M_BRAIN); BRAIN.data.materials.append(M_BRAINCUT)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.01, CUTZ - 0.002 + 0.25)); CUT2 = bpy.context.active_object; CUT2.name = "XR_CutterBrain"
CUT2.scale = (0.5, 0.5, 0.5); CUT2.data.materials.append(M_BRAINCUT)
bo = BRAIN.modifiers.new("cap", 'BOOLEAN'); bo.operation = 'DIFFERENCE'; bo.object = CUT2; bo.solver = 'EXACT'
try: bo.material_mode = 'TRANSFER'
except Exception: pass
bpy.context.view_layer.objects.active = BRAIN; bpy.ops.object.modifier_apply(modifier="cap")
bpy.data.objects.remove(CUT2, do_unlink=True)
for p in BRAIN.data.polygons:
    p.use_smooth = True
    if abs(p.normal.z - 1.0) < 1e-3 and abs(p.center.z - (CUTZ - 0.002)) < 2e-4: p.material_index = 1; p.use_smooth = False
zs_ = [v.co.z for v in BRAIN.data.vertices]; print("BRAIN cut zmax", round(max(zs_), 4))
CAP = BRAIN
print("BRAIN cap faces", sum(1 for p in BRAIN.data.polygons if p.material_index == 1))
# eyeballs: white sclera, blue iris, black pupil (procedural, glossy), in front of the orbits; local -Y = gaze
def eyeball(name, x):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0125, segments=32, ring_count=16, location=(0, 0, 0))
    o = bpy.context.active_object; o.name = name
    m = bpy.data.materials.new("M_" + name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); se = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], se.inputs[0])
    mm = nt.nodes.new("ShaderNodeMath"); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = -80.0
    nt.links.new(se.outputs["Y"], mm.inputs[0])
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'EASE'
    cr.color_ramp.elements[0].position = 0.80; cr.color_ramp.elements[0].color = (0.95, 0.95, 0.96, 1)
    cr.color_ramp.elements[1].position = 0.86; cr.color_ramp.elements[1].color = (0.06, 0.30, 0.75, 1)
    e_ = cr.color_ramp.elements.new(0.955); e_.color = (0.10, 0.45, 0.95, 1)
    e_ = cr.color_ramp.elements.new(0.965); e_.color = (0.01, 0.01, 0.01, 1)
    nt.links.new(mm.outputs[0], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.12; p.inputs["Coat Weight"].default_value = 1.0
    o.data.materials.append(m); bpy.ops.object.shade_smooth()
    o.location = (x, -0.062, 0.042)
    return o
EYE_R = eyeball("XR_EyeR", -0.032); EYE_L = eyeball("XR_EyeL", 0.032)
for e_ in (EYE_R, EYE_L): e_.location.y = -0.050; e_.location.z = 0.040
# island root: everything parented to one empty so the skull can recoil (stage B keys XR_Root)
XR = bpy.data.objects.new("XR_Root", None); C_XRAY.objects.link(XR); XR.location = (XX, 0, SKZ)
# a faint rim-lit ghost of HIS head round the skull (his own face mesh, rest pose, fresnel glow only, no solid fill)
gh = SB.copy(); gh.data = SB.data.copy(); gh.name = "XR_GhostHead"; sc.collection.objects.link(gh)
for md in list(gh.modifiers): gh.modifiers.remove(md)
gh.parent = None; gh.matrix_world = Matrix.Identity(4)
for vg in list(gh.vertex_groups): pass
if gh.data.shape_keys: gh.shape_key_clear()
bmg = bmesh.new(); bmg.from_mesh(gh.data)
_dl = bmg.verts.layers.deform.active
_hg = SB.vertex_groups['HelperGeometry'].index; _jc = SB.vertex_groups['JointCubes'].index
neckz = SOL.data.bones["neck02"].head_local.z
bmesh.ops.delete(bmg, geom=[v for v in bmg.verts if v.co.z < neckz + 0.02 or v[_dl].get(_hg, 0) > 0.5 or v[_dl].get(_jc, 0) > 0.5], context='VERTS')
bmg.to_mesh(gh.data); bmg.free()
eyeC = (SOL.data.bones["eye.L"].head_local + SOL.data.bones["eye.R"].head_local) / 2
gh.data.transform(Matrix.Translation(Vector((0, -0.050, 0.040)) - eyeC))
mgh = bpy.data.materials.new("M_GhostHead"); mgh.use_nodes = True; nt = mgh.node_tree
for n_ in list(nt.nodes):
    if n_.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n_)
lw_ = nt.nodes.new("ShaderNodeLayerWeight"); lw_.inputs["Blend"].default_value = 0.12
pw_ = nt.nodes.new("ShaderNodeMath"); pw_.operation = 'POWER'; pw_.inputs[1].default_value = 5.0
em_ = nt.nodes.new("ShaderNodeEmission"); em_.inputs["Color"].default_value = (0.35, 0.80, 1.0, 1); em_.inputs["Strength"].default_value = 0.5; em_.name = "GhostEmit"
tr_ = nt.nodes.new("ShaderNodeBsdfTransparent"); mx_ = nt.nodes.new("ShaderNodeMixShader")
nt.links.new(lw_.outputs["Fresnel"], pw_.inputs[0]); nt.links.new(pw_.outputs[0], mx_.inputs["Fac"])
nt.links.new(tr_.outputs[0], mx_.inputs[1]); nt.links.new(em_.outputs[0], mx_.inputs[2]); nt.links.new(mx_.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
gh.data.materials.clear(); gh.data.materials.append(mgh)
for p_ in gh.data.polygons: p_.material_index = 0
gh.visible_shadow = False; gh.visible_diffuse = False; gh.visible_glossy = False
for o in (SKULL, BRAIN, EYE_R, EYE_L, gh):
    to_col(o, C_XRAY); o.parent = XR
# measure the orbit fronts / cheekbone on the real skull mesh (raycasts from the front)
bm2 = bmesh.new(); bm2.from_mesh(SKULL.data); bmesh.ops.triangulate(bm2, faces=bm2.faces[:]); bv2 = BVHTree.FromBMesh(bm2)
def front_hit(x, z):
    h = bv2.ray_cast(Vector((x, -0.4, z)), Vector((0, 1, 0)), 1.0); return h[0]
for nm, x, z in (("orbitR", -0.032, 0.042), ("cheekR", -0.045, 0.005), ("brow", 0.0, 0.075)):
    print("SKULL hit", nm, front_hit(x, z))
ch_ = front_hit(-0.048, 0.013) or Vector((-0.048, -0.055, 0.013))
sc["XR_CHEEK"] = tuple(ch_)
bm2.free()
# bullets: the flying one (x-ray island) and the film copy lives in the texture
BUL = minie("XR_Bullet", 1.0); to_col(BUL, C_XRAY)
BUL.parent = None
# a heat trail behind the bullet (a thin emissive cone fading backwards), parented to the bullet
bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.0040, radius2=0.0004, depth=0.07, location=(0, 0, 0))
HG = bpy.context.active_object; HG.name = "XR_BulletGlow"
HG.data.transform(Matrix.Rotation(R_(90), 4, 'X')); HG.data.transform(Matrix.Translation((0, -0.012 - 0.035, 0)))
mg = bpy.data.materials.new("M_BulletGlow"); mg.use_nodes = True; nt = mg.node_tree
for n_ in list(nt.nodes):
    if n_.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n_)
em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (1.0, 0.42, 0.08, 1); em.name = "Emission"; em.inputs["Strength"].default_value = 0.0
tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mxs = nt.nodes.new("ShaderNodeMixShader")
tc = nt.nodes.new("ShaderNodeTexCoord"); se = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], se.inputs[0])
mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -0.10; mr.inputs["From Max"].default_value = -0.012
nt.links.new(se.outputs["Y"], mr.inputs["Value"])
pw = nt.nodes.new("ShaderNodeMath"); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.0; nt.links.new(mr.outputs["Result"], pw.inputs[0])
nt.links.new(pw.outputs[0], mxs.inputs["Fac"]); nt.links.new(tr.outputs[0], mxs.inputs[1]); nt.links.new(em.outputs[0], mxs.inputs[2])
nt.links.new(mxs.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
HG.data.materials.append(mg); HG.visible_shadow = False; HG.parent = BUL; to_col(HG, C_XRAY)
# bone chips (irregular shards) parked at the cheek; stage B throws them
CHIPS = []
for i in range(14):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.003 + 0.003 * random.random(), location=(0, 0, 0))
    o = bpy.context.active_object; o.name = "XR_Chip%02d" % i
    for v in o.data.vertices: v.co *= 0.6 + 0.8 * random.random()
    o.scale = (1.0, 0.25 + 0.15 * random.random(), 0.7)
    o.data.materials.append(M_BONE); to_col(o, C_XRAY); CHIPS.append(o)
    for p_ in o.data.polygons: p_.use_smooth = False
    o.hide_render = True; o.hide_viewport = True
# crack lines across the cheekbone and to the orbit (emissive curves on the bone surface, revealed in stage B)
bm3 = bmesh.new(); bm3.from_mesh(SKULL.data); bmesh.ops.triangulate(bm3, faces=bm3.faces[:]); bv3 = BVHTree.FromBMesh(bm3)
def on_bone(x, z):
    h = bv3.ray_cast(Vector((x, -0.4, z)), Vector((0, 1, 0)), 1.0)
    return (h[0] + h[1] * 0.0006) if h[0] is not None else None
CRACKS = []
for k, (dx, dz) in enumerate(((0.020, 0.030), (-0.022, 0.018), (0.012, -0.028), (-0.018, -0.022), (0.030, -0.004))):
    pts = []
    x0, z0 = ch_.x, ch_.z
    for j in range(7):
        u = j / 6.0
        x = x0 + dx * u + random.uniform(-0.002, 0.002) * (j > 0); z = z0 + dz * u + random.uniform(-0.002, 0.002) * (j > 0)
        p = on_bone(x, z)
        if p is None: break
        pts.append(p)
    if len(pts) < 3: continue
    cu = bpy.data.curves.new("XR_Crack%d" % k, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.0007; cu.bevel_resolution = 2
    sp_ = cu.splines.new('POLY'); sp_.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp_.points[i].co = (*p, 1)
    o = bpy.data.objects.new("XR_Crack%d" % k, cu); C_XRAY.objects.link(o); o.parent = XR
    cu.materials.append(M_CRACK); cu.bevel_factor_end = 0.0; CRACKS.append(o)
bm3.free()
# the red channel the bullet ploughs across the brain's cut face, front-right to the lodge point
bm4 = bmesh.new(); bm4.from_mesh(CAP.data); bmesh.ops.triangulate(bm4, faces=bm4.faces[:]); bv4 = BVHTree.FromBMesh(bm4)
def on_cut(x, y):
    h = bv4.ray_cast(Vector((x, y, 0.5)), Vector((0, 0, -1)), 1.0)
    return (h[0] + Vector((0, 0, 0.0004))) if h[0] is not None else None
tr_pts = []
for j in range(13):
    u = j / 12.0
    p = on_cut(-0.026 + 0.008 * u + 0.002 * math.sin(u * 7), -0.045 + 0.070 * u)
    if p: tr_pts.append(p)
LODGE = tr_pts[-1] if tr_pts else Vector((-0.02, 0.02, CUTZ - 0.002))
sc["XR_LODGE"] = tuple(LODGE); sc["XR_CUTZ"] = CUTZ
print("LODGE", LODGE, "track pts", len(tr_pts))
cu = bpy.data.curves.new("XR_Track", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.0028; cu.bevel_resolution = 3
sp_ = cu.splines.new('BEZIER'); sp_.bezier_points.add(len(tr_pts) - 1)
for i, p in enumerate(tr_pts):
    bp_ = sp_.bezier_points[i]; bp_.co = p; bp_.handle_left_type = bp_.handle_right_type = 'AUTO'
TRK = bpy.data.objects.new("XR_Track", cu); C_XRAY.objects.link(TRK); TRK.parent = XR
cu.materials.append(M_TRACK); cu.bevel_factor_end = 0.0
bm4.free()
# metal fragments (time-lapse) parked at the lodge point
FRAGS = []
for i in range(9):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.0016 + 0.001 * random.random(), location=(0, 0, 0))
    o = bpy.context.active_object; o.name = "XR_Frag%02d" % i
    for v in o.data.vertices: v.co *= 0.6 + 0.8 * random.random()
    o.data.materials.append(M_LEAD); to_col(o, C_XRAY); o.parent = XR; FRAGS.append(o)
    o.location = LODGE; o.hide_render = True; o.hide_viewport = True
# the x-ray dome: an inward emission sphere, bright cyan behind, deep blue at the edges, a soft grid
bpy.ops.mesh.primitive_uv_sphere_add(radius=6.0, segments=64, ring_count=32, location=(XX, 0, SKZ))
DOME = bpy.context.active_object; DOME.name = "XR_Dome"; DOME.visible_shadow = False
md_ = bpy.data.materials.new("M_XrayDome"); md_.use_nodes = True; nt = md_.node_tree
for n_ in list(nt.nodes):
    if n_.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n_)
tc = nt.nodes.new("ShaderNodeTexCoord"); se = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], se.inputs[0])
mz = nt.nodes.new("ShaderNodeMapRange"); mz.inputs["From Min"].default_value = -6; mz.inputs["From Max"].default_value = 6
nt.links.new(se.outputs["Z"], mz.inputs["Value"])
cr = nt.nodes.new("ShaderNodeValToRGB")
cr.color_ramp.elements[0].color = (0.002, 0.006, 0.025, 1); cr.color_ramp.elements[1].color = (0.03, 0.10, 0.22, 1)
e_ = cr.color_ramp.elements.new(0.5); e_.color = (0.01, 0.035, 0.10, 1)
nt.links.new(mz.outputs["Result"], cr.inputs["Fac"])
gw = nt.nodes.new("ShaderNodeTexWave"); gw.wave_type = 'BANDS'; gw.inputs["Scale"].default_value = 18.0
gw2 = nt.nodes.new("ShaderNodeTexWave"); gw2.wave_type = 'BANDS'; gw2.bands_direction = 'Z'; gw2.inputs["Scale"].default_value = 18.0
nt.links.new(tc.outputs["Object"], gw.inputs["Vector"]); nt.links.new(tc.outputs["Object"], gw2.inputs["Vector"])
gm = nt.nodes.new("ShaderNodeMath"); gm.operation = 'MAXIMUM'
nt.links.new(gw.outputs["Fac"], gm.inputs[0]); nt.links.new(gw2.outputs["Fac"], gm.inputs[1])
gp = nt.nodes.new("ShaderNodeMath"); gp.operation = 'POWER'; gp.inputs[1].default_value = 30.0
nt.links.new(gm.outputs[0], gp.inputs[0])
gs = nt.nodes.new("ShaderNodeMath"); gs.operation = 'MULTIPLY'; gs.inputs[1].default_value = 0.05
nt.links.new(gp.outputs[0], gs.inputs[0])
ad = nt.nodes.new("ShaderNodeMix"); ad.data_type = 'RGBA'; ad.blend_type = 'ADD'
nt.links.new(gs.outputs[0], ad.inputs["Factor"]); nt.links.new(cr.outputs["Color"], ad.inputs["A"]); ad.inputs["B"].default_value = (0.4, 0.9, 1.0, 1)
em = nt.nodes.new("ShaderNodeEmission"); em.name = "DomeEmit"; em.inputs["Strength"].default_value = 1.0
nt.links.new(ad.outputs["Result"], em.inputs["Color"]); nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
DOME.data.materials.append(md_); to_col(DOME, C_XRAY)
for p in DOME.data.polygons: p.use_smooth = True
# x-ray island lights: a cool key, a warm rim, a top light into the cranium
def area(name, loc, power, size, col_, target, shape='DISK', c=C_XRAY):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = power; ld.size = size; ld.color = col_; ld.shape = shape
    o = bpy.data.objects.new(name, ld); c.objects.link(o); o.location = loc
    d = Vector(target) - o.location; o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return o
T_ = (XX, 0, SKZ + 0.04)
area("XR_Key", (XX - 0.8, -1.0, SKZ + 0.7), 120, 1.0, (0.85, 0.95, 1.0), T_)
area("XR_Rim", (XX + 0.9, 0.8, SKZ + 0.5), 140, 0.8, (1.0, 0.75, 0.45), T_)
area("XR_Top", (XX, 0.0, SKZ + 1.2), 18, 0.6, (1.0, 0.95, 0.9), T_)
area("XR_Fill", (XX + 0.6, -1.2, SKZ - 0.2), 40, 1.2, (0.5, 0.8, 1.0), T_)

# ================================================================== FOREST
bpy.ops.mesh.primitive_plane_add(size=90, location=(0, -10, 0))
GND = bpy.context.active_object; GND.name = "FOR_Ground"; GND.data.materials.append(M_GROUND); to_col(GND, C_FOREST)
# pines: two CC-BY models, linked duplicates; clear path |x|<2.6 for y in -8..7 and the tent area
pine_src = imp_join(os.path.join(GLB, "pine.glb"), "FOR_PineSrcA")
mn, mx_ = vbb(pine_src); pine_src.data.transform(Matrix.Translation(Vector((-(mn.x + mx_.x) / 2, -(mn.y + mx_.y) / 2, -mn.z))))
pine_src.data.transform(Matrix.Scale(9.0 / (mx_.z - mn.z), 4))
soften(pine_src, rough_min=0.5)
for m in pine_src.data.materials: tint(m, (0.55, 0.85, 0.65))
to_col(pine_src, C_FOREST)
trees = []
cand = []
for i in range(900):
    x = random.uniform(-26, 26); y = random.uniform(-40, 24)
    if abs(x) < 2.8 and -9 < y < 6.5: continue
    if -3.6 < x < 3.6 and 4.5 < y < 13.8: continue
    if any((Vector((x, y)) - c_).length < 2.4 for c_ in cand): continue
    cand.append(Vector((x, y)))
for i, c_ in enumerate(cand[:150]):
    o = pine_src.copy(); o.name = "FOR_Pine%03d" % i; C_FOREST.objects.link(o)
    s_ = random.uniform(0.75, 1.25); o.location = (c_.x, c_.y, -0.05); o.scale = (s_, s_, s_ * random.uniform(0.9, 1.15))
    o.rotation_euler = (0, 0, random.uniform(0, 6.28)); trees.append(o)
pine_src.location = (3.4, -2.0, -0.05)
print("pines", len(trees))
# rocks/stumps along the path edges (low, smooth), fallen log
M_ROCK = noisy("M_Rock", (0.14, 0.15, 0.20), (0.22, 0.22, 0.28), scale=8, rough=0.7, bump=0.3)
for i in range(14):
    x = random.choice((-1, 1)) * random.uniform(2.9, 5.0); y = random.uniform(-9, 5)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=random.uniform(0.18, 0.42), location=(x, y, 0.02))
    o = bpy.context.active_object; o.name = "FOR_Rock%02d" % i; o.scale = (1.3, 1.0, 0.55)
    d_ = o.modifiers.new("d", 'DISPLACE'); tx = bpy.data.textures.new("rk%d" % i, 'CLOUDS'); tx.noise_scale = 0.25; d_.texture = tx; d_.strength = 0.08
    o.data.materials.append(M_ROCK); bpy.ops.object.shade_smooth(); to_col(o, C_FOREST)
# ground cover: low ferns made of curved blades around the path (instanced)
M_FERN = mat("M_Fern", (0.05, 0.28, 0.06), rough=0.6, sheen=0.2)
def fern():
    bm = bmesh.new()
    for k in range(7):
        a0 = 2 * math.pi * k / 7 + random.uniform(-0.2, 0.2); L = random.uniform(0.35, 0.6)
        prev = None
        for j in range(6):
            u = j / 5.0; r = L * u; z = 0.28 * math.sin(math.pi * u * 0.8) * (1 - 0.3 * u); w = 0.06 * math.sin(math.pi * u) + 0.005
            c0 = Vector((math.cos(a0) * r, math.sin(a0) * r, z)); sd = Vector((-math.sin(a0), math.cos(a0), 0)) * w
            v1 = bm.verts.new(c0 - sd); v2 = bm.verts.new(c0 + sd)
            if prev: bm.faces.new((prev[0], prev[1], v2, v1))
            prev = (v1, v2)
    me = bpy.data.meshes.new("fern"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("FOR_FernSrc", me); C_FOREST.objects.link(o); me.materials.append(M_FERN)
    so = o.modifiers.new("s", 'SOLIDIFY'); so.thickness = 0.004
    return o
FERN = fern(); FERN.location = (2.9, -5, 0)
for i in range(70):
    x = random.choice((-1, 1)) * random.uniform(1.9, 7.0); y = random.uniform(-14, 5.5)
    if -3.4 < x < 3.4 and y > 4.6: continue
    o = FERN.copy(); o.name = "FOR_Fern%02d" % i; C_FOREST.objects.link(o); o.location = (x, y, 0); s_ = random.uniform(0.8, 1.5)
    o.scale = (s_, s_, s_); o.rotation_euler = (0, 0, random.uniform(0, 6.28))
# moon + sky
sun = bpy.data.lights.new("FOR_Moon", 'SUN'); sun.energy = 0.55; sun.color = (0.55, 0.68, 1.0); sun.angle = R_(3)
so_ = bpy.data.objects.new("FOR_Moon", sun); C_FOREST.objects.link(so_); so_.rotation_euler = (R_(52), 0, R_(200))
w = bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True
wn = w.node_tree; bg = wn.nodes["Background"]
sky = wn.nodes.new("ShaderNodeTexGradient"); wtc = wn.nodes.new("ShaderNodeTexCoord"); wmp = wn.nodes.new("ShaderNodeMapping")
wmp.inputs["Rotation"].default_value = (0, R_(-90), 0)
wn.links.new(wtc.outputs["Generated"], wmp.inputs["Vector"]); wn.links.new(wmp.outputs["Vector"], sky.inputs["Vector"])
wcr = wn.nodes.new("ShaderNodeValToRGB"); wcr.color_ramp.elements[0].color = (0.10, 0.12, 0.42, 1); wcr.color_ramp.elements[1].color = (0.01, 0.02, 0.10, 1)
wn.links.new(sky.outputs["Fac"], wcr.inputs["Fac"]); wn.links.new(wcr.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 0.6
# explosions (stage B keys scale/strength): fireball + smoke + light, behind him
M_FIRE = emis("M_Fire", (1.0, 0.45, 0.06), 0.0)
M_SMOKE = mat("M_Smoke", (0.08, 0.07, 0.09), rough=1.0)
EXPL = []
for i, (x, y) in enumerate(((-5.0, -22.0), (6.0, -26.0), (-1.5, -30.0), (9.0, -19.0))):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1.0, location=(x, y, 1.5))
    fb = bpy.context.active_object; fb.name = "FX_Fireball%d" % i
    d_ = fb.modifiers.new("d", 'DISPLACE'); tx = bpy.data.textures.new("fb%d" % i, 'CLOUDS'); tx.noise_scale = 0.45; d_.texture = tx; d_.strength = 0.45
    mfi = M_FIRE.copy(); mfi.name = "M_Fire%d" % i; fb.data.materials.append(mfi); bpy.ops.object.shade_smooth(); to_col(fb, C_FX)
    fb.visible_shadow = False; fb.scale = (0.01, 0.01, 0.01)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0, location=(x, y, 2.5))
    sm = bpy.context.active_object; sm.name = "FX_Smoke%d" % i
    d_ = sm.modifiers.new("d", 'DISPLACE'); d_.texture = tx; d_.strength = 0.6
    sm.data.materials.append(M_SMOKE); bpy.ops.object.shade_smooth(); to_col(sm, C_FX); sm.scale = (0.01, 0.01, 0.01)
    ld = bpy.data.lights.new("FX_FireLight%d" % i, 'POINT'); ld.energy = 0.0; ld.color = (1.0, 0.5, 0.15); ld.shadow_soft_size = 1.5
    lo = bpy.data.objects.new("FX_FireLight%d" % i, ld); C_FX.objects.link(lo); lo.location = (x, y + 3, 3.0)
    EXPL.append((fb, sm, lo))
# flares (drifting lights in the sky) and tracers
FLARES = []
for i in range(3):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.12, location=(0, 0, 0)); fl = bpy.context.active_object; fl.name = "FX_Flare%d" % i
    fl.data.materials.append(emis("M_Flare%d" % i, (1.0, 0.85, 0.6), 0.0)); to_col(fl, C_FX); fl.visible_shadow = False
    ld = bpy.data.lights.new("FX_FlareL%d" % i, 'POINT'); ld.energy = 0.0; ld.color = (1.0, 0.82, 0.55); ld.shadow_soft_size = 0.3
    lo = bpy.data.objects.new("FX_FlareL%d" % i, ld); C_FX.objects.link(lo); lo.parent = fl
    FLARES.append(fl)
M_TRACER = emis("M_Tracer", (1.0, 0.55, 0.15), 30.0)
for i in range(6):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.025, depth=2.2, location=(0, 0, -50), rotation=(R_(90), 0, 0), vertices=8)
    o = bpy.context.active_object; o.name = "FX_Tracer%d" % i; o.data.materials.append(M_TRACER); to_col(o, C_FX); o.visible_shadow = False
# dirt clods (debris kicked by near blasts)
M_DIRT = mat("M_Dirt", (0.16, 0.10, 0.05), rough=0.95)
for i in range(24):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=random.uniform(0.03, 0.08), location=(0, 0, -50))
    o = bpy.context.active_object; o.name = "FX_Clod%02d" % i
    for v in o.data.vertices: v.co *= 0.6 + 0.8 * random.random()
    o.data.materials.append(M_DIRT); to_col(o, C_FX)

# ================================================================== TENT (field hospital)
TX0, TX1, TY0, TY1, WH, RH = -2.2, 2.2, 6.0, 12.0, 1.7, 3.0
DW, DH = 2.3, 2.25
def tent_mesh():
    bm = bmesh.new()
    def q(a_, b_, c_, d_): bm.faces.new([bm.verts.new(p) for p in (a_, b_, c_, d_)])
    def tri(a_, b_, c_): bm.faces.new([bm.verts.new(p) for p in (a_, b_, c_)])
    # side walls and roof slopes, subdivided for sag
    q((TX0, TY0, 0), (TX0, TY1, 0), (TX0, TY1, WH), (TX0, TY0, WH))
    q((TX1, TY1, 0), (TX1, TY0, 0), (TX1, TY0, WH), (TX1, TY1, WH))
    q((TX0, TY0, WH), (TX0, TY1, WH), (0, TY1, RH), (0, TY0, RH))
    q((0, TY0, RH), (0, TY1, RH), (TX1, TY1, WH), (TX1, TY0, WH))
    # back wall + gable
    q((TX1, TY1, 0), (TX0, TY1, 0), (TX0, TY1, WH), (TX1, TY1, WH)); tri((TX0, TY1, WH), (0, TY1, RH), (TX1, TY1, WH))
    # front wall with the door opening (|x| < DW/2, z < DH)
    hw = DW / 2
    q((TX0, TY0, 0), (-hw, TY0, 0), (-hw, TY0, WH), (TX0, TY0, WH))
    q((hw, TY0, 0), (TX1, TY0, 0), (TX1, TY0, WH), (hw, TY0, WH))
    q((-hw, TY0, WH), (hw, TY0, WH), (hw, TY0, DH), (-hw, TY0, DH))
    tri((TX0, TY0, WH), (-hw, TY0, WH), (0, TY0, RH)); tri((hw, TY0, WH), (TX1, TY0, WH), (0, TY0, RH))
    tri((-hw, TY0, WH), (hw, TY0, WH), (0, TY0, RH))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=6, use_grid_fill=True)
    me = bpy.data.meshes.new("TENT_Canvas"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("TENT_Canvas", me); C_TENT.objects.link(o)
    return o
TENT = tent_mesh()
# door hole: the front-wall triangle above the door must not cover the opening (the gable piece starts at WH > DH? no: DH 2.25 > WH)
for v in TENT.data.vertices:
    # sag between poles on the roof, slight billow on the walls
    if v.co.z > WH - 0.01 and abs(v.co.x) > 0.05:
        v.co.z -= 0.05 * math.sin(math.pi * (v.co.y - TY0) / (TY1 - TY0)) * math.sin(math.pi * abs(v.co.x) / 2.2)
TENT.data.materials.append(M_CANVAS)
so = TENT.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.012
TENT.data.materials.append(M_CANVAS_IN); so.material_offset = 1
tx = bpy.data.textures.new("canvasfold", 'CLOUDS'); tx.noise_scale = 0.35
d_ = TENT.modifiers.new("folds", 'DISPLACE'); d_.texture = tx; d_.strength = 0.03; d_.direction = 'NORMAL'
for p in TENT.data.polygons: p.use_smooth = True
# canvas glows warm from inside at night: a translucent layer
for m_ in (M_CANVAS,):
    nt = m_.node_tree; p_ = nt.nodes["Principled BSDF"]
    tl = nt.nodes.new("ShaderNodeBsdfTranslucent"); tl.inputs["Color"].default_value = (1.0, 0.62, 0.28, 1)
    mxs = nt.nodes.new("ShaderNodeMixShader"); mxs.inputs["Fac"].default_value = 0.35
    out = nt.nodes["Material Output"]
    nt.links.new(p_.outputs["BSDF"], mxs.inputs[1]); nt.links.new(tl.outputs["BSDF"], mxs.inputs[2]); nt.links.new(mxs.outputs[0], out.inputs["Surface"])
# rolled door flaps, ridge pole, back pole, guy ropes and pegs
for sx in (-1, 1):
    o = cyl("TENT_Flap", 0.09, DH - 0.1, (sx * (DW / 2 + 0.10), TY0 - 0.05, (DH - 0.1) / 2), M_CANVAS, verts=16)
    to_col(o, C_TENT)
to_col(cyl("TENT_Ridge", 0.04, TY1 - TY0 + 0.3, (0, (TY0 + TY1) / 2, RH - 0.05), M_WOOD, rot=(R_(90), 0, 0), verts=16), C_TENT)
to_col(cyl("TENT_PoleBack", 0.04, RH, (0, TY1 - 0.05, RH / 2), M_WOOD, verts=16), C_TENT)
M_ROPE = mat("M_Rope", (0.75, 0.62, 0.40), rough=0.9)
for sx in (-1, 1):
    for y in (TY0 + 0.6, (TY0 + TY1) / 2, TY1 - 0.6):
        a0 = Vector((sx * 2.2, y, WH)); b0 = Vector((sx * 3.5, y, 0.0)); d0 = b0 - a0
        o = cyl("TENT_Guy", 0.008, d0.length, (a0 + b0) / 2, M_ROPE, verts=6)
        o.rotation_euler = d0.to_track_quat('Z', 'Y').to_euler(); to_col(o, C_TENT)
        to_col(cyl("TENT_Peg", 0.02, 0.3, b0 + Vector((0, 0, 0.05)), M_WOOD, verts=8), C_TENT)
# floor: wooden boards inside the tent
M_BOARDS = woodmat("M_Boards", (0.45, 0.24, 0.10), (0.33, 0.16, 0.06), scale=0.9)
to_col(box("TENT_Floor", (TX1 - TX0 - 0.04, TY1 - TY0 - 0.04, 0.03), (0, (TY0 + TY1) / 2, 0.015), M_BOARDS, bevel=0), C_TENT)
FZ = 0.03
# lanterns (CC-BY) hanging from the ridge on short chains; light inside each
lan_src = imp_join(os.path.join(GLB, "lantern.glb"), "TENT_LanternSrc")
mn, mx_ = vbb(lan_src); lan_src.data.transform(Matrix.Translation(Vector((0, 0, -mx_.z))))      # origin at the hanging point
lan_src.data.transform(Matrix.Scale(0.42 / (mx_.z - mn.z), 4))
soften(lan_src)
for m in lan_src.data.materials:
    if "glow" in m.name.lower():
        p = m.node_tree.nodes.get("Principled BSDF")
        if p: p.inputs["Emission Color"].default_value = (1.0, 0.65, 0.3, 1); p.inputs["Emission Strength"].default_value = 25.0
LANTERNS = []
for i, (x, y) in enumerate(((0.0, 7.6), (0.0, 10.4))):
    piv = bpy.data.objects.new("TENT_LanternPivot%d" % i, None); C_TENT.objects.link(piv); piv.location = (x, y, RH - 0.10)
    ln = lan_src.copy(); ln.name = "TENT_Lantern%d" % i; C_TENT.objects.link(ln); ln.parent = piv; ln.location = (0, 0, -0.45)
    chn = cyl("TENT_Chain%d" % i, 0.004, 0.45, (0, 0, 0), M_IRON, verts=6); chn.parent = piv; chn.location = (0, 0, -0.225); to_col(chn, C_TENT)
    ld = bpy.data.lights.new("TENT_LanternL%d" % i, 'POINT'); ld.energy = 75.0; ld.color = (1.0, 0.68, 0.36); ld.shadow_soft_size = 0.06
    lo = bpy.data.objects.new("TENT_LanternL%d" % i, ld); C_TENT.objects.link(lo); lo.parent = piv; lo.location = (0, 0, -0.62)
    LANTERNS.append(piv)
lan_src.location = (0, -50, -10); lan_src.hide_render = True
# crates: the soldier's seat crate and the logo crate (dark green, stencilled DA KRAS FILMS in white)
def crate(name, sx_, sy_, sz_, loc, rotz, m=M_CRATE):
    parts = [box(name + "_B", (sx_, sy_, sz_), (0, 0, sz_ / 2), m, bevel=0.012)]
    for z in (0.06, sz_ - 0.06):
        parts.append(box(name + "_Band", (sx_ + 0.012, sy_ + 0.012, 0.045), (0, 0, z), M_WOOD, bevel=0.006))
    o = join(parts, name); o.location = loc; o.rotation_euler = (0, 0, R_(rotz)); to_col(o, C_TENT); return o
SEAT = crate("TENT_SeatCrate", 0.55, 0.40, 0.42, (-0.55, 9.0, FZ), 37)
sc["SEAT_TOP"] = FZ + 0.42; sc["SEAT_XY"] = (-0.55, 9.0)
LCR = crate("TENT_LogoCrate", 0.80, 0.50, 0.55, (1.00, 7.60, FZ), -41)
crate("TENT_Crate3", 0.60, 0.45, 0.40, (-1.75, 6.65, FZ), 12)
crate("TENT_Crate4", 0.50, 0.50, 0.50, (-1.75, 11.3, FZ), 5)
lg = bpy.data.images.load(LOGO_W); lg.name = "DaKrasFilms_logo_white"
lm = bpy.data.materials.new("M_LogoDecal"); lm.use_nodes = True; nt = lm.node_tree
pb_ = nt.nodes["Principled BSDF"]; ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = lg; ti.extension = 'CLIP'
nt.links.new(ti.outputs["Color"], pb_.inputs["Base Color"]); nt.links.new(ti.outputs["Alpha"], pb_.inputs["Alpha"])
pb_.inputs["Roughness"].default_value = 0.6
asp = lg.size[0] / max(1, lg.size[1])
LW_ = 0.62; LH_ = LW_ / asp
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0), rotation=(R_(90), 0, 0))
DEC = bpy.context.active_object; DEC.name = "TENT_CrateLogo"; DEC.scale = (LW_, LH_, 1); bpy.ops.object.transform_apply(scale=True)
DEC.data.materials.append(lm); to_col(DEC, C_TENT)
DEC.parent = LCR; DEC.location = (0.0, -0.25 - 0.0015, 0.30)
bpy.context.view_layer.update()
sc["LOGO_PT"] = tuple(DEC.matrix_world.translation)
print("LOGO at", tuple(round(v, 3) for v in DEC.matrix_world.translation))
# the cot (wood frame + canvas) along the west wall, a folded blanket
cot = [box("COT_Frame", (0.70, 1.90, 0.05), (0, 0, 0.42), M_WOOD, bevel=0.01),
       box("COT_Canvas", (0.62, 1.84, 0.03), (0, 0, 0.455), fabric("M_CotCanvas", (0.20, 0.30, 0.10), scale=500), bevel=0.01),
       box("COT_Blanket", (0.55, 0.45, 0.06), (0, 0.55, 0.50), fabric("M_Blanket", (0.55, 0.06, 0.05), scale=300, bump=0.4), bevel=0.02)]
for sx in (-1, 1):
    for sy in (-1, 1):
        cot.append(box("COT_Leg", (0.04, 0.04, 0.42), (sx * 0.31, sy * 0.88, 0.21), M_WOOD, bevel=0.004))
COT = join(cot, "TENT_Cot"); COT.location = (-1.65, 9.6, FZ); to_col(COT, C_TENT)
# the surgical tray on a stand (instruments lie in it, nobody touches them)
tr_ = [box("TR_Tray", (0.46, 0.32, 0.03), (0, 0, 0.95), M_STEEL, bevel=0.008), cyl("TR_Post", 0.015, 0.93, (0, 0, 0.47), M_IRON, verts=10),
       box("TR_Foot", (0.36, 0.36, 0.02), (0, 0, 0.01), M_IRON, bevel=0.004)]
for i in range(4):
    tr_.append(box("TR_Inst", (0.18, 0.012, 0.006), (-0.08 + 0.05 * i, 0.0, 0.972), M_STEEL, bevel=0.002, rot=(0, 0, R_(80 + 5 * i))))
TRAY = join(tr_, "TENT_Tray"); TRAY.location = (-1.38, 8.48, FZ); TRAY.rotation_euler = (0, 0, R_(30)); to_col(TRAY, C_TENT)
# the open surgical kit on the tray: a wooden case, its lid open, steel instruments in a velvet lining
kit = [box("KIT_Case", (0.34, 0.20, 0.05), (0, 0, 0.995), M_WOOD, bevel=0.004),
       box("KIT_Lining", (0.31, 0.17, 0.01), (0, 0, 1.017), mat("M_Velvet", (0.45, 0.02, 0.05), rough=0.9, sheen=0.5), bevel=0.002),
       box("KIT_Lid", (0.34, 0.012, 0.20), (0, 0.106, 1.115), M_WOOD, bevel=0.004)]
for i in range(5):
    kit.append(box("KIT_Inst", (0.22, 0.008, 0.006), (0.0, -0.06 + 0.03 * i, 1.026), M_STEEL, bevel=0.002))
    kit.append(cyl("KIT_InstHandle", 0.006, 0.06, (-0.10, -0.06 + 0.03 * i, 1.026), M_WOOD, rot=(0, R_(90), 0), verts=10))
KIT = join(kit, "TENT_Kit"); KIT.location = TRAY.location.copy(); KIT.rotation_euler = TRAY.rotation_euler.copy(); to_col(KIT, C_TENT)
# the doctor's candle: a brass chamberstick along local +X (stem grip at x=0.05), candle, flame + light
M_BRASS = mat("M_Brass", (0.85, 0.55, 0.15), rough=0.25, metal=1.0)
cs = [cyl("CS_Dish", 0.045, 0.008, (0.004, 0, 0), M_BRASS, rot=(0, R_(90), 0), verts=24),
      cyl("CS_Stem", 0.009, 0.09, (0.05, 0, 0), M_BRASS, rot=(0, R_(90), 0), verts=16),
      cyl("CS_Cup", 0.016, 0.02, (0.10, 0, 0), M_BRASS, rot=(0, R_(90), 0), verts=16),
      cyl("CS_Candle", 0.011, 0.09, (0.155, 0, 0), mat("M_Wax", (0.95, 0.90, 0.75), rough=0.5, sss=0.3), rot=(0, R_(90), 0), verts=16)]
CANDLE = join(cs, "TENT_Candle"); to_col(CANDLE, C_TENT)
bpy.ops.object.select_all(action='DESELECT'); CANDLE.select_set(True); bpy.context.view_layer.objects.active = CANDLE
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.008, segments=16, ring_count=8, location=(0.215, 0, 0))
FL_ = bpy.context.active_object; FL_.name = "TENT_CandleFlame"; FL_.scale = (1.9, 1.0, 1.0)
FL_.data.materials.append(emis("M_CandleFlame", (1.0, 0.62, 0.18), 30.0)); FL_.visible_shadow = False; FL_.parent = CANDLE; to_col(FL_, C_TENT)
ld = bpy.data.lights.new("TENT_CandleL", 'POINT'); ld.energy = 6.0; ld.color = (1.0, 0.62, 0.25); ld.shadow_soft_size = 0.02
lo = bpy.data.objects.new("TENT_CandleL", ld); C_TENT.objects.link(lo); lo.parent = CANDLE; lo.location = (0.24, 0, 0)
# dust motes (fall in stage B when the shell lands)
M_DUST = emis("M_Dust", (1.0, 0.8, 0.55), 1.5)
for i in range(40):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.006, location=(random.uniform(-1.8, 1.8), random.uniform(6.5, 11.5), RH - 0.3 - random.random() * 0.4))
    o = bpy.context.active_object; o.name = "TENT_Dust%02d" % i; o.data.materials.append(M_DUST); to_col(o, C_TENT); o.visible_shadow = False
# tent fill (warm, soft) so faces read, plus the door glow seen from outside
area("TENT_Fill", (-0.4, 7.0, 2.4), 90, 1.6, (1.0, 0.75, 0.5), (0.3, 9.6, 1.2), c=C_TENT)
area("TENT_Spill", (0.0, 6.3, 2.0), 0.0, 1.0, (1.0, 0.7, 0.4), (0.0, 3.0, 0.0), c=C_TENT)

# ================================================================== HOME island (30 years later)
HC = Vector((HX, 0.0, 0.0))
M_HWALL = noisy("M_HomeWall", (0.02, 0.30, 0.33), (0.04, 0.36, 0.38), scale=6, rough=0.7, bump=0.05)
M_HWAIN = woodmat("M_Wainscot", (0.30, 0.08, 0.05), (0.22, 0.05, 0.03), scale=2.5)
M_HFLOOR = woodmat("M_HomeFloor", (0.50, 0.24, 0.09), (0.36, 0.16, 0.05), scale=3.0)
M_RUG = noisy("M_Rug", (0.55, 0.08, 0.10), (0.75, 0.35, 0.06), scale=25, rough=0.9, bump=0.1)
to_col(box("HOME_Floor", (5.0, 5.0, 0.05), (HX, 0.5, -0.025), M_HFLOOR, bevel=0), C_HOME)
to_col(box("HOME_Rug", (2.4, 1.8, 0.01), (HX, 0.2, 0.005), M_RUG, bevel=0.005), C_HOME)
to_col(box("HOME_WallBack", (5.0, 0.1, 2.8), (HX, 2.6, 1.4), M_HWALL, bevel=0), C_HOME)
to_col(box("HOME_WallL", (0.1, 5.0, 2.8), (HX - 2.5, 0.5, 1.4), M_HWALL, bevel=0), C_HOME)
to_col(box("HOME_WallR", (0.1, 5.0, 2.8), (HX + 2.5, 0.5, 1.4), M_HWALL, bevel=0), C_HOME)
to_col(box("HOME_Ceil", (5.0, 5.0, 0.05), (HX, 0.5, 2.82), M_HWALL, bevel=0), C_HOME)
to_col(box("HOME_WainBack", (5.0, 0.04, 0.9), (HX, 2.53, 0.45), M_HWAIN, bevel=0.005), C_HOME)
# window in the back wall (left of the chair): frame + bright sky card behind it
WINX = HX - 1.15
to_col(box("HOME_WinFrame", (1.1, 0.12, 1.3), (WINX, 2.55, 1.65), M_WOOD, bevel=0.01), C_HOME)
M_WINSKY = emis("M_WinSky", (0.55, 0.80, 1.0), 3.0)
to_col(box("HOME_WinSky", (0.95, 0.02, 1.15), (WINX, 2.50, 1.65), M_WINSKY, bevel=0), C_HOME)
for dz in (-0.29, 0.0, 0.29):
    to_col(box("HOME_WinMullion", (0.95, 0.03, 0.03), (WINX, 2.48, 1.65 + dz), M_WOOD, bevel=0.003), C_HOME)
to_col(box("HOME_WinMullionV", (0.03, 0.03, 1.15), (WINX, 2.48, 1.65), M_WOOD, bevel=0.003), C_HOME)
WSUN = area("HOME_WinSun", (WINX + 0.3, 3.4, 2.4), 400, 1.0, (1.0, 0.85, 0.6), (HX, 0.4, 0.6), shape='SQUARE', c=C_HOME)
area("HOME_Fill", (HX + 1.2, -1.8, 2.2), 110, 1.6, (1.0, 0.85, 0.7), (HX, 0.7, 1.1), c=C_HOME)
area("HOME_Rim", (HX + 1.8, 2.0, 2.0), 80, 0.8, (0.6, 0.8, 1.0), (HX, 0.7, 1.2), c=C_HOME)
# armchair (CC-BY), deep red, facing -Y at the room centre
arm = imp_join(os.path.join(GLB, "armchair.glb"), "HOME_Armchair")
mn, mx_ = vbb(arm); arm.data.transform(Matrix.Translation(Vector((-(mn.x + mx_.x) / 2, -(mn.y + mx_.y) / 2, -mn.z))))
mn, mx_ = vbb(arm); d_ = mx_ - mn; print("ARMCHAIR raw dims", tuple(round(x, 3) for x in d_))
arm.data.transform(Matrix.Scale(1.05 / d_.z, 4))
mn, mx_ = vbb(arm); print("ARMCHAIR dims", tuple(round(x, 3) for x in (mx_ - mn)))
soften(arm)
_im = [n.image for m in arm.data.materials for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image]
M_ARM = fabric("M_Armchair", (0.70, 0.03, 0.06), scale=500, bump=0.2)
if _im:
    nt_ = M_ARM.node_tree; p_ = nt_.nodes["Principled BSDF"]
    ti_ = nt_.nodes.new("ShaderNodeTexImage"); ti_.image = _im[0]
    hs = nt_.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 0.0; hs.inputs['Value'].default_value = 2.0
    mx = nt_.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
    mx.inputs['B'].default_value = (0.70, 0.03, 0.06, 1)
    nt_.links.new(ti_.outputs["Color"], hs.inputs['Color']); nt_.links.new(hs.outputs['Color'], mx.inputs['A']); nt_.links.new(mx.outputs['Result'], p_.inputs["Base Color"])
arm.data.materials.clear(); arm.data.materials.append(M_ARM)
arm.location = (HX, 0.85, 0.0); to_col(arm, C_HOME)
sc["ARM_LOC"] = tuple(arm.location)
# side table with a lamp and a framed photograph
st = imp_join(os.path.join(GLB, "sidetable.glb"), "HOME_SideTable")
mn, mx_ = vbb(st); st.data.transform(Matrix.Translation(Vector((-(mn.x + mx_.x) / 2, -(mn.y + mx_.y) / 2, -mn.z))))
mn, mx_ = vbb(st); st.data.transform(Matrix.Scale(0.70 / (mx_.z - mn.z), 4)); soften(st)
st.location = (HX + 0.85, 0.95, 0); to_col(st, C_HOME)
mn, mx_ = vbb(st, world=True); ST_TOP = mx_.z
LMP = lan_src.copy(); LMP.name = "HOME_Lamp"; C_HOME.objects.link(LMP); LMP.hide_render = False
LMP.location = (HX + 0.80, 1.00, ST_TOP + 0.42 * 0.98)
pl = bpy.data.lights.new("HOME_LampL", 'POINT'); pl.energy = 40; pl.color = (1.0, 0.75, 0.45); pl.shadow_soft_size = 0.1
o_ = bpy.data.objects.new("HOME_LampL", pl); C_HOME.objects.link(o_); o_.location = LMP.location + Vector((0, 0, -0.20))

# ================================================================== look + fast render settings
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception:
    try: sc.view_settings.look = 'Punchy'
    except Exception: pass
sc.render.engine = 'CYCLES'
cy = sc.cycles
cy.samples = 24; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.05; cy.adaptive_min_samples = 8; cy.use_denoising = True
try: cy.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
cy.max_bounces = 4; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transmission_bounces = 4; cy.transparent_max_bounces = 8
cy.volume_bounces = 0; cy.caustics_reflective = False; cy.caustics_refractive = False
sc.render.use_persistent_data = True; sc.render.use_motion_blur = False
sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 1; cy.texture_limit_render = '2048'
import colorsys
for m_ in bpy.data.materials:
    if not m_.use_nodes or not m_.name.startswith("M_") or m_.name in ("M_Steel", "M_Iron", "M_Lead"): continue
    for n_ in m_.node_tree.nodes:
        if n_.type == 'BSDF_PRINCIPLED' and not n_.inputs["Base Color"].is_linked:
            r_, g_, b_, a_ = n_.inputs["Base Color"].default_value
            h_, l_, s__ = colorsys.rgb_to_hls(r_, g_, b_)
            if s__ > 0.05: n_.inputs["Base Color"].default_value = (*colorsys.hls_to_rgb(h_, l_, min(1.0, s__ * 1.2)), a_)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("BUILD_OK", OUT)
for r in (SOL, D1, D2):
    print("BONES", r.name, {n: tuple(round(x, 3) for x in r.data.bones[n].head_local) for n in ("root", "head", "eye.L", "eye.R", "foot.L", "wrist.L")})
