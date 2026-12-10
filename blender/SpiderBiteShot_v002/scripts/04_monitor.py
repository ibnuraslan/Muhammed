"""SpiderBiteShot v002 stage B part 4: the monitor pictures. Renders the "live-action" frame (hand + spider, f1700, from the
CGI view's opening camera) and the finished composite (the bite mark, f2089, from its closing camera), both 16:9, without
the CG layer, then puts them on the video-village screen (live until the composite comes back out of the monitor at 2090).
blender -b b.blend --python 04_monitor.py -- <tex_dir> <out.blend>"""
import bpy, sys, os
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; TEX, OUT = a[0], a[1]
sc = bpy.context.scene; O = bpy.data.objects; r = sc.render
cam = bpy.data.objects.new("MON_Cam", bpy.data.cameras.new("MON_Cam")); sc.collection.objects.link(cam)
cam.data.lens = 30; cam.data.sensor_fit = 'AUTO'; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 11
keep = (sc.camera, r.resolution_x, r.resolution_y, r.filepath, r.image_settings.file_format, sc.cycles.samples)
sc.camera = cam; r.resolution_x, r.resolution_y = 960, 540; r.image_settings.file_format = 'PNG'; sc.cycles.samples = 24
CG = [o for o in O if o.name.startswith("CG_")]
def mute(objs, on):
    for o in objs:
        for idb in (o, o.data):
            ad_ = getattr(idb, "animation_data", None)
            if ad_ and ad_.action:
                for lay in ad_.action.layers:
                    for st in lay.strips:
                        for cb in st.channelbags:
                            for fc in cb.fcurves:
                                if "hide" in fc.data_path or "energy" in fc.data_path or "scale" in fc.data_path: fc.mute = on
MARK = O["CG_BiteMark"]
def shot(f, key, name, mark):
    sc.frame_set(f)
    p, t = (Vector(v) for v in sc[key])
    cam.location = p; cam.rotation_euler = (t - p).to_track_quat('-Z', 'Y').to_euler(); cam.data.dof.focus_distance = (t - p).length
    mute(CG + [O["SET_Table"]], True)
    O["SET_Table"].hide_render = False          # v002: the table is hidden only inside the CGI beat
    for o in CG:
        o.hide_render = True
        if o.type == 'LIGHT': o.data.energy = 0.0
    if mark:
        MARK.hide_render = False; MARK.scale = (1, 1, 1)
    r.filepath = os.path.join(TEX, name); bpy.ops.render.render(write_still=True)
    mute(CG + [O["SET_Table"]], False)
shot(1700, "C_CG0", "monitor_live.png", False)
shot(2089, "C_CG1", "monitor_final.png", True)
sc.camera, r.resolution_x, r.resolution_y, r.filepath, r.image_settings.file_format, sc.cycles.samples = keep
bpy.data.objects.remove(cam, do_unlink=True)
# reload the file state of the mark (its visibility keys) by frame-setting; the screen material
scr = O["VV_Screen"]
m = bpy.data.materials.new("M_Screen"); m.use_nodes = True; nt = m.node_tree
for n_ in list(nt.nodes):
    if n_.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n_)
tc = nt.nodes.new("ShaderNodeTexCoord")
i1 = nt.nodes.new("ShaderNodeTexImage"); i1.image = bpy.data.images.load(os.path.join(TEX, "monitor_live.png"))
i2 = nt.nodes.new("ShaderNodeTexImage"); i2.image = bpy.data.images.load(os.path.join(TEX, "monitor_final.png"))
for i_ in (i1, i2): nt.links.new(tc.outputs["UV"], i_.inputs[0])
mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.name = "Swap"
nt.links.new(i1.outputs["Color"], mx.inputs["A"]); nt.links.new(i2.outputs["Color"], mx.inputs["B"])
em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 1.25
nt.links.new(mx.outputs["Result"], em.inputs["Color"])
gl = nt.nodes.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.08
ad = nt.nodes.new("ShaderNodeAddShader"); nt.links.new(em.outputs[0], ad.inputs[0]); nt.links.new(gl.outputs[0], ad.inputs[1])
fac = nt.nodes.new("ShaderNodeMixShader"); fac.inputs["Fac"].default_value = 0.0
nt.links.new(em.outputs[0], fac.inputs[1]); nt.links.new(ad.outputs[0], fac.inputs[2])
nt.links.new(fac.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
mx.inputs["Factor"].default_value = 0.0; mx.inputs["Factor"].keyframe_insert("default_value", frame=1)
mx.inputs["Factor"].keyframe_insert("default_value", frame=2089)
mx.inputs["Factor"].default_value = 1.0; mx.inputs["Factor"].keyframe_insert("default_value", frame=2090)
scr.data.materials.clear(); scr.data.materials.append(m)
# UVs: the plane's default UVs map the image across the screen (it faces -y after its 90 deg tilt)
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("MONITOR_DONE", OUT)
