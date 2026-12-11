"""DaKras, the studio's main character: reusable MPFB asset (step 2, after make_textures.py).
    blender -b --factory-startup? NO - MPFB must be enabled, so run with the studio's normal user config:
    /opt/blender/blender-5.2.2-linux-x64/blender -b --python build_dakras.py -- <out.blend>

The film pipeline's own recipe (InsuranceLegs/PlaneDoorHandle lib_build.human), so he drops into any film:
  * MPFB 2 human, rig "default" (the rig anim_lib.make_human_ctrl and hand_poses.py are written for)
  * real CC0 MakeHuman garments: male_casualsuit06 (crew-neck tee + trousers) and shoes05 (sneakers), recoloured
  * hair short02 recoloured red; eyebrow001 dark brown; brown procedural eyes with the black-hole eye fix (LESSONS 3)
  * trimmed dark-brown beard + moustache: a painted mask on the skin plus a 1.2 mm skin-following shell that uses the
    same mask as alpha (no hair particles: fast to render, deforms with the rig and the face keys)
  * "DA KRAS FILMS" chest print (the studio logo, red) on the wearer's left chest via its own projected UV layer
  * hand limits (STYLE_ANIMATED) and a relaxed finger pose; shape keys HalfSmile / Smile (body + beard, driven)
Everything is in the collection "DaKras" (append that collection into a film). "DaKras_Stage" holds a lookdev camera,
lights and backdrop only for this file's own stills; do not append it into films."""
import bpy, bmesh, sys, os, math, json
import numpy as np
from mathutils import Vector, Matrix
from mathutils.geometry import barycentric_transform
from bl_ext.user_default.mpfb.services.humanservice import HumanService

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
TEX = os.path.join(PKG, "textures")
PIPE = os.path.join(PKG, "..", "..", "pipeline")
OUT = sys.argv[sys.argv.index("--") + 1]
exec(open(os.path.join(PIPE, "hand_poses.py")).read())        # add_hand_limits, apply_pose (studio hand library)

def lin(c):                                                     # sRGB 0..255 -> linear 0..1
    return tuple(((x / 255.0 + 0.055) / 1.055) ** 2.4 if x / 255.0 > 0.04045 else x / 255.0 / 12.92 for x in c)

HAIR_RED = lin((196, 58, 30))        # the reference: bright copper-red
BROW = lin((74, 44, 30))             # dark brown
BEARD = lin((46, 28, 18))            # dark-brown trimmed beard and moustache
SKIN_TINT = (0.96, 0.82, 0.64)       # young_caucasian_male -> warm light olive
IRIS = ([0.34, 0.14, 0.04, 1.0], [0.13, 0.05, 0.015, 1.0])   # warm brown (reads through the cornea)

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
sc = bpy.context.scene
sc.render.fps = 60; sc.render.fps_base = 1.0
sc.frame_start, sc.frame_end = 1, 1

# ================================================================== 1. the MPFB body with real garments
EYE = json.load(open("/root/.config/blender/5.2/extensions/user_default/mpfb/data/settings/eye_settings.default.json"))
info = HumanService._create_default_human_info_dict()
info["name"] = "DaKras"
info["phenotype"] = {"gender": 1.0, "age": 0.52, "muscle": 0.5, "weight": 0.4, "proportions": 0.6, "height": 0.55,
                     "cupsize": 0.5, "firmness": 0.5, "race": {"asian": 0.10, "caucasian": 0.80, "african": 0.10}}
