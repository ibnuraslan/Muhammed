"""Build the keeper twice (young flashback + 5-years-older) with MPFB2 + MakeHuman CC0 assets.
blender -b --python 01_build_men.py -- out.blend"""
import sys, bpy
from bl_ext.user_default.mpfb.services.humanservice import HumanService
out = sys.argv[sys.argv.index("--") + 1]
for ob in list(bpy.data.objects): bpy.data.objects.remove(ob, do_unlink=True)
def make(name, age, skin, hair, suit, x):
    info = HumanService._create_default_human_info_dict()
    info["name"] = name
    info["phenotype"] = {"gender": 1.0, "age": age, "muscle": 0.6, "weight": 0.5, "proportions": 0.65, "height": 0.6,
                         "cupsize": 0.5, "firmness": 0.5, "race": {"asian": 0.0, "caucasian": 0.95, "african": 0.05}}
    info["rig"] = "default"
    info["eyes"] = "high-poly/high-poly.mhclo"; info["eyebrows"] = "eyebrow001/eyebrow001.mhclo"
    info["eyelashes"] = "eyelashes01/eyelashes01.mhclo"; info["teeth"] = "teeth_base/teeth_base.mhclo"
    info["tongue"] = "tongue01/tongue01.mhclo"; info["hair"] = hair
    info["clothes"] = [suit, "shoes02/shoes02.mhclo"]
    info["skin_mhmat"] = skin; info["skin_material_type"] = "ENHANCED_SSS"; info["eyes_material_type"] = "PROCEDURAL_EYES"
    st = HumanService.get_default_deserialization_settings(); st["subdiv_levels"] = 1
    bm = HumanService.deserialize_from_dict(info, st)
    rig = bm.parent if bm.parent else bm
    rig.location.x = x
    return rig
make("Young", 0.42, "young_caucasian_male/young_caucasian_male.mhmat", "short02/short02.mhclo", "male_casualsuit03/male_casualsuit03.mhclo", -1.0)
make("Old", 0.72, "middleage_caucasian_male/middleage_caucasian_male.mhmat", "short02/short02.mhclo", "male_casualsuit01/male_casualsuit01.mhclo", 1.0)
for ob in bpy.data.objects:
    print("OBJ", ob.name, ob.type, ob.parent.name if ob.parent else None, tuple(round(d, 3) for d in ob.dimensions))
bpy.ops.wm.save_as_mainfile(filepath=out)
