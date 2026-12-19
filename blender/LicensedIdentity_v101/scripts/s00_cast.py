"""LicensedIdentity v101 - cast from MakeHuman/MPFB2 system assets (CC0), the Batch 3 method.
blender -b --factory-startup --python s00_cast.py -- OUT.blend
LEAD (Theo: late 20s, black curly hair, mustard tee, grey chinos, grey slides) - DBL (same body+face, charcoal suit, slick hair)
EMP (employee, navy suit) - G1/G2 (guards, navy uniform shirts) - STRANGER (woman for the loop shot).
Every rig gets the studio IK controls (anim_lib.make_human_ctrl) and hand limits (hand_poses.add_hand_limits)."""
import bpy, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "b3lib"))
PIPE = os.path.join(HERE, "..", "..", "pipeline")
OUT = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
from lib_build import human, bake_keys, eye_fix, eye_group_fix, tint
exec(open(os.path.join(PIPE, "anim_lib.py")).read())
exec(open(os.path.join(PIPE, "hand_poses.py")).read())
D = bpy.data


WAIST = 0.62


def recolor_garment(m, top_col, bottom_col=None, sat_cut=0.22, waist=None):
    W_ = waist or WAIST
    """multiply-tint a garment texture; with bottom_col, low-saturation bright pixels (the tee) get top_col and the
    saturated blue denim gets bottom_col (value kept so folds stay)."""
    if not m or not m.use_nodes: return
    nt = m.node_tree
    for nd in list(nt.nodes):
        if nd.type == 'TEX_IMAGE' and nd.image and "diffuse" in nd.image.name.lower():
            for lk in list(nd.outputs['Color'].links):
                to = lk.to_socket
                hsv = nt.nodes.new('ShaderNodeSeparateColor'); hsv.mode = 'HSV'
                nt.links.new(nd.outputs['Color'], hsv.inputs[0])
                val = nt.nodes.new('ShaderNodeMath'); val.operation = 'POWER'; val.inputs[1].default_value = 0.8
                nt.links.new(hsv.outputs[2], val.inputs[0])
                # the top (tee) gets an almost flat colour so the MakeHuman logo print disappears (no readable brands)
                flat = nt.nodes.new('ShaderNodeMapRange'); flat.inputs['To Min'].default_value = 0.9 if bottom_col is not None else 0.0
                flat.inputs['To Max'].default_value = 1.0
                nt.links.new(val.outputs[0], flat.inputs['Value'])
                top = nt.nodes.new('ShaderNodeMix'); top.data_type = 'RGBA'; top.blend_type = 'MULTIPLY'
                top.inputs['Factor'].default_value = 1.0; top.inputs['A'].default_value = (1, 1, 1, 1)
                nt.links.new(flat.outputs[0], top.inputs['A']); top.inputs['B'].default_value = (*top_col, 1)
                if bottom_col is None:
                    nt.links.new(top.outputs['Result'], to); continue
                bot = nt.nodes.new('ShaderNodeMix'); bot.data_type = 'RGBA'; bot.blend_type = 'MULTIPLY'
                bot.inputs['Factor'].default_value = 1.0
                nt.links.new(val.outputs[0], bot.inputs['A']); bot.inputs['B'].default_value = (*bottom_col, 1)
                # tee vs trousers by height on the garment's rest shape (Generated coords), not by colour
                tcg = nt.nodes.new('ShaderNodeTexCoord'); sz = nt.nodes.new('ShaderNodeSeparateXYZ')
                nt.links.new(tcg.outputs['Generated'], sz.inputs[0])
                mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = W_ - 0.012
                mr.inputs['From Max'].default_value = W_ + 0.012
                nt.links.new(sz.outputs['Z'], mr.inputs['Value'])
                mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
                nt.links.new(mr.outputs['Result'], mx.inputs['Factor'])
                nt.links.new(bot.outputs['Result'], mx.inputs['A']); nt.links.new(top.outputs['Result'], mx.inputs['B'])
                nt.links.new(mx.outputs['Result'], to)