info["rig"] = "default"
info["eyes"] = "high-poly/high-poly.mhclo"; info["eyebrows"] = "eyebrow001/eyebrow001.mhclo"
info["eyelashes"] = "eyelashes01/eyelashes01.mhclo"; info["teeth"] = "teeth_base/teeth_base.mhclo"
info["tongue"] = "tongue01/tongue01.mhclo"; HAIR = os.environ.get("DAKRAS_HAIR", "short02")
info["hair"] = "%s/%s.mhclo" % (HAIR, HAIR)
info["clothes"] = ["male_casualsuit06/male_casualsuit06.mhclo", "shoes05/shoes05.mhclo"]
es = dict(EYE); es["IrisMajorColor"], es["IrisMinorColor"] = IRIS
es["IrisSection4Color"] = [0.06, 0.028, 0.012, 1.0]                  # the iris rim: dark brown, not the default blue
info["eyes_material_settings"] = es
info["skin_mhmat"] = "young_caucasian_male/young_caucasian_male.mhmat"
info["skin_material_type"] = "ENHANCED_SSS"; info["eyes_material_type"] = "PROCEDURAL_EYES"
st = HumanService.get_default_deserialization_settings(); st["subdiv_levels"] = 1
HumanService.deserialize_from_dict(info, st)
RIG = bpy.data.objects["DaKras"]
BODY = bpy.data.objects["DaKras.body"]
PART = {c.name.split(".", 1)[1]: c for c in RIG.children if c.type == 'MESH'}
print("PARTS", sorted(PART))

# bake the phenotype shape keys (as the films do) so new face keys start from the final shape
bpy.ops.object.select_all(action='DESELECT'); BODY.select_set(True); bpy.context.view_layer.objects.active = BODY
if BODY.data.shape_keys:
    bpy.ops.object.shape_key_remove(all=True, apply_mix=True)

