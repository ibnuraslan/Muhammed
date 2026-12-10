"""LakeSword v004: render-speed pass (target: every 1080x1920 frame <= 120 s on a 4-core CPU).

blender -b in.blend --python 30_render_speed_v004.py -- out.blend

Measured on frame 1590 (camp, 4 cores): 10.5 s per sample at 48 spp -> 437 s a frame. Profiling showed the pine/fir
twig cards (rays through the canopies for shadows and bounce light) and the light tree as the cost.
  - trees: visible to camera and reflections only (no shadows, no bounce light from them): flat, evenly lit canopies,
    which also suits the bright animated look
  - twig shader: diffuse + alpha (the Principled + Translucent stack cost 20 % more for no visible gain at this size)
  - light tree off; each set's lights are keyed visible only in that set's shots (sun outdoors, fire at the camp,
    the three panels in the museum), so no samples go to lights that cannot reach the frame
  - the unused macro set (emissive dome + 3 lights at x=200, not seen since the v003 macro moved to the shore) is deleted
  - 24 samples, adaptive (threshold 0.05), OpenImageDenoise with albedo + normal
  - the companion (Comp) is removed: person_check.py finds him in no frame of v003/v004 (he walks behind the tents,
    off camera, and through tent.001), so he cost render time and carried hidden hand faults for nothing
"""
import bpy, sys, json, os
OUT = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
c = sc.cycles

for o in list(bpy.data.collections["SET_Macro"].objects):
    bpy.data.objects.remove(o, do_unlink=True)
bpy.data.collections.remove(bpy.data.collections["SET_Macro"])

comp = bpy.data.objects.get("Comp")
if comp:
    for ch in list(comp.children): bpy.data.objects.remove(ch, do_unlink=True)
    bpy.data.objects.remove(comp, do_unlink=True)

for o in sc.objects:
    if o.name.startswith(("I_P_pine", "I_P_fir")):
        o.visible_diffuse = False; o.visible_shadow = False; o.visible_transmission = False; o.visible_volume_scatter = False

for mn in ("pine_tree_01_twig", "fir_tree_01_twig"):
    m = bpy.data.materials[mn]; nt = m.node_tree
    p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    mix = next(n for n in nt.nodes if n.type == 'MIX_SHADER' and n.inputs[1].is_linked and n.inputs[1].links[0].from_node.type == 'BSDF_TRANSPARENT')
    d = nt.nodes.new("ShaderNodeBsdfDiffuse"); d.name = "TwigDiffuse"
    nt.links.new(p.inputs['Base Color'].links[0].from_socket, d.inputs['Color'])
    nt.links.new(d.outputs[0], mix.inputs[2])

# per-set light windows (shots: lake 1-833 + 1218-1452 + 1776-1826, museum 834-1217, camp 1453-1775)
def key_vis(o, f, show):
    o.hide_render = o.hide_viewport = not show
    o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)
def windows(o, wins):
    if o.animation_data: o.animation_data_clear()
    key_vis(o, 1, False)
    for a, b in wins:
        key_vis(o, a, True); key_vis(o, b + 1, False)
    for fc in o.animation_data.action.layers[0].strips[0].channelbag(o.animation_data.action_slot).fcurves:
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
OUTDOOR = [(1, 833), (1218, 1826)]
MUSEUM = [(834, 1217)]
CAMP = [(1453, 1775)]
windows(bpy.data.objects["Sun"], OUTDOOR)
windows(bpy.data.objects["FireLight"], CAMP)
for n in ("MusArea", "MusArea.001", "MusArea.002"):
    windows(bpy.data.objects[n], MUSEUM)

c.use_light_tree = False
c.samples = 24
c.use_adaptive_sampling = True
c.adaptive_threshold = 0.05
c.adaptive_min_samples = 0
c.use_denoising = True
c.denoiser = "OPENIMAGEDENOISE"
c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
c.transparent_max_bounces = 8
sc["render_speed_v004"] = "trees camera+glossy only, twig diffuse, light tree off, per-set lights, 24 spp adaptive"
print("[speed] done")
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
