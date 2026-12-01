"""TitanicIceberg v015 stage B2: the photograph. Renders the photographer's view (CAM_Photo, frame 40) and puts it on every print.
blender -b b.blend --python 02b_photo.py -- <photo.png> <out.blend>"""
import bpy, sys, os
a = sys.argv[sys.argv.index("--") + 1:]; PNG, OUT = a[0], a[1]
sc = bpy.context.scene; O = bpy.data.objects
cam0 = sc.camera; sc.camera = O["CAM_Photo"]; sc.frame_set(40)
# the live view after the f1292 swap has no debris near the berg, so the photo leaves it out too (no pop at the swap)
_deb = [o for o in O if o.name.startswith("DEB_")]
_act = [(o.animation_data.action, o.animation_data.action_slot) if o.animation_data else None for o in _deb]
for o in _deb:                                   # unhook the keys for this one render, else they re-show the debris
    if o.animation_data: o.animation_data.action = None
    o.hide_render = True
r = sc.render; rx, ry = r.resolution_x, r.resolution_y; smp = sc.cycles.samples
r.resolution_x, r.resolution_y = 900, 1200; sc.cycles.samples = 48
# the photo is kept SCENE-LINEAR (half-float EXR), so the enlargement can show it as emission through the same view
# transform as the live shot: at the f1292 swap the grade matches exactly
EXR = os.path.splitext(PNG)[0] + ".exr"
r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '16'; r.image_settings.exr_codec = 'ZIP'
r.image_settings.color_mode = 'RGB'; r.filepath = EXR
bpy.ops.render.render(write_still=True)
for o, a_ in zip(_deb, _act):
    if a_: o.animation_data.action = a_[0]; o.animation_data.action_slot = a_[1]
sc.frame_set(40)
print("PHOTO debris re-keyed", sum(1 for o in _deb if o.animation_data and o.animation_data.action))
r.resolution_x, r.resolution_y = rx, ry; sc.cycles.samples = smp; sc.camera = cam0
r.image_settings.file_format = 'PNG'; r.image_settings.color_depth = '8'; r.image_settings.color_mode = 'RGB'
pr = bpy.data.images["PhotoPrint"]; pr.source = 'FILE'; pr.filepath = EXR; pr.reload(); pr.colorspace_settings.name = 'Linear Rec.709'; pr.pack()
for mm in bpy.data.materials:                               # the small prints: linear photo as paper albedo, kept <= 1
    if mm.node_tree and "DEVELOP" in mm.node_tree.nodes: mm.node_tree.nodes["DEVELOP"].clamp_result = True
print("PHOTO image", pr.size[:], pr.colorspace_settings.name)
# the enlargement: the photo as emission (no light falls on it), a dark matte base -> the same pixel values as the live render
m = bpy.data.materials["M_PrintBig"]; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
for lk in list(p.inputs["Base Color"].links): nt.links.remove(lk)
p.inputs["Base Color"].default_value = (0.0, 0.0, 0.0, 1); p.inputs["Roughness"].default_value = 0.9
p.inputs["Specular IOR Level"].default_value = 0.0; p.inputs["Coat Weight"].default_value = 0.0
nt.links.new(nt.nodes["PHOTO"].outputs["Color"], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = 1.0
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("PHOTO_DONE", OUT)
