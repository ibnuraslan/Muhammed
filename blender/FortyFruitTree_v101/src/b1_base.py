"""C27 FortyFruitTree v101, stage 1: base scene (settings, sky gradient world, sun, ground, tree, Leo, grade).
blender -b --python b1_base.py -- <assets_dir> <out.blend>"""
import bpy, sys, math, os
from mathutils import Vector, Matrix
A, OUT = sys.argv[sys.argv.index("--")+1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 60; sc.frame_start, sc.frame_end = 1, 3090
r.engine = 'CYCLES'; sc.cycles.samples = 128; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 16; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
r.film_transparent = False
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = 0.33
def hexc(h, a=1.0):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(((x/12.92) if x <= 0.04045 else ((x+0.055)/1.055)**2.4) for x in c) + (a,)
# ---------------- world: camera rays see the approved radial gradient, lighting sees a soft sky blue
w = bpy.data.worlds.new("SkyGradient"); sc.world = w; w.use_nodes = True; nt = w.node_tree; N = nt.nodes; L = nt.links
for n in list(N): N.remove(n)
out = N.new("ShaderNodeOutputWorld")
tc = N.new("ShaderNodeTexCoord")
sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Window"], sep.inputs[0])
# radial distance from the light centre (0.5, 0.40) in screen space, aspect-corrected (9:16)
mx = N.new("ShaderNodeMath"); mx.operation = 'SUBTRACT'; mx.inputs[1].default_value = 0.5; L.new(sep.outputs[0], mx.inputs[0])
mx2 = N.new("ShaderNodeMath"); mx2.operation = 'MULTIPLY'; mx2.inputs[1].default_value = 0.5625; L.new(mx.outputs[0], mx2.inputs[0])
my = N.new("ShaderNodeMath"); my.operation = 'SUBTRACT'; my.inputs[1].default_value = 0.40; L.new(sep.outputs[1], my.inputs[0])
cmb = N.new("ShaderNodeCombineXYZ"); L.new(mx2.outputs[0], cmb.inputs[0]); L.new(my.outputs[0], cmb.inputs[1])
ln = N.new("ShaderNodeVectorMath"); ln.operation = 'LENGTH'; L.new(cmb.outputs[0], ln.inputs[0])
mr = N.new("ShaderNodeMapRange"); mr.inputs[1].default_value = 0.05; mr.inputs[2].default_value = 0.75; L.new(ln.outputs["Value"], mr.inputs[0])
ramp = N.new("ShaderNodeValToRGB"); L.new(mr.outputs[0], ramp.inputs[0])
ramp.color_ramp.elements[0].color = hexc("#5CCFF5"); ramp.color_ramp.elements[1].color = hexc("#0E8FCF")
ramp.color_ramp.interpolation = 'EASE'
bgc = N.new("ShaderNodeBackground"); bgc.inputs[1].default_value = 1.0; L.new(ramp.outputs[0], bgc.inputs[0]); bgc.name = "CamBG"
bgl = N.new("ShaderNodeBackground"); bgl.inputs[0].default_value = hexc("#7CC8EE"); bgl.inputs[1].default_value = 1.7; bgl.name = "LightBG"
lp = N.new("ShaderNodeLightPath")
mix = N.new("ShaderNodeMixShader"); L.new(lp.outputs["Is Camera Ray"], mix.inputs[0]); L.new(bgl.outputs[0], mix.inputs[1]); L.new(bgc.outputs[0], mix.inputs[2])
L.new(mix.outputs[0], out.inputs[0])
# ---------------- sun (warm key) + cool fill comes from the world
sd = bpy.data.lights.new("Sun", 'SUN'); sd.energy = 6.0; sd.color = (1.0, 0.86, 0.68); sd.angle = math.radians(1.5)
sun = bpy.data.objects.new("Sun", sd); sc.collection.objects.link(sun); sun.rotation_euler = (math.radians(50), 0, math.radians(-40))
# ---------------- textures helper
def pbr(name, folder, scale=1.0, tint=None, sat=1.0, val=1.0, rough_mul=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    bs = N["Principled BSDF"]
    tx = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale, scale)
    L.new(tx.outputs["UV"], mp.inputs[0])
    d = os.path.join(A, "ph", folder, "textures"); files = os.listdir(d)
    def img(key, non_color=False):
        f = [x for x in files if key in x.lower()]
        if not f: return None
        t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(d, f[0]))
        if non_color: t.image.colorspace_settings.name = 'Non-Color'
        L.new(mp.outputs[0], t.inputs[0]); return t
    dif = img("diff"); 
    hs = N.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = sat; hs.inputs["Value"].default_value = val
    L.new(dif.outputs[0], hs.inputs["Color"])
    if tint:
        mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.0
        L.new(hs.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = tint; L.new(mx.outputs[2], bs.inputs["Base Color"])
    else: L.new(hs.outputs[0], bs.inputs["Base Color"])
    ro = img("rough", True)
    if ro:
        mm = N.new("ShaderNodeMath"); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = rough_mul
        L.new(ro.outputs[0], mm.inputs[0]); L.new(mm.outputs[0], bs.inputs["Roughness"])
    no = img("nor_gl", True)
    if no:
        nm = N.new("ShaderNodeNormalMap"); L.new(no.outputs[0], nm.inputs["Color"]); L.new(nm.outputs[0], bs.inputs["Normal"])
    return m
# ---------------- ground: a wide lawn
bpy.ops.mesh.primitive_plane_add(size=160, location=(0, 0, 0)); g = bpy.context.object; g.name = "Lawn"
g.data.materials.append(pbr("Lawn", "leafy_grass", scale=60, tint=(0.62, 1.0, 0.32, 1), sat=1.3, val=1.45))
# ---------------- the tree (Poly Haven Jacaranda, LOD1 realised mesh), scaled to an old orchard tree
TS = 0.29
with bpy.data.libraries.load(os.path.join(A, "ph/jacaranda_tree/jacaranda_tree_2k.blend")) as (fr, to):
    to.objects = ["jacaranda_tree_LOD1"]
tree = to.objects[0]; sc.collection.objects.link(tree); tree.name = "Tree"; tree.scale = (TS, TS, TS)
for m in tree.data.materials:
    if "leaves" in m.name:
        bs = m.node_tree.nodes.get("Principled BSDF")
    # brighten + saturate leaves a little, keep their textures
    for n in m.node_tree.nodes:
        if n.type == 'TEX_IMAGE' and n.image and 'diff' in n.image.name.lower() and 'leaves' in m.name:
            hs = m.node_tree.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 1.3; hs.inputs["Value"].default_value = 1.7
            hs.inputs["Hue"].default_value = 0.48
            for l in list(n.outputs[0].links):
                to_s = l.to_socket; m.node_tree.links.remove(l); m.node_tree.links.new(hs.outputs[0], to_s)
            m.node_tree.links.new(n.outputs[0], hs.inputs["Color"])
# ---------------- Leo Hartley (Tripo GLB), decimated, scaled to 1.85 m
bpy.ops.import_scene.gltf(filepath="/home/user/Muhammed/blender/characters/cast/models/leo_hartley.glb")
leo = [o for o in bpy.context.selected_objects if o.type == 'MESH'][0]; leo.name = "Leo"
for o in bpy.context.selected_objects:
    if o != leo and o.type == 'EMPTY': pass
leo.parent = None
dm = leo.modifiers.new("Decimate", 'DECIMATE'); dm.ratio = 0.075
bpy.context.view_layer.objects.active = leo; bpy.ops.object.modifier_apply(modifier="Decimate")
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
mn = min((leo.matrix_world @ v.co).z for v in leo.data.vertices); mxz = max((leo.matrix_world @ v.co).z for v in leo.data.vertices)
s = 1.85 / (mxz - mn); leo.scale = (s, s, s); bpy.ops.object.transform_apply(scale=True)
mn = min(v.co.z for v in leo.data.vertices)
cx = sum(v.co.x for v in leo.data.vertices)/len(leo.data.vertices); cy = sum(v.co.y for v in leo.data.vertices)/len(leo.data.vertices)
for v in leo.data.vertices: v.co -= Vector((cx, cy, mn))
for o in list(bpy.data.objects):
    if o.type == 'EMPTY': bpy.data.objects.remove(o)
leo.location = (1.6, -1.4, 0); leo.rotation_euler = (0, 0, math.radians(150))
print("LEO verts", len(leo.data.vertices))
# ---------------- compositor grade: saturation x1.3, gentle S-curve
sc.render.compositor_device = "CPU"
gt = bpy.data.node_groups.new("Grade", "CompositorNodeTree"); sc.compositing_node_group = gt
gt.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor')
gt.interface.new_socket("Image", in_out='INPUT', socket_type='NodeSocketColor')
gi = gt.nodes.new("NodeGroupInput"); go = gt.nodes.new("NodeGroupOutput")
rl = gt.nodes.new("CompositorNodeRLayers")
hs = gt.nodes.new("CompositorNodeHueSat"); 
for k, v in (("Saturation", 1.25), ("Value", 1.0)):
    if k in hs.inputs: hs.inputs[k].default_value = v
cv = gt.nodes.new("CompositorNodeCurveRGB"); c = cv.mapping.curves[3]
c.points[0].location = (0, 0); c.points[1].location = (1, 1); c.points.new(0.20, 0.065); c.points.new(0.75, 0.87); cv.mapping.update()   # style gate: deeper shadows, sky and lawn colours kept
gl = gt.nodes.new("CompositorNodeGlare"); 
try: gl.inputs["Type"].default_value = 'Bloom'
except Exception as e: print("GLARE", e)
for k, v in (("Threshold", 0.7), ("Strength", 0.6), ("Size", 0.5)):
    if k in gl.inputs: gl.inputs[k].default_value = v
gt.links.new(rl.outputs["Image"], hs.inputs["Image"]); gt.links.new(hs.outputs["Image"], cv.inputs["Image"])
gt.links.new(cv.outputs["Image"], gl.inputs["Image"]); gt.links.new(gl.outputs["Image"], go.inputs[0])
print("HS inputs", [i.name for i in hs.inputs], "GL inputs", [i.name for i in gl.inputs])
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT)