# ================================================================== 2. eyes (LESSONS 3: black-hole eyes)
def eye_fix(rig):
    for c in rig.children:
        if c.type != 'MESH': continue
        for m in c.data.materials:
            if not m or not m.use_nodes: continue
            nt = m.node_tree
            for p in [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED']:
                tw = p.inputs["Transmission Weight"].default_value
                if tw > 0.05 and not p.inputs["Transmission Weight"].is_linked:
                    p.inputs["Transmission Weight"].default_value = 0.0
                    outs = list(p.outputs["BSDF"].links)
                    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
                    mx.inputs["Fac"].default_value = min(0.9, tw)
                    nt.links.new(p.outputs["BSDF"], mx.inputs[1]); nt.links.new(tr.outputs["BSDF"], mx.inputs[2])
                    for lk in outs: nt.links.new(mx.outputs["Shader"], lk.to_socket)
def eye_group_fix():
    g = bpy.data.node_groups.get("EnhancedEye")
    if not g: return
    p = g.nodes["Principled BSDF"]; ti = p.inputs["Transmission Weight"]
    if ti.is_linked:
        src = ti.links[0].from_socket; g.links.remove(ti.links[0]); ti.default_value = 0.0
        outs = list(p.outputs["BSDF"].links)
        tr = g.nodes.new("ShaderNodeBsdfTransparent"); mx = g.nodes.new("ShaderNodeMixShader")
        mm = g.nodes.new("ShaderNodeMath"); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = 0.96
        g.links.new(src, mm.inputs[0]); g.links.new(mm.outputs[0], mx.inputs["Fac"])
        g.links.new(p.outputs["BSDF"], mx.inputs[1]); g.links.new(tr.outputs["BSDF"], mx.inputs[2])
        for lk in outs: g.links.new(mx.outputs["Shader"], lk.to_socket)
        print("EYEFIX group done")
eye_fix(RIG); eye_group_fix()

# ================================================================== 3. materials
def trees(nt, seen=None):
    """a node tree and every group tree inside it"""
    seen = seen if seen is not None else set()
    if nt is None or nt.name in seen: return
    seen.add(nt.name); yield nt
    for n in nt.nodes:
        if n.type == 'GROUP' and n.node_tree: yield from trees(n.node_tree, seen)

def diffuse_nodes(m):
    out = []
    for nt in trees(m.node_tree):
        for nd in nt.nodes:
            if nd.type == 'TEX_IMAGE' and nd.image and "diffuse" in nd.image.name.lower() and nd.outputs['Color'].links:
                out.append((nt, nd))
    return out

def tint(m, mult):
    for nt, nd in diffuse_nodes(m):
        for lk in list(nd.outputs['Color'].links):
            mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.label = "DaKras_tint"
            mx.inputs['Factor'].default_value = 1.0; mx.inputs['B'].default_value = (*mult, 1)
            nt.links.new(nd.outputs['Color'], mx.inputs['A']); nt.links.new(mx.outputs['Result'], lk.to_socket)

def img_mean_lum(im):
    px = np.empty(im.size[0] * im.size[1] * im.channels, np.float32); im.pixels.foreach_get(px)
    px = px.reshape(-1, im.channels)
    a = px[:, 3] if im.channels == 4 else np.ones(len(px), np.float32)
    l = px[:, :3] @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    return float(l[a > 0.5].mean()) if (a > 0.5).any() else float(l.mean())

def recolor(m, col, contrast=1.0):
    """hair-type recolour: keep the texture's strand luminance (and alpha), replace its hue with `col`"""
    nt = m.node_tree; p = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    tex = [n for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image and n.outputs['Color'].links][0]
    gain = 1.0 / max(img_mean_lum(tex.image), 1e-3)
    bw = nt.nodes.new('ShaderNodeRGBToBW'); mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    mul.inputs[1].default_value = gain
    pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = contrast
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.label = "DaKras_recolor"
    mx.inputs['Factor'].default_value = 1.0; mx.inputs['A'].default_value = (*col, 1)
    nt.links.new(tex.outputs['Color'], bw.inputs[0]); nt.links.new(bw.outputs[0], mul.inputs[0])
    nt.links.new(mul.outputs[0], pw.inputs[0]); nt.links.new(pw.outputs[0], mx.inputs['B'])
    nt.links.new(mx.outputs['Result'], p.inputs['Base Color'])
    return p

def load(name):
    im = bpy.data.images.load(os.path.join(TEX, name), check_existing=True); im.name = os.path.splitext(name)[0]
    return im

# skin: warm light olive, smooth (STYLE_ANIMATED: clean skin)
SKIN = BODY.data.materials[0]
tint(SKIN, SKIN_TINT)
# hair, brows
p = recolor(PART[HAIR].data.materials[0], HAIR_RED, contrast=0.75); p.inputs["Roughness"].default_value = 0.72
if "Coat Weight" in p.inputs: p.inputs["Coat Weight"].default_value = 0.0
p.inputs["Specular IOR Level"].default_value = 0.25
p = recolor(PART["eyebrow001"].data.materials[0], BROW); p.inputs["Roughness"].default_value = 0.6
for m in PART["eyelashes01"].data.materials: tint(m, (0.35, 0.3, 0.28))

# suit: our recoloured CC0 textures (white tee, red trousers, no third-party logos)
SUIT = PART["male_casualsuit06"]; SM = SUIT.data.materials[0]; SM.name = "DaKras_suit"
for nd in SM.node_tree.nodes:
    if nd.type == 'TEX_IMAGE' and nd.image:
        n = nd.image.name.lower()
        if "diffuse" in n: nd.image = load("DaKras_suit_diffuse.png")
        elif "normal" in n: nd.image = load("DaKras_suit_normal.png"); nd.image.colorspace_settings.name = 'Non-Color'
for nd in SM.node_tree.nodes:
    if nd.type == 'NORMAL_MAP': nd.inputs["Strength"].default_value = 0.4           # STYLE: bump/normal 0.3-0.4
    if nd.type == 'BSDF_PRINCIPLED':
        nd.inputs["Roughness"].default_value = 0.75
        if "Sheen Weight" in nd.inputs: nd.inputs["Sheen Weight"].default_value = 0.15

# shoes: plain white sneakers
SH = PART["shoes05"]; SH.data.materials[0].name = "DaKras_shoes"
for nd in SH.data.materials[0].node_tree.nodes:
    if nd.type == 'TEX_IMAGE' and nd.image and "diffuse" in nd.image.name.lower(): nd.image = load("DaKras_shoes_diffuse.png")
    if nd.type == 'BSDF_PRINCIPLED': nd.inputs["Roughness"].default_value = 0.5

# ================================================================== 4. chest print: projected UV layer "PrintUV"
# On the wearer's LEFT chest (+X; he faces -Y). 10 cm wide like the reference. Front-facing vertices get the
# projected UV; all others sit far outside 0..1 and the image (extension CLIP) is transparent there.
dg = bpy.context.evaluated_depsgraph_get()
PRINT_C = Vector((0.092, 0.0, 1.338)); PRINT_W = 0.100
pim = load("DaKras_print.png"); PRINT_H = PRINT_W * pim.size[1] / pim.size[0]
me = SUIT.data
puv = me.uv_layers.new(name="PrintUV"); main_uv = me.uv_layers[0].name
me.uv_layers.active = me.uv_layers[main_uv]
for i, uvl in enumerate(me.uv_layers): uvl.active_render = (uvl.name == main_uv)
nrm = [v.normal.copy() for v in me.vertices]
for poly in me.polygons:
    front = all(nrm[me.loops[li].vertex_index].y < -0.35 for li in poly.loop_indices)
    for li in poly.loop_indices:
        co = me.vertices[me.loops[li].vertex_index].co
        puv.data[li].uv = (((co.x - PRINT_C.x) / PRINT_W + 0.5, (co.z - PRINT_C.z) / PRINT_H + 0.5) if front else (-5.0, -5.0))
nt = SM.node_tree; pb = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
base_link = pb.inputs["Base Color"].links[0]
uvn = nt.nodes.new("ShaderNodeUVMap"); uvn.uv_map = "PrintUV"
ptx = nt.nodes.new("ShaderNodeTexImage"); ptx.image = pim; ptx.extension = 'CLIP'; ptx.interpolation = 'Cubic'
pmx = nt.nodes.new("ShaderNodeMix"); pmx.data_type = 'RGBA'; pmx.label = "DaKras_print"
nt.links.new(uvn.outputs["UV"], ptx.inputs["Vector"])
nt.links.new(base_link.from_socket, pmx.inputs["A"]); nt.links.new(ptx.outputs["Color"], pmx.inputs["B"])
nt.links.new(ptx.outputs["Alpha"], pmx.inputs["Factor"]); nt.links.new(pmx.outputs["Result"], pb.inputs["Base Color"])
print("PRINT placed at", tuple(PRINT_C), "size", PRINT_W, round(PRINT_H, 3))

# ================================================================== 5. face shape keys: Smile, HalfSmile
me = BODY.data
G = {g.name: g.index for g in BODY.vertex_groups}
def wgt(v, name):
    gi = G.get(name)
    return next((g.weight for g in v.groups if g.group == gi), 0.0) if gi is not None else 0.0
helper = np.array([wgt(v, "HelperGeometry") > 0.5 for v in me.vertices])
CO = np.array([v.co[:] for v in me.vertices], np.float32)     # rest (keys baked), object space = world (rig at origin)
lips_idx = [i for i, v in enumerate(me.vertices) if wgt(v, "lips") > 0.3 and not helper[i]]
LP = CO[lips_idx]
corner_L = LP[np.argmax(LP[:, 0])]; corner_R = LP[np.argmin(LP[:, 0])]
print("MOUTH corners", corner_L.round(3), corner_R.round(3))
if not me.shape_keys: BODY.shape_key_add(name="Basis", from_mix=False)
def smile_key(name, sides):
    k = BODY.shape_key_add(name=name, from_mix=False)
    d = np.zeros_like(CO)
    for c, sx in sides:
        r = np.linalg.norm(CO - c, axis=1)
        w = np.clip(1.0 - r / 0.036, 0, 1) ** 2 * (3 - 2 * np.clip(1.0 - r / 0.036, 0, 1))   # smooth falloff
        w[helper] = 0
        d += w[:, None] * np.array([0.0024 * sx, 0.0016, 0.0050], np.float32)
        ch = c + np.array([0.012 * sx, 0.012, 0.024], np.float32)                         # the cheek above lifts a little
        r2 = np.linalg.norm(CO - ch, axis=1); w2 = np.clip(1.0 - r2 / 0.025, 0, 1) ** 2; w2[helper] = 0
        d += w2[:, None] * np.array([0.0, -0.0008, 0.0022], np.float32)
    flat = (CO + d).ravel(); k.data.foreach_set("co", flat); k.value = 0.0
    return k
smile_key("Smile", [(corner_L, 1.0), (corner_R, -1.0)])
HALF = smile_key("HalfSmile", [(corner_L, 1.0)])
HALF.value = 0.6                                               # his default: the confident half-smile (films may key it)

# ================================================================== 6. beard: vertex mask -> UV mask -> skin + shell
ax, y, z = np.abs(CO[:, 0]), CO[:, 1], CO[:, 2]
def ss(x, w):                                                   # smoothstep ramp of width w, 0 below 0
    t = np.clip(x / w, 0, 1); return t * t * (3 - 2 * t)
t = np.clip((-y - 0.06) / 0.075, 0, 1)                         # 0 at the ear front (sideburn) .. 1 at the mouth front
zmax = 1.672 - 0.045 * t                                        # cheek line: sideburn down to the mouth corners
zmax = np.where((ax < 0.033) & (y < -0.125), 1.632, zmax)       # moustache up to the nose base
zmin = 1.635 - 0.07 * np.clip((-y - 0.04) / 0.06, 0, 1)         # neckline: under the ear -> just under the jaw at the throat
mask = ss(zmax - z, 0.007) * ss(z - zmin, 0.010) * ss(-y - 0.058, 0.010) * (ax < 0.1) * (z > 1.50)
lips_w = np.array([wgt(v, "lips") for v in me.vertices], np.float32)
mask *= 1.0 - np.clip(lips_w * 2.0, 0, 1)
ears_w = np.array([wgt(v, "ears") for v in me.vertices], np.float32)
mask *= 1.0 - np.clip(ears_w * 3.0, 0, 1)
mask[helper] = 0
print("BEARD verts", int((mask > 0.05).sum()))

# rasterise the per-vertex mask into the body UV space
RES = 2048
uvl = me.uv_layers[0].data
mimg = np.zeros((RES, RES), np.float32)
me.calc_loop_triangles()
for tri in me.loop_triangles:
    mv = mask[list(tri.vertices)]
    if mv.max() < 0.01: continue
    uv01 = np.array([uvl[l].uv[:] for l in tri.loops], np.float32)
    cu, cv = uv01.mean(0)
    if cu > 0.745 and cv < 0.17: continue                       # the mouth-cavity UV island (MakeHuman base mesh layout)
    uv = uv01 * (RES - 1)
    x0, y0 = np.floor(uv.min(0)).astype(int); x1, y1 = np.ceil(uv.max(0)).astype(int)
    xs, ys = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
    P = np.stack([xs.ravel(), ys.ravel()], 1).astype(np.float32)
    a, b, c = uv; v0, v1 = b - a, c - a; den = v0[0] * v1[1] - v1[0] * v0[1]
    if abs(den) < 1e-9: continue
    v2 = P - a; l1 = (v2[:, 0] * v1[1] - v1[0] * v2[:, 1]) / den; l2 = (v0[0] * v2[:, 1] - v2[:, 0] * v0[1]) / den
    l0 = 1 - l1 - l2; ins = (l0 >= -0.02) & (l1 >= -0.02) & (l2 >= -0.02)
    val = l0 * mv[0] + l1 * mv[1] + l2 * mv[2]
    px, py = P[ins, 0].astype(int), P[ins, 1].astype(int)
    ok = (px >= 0) & (px < RES) & (py >= 0) & (py < RES)
    mimg[py[ok], px[ok]] = np.maximum(mimg[py[ok], px[ok]], val[ins][ok])
# short-hair strands: fine anisotropic noise (seeded, reproducible), ragged soft edge
rng = np.random.default_rng(7)
n1 = rng.random((RES, RES)).astype(np.float32)
k = 3; n2 = sum(np.roll(n1, s, axis=0) for s in range(-k, k + 1)) / (2 * k + 1)     # short vertical streaks
strand = np.clip(0.55 + 0.9 * (n2 - 0.5) * 2.2 + 0.25 * (n1 - 0.5), 0, 1)
alpha = np.clip(mimg * 1.25, 0, 1)
alpha = alpha * (0.50 + 0.45 * strand)
alpha = np.where(mimg < 0.35, alpha * (0.4 + 0.6 * (n1 > 1.0 - mimg * 2.2)), alpha)  # sparse hairs at the edges
rgba = np.zeros((RES, RES, 4), np.float32)
shade = 0.6 + 0.7 * strand
for ci in range(3): rgba[..., ci] = BEARD[ci] * shade          # linear values; the image is saved as sRGB below
rgba[..., 3] = alpha
bim = bpy.data.images.new("DaKras_beard", RES, RES, alpha=True, float_buffer=False)
bim.colorspace_settings.name = 'sRGB'
srgb = rgba.copy()
srgb[..., :3] = np.where(srgb[..., :3] <= 0.0031308, srgb[..., :3] * 12.92, 1.055 * np.power(np.clip(srgb[..., :3], 0, 1), 1 / 2.4) - 0.055)
bim.pixels.foreach_set(srgb.ravel())
bim.filepath_raw = os.path.join(TEX, "DaKras_beard.png"); bim.file_format = 'PNG'
bim.save()                                                      # Image.save keeps alpha (LESSONS 3: no save_render)
bim.source = 'FILE'; bim.filepath = bim.filepath_raw; bim.reload()

# 6a. the skin under the beard darkens (stubble shadow) inside the skin material
for nt_ in list(trees(SKIN.node_tree)):
    for mx in [n for n in nt_.nodes if n.label == "DaKras_tint"]:   # after the olive tint
        outs = list(mx.outputs['Result'].links)
        bt = nt_.nodes.new("ShaderNodeTexImage"); bt.image = bim; bt.label = "DaKras_beard_skin"
        uvm = nt_.nodes.new("ShaderNodeUVMap"); uvm.uv_map = me.uv_layers[0].name
        nt_.links.new(uvm.outputs["UV"], bt.inputs["Vector"])
        fm = nt_.nodes.new("ShaderNodeMath"); fm.operation = 'MULTIPLY'; fm.inputs[1].default_value = 0.55
        nt_.links.new(bt.outputs["Alpha"], fm.inputs[0])
        dm = nt_.nodes.new("ShaderNodeMix"); dm.data_type = 'RGBA'; dm.blend_type = 'MIX'; dm.label = "DaKras_beard_mix"
        nt_.links.new(mx.outputs['Result'], dm.inputs['A']); nt_.links.new(bt.outputs['Color'], dm.inputs['B'])
        nt_.links.new(fm.outputs[0], dm.inputs['Factor'])
        for lk in outs: nt_.links.new(dm.outputs['Result'], lk.to_socket)
        print("BEARD skin mix in", nt_.name)

# 6b. the shell: a copy of the beard faces of the body, 1.2 mm out along the deformed normals, same UVs + mask alpha
sh = BODY.copy(); sh.data = BODY.data.copy(); sh.name = "DaKras.beard"; sh.data.name = "DaKras.beard"
for c_ in BODY.users_collection: c_.objects.link(sh)
sh.parent = RIG; sh.matrix_world = BODY.matrix_world.copy()
for m in list(sh.modifiers):
    if m.type in ('MASK', 'SUBSURF'): sh.modifiers.remove(m)
bm = bmesh.new(); bm.from_mesh(sh.data)
_uvl = bm.loops.layers.uv.active
def keep_face(f):
    cu = sum(l[_uvl].uv.x for l in f.loops) / len(f.loops); cv = sum(l[_uvl].uv.y for l in f.loops) / len(f.loops)
    return max(mask[v.index] for v in f.verts) > 0.05 and not (cu > 0.745 and cv < 0.17)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep_face(f)], context='FACES_ONLY')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