def finish(rig, hair_tint=None, skin_tint=(1.0, 0.9, 0.82), garments=(), shoe_tint=None, iris=None):
    for c in rig.children:
        if c.type != 'MESH': continue
        nl = c.name.lower()
        if c.name.endswith(".body"):
            for m in c.data.materials: tint(m, skin_tint)
        elif any(k in nl for k in ("afro", "short", "bob", "long", "ponytail", "eyebrow")) and hair_tint:
            for m in c.data.materials: tint(m, hair_tint)
        elif "shoes" in nl and shoe_tint:
            for m in c.data.materials: recolor_garment(m, shoe_tint)
        elif "teeth" in nl:
            for m in c.data.materials: tint(m, (1.5, 1.45, 1.4))
        for g_ in garments:
            key, top, bot = g_[:3]; wz = g_[3] if len(g_) > 3 else None
            if key in nl:
                for m in c.data.materials: recolor_garment(m, top, bot, waist=wz)
                so = c.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.003; so.offset = 1.0
        if "high-poly" in nl and iris:
            for m in c.data.materials:
                for n in m.node_tree.nodes:
                    if n.type == 'GROUP' and "IrisMajorColor" in n.inputs:
                        n.inputs["IrisMajorColor"].default_value = (*iris, 1)
    eye_fix(rig)


def make(name, gender, age, race, hair, skin, brow, clothes, **ph):
    rig, body = human(name, gender, age, race, hair + "/" + hair + ".mhclo", skin + "/" + skin + ".mhmat",
                      brow + "/" + brow + ".mhclo", clothes=[c + "/" + c + ".mhclo" for c in clothes], **ph)
    bake_keys(body)
    return rig


LEAD_PH = dict(height=0.62, weight=0.45, muscle=0.55, prop=0.6)
LEAD_RACE = {"asian": 0.05, "caucasian": 0.75, "african": 0.20}
lead = make("LEAD", 1.0, 0.42, LEAD_RACE, "short02", "young_caucasian_male", "eyebrow001",
            ["male_casualsuit06", "shoes02"], **LEAD_PH)
finish(lead, hair_tint=(0.30, 0.22, 0.18), garments=[("casualsuit06", (1.0, 0.62, 0.08), (0.42, 0.44, 0.46), 0.60)],
       shoe_tint=(0.5, 0.52, 0.55), iris=(0.22, 0.13, 0.06))
dbl = make("DBL", 1.0, 0.42, LEAD_RACE, "short01", "young_caucasian_male", "eyebrow001",
           ["male_elegantsuit01", "shoes03"], **LEAD_PH)
finish(dbl, hair_tint=(0.10, 0.08, 0.07), garments=[("elegantsuit01", (0.55, 0.58, 0.62), None)], iris=(0.22, 0.13, 0.06))
emp = make("EMP", 1.0, 0.62, {"asian": 0.65, "caucasian": 0.30, "african": 0.05}, "short04", "middleage_asian_male", "eyebrow004",
           ["male_elegantsuit01", "shoes03"], height=0.5, weight=0.55, muscle=0.45, prop=0.55)
finish(emp, hair_tint=(0.35, 0.3, 0.28), garments=[("elegantsuit01", (0.45, 0.62, 1.25), None)], iris=(0.1, 0.07, 0.05))
g1 = make("G1", 1.0, 0.5, {"asian": 0.0, "caucasian": 0.1, "african": 0.9}, "short01", "young_african_male", "eyebrow002",
          ["male_casualsuit01", "shoes03"], height=0.58, weight=0.6, muscle=0.75, prop=0.6)
finish(g1, hair_tint=(0.3, 0.3, 0.3), garments=[("casualsuit01", (0.05, 0.09, 0.26), (0.12, 0.13, 0.16), 0.57)])
g2 = make("G2", 1.0, 0.58, {"asian": 0.1, "caucasian": 0.85, "african": 0.05}, "short03", "middleage_caucasian_male", "eyebrow005",
          ["male_casualsuit01", "shoes03"], height=0.6, weight=0.65, muscle=0.65, prop=0.55)
finish(g2, hair_tint=(0.6, 0.5, 0.4), garments=[("casualsuit01", (0.05, 0.09, 0.26), (0.12, 0.13, 0.16), 0.57)])
st = make("STRANGER", 0.0, 0.45, {"asian": 0.6, "caucasian": 0.35, "african": 0.05}, "bob02", "young_asian_female", "eyebrow010",
          ["female_casualsuit01", "shoes01"], height=0.45, weight=0.45, muscle=0.4, prop=0.6)
finish(st, hair_tint=(0.25, 0.2, 0.2), garments=[("casualsuit01", (0.15, 0.62, 0.66), (0.18, 0.2, 0.35), 0.64)])
eye_group_fix()
for rig in (lead, dbl, emp, g1, g2, st):
    make_human_ctrl(rig)
    add_hand_limits(rig)
    col = D.collections.new("CH_" + rig.name); bpy.context.scene.collection.children.link(col)
    for o in [rig] + list(rig.children):
        for c in list(o.users_collection): c.objects.unlink(o)
        col.objects.link(o)
    print("CAST", rig.name, round(rig.dimensions.z, 3), len(rig.children), [c.name for c in rig.children])
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("SAVED", OUT)
