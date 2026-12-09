import sys, bpy
from bl_ext.user_default.mpfb.services.humanservice import HumanService
out = sys.argv[sys.argv.index("--") + 1]
for ob in list(bpy.data.objects): bpy.data.objects.remove(ob, do_unlink=True)
def mk(name, ph, clothes, skin, hair, brows):
    info = HumanService._create_default_human_info_dict()
    info["name"] = name; info["phenotype"] = ph; info["rig"] = "default"
    info["eyes"] = "high-poly/high-poly.mhclo"; info["eyebrows"] = brows
    info["eyelashes"] = "eyelashes01/eyelashes01.mhclo"; info["teeth"] = "teeth_base/teeth_base.mhclo"
    info["tongue"] = "tongue01/tongue01.mhclo"; info["hair"] = hair
    info["clothes"] = clothes; info["skin_mhmat"] = skin
    info["skin_material_type"] = "ENHANCED_SSS"; info["eyes_material_type"] = "PROCEDURAL_EYES"
    st = HumanService.get_default_deserialization_settings(); st["subdiv_levels"] = 1
    return HumanService.deserialize_from_dict(info, st)
mk("Sailor", {"gender": 1.0, "age": 0.62, "muscle": 0.6, "weight": 0.3, "proportions": 0.6, "height": 0.5, "cupsize": 0.5, "firmness": 0.5,
     "race": {"asian": 0.85, "caucasian": 0.1, "african": 0.05}},
   ["male_casualsuit04/male_casualsuit04.mhclo"], "middleage_asian_male/middleage_asian_male.mhmat", "short01/short01.mhclo", "eyebrow001/eyebrow001.mhclo")
import bpy
for o in bpy.data.objects:
    if o.parent is None: o.location.x = 0
mk("Rescuer", {"gender": 1.0, "age": 0.7, "muscle": 0.6, "weight": 0.6, "proportions": 0.6, "height": 0.55, "cupsize": 0.5, "firmness": 0.5,
     "race": {"asian": 0.05, "caucasian": 0.6, "african": 0.35}},
   ["male_worksuit01/male_worksuit01.mhclo"], "middleage_caucasian_male/middleage_caucasian_male.mhmat", "short04/short04.mhclo", "eyebrow003/eyebrow003.mhclo")
for o in bpy.data.objects:
    print("OBJ", o.name, o.type, o.parent.name if o.parent else None, tuple(round(d,3) for d in o.dimensions), [m.name for m in o.material_slots] if o.type=='MESH' else "")
bpy.ops.wm.save_as_mainfile(filepath=out)