bm.to_mesh(sh.data); bm.free()
sh.data.materials.clear()
bmat = bpy.data.materials.new("DaKras_beard"); bmat.use_nodes = True
bnt = bmat.node_tree; bp = bnt.nodes["Principled BSDF"]
btx = bnt.nodes.new("ShaderNodeTexImage"); btx.image = bim
buv = bnt.nodes.new("ShaderNodeUVMap"); buv.uv_map = sh.data.uv_layers[0].name
bnt.links.new(buv.outputs["UV"], btx.inputs["Vector"])
bnt.links.new(btx.outputs["Color"], bp.inputs["Base Color"]); bnt.links.new(btx.outputs["Alpha"], bp.inputs["Alpha"])
bp.inputs["Roughness"].default_value = 0.8
bp.inputs["Specular IOR Level"].default_value = 0.2
try: bmat.surface_render_method = 'DITHERED'
except Exception: bmat.blend_method = 'HASHED'
sh.data.materials.append(bmat)
dsp = sh.modifiers.new("BeardOffset", 'DISPLACE'); dsp.direction = 'NORMAL'; dsp.strength = 0.0012; dsp.mid_level = 0.0
sub = sh.modifiers.new("Subdivision", 'SUBSURF'); sub.levels = 1; sub.render_levels = 1
for m in sh.modifiers: print("BEARD mod", m.name, m.type)
# the beard follows the face keys (drivers read the body's key values; no Python expressions, no auto-run needed)
for kb in sh.data.shape_keys.key_blocks[1:]:
    fc = kb.driver_add("value"); dr = fc.driver; dr.type = 'SUM'
    var = dr.variables.new(); var.type = 'SINGLE_PROP'
    var.targets[0].id_type = 'KEY'; var.targets[0].id = BODY.data.shape_keys
    var.targets[0].data_path = 'key_blocks["%s"].value' % kb.name
