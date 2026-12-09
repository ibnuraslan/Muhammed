import bpy, sys, math
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from mathutils import Vector
sc=bpy.context.scene
for ob in list(bpy.data.objects): bpy.data.objects.remove(ob, do_unlink=True)
cam=bpy.data.cameras.new("c"); co=bpy.data.objects.new("cam",cam); sc.collection.objects.link(co); sc.camera=co; cam.lens=50
sun=bpy.data.lights.new("s","SUN"); sun.energy=4; so=bpy.data.objects.new("s",sun); sc.collection.objects.link(so); so.rotation_euler=(0.9,0,-0.5)
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(0.5,0.7,1,1)
sc.render.engine='CYCLES'; sc.cycles.samples=12; sc.render.resolution_x=200; sc.render.resolution_y=240
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Punchy'
for i,(hair,age,wt,skin) in enumerate([("short01",0.6,0.3,"young_asian_male"),("short03",0.6,0.3,"young_asian_male"),("short04",0.62,0.3,"middleage_asian_male"),("short02",0.65,0.25,"middleage_asian_male")]):
    info = HumanService._create_default_human_info_dict(); info["name"]="H%d"%i
    info["phenotype"]={"gender":1.0,"age":age,"muscle":0.6,"weight":wt,"proportions":0.6,"height":0.5,"cupsize":0.5,"firmness":0.5,"race":{"asian":0.8,"caucasian":0.1,"african":0.1}}
    info["rig"]="default"; info["eyes"]="high-poly/high-poly.mhclo"; info["eyebrows"]="eyebrow001/eyebrow001.mhclo"; info["eyelashes"]="eyelashes01/eyelashes01.mhclo"
    info["hair"]="%s/%s.mhclo"%(hair,hair); info["clothes"]=[]; info["skin_mhmat"]="%s/%s.mhmat"%(skin,skin); info["skin_material_type"]="ENHANCED_SSS"; info["eyes_material_type"]="PROCEDURAL_EYES"
    st=HumanService.get_default_deserialization_settings(); st["subdiv_levels"]=1
    b=HumanService.deserialize_from_dict(info, st)
    for o in bpy.data.objects:
        if o.name.startswith("H%d"%i) and o.parent is None: o.location.x=i*1.0
    bpy.context.view_layer.update()
    rig=bpy.data.objects["H%d"%i]; H=rig.matrix_world@rig.data.bones["head"].head_local+Vector((0,0,0.08))
    co.location=H+Vector((0.25,-0.75,0.05)); co.rotation_euler=(H-co.location).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath="//ht/%d_%s.png"%(i,hair); bpy.ops.render.render(write_still=True)
