# EagleBeak_v101 step 1: assemble the base scene.
#   blender -b --factory-startup --python build_set.py -- <ToucanBeak_v009.blend> <eagle_cut.blend> <out.blend>
# Appends the clinic set, printer, props and the two MPFB gloved vets (used ONLY as forearm+hand in macros)
# from ToucanBeak_v009 (same credited assets), repaints the clinic teal, adds the recoloured CC0 eagle scan,
# the sky-gradient world, and 1080x1920 60 fps Cycles settings.
import bpy, sys, math
from mathutils import Vector

a = sys.argv[sys.argv.index("--") + 1:]
SRC, EAG, OUT = a
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

KEEP_PREFIX = ("Clinic_ceiling", "Clinic_floor", "Wall_", "WallW_", "Win_", "Lamp_", "Exam_lamp", "Exam_top", "Table_leg_",
               "Table_shelf", "Towel", "desk", "chair", "Monitor", "Mouse", "Printer_root", "Printer_void", "Nozzle",
               "Side_bench", "Bench_leg_", "Supplies_", "Shelf_", "cabinet", "Clinic_plant", "Desk_plant", "Photo_",
               "Glue_syringe", "Pin", "Tweezers", "VetA", "VetB", "Perch_enclosure", "Ground", "fence", "Exam_key",
               "Exam_rim", "Clinic_fill")
with bpy.data.libraries.load(SRC, link=False) as (src, dst):
    dst.objects = [n for n in src.objects if n.startswith(KEEP_PREFIX) and not n.startswith("Photo_2")]
for o in dst.objects:
    if o is None:
        continue
    sc.collection.objects.link(o)
    if o.animation_data:
        o.animation_data_clear()
    if o.type == 'MESH' and o.data.shape_keys and o.data.shape_keys.animation_data:
        o.data.shape_keys.animation_data_clear()
# parents that were not appended
for o in sc.objects:
    if o.parent and o.parent.name not in sc.objects:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
for v in ("VetA", "VetB"):
    r = bpy.data.objects[v]
    for pb in r.pose.bones:
        pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.rotation_euler = (0, 0, 0); pb.scale = (1, 1, 1)
# keyed visibility left from the old film -> show everything
for o in sc.objects:
    o.hide_render = False; o.hide_viewport = False

# ---- repaint the clinic: teal walls, light ceiling, blue-grey floor
def flat(name, col, rough=0.6):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = col; b.inputs["Roughness"].default_value = rough
    return m
teal = flat("Wall_teal", (0.025, 0.30, 0.38, 1), 0.55)
ceil = flat("Ceiling_white", (0.85, 0.9, 0.92, 1), 0.7)
for o in sc.objects:
    if o.name.startswith(("Wall_", "WallW_")):
        o.data.materials.clear(); o.data.materials.append(teal)
    if o.name == "Clinic_ceiling":
        o.data.materials.clear(); o.data.materials.append(ceil)
fl = bpy.data.objects["Clinic_floor"].active_material
if fl and fl.use_nodes:
    for n in fl.node_tree.nodes:
        if n.type == 'BSDF_PRINCIPLED' and not n.inputs["Base Color"].is_linked:
            n.inputs["Base Color"].default_value = (0.55, 0.62, 0.66, 1)

# ---- clinic lights: a little softer and warmer than the old film (teal walls bounce a lot of light)
for n, e in (("Clinic_fill", 80), ("Lamp_0", 150), ("Lamp_1", 150), ("Lamp_2", 150), ("Lamp_3", 150), ("Exam_key", 300)):
    L_ = bpy.data.objects.get(n)
    if L_:
        L_.data.energy = e; L_.data.color = (1.0, 0.95, 0.88)
# ---- eagle (CC0 scan recoloured as a bald eagle) + its cut-off beak tip
with bpy.data.libraries.load(EAG, link=False) as (src, dst):
    dst.objects = ["Eagle_body", "Beak_tip"]
for o in dst.objects:
    sc.collection.objects.link(o)
exec(open(__file__.replace("build_set.py", "eagle_mat.py")).read())
bald_material(bpy.data.objects["Eagle_body"].data.materials[0])

# ---- sky gradient world (#5CCFF5 at the horizon -> #0E8FCF at the top), no clouds
def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (1,)
w = bpy.data.worlds.new("Sky_gradient"); sc.world = w; w.use_nodes = True
N = w.node_tree.nodes; L = w.node_tree.links
bg = N["Background"]; bg.inputs[1].default_value = 1.0
tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sp.inputs[0])
ramp = N.new("ShaderNodeValToRGB"); L.new(sp.outputs[2], ramp.inputs[0])
# AgX Punchy cannot display #5CCFF5 itself (it compresses bright saturated cyan), so these linear inputs are
# calibrated (probe renders, with the grade below) to land closest to it: horizon ~#6FADD3, top ~#247FC6.
ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0.12, 0.55, 1.0, 1)
ramp.color_ramp.elements[1].position = 0.75; ramp.color_ramp.elements[1].color = (0.05, 0.40, 1.0, 1)
stm = N.new("ShaderNodeMapRange"); L.new(sp.outputs[2], stm.inputs[0]); stm.inputs[1].default_value = 0.0; stm.inputs[2].default_value = 0.75
stm.inputs[3].default_value = 2.2; stm.inputs[4].default_value = 1.4; L.new(stm.outputs[0], bg.inputs[1])
# camera rays see the calibrated gradient; lighting gets a softer, less saturated sky so the warm sun key dominates
lp = N.new("ShaderNodeLightPath"); bl = N.new("ShaderNodeBackground"); bl.inputs[0].default_value = (0.55, 0.72, 0.95, 1); bl.inputs[1].default_value = 0.55
ms = N.new("ShaderNodeMixShader"); L.new(lp.outputs["Is Camera Ray"], ms.inputs[0]); L.new(bl.outputs[0], ms.inputs[1]); L.new(bg.outputs[0], ms.inputs[2])
L.new(ms.outputs[0], N["World Output"].inputs[0])
L.new(ramp.outputs[0], bg.inputs[0])

# ---- render settings (final)
r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 60; r.engine = 'CYCLES'
sc.cycles.samples = 128; sc.cycles.use_denoising = True
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
r.use_motion_blur = True; r.motion_blur_shutter = 0.5
sc.frame_start, sc.frame_end = 1, 2521
# ---- grade (STYLE_BIBLE 3): saturation x1.3 in the compositor (CPU) + a mild S-curve in colour management
ng = bpy.data.node_groups.new("Grade", "CompositorNodeTree"); sc.compositing_node_group = ng
ng.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor')
rl = ng.nodes.new("CompositorNodeRLayers"); hs = ng.nodes.new("CompositorNodeHueSat"); go = ng.nodes.new("NodeGroupOutput")
hs.inputs["Saturation"].default_value = 1.3
ng.links.new(rl.outputs["Image"], hs.inputs["Image"]); ng.links.new(hs.outputs[0], go.inputs[0])
r.use_compositing = True
try:
    r.compositor_device = 'CPU'
except Exception:
    pass
vs = sc.view_settings; vs.use_curve_mapping = True
c = vs.curve_mapping.curves[3]
pts = [(0.0, 0.0), (0.22, 0.18), (0.5, 0.5), (0.78, 0.84), (1.0, 1.0)]
while len(c.points) < len(pts): c.points.new(0.5, 0.5)
for p_, (x, y) in zip(c.points, pts): p_.location = (x, y)
vs.curve_mapping.update()
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("BASE_OK", len(sc.objects))