print("BEARD shell verts", len(sh.data.vertices), "keys", [k.name for k in sh.data.shape_keys.key_blocks])

# ================================================================== 7. hands: limits + relaxed fingers (no keys left)
add_hand_limits(RIG)
for s in "LR": apply_pose(RIG, s, "relaxed", 1)
RIG.animation_data_clear()                                     # keep the relaxed pose values, ship no action

# ================================================================== 8. collections, lookdev stage, render settings
col = bpy.data.collections.get("DaKras") or bpy.data.collections.new("DaKras")
if col.name not in sc.collection.children: sc.collection.children.link(col)
for o in [RIG] + list(RIG.children):
    for c_ in list(o.users_collection): c_.objects.unlink(o)
    col.objects.link(o)
stage = bpy.data.collections.new("DaKras_Stage"); sc.collection.children.link(stage)
def add(o):
    for c_ in list(o.users_collection): c_.objects.unlink(o)
    stage.objects.link(o); return o
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 1.2, 0))
bd = add(bpy.context.active_object); bd.name = "Stage_backdrop"
bm = bmesh.new(); bm.from_mesh(bd.data)                         # a curved cyclorama: floor sweeping up into the back wall
bmesh.ops.delete(bm, geom=bm.verts[:], context='VERTS')
prof = [(-7.0, 0.0)] + [(1.2 + 0.8 * math.sin(a), 0.8 - 0.8 * math.cos(a)) for a in np.linspace(0, math.pi / 2, 12)] + [(2.0, 4.0)]
rows = []
for xx in (-5.0, 5.0):
    rows.append([bm.verts.new((xx, py - 1.2, pz)) for py, pz in prof])
