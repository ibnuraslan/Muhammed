"""Rescuer (MPFB2 + MakeHuman CC0): woman ~35, teal scrubs (tinted casual suit), ponytail, nitrile gloves later.
blender -b --python 01_build_rescuer.py -- out.blend"""
import sys, bpy
from bl_ext.user_default.mpfb.services.humanservice import HumanService
out = sys.argv[sys.argv.index("--") + 1]
for ob in list(bpy.data.objects): bpy.data.objects.remove(ob, do_unlink=True)
name = "Rescuer"; clothes = "female_casualsuit01/female_casualsuit01.mhclo"
info = HumanService._create_default_human_info_dict()
info["name"] = name
info["phenotype"] = {"gender": 0.0, "age": 0.42, "muscle": 0.5, "weight": 0.5, "proportions": 0.6, "height": 0.5,
                     "cupsize": 0.4, "firmness": 0.5, "race": {"asian": 0.15, "caucasian": 0.25, "african": 0.6}}
info["rig"] = "default"
info["eyes"] = "high-poly/high-poly.mhclo"; info["eyebrows"] = "eyebrow001/eyebrow001.mhclo"
info["eyelashes"] = "eyelashes01/eyelashes01.mhclo"; info["teeth"] = "teeth_base/teeth_base.mhclo"
info["tongue"] = "tongue01/tongue01.mhclo"; info["hair"] = "ponytail01/ponytail01.mhclo"
info["clothes"] = [clothes, "shoes03/shoes03.mhclo"]
info["skin_mhmat"] = "young_african_female/young_african_female.mhmat"; info["skin_material_type"] = "ENHANCED_SSS"
info["eyes_material_type"] = "PROCEDURAL_EYES"
st = HumanService.get_default_deserialization_settings(); st["subdiv_levels"] = 1
HumanService.deserialize_from_dict(info, st)
rig = bpy.data.objects[name]
for ch in rig.children:
    if ch.type == 'MESH' and "casualsuit" in ch.name:
        for m in ch.data.materials:
            for nd in list(m.node_tree.nodes):
                if nd.type == 'TEX_IMAGE' and nd.image and "diffuse" in nd.image.name.lower():
                    for lk in list(nd.outputs['Color'].links):
                        mx = m.node_tree.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
                        mx.inputs['Factor'].default_value = 1.0; mx.inputs['B'].default_value = (0.05, 0.42, 0.40, 1)
                        m.node_tree.links.new(nd.outputs['Color'], mx.inputs['A']); m.node_tree.links.new(mx.outputs['Result'], lk.to_socket)
print("RESCUER", [c.name for c in rig.children], len(rig.data.bones))
bpy.ops.wm.save_as_mainfile(filepath=out)
