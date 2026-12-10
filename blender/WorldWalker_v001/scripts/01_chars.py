"""WorldWalker v001 stage A1: the characters (MPFB 2 + MakeHuman CC0 system assets), one model per look.
blender -b --python 01_chars.py -- <out.blend>
  WalkA  the walker, Chile + jungle: teal long-sleeve trail shirt, sand trousers, boots
  WalkB  the walker, Bering ice + border: orange-red expedition jacket, charcoal trousers, boots
  WalkC  the walker, years later (return + Europe): mustard tee, jeans, boots
  WalkS  the walker swimming: a black/blue neoprene wetsuit (painted on the body, no shrinkwrap copy), orange swim cap
  Guard1, Guard2  Russian border guards: olive work uniforms
Every rig is built at the world origin; only one walker is ever visible (keyed in stage B)."""
import bpy, sys, os, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); PKG = os.path.dirname(HERE)
exec(open(os.path.join(HERE, "lib_build.py")).read())
OUT = sys.argv[sys.argv.index("--") + 1:][0]
for ob in list(bpy.data.objects): bpy.data.objects.remove(ob, do_unlink=True)
sc = bpy.context.scene
def col(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in sc.collection.children: sc.collection.children.link(c)
    return c
C_CHAR = col("CHAR")
def to_col(o, c):
    for cc in list(o.users_collection): cc.objects.unlink(o)
    c.objects.link(o); return o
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

WALK_RACE = {"caucasian": 0.75, "asian": 0.10, "african": 0.15}
WSKIN = "middleage_caucasian_male/middleage_caucasian_male.mhmat"
SPEC = [  # name, age, race, hair, skin, brow, height, weight, muscle, clothes, suit texture, suit tint
    ("WalkA", 0.52, WALK_RACE, "short02/short02.mhclo", WSKIN, "eyebrow001/eyebrow001.mhclo", 0.58, 0.48, 0.6,
     ["male_casualsuit02/male_casualsuit02.mhclo", "shoes03/shoes03.mhclo"], "walkA_suit_diffuse.png"),
    ("WalkB", 0.52, WALK_RACE, "short02/short02.mhclo", WSKIN, "eyebrow001/eyebrow001.mhclo", 0.58, 0.48, 0.6,
     ["male_casualsuit05/male_casualsuit05.mhclo", "shoes03/shoes03.mhclo"], "walkB_suit_diffuse.png"),
    ("WalkC", 0.58, WALK_RACE, "short02/short02.mhclo", WSKIN, "eyebrow001/eyebrow001.mhclo", 0.58, 0.48, 0.6,
     ["male_casualsuit06/male_casualsuit06.mhclo", "shoes03/shoes03.mhclo"], "walkC_suit_diffuse.png"),
    ("WalkS", 0.55, WALK_RACE, "", WSKIN, "eyebrow001/eyebrow001.mhclo", 0.58, 0.48, 0.6, [], None),
    ("Guard1", 0.45, {"caucasian": 0.15, "asian": 0.05, "african": 0.8}, "short04/short04.mhclo",
     "middleage_african_male/middleage_african_male.mhmat", "eyebrow007/eyebrow007.mhclo", 0.72, 0.72, 0.75,
     ["male_worksuit01/male_worksuit01.mhclo", "shoes03/shoes03.mhclo"], "guard_suit_diffuse.png"),
    ("Guard2", 0.78, {"caucasian": 0.1, "asian": 0.9, "african": 0.0}, "short01/short01.mhclo",
     "middleage_asian_male/middleage_asian_male.mhmat", "eyebrow010/eyebrow010.mhclo", 0.45, 0.78, 0.5,
     ["male_worksuit01/male_worksuit01.mhclo", "shoes03/shoes03.mhclo"], "guard_suit_diffuse.png"),
    ("Greeter", 0.55, {"caucasian": 0.6, "asian": 0.1, "african": 0.3}, "bob01/bob01.mhclo",
     "middleage_caucasian_female/middleage_caucasian_female.mhmat", "eyebrow011/eyebrow011.mhclo", 0.45, 0.5, 0.45,
     ["female_elegantsuit01/female_elegantsuit01.mhclo", "shoes01/shoes01.mhclo"], None),
]
GENDER = {"Greeter": 0.0}
RIGS = {}
for nm, age, race, hair, skin, brow, ht, wt, mu, cl, tex in SPEC:
    r, b = human(nm, GENDER.get(nm, 1.0), age, race, hair, skin, brow, height=ht, weight=wt, muscle=mu, clothes=cl)
    bake_keys(b); eye_fix(r)
    if nm != "Greeter": flatten_chest(r, b)
    RIGS[nm] = (r, b, tex)
eye_group_fix()
HAIRC = {"WalkA": (0.20, 0.12, 0.07), "WalkB": (0.20, 0.12, 0.07), "WalkC": (0.30, 0.25, 0.21), "WalkS": (0.20, 0.12, 0.07),
         "Guard1": (0.05, 0.04, 0.03), "Guard2": (0.03, 0.03, 0.03), "Greeter": (0.25, 0.14, 0.07)}
for nm, (r, b, tex) in RIGS.items():
    for c in r.children:
        if c.type != 'MESH': continue
        nl = c.name.lower()
        if any(k in nl for k in ("short0", "eyebrow", "bob0")):
            for m in c.data.materials: tint(m, HAIRC[nm])
        if "teeth" in nl:
            for m in c.data.materials: tint(m, (1.5, 1.45, 1.4))
        if c.name.endswith(".body"):
            for m in c.data.materials: tint(m, (1.0, 0.86, 0.74))
        if "suit" in nl and tex:
            img = bpy.data.images.get(tex) or bpy.data.images.load(os.path.join(PKG, "assets/tex", tex)); img.name = tex
            for m in c.data.materials:
                m.name = nm + "_suit"
                for nd in m.node_tree.nodes:
                    if nd.type == 'TEX_IMAGE' and nd.image and "diffuse" in nd.image.name.lower(): nd.image = img
                    if nd.type == 'NORMAL_MAP': nd.inputs["Strength"].default_value = 0.5
            c.name = nm + ".clothes"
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
                n.inputs["IrisMajorColor"].default_value = (0.13, 0.07, 0.03, 1); n.inputs["IrisMinorColor"].default_value = (0.05, 0.03, 0.01, 1)
EG = bpy.data.node_groups.get("EnhancedEye")
for n in (EG.nodes if EG else []):
    if n.type == 'MATH' and abs(n.inputs[1].default_value - 0.92) < 1e-4: n.inputs[1].default_value = 0.96

# ---- the swimmer's wetsuit: painted on the body by bone region (head, neck and hands stay skin; the scalp is an orange cap)
r, b, _ = RIGS["WalkS"]
idx2name = {vg.index: vg.name for vg in b.vertex_groups if vg.name in bone_names(r)}
head_z = r.data.bones["head"].head_local.z
brow_z = (r.data.bones["eye.L"].head_local.z if "eye.L" in r.data.bones else head_z + 0.08)
SK = ("head", "jaw", "eye", "orbic", "oris", "levator", "risor", "temporal", "tongue", "neck", "wrist", "finger", "metacarpal", "special", "nose", "cheek", "lip", "ear", "mouth")
attr = b.data.attributes.new("suit", 'FLOAT', 'POINT'); cap = b.data.attributes.new("cap", 'FLOAT', 'POINT'); pan = b.data.attributes.new("panel", 'FLOAT', 'POINT'); rim = b.data.attributes.new("caprim", 'FLOAT', 'POINT')
eye_z = r.data.bones["eye.L"].head_local.z
for v in b.data.vertices:
    bn = dom_bone(((g.group, g.weight) for g in v.groups), idx2name)
    skin = bn is not None and any(bn.startswith(k) for k in SK)
    # the neck below the jaw line is wetsuit collar
    if bn and bn.startswith("neck") and v.co.z < head_z - 0.06: skin = False
    attr.data[v.index].value = 0.0 if skin else 1.0
    pan.data[v.index].value = 1.0 if (bn is not None and bn.startswith(("upperarm", "lowerarm", "clavicle", "shoulder"))) else 0.0
    strap = abs(v.co.z - eye_z) < 0.013 and v.co.y > -0.02 and bn is not None and bn.startswith(("head", "temporal", "special"))
    if strap: attr.data[v.index].value = 1.0
    rim.data[v.index].value = 1.0 if (not strap and brow_z + 0.045 < v.co.z < brow_z + 0.062 and v.co.y > -0.06 and bn is not None and bn.startswith(("head", "temporal", "special"))) else 0.0
    cap.data[v.index].value = 0.0 if strap else 1.0 if (v.co.z > brow_z + 0.045 and bn is not None and any(bn.startswith(k) for k in ("head", "temporal", "special"))) and v.co.y > -0.06 else 0.0
for m in b.data.materials:
    nt = m.node_tree; outn = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    src = outn.inputs["Surface"].links[0].from_socket
    neo = nt.nodes.new("ShaderNodeBsdfPrincipled"); neo.inputs["Base Color"].default_value = (0.015, 0.015, 0.02, 1)
    neo.inputs["Roughness"].default_value = 0.42; neo.inputs["Coat Weight"].default_value = 0.4
    capb = nt.nodes.new("ShaderNodeBsdfPrincipled"); capb.inputs["Base Color"].default_value = (0.95, 0.06, 0.03, 1)
    capb.inputs["Roughness"].default_value = 0.3; capb.inputs["Coat Weight"].default_value = 0.6
    a1 = nt.nodes.new("ShaderNodeAttribute"); a1.attribute_name = "suit"; a2 = nt.nodes.new("ShaderNodeAttribute"); a2.attribute_name = "cap"
    m1 = nt.nodes.new("ShaderNodeMixShader"); m2 = nt.nodes.new("ShaderNodeMixShader")
    a3 = nt.nodes.new("ShaderNodeAttribute"); a3.attribute_name = "panel"
    blu = nt.nodes.new("ShaderNodeBsdfPrincipled"); blu.inputs["Base Color"].default_value = (0.0, 0.32, 0.95, 1); blu.inputs["Roughness"].default_value = 0.38; blu.inputs["Coat Weight"].default_value = 0.4
    m0 = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(a3.outputs["Fac"], m0.inputs[0]); nt.links.new(neo.outputs[0], m0.inputs[1]); nt.links.new(blu.outputs[0], m0.inputs[2])
    nt.links.new(a1.outputs["Fac"], m1.inputs[0]); nt.links.new(src, m1.inputs[1]); nt.links.new(m0.outputs[0], m1.inputs[2])
    nt.links.new(a2.outputs["Fac"], m2.inputs[0]); nt.links.new(m1.outputs[0], m2.inputs[1]); nt.links.new(capb.outputs[0], m2.inputs[2])
    a4 = nt.nodes.new("ShaderNodeAttribute"); a4.attribute_name = "caprim"
    wht = nt.nodes.new("ShaderNodeBsdfPrincipled"); wht.inputs["Base Color"].default_value = (0.95, 0.95, 0.95, 1); wht.inputs["Roughness"].default_value = 0.3
    m3 = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(a4.outputs["Fac"], m3.inputs[0]); nt.links.new(m2.outputs[0], m3.inputs[1]); nt.links.new(wht.outputs[0], m3.inputs[2])
    nt.links.new(m3.outputs[0], outn.inputs["Surface"])
print("CHARS", list(RIGS))
for o in bpy.data.objects: print("OBJ", o.name, o.type, o.parent.name if o.parent else None)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