for i in range(len(prof) - 1):
    bm.faces.new((rows[0][i], rows[0][i + 1], rows[1][i + 1], rows[1][i]))
bm.to_mesh(bd.data); bm.free(); bd.location = (0, 0, 0)
for p_ in bd.data.polygons: p_.use_smooth = True
bdm = bpy.data.materials.new("Stage_sky"); bdm.use_nodes = True
bnt = bdm.node_tree; bpp = bnt.nodes["Principled BSDF"]
tco = bnt.nodes.new("ShaderNodeTexCoord"); sep = bnt.nodes.new("ShaderNodeSeparateXYZ"); ramp = bnt.nodes.new("ShaderNodeValToRGB")
bnt.links.new(tco.outputs["Object"], sep.inputs[0])
ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (*lin((232, 247, 255)), 1)  # STYLE sky gradient
ramp.color_ramp.elements[1].position = 3.0 / 4.0; ramp.color_ramp.elements[1].color = (*lin((79, 195, 247)), 1)
mr = bnt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.0; mr.inputs["From Max"].default_value = 4.0
bnt.links.new(sep.outputs["Z"], mr.inputs["Value"]); bnt.links.new(mr.outputs["Result"], ramp.inputs[0])
bnt.links.new(ramp.outputs["Color"], bpp.inputs["Base Color"]); bpp.inputs["Roughness"].default_value = 0.9
bd.data.materials.append(bdm)
def light(name, loc, power, size, col_=(1, 1, 1)):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = power; ld.size = size; ld.color = col_
    o = bpy.data.objects.new(name, ld); stage.objects.link(o); o.location = loc
    d = Vector((0, 0, 1.2)) - Vector(loc); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return o
light("Stage_key", (-1.6, -2.4, 2.6), 380, 1.6, (1.0, 0.96, 0.9))
light("Stage_fill", (2.0, -2.2, 1.6), 160, 2.0, (0.92, 0.96, 1.0))
light("Stage_rim", (0.8, 1.6, 2.6), 260, 1.0, (1.0, 0.95, 0.9))
light("Stage_eye", (0.0, -1.2, 1.68), 4, 0.15, (1.0, 1.0, 1.0))        # small catchlight (LESSONS 8: eyes read)
cd = bpy.data.cameras.new("Stage_cam"); cd.lens = 50; cd.dof.use_dof = False
cam = bpy.data.objects.new("Stage_cam", cd); stage.objects.link(cam)
cam.location = (0, -5.2, 1.0); cam.rotation_euler = (math.radians(90), 0, 0)
sc.camera = cam
w = sc.world or bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (*lin((200, 232, 250)), 1)
w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6

r = sc.render; cy = sc.cycles
r.engine = 'CYCLES'; cy.device = 'CPU'
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
cy.samples = 64; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.04
cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
try: cy.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
except Exception: pass
cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transmission_bounces = 6; cy.transparent_max_bounces = 16
cy.caustics_reflective = False; cy.caustics_refractive = False
r.use_persistent_data = True
r.use_simplify = True; r.simplify_subdivision_render = 2
try: r.simplify_image_limit = '2048'
except Exception: pass
r.use_motion_blur = False
sc.view_settings.view_transform = 'AgX'
for look in ('AgX - Punchy', 'Punchy'):
    try: sc.view_settings.look = look; break
    except Exception: pass
r.image_settings.file_format = 'PNG'; r.filepath = "//render/DaKras_####.png"

# ================================================================== 9. pack + save
sc["DaKras_version"] = "v001"
for im in bpy.data.images:
    if im.source == 'FILE' and not im.packed_file and im.filepath:
        try: im.pack()
        except Exception as e: print("PACKFAIL", im.name, e)
bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True, relative_remap=True)
print("SAVED", OUT, round(os.path.getsize(OUT) / 1e6, 1), "MB")
