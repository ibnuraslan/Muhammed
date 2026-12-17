"""C25 CantBlink v101: build the whole film.
blender -b --python build.py -- OUT.blend
Sets (one scene, one camera):
  OR clinic at the origin (the Eye hologram floats above the table; close-ups of the Eye happen here too)
  School corridor at x=+40
  Mia's room at x=+80
Timing: TIMING.md (2.5 words/s + 0.5 s breaks), 60 fps, frames 1..3180.
"""
import bpy, sys, os, math, random
import numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import eye as EYE
import posing as P

ROOT = os.path.abspath(os.path.join(HERE, ".."))
SF = "/tmp/claude-0/s/084641947798/scratchpad/sf/dl"
ASSETS = os.path.join(ROOT, "assets")
OUT = sys.argv[sys.argv.index("--") + 1]
FPS = 60


def F(t):
    return int(round(1 + t * FPS))


# ------------------------------------------------------------------ helpers
def link_from(path, prefix):
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.objects = list(src.objects)
    obs = []
    for o in dst.objects:
        if o is None:
            continue
        bpy.context.collection.objects.link(o)
        obs.append(o)
    return obs


def import_glb(path, name, target=None, axis=2, loc=(0, 0, 0), rotz=0.0, floor=True):
    """Import a GLB under one parent empty, scaled so its size along `axis` = target (m)."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(root)
    tops = [o for o in new if o.parent is None]
    for o in tops:
        o.parent = root
    bpy.context.view_layer.update()
    pts = []
    for o in new:
        if o.type == "MESH" and o.name not in ("Icosphere",):
            M = o.matrix_world
            v = o.data.vertices
            if len(v) == 0:
                continue
            step = max(1, len(v) // 3000)
            pts += [M @ v[i].co for i in range(0, len(v), step)]
    P_ = np.array([p[:] for p in pts])
    lo, hi = P_.min(0), P_.max(0)
    s = 1.0
    if target:
        s = target / (hi[axis] - lo[axis])
    root.scale = (s, s, s)
    c = (lo + hi) / 2
    root.rotation_euler = (0, 0, rotz)
    # put the bbox bottom-centre at loc
    off = Matrix.Rotation(rotz, 4, "Z") @ Vector((-c[0] * s, -c[1] * s, -lo[2] * s if floor else -c[2] * s))
    root.location = Vector(loc) + off
    for o in new:
        if o.name.startswith("Icosphere"):
            o.hide_render = True; o.hide_viewport = True
    return root, new


def mat(name, col, rough=0.4, metal=0.0, spec=0.5, emit=None, es=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*col, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    p.inputs["Specular IOR Level"].default_value = spec
    if emit:
        p.inputs["Emission Color"].default_value = (*emit, 1)
        p.inputs["Emission Strength"].default_value = es
    return m


def plane(name, size, loc, rot, m):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name
    o.scale = (size[0], size[1], 1)
    o.data.materials.append(m)
    return o


def area(name, loc, tgt, energy, size, col=(1, 1, 1), shape="RECTANGLE", sy=None):
    l = bpy.data.lights.new(name, "AREA"); l.energy = energy; l.color = col
    l.shape = shape; l.size = size
    if sy:
        l.size_y = sy
    o = bpy.data.objects.new(name, l); bpy.context.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def keyv(node_or_obj, path, frames_vals, idx=None):
    for f, v in frames_vals:
        if idx is None:
            setattr_path(node_or_obj, path, v)
            node_or_obj.keyframe_insert(path, frame=f)
        else:
            getattr(node_or_obj, path)[idx] = v
            node_or_obj.keyframe_insert(path, index=idx, frame=f)


def setattr_path(o, path, v):
    setattr(o, path, v)


def key_value_node(m, label, fv):
    n = m.node_tree.nodes[label]
    for f, v in fv:
        n.outputs[0].default_value = v
        n.outputs[0].keyframe_insert("default_value", frame=f)


def smooth_all():
    for a in bpy.data.actions:
        for fc in P.fcurves_of(a):
            for kp in fc.keyframe_points:
                if kp.interpolation != "CONSTANT":
                    kp.interpolation = "BEZIER"
                    kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"


# ------------------------------------------------------------------ scene
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, 3180
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.engine = "CYCLES"
sc.cycles.samples = 128
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 8
sc.cycles.transparent_max_bounces = 16
sc.render.use_motion_blur = True
sc.render.motion_blur_shutter = 0.4
vs = sc.view_settings
vs.view_transform = "Standard"; vs.look = "Medium High Contrast"; vs.exposure = -1.1

# post grade (STYLE_BIBLE: saturation x1.4 and an S-curve)
def comp_grade(sat=1.15):
    ng = bpy.data.node_groups.new("Grade", "CompositorNodeTree")
    sc.compositing_node_group = ng
    gi = ng.nodes.new("NodeGroupInput"); go = ng.nodes.new("NodeGroupOutput")
    ng.interface.new_socket("Image", in_out="INPUT", socket_type="NodeSocketColor")
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl = ng.nodes.new("CompositorNodeRLayers")
    hs = ng.nodes.new("CompositorNodeHueSat")
    try:
        hs.inputs["Saturation"].default_value = sat
    except Exception:
        hs.color_saturation = sat
    cv = ng.nodes.new("CompositorNodeCurveRGB")
    c = cv.mapping.curves[3]
    c.points[0].location = (0, 0); c.points[1].location = (1, 1)
    c.points.new(0.22, 0.09); c.points.new(0.78, 0.91)
    cv.mapping.update()
    ng.links.new(rl.outputs["Image"], hs.inputs["Image"])
    ng.links.new(hs.outputs["Image"], cv.inputs["Image"])
    ng.links.new(cv.outputs["Image"], go.inputs[0])
try:
    sc.render.compositor_device = "CPU"
except Exception as e:
    print("compositor_device", e)
comp_grade()

# world: the approved sky-blue gradient for camera rays, soft blue-white fill for lighting
w = bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True
nt = w.node_tree; N = nt.nodes; L = nt.links
bg = N["Background"]; bg.inputs[0].default_value = (0.55, 0.75, 0.95, 1); bg.inputs[1].default_value = 0.6
tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ")
L.new(tc.outputs["Window"], sep.inputs[0])
# radial-ish gradient: light near horizon/centre-bottom, deep at the top/edges
mr = N.new("ShaderNodeMapRange"); mr.inputs[1].default_value = 0.3; mr.inputs[2].default_value = 1.0
L.new(sep.outputs["Y"], mr.inputs[0])
ramp = N.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].color = (0.107, 0.623, 0.913, 1)   # #5CCFF5 (linear)
ramp.color_ramp.elements[1].color = (0.0044, 0.275, 0.624, 1)  # #0E8FCF (linear)
L.new(mr.outputs[0], ramp.inputs[0])
skyb = N.new("ShaderNodeBackground"); skyb.inputs[1].default_value = 1.0
L.new(ramp.outputs[0], skyb.inputs[0])
lp = N.new("ShaderNodeLightPath"); mx = N.new("ShaderNodeMixShader")
L.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); L.new(bg.outputs[0], mx.inputs[1]); L.new(skyb.outputs[0], mx.inputs[2])
L.new(mx.outputs[0], N["World Output"].inputs[0])

# ================================================================== SET 1: OR CLINIC (origin)
_objs0 = set(bpy.data.objects)
EYE_C = Vector((0, 0, 1.55))
eyed = EYE.build(tuple(EYE_C))
eroot = eyed["root"]

wall = mat("OR_wall", (0.05, 0.45, 0.58), rough=0.5)        # teal-cyan walls
wall2 = mat("OR_wall_panel", (0.45, 0.78, 0.85), rough=0.35)
floor_m = mat("OR_floor", (0.30, 0.48, 0.58), rough=0.18, spec=0.6)
ceil_m = mat("OR_ceiling", (0.92, 0.96, 0.98), rough=0.6)
plane("OR_floor", (9, 9), (0, 0, 0), (0, 0, 0), floor_m)
plane("OR_ceiling", (9, 9), (0, 0, 3.3), (math.pi, 0, 0), ceil_m)
plane("OR_back", (9, 3.3), (0, 3.2, 1.65), (math.pi / 2, 0, 0), wall)
plane("OR_left", (9, 3.3), (-3.6, 0, 1.65), (math.pi / 2, 0, math.pi / 2), wall)
plane("OR_right", (9, 3.3), (3.6, 0, 1.65), (math.pi / 2, 0, -math.pi / 2), wall)
plane("OR_front", (9, 3.3), (0, -4.5, 1.65), (math.pi / 2, 0, math.pi), wall)
# light wall panels (glowing) on the back wall for depth
for i, x in enumerate((-2.4, -0.8, 0.8, 2.4)):
    plane("OR_panel%d" % i, (1.2, 2.0), (x, 3.18, 1.45), (math.pi / 2, 0, 0), wall2)
lightpanel = mat("OR_lightpanel", (1, 1, 1), emit=(0.95, 0.98, 1.0), es=2.5)
for i, (x, y) in enumerate(((-1.2, -0.8), (1.2, -0.8), (-1.2, 1.2), (1.2, 1.2))):
    plane("OR_ceil_light%d" % i, (1.1, 1.1), (x, y, 3.28), (math.pi, 0, 0), lightpanel)

table, _ = import_glb(os.path.join(SF, "ortable/ortable.glb"), "OR_table", target=2.0, axis=0, loc=(0, 0.15, 0), rotz=0)
lamps, _ = import_glb(os.path.join(SF, "orlamps/orlamps.glb"), "OR_lamps", target=1.3, axis=2, loc=(0.6, 1.2, 2.5))
mons = None  # ceiling monitors dropped: off-frame in the wide, and they showed in the whip
# hologram projector disc on the table, under the Eye
holo_m = mat("Holo_ring", (0.2, 0.85, 1.0), emit=(0.2, 0.85, 1.0), es=8)
bpy.ops.mesh.primitive_torus_add(major_radius=0.32, minor_radius=0.012, location=(0, 0.1, 1.02))
ring = bpy.context.active_object; ring.name = "Holo_ring"; ring.data.materials.append(holo_m)
beam_m = bpy.data.materials.new("Holo_beam"); beam_m.use_nodes = True
bn = beam_m.node_tree.nodes; bl = beam_m.node_tree.links
em = bn.new("ShaderNodeEmission"); em.inputs[0].default_value = (0.25, 0.85, 1.0, 1); em.inputs[1].default_value = 0.5
tr = bn.new("ShaderNodeBsdfTransparent"); ms = bn.new("ShaderNodeAddShader")
bl.new(em.outputs[0], ms.inputs[0]); bl.new(tr.outputs[0], ms.inputs[1]); bl.new(ms.outputs[0], bn["Material Output"].inputs[0])
bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=0.32, radius2=0.55, depth=0.32, location=(0, 0.1, 1.18), end_fill_type="NOTHING")
beam = bpy.context.active_object; beam.name = "Holo_beam"; beam.data.materials.append(beam_m)
# "nowhere" backdrop for the Eye close-ups: the approved sky-blue radial gradient, faded out for the OR reveal
bd_m = bpy.data.materials.new("EyeBackdrop"); bd_m.use_nodes = True
bnn = bd_m.node_tree.nodes; bll = bd_m.node_tree.links
gtc = bnn.new("ShaderNodeTexCoord"); gr = bnn.new("ShaderNodeTexGradient"); gr.gradient_type = "SPHERICAL"
gmp = bnn.new("ShaderNodeMapping"); gmp.inputs["Scale"].default_value = (0.42, 0.42, 0.42)
bll.new(gtc.outputs["Object"], gmp.inputs[0]); bll.new(gmp.outputs[0], gr.inputs[0])
grr = bnn.new("ShaderNodeValToRGB")
grr.color_ramp.elements[0].color = (0.0044, 0.275, 0.624, 1); grr.color_ramp.elements[1].color = (0.107, 0.623, 0.913, 1)
grr.color_ramp.elements[1].position = 0.85
bll.new(gr.outputs["Fac"], grr.inputs[0])
bem = bnn.new("ShaderNodeEmission"); bem.inputs[1].default_value = 1.0
bll.new(grr.outputs[0], bem.inputs[0])
btr = bnn.new("ShaderNodeBsdfTransparent"); bmx = bnn.new("ShaderNodeMixShader")
bv = bnn.new("ShaderNodeValue"); bv.name = bv.label = "BACKDROP"; bv.outputs[0].default_value = 1.0
bll.new(bv.outputs[0], bmx.inputs[0]); bll.new(btr.outputs[0], bmx.inputs[1]); bll.new(bem.outputs[0], bmx.inputs[2])
bll.new(bmx.outputs[0], bnn["Material Output"].inputs[0])
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 1.6, 1.55), rotation=(math.pi / 2, 0, 0))
backdrop = bpy.context.active_object; backdrop.name = "EyeBackdrop"; backdrop.scale = (14.0, 8.0, 1)
backdrop.data.materials.append(bd_m)
backdrop.visible_shadow = False
backdrop.visible_diffuse = False; backdrop.visible_glossy = False
# the catch light lights ONLY the eyeball (light linking): a strong cornea glint without shiny skin or white brows
_rc = bpy.data.collections.new("CatchReceivers"); _rc.objects.link(eyed["ball"])
eye_catch_ref = None
# OR lights
area("OR_key", (-1.6, -2.4, 2.8), (0.3, 0, 1.4), 450, 2.2, (1.0, 0.95, 0.88))
area("OR_fill", (2.4, -2.2, 1.8), (0, 0, 1.3), 160, 2.5, (0.75, 0.9, 1.0))
area("OR_top", (0, 0.2, 3.2), (0, 0.2, 0), 220, 2.5)
area("OR_rim", (0.6, 2.6, 2.4), (0.6, 0, 1.5), 300, 1.5, (0.95, 0.95, 1.0))
# eye close-up lights (only matter near the Eye)
eye_key = area("EYE_key", (0.95, -0.75, 2.15), tuple(EYE_C), 105, 0.4, (1.0, 0.95, 0.90))
eye_catch = area("EYE_catch", (-0.35, -2.2, 2.05), tuple(EYE_C), 1200, 0.045, (1.0, 1.0, 1.0))
eye_catch.light_linking.receiver_collection = bpy.data.collections['CatchReceivers']; eye_catch.visible_diffuse = False; eye_catch.visible_transmission = False; eye_catch.visible_volume_scatter = False
eye_fill = area("EYE_fill", (-1.0, -0.7, 1.2), tuple(EYE_C), 10, 0.8, (0.25, 0.60, 1.0))

# ---- Leo (doctor, teal scrubs by recolour)
leo_obs = link_from(os.path.join(ASSETS, "leo_rig.blend"), "leo")
leo = next(o for o in leo_obs if o.type == "ARMATURE")
leo_body = next(o for o in leo_obs if o.type == "MESH")
leo.location = (1.18, 0.05, 0)
leo.rotation_euler = (0, 0, math.radians(-50))


def recolour_scrubs(body, shirt_hue=(0.55, 0.75), pants=True, scrub=(0.02, 0.42, 0.40)):
    """Teal scrubs: the navy shirt is found by hue in the texture; the trousers by the leg vertex groups."""
    m = body.active_material
    nt = m.node_tree; N = nt.nodes; L = nt.links
    p = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    if not p.inputs["Base Color"].is_linked:
        return
    src = p.inputs["Base Color"].links[0].from_socket
    sep = N.new("ShaderNodeSeparateColor"); sep.mode = "HSV"
    L.new(src, sep.inputs[0])
    # shirt mask: navy (hue 0.55-0.75) & saturation > 0.15
    h1 = N.new("ShaderNodeMath"); h1.operation = "COMPARE"; h1.inputs[1].default_value = sum(shirt_hue) / 2; h1.inputs[2].default_value = (shirt_hue[1] - shirt_hue[0]) / 2
    L.new(sep.outputs[0], h1.inputs[0])
    s1 = N.new("ShaderNodeMath"); s1.operation = "GREATER_THAN"; s1.inputs[1].default_value = 0.15
    L.new(sep.outputs[1], s1.inputs[0])
    shirt = N.new("ShaderNodeMath"); shirt.operation = "MULTIPLY"; L.new(h1.outputs[0], shirt.inputs[0]); L.new(s1.outputs[0], shirt.inputs[1])
    mask = shirt
    if pants:
        at = N.new("ShaderNodeAttribute"); at.attribute_name = "pants"
        mx_ = N.new("ShaderNodeMath"); mx_.operation = "MAXIMUM"
        L.new(shirt.outputs[0], mx_.inputs[0]); L.new(at.outputs["Fac"], mx_.inputs[1]); mask = mx_
    # recoloured: scrub colour scaled by the texture's value (keeps folds/shading)
    val = N.new("ShaderNodeMath"); val.operation = "MULTIPLY"; val.inputs[1].default_value = 2.2
    L.new(sep.outputs[2], val.inputs[0])
    vcl = N.new("ShaderNodeMath"); vcl.operation = "MINIMUM"; vcl.inputs[1].default_value = 1.4
    L.new(val.outputs[0], vcl.inputs[0])
    tint = N.new("ShaderNodeMix"); tint.data_type = "RGBA"; tint.blend_type = "MULTIPLY"
    tint.inputs["Factor"].default_value = 1.0
    tint.inputs["A"].default_value = (*scrub, 1)
    L.new(vcl.outputs[0], tint.inputs["B"])
    mix_ = N.new("ShaderNodeMix"); mix_.data_type = "RGBA"
    L.new(mask.outputs[0], mix_.inputs["Factor"]); L.new(src, mix_.inputs["A"]); L.new(tint.outputs["Result"], mix_.inputs["B"])
    L.new(mix_.outputs["Result"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.55
    if p.inputs["Roughness"].is_linked:
        L.remove(p.inputs["Roughness"].links[0])
    p.inputs["Specular IOR Level"].default_value = 0.35


def pants_attr(body):
    me = body.data
    gi = {g.index: g.name for g in body.vertex_groups}
    at = me.attributes.new("pants", "FLOAT", "POINT")
    for v in me.vertices:
        wl = sum(g.weight for g in v.groups if gi[g.group].startswith(("upperleg", "lowerleg")))
        wf = sum(g.weight for g in v.groups if gi[g.group].startswith("foot"))
        z = v.co.z
        wa = sum(g.weight for g in v.groups if gi[g.group].startswith(("upperarm", "lowerarm", "wrist", "clavicle")))
        at.data[v.index].value = 1.0 if (wf < 0.3 and wa < 0.2 and 0.13 < z < 0.565 * 1.85 and (wl > 0.3 or z < 0.565 * 1.85)) else 0.0


pants_attr(leo_body)
recolour_scrubs(leo_body)

SET_OR = set(bpy.data.objects) - _objs0
# ================================================================== SET 2: CORRIDOR (x = +40), built from the locker asset
CX = 40.0
CW = 3.4          # corridor width
CL = 22.0         # length along +Y
tile = bpy.data.materials.new("Cor_floor"); tile.use_nodes = True
tn = tile.node_tree.nodes; tl = tile.node_tree.links
chk = tn.new("ShaderNodeTexChecker"); chk.inputs["Scale"].default_value = 1.0
chk.inputs["Color1"].default_value = (0.62, 0.70, 0.74, 1); chk.inputs["Color2"].default_value = (0.20, 0.48, 0.62, 1)
tcx = tn.new("ShaderNodeTexCoord"); mp = tn.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.6, 1.6, 1.6)
tl.new(tcx.outputs["Object"], mp.inputs[0]); tl.new(mp.outputs[0], chk.inputs[0])
pb_ = tn["Principled BSDF"]; tl.new(chk.outputs[0], pb_.inputs["Base Color"]); pb_.inputs["Roughness"].default_value = 0.12
plane("Cor_floor", (CW, CL), (CX, CL / 2 - 2, 0), (0, 0, 0), tile)
cwall = mat("Cor_wall", (0.10, 0.55, 0.66), rough=0.5)        # teal paint above the lockers
cwall_lo = mat("Cor_wall_low", (0.85, 0.92, 0.94), rough=0.5)
plane("Cor_ceiling", (CW, CL), (CX, CL / 2 - 2, 3.1), (math.pi, 0, 0), mat("Cor_ceil", (0.93, 0.96, 0.98), rough=0.6))
for sd in (-1, 1):
    plane("Cor_wall_%d" % sd, (CL, 3.1), (CX + sd * CW / 2, CL / 2 - 2, 1.55), (math.pi / 2, 0, -sd * math.pi / 2), cwall)
plane("Cor_back", (CW, 3.1), (CX, -3.5, 1.55), (math.pi / 2, 0, math.pi), cwall)
# end wall with a big window opening (sky shows through)
endy = CL - 2
for nm, sz, lc in (("Cor_end_L", (0.7, 3.1), (CX - CW / 2 + 0.35, endy, 1.55)), ("Cor_end_R", (0.7, 3.1), (CX + CW / 2 - 0.35, endy, 1.55)),
                   ("Cor_end_B", (CW, 0.8), (CX, endy, 0.4)), ("Cor_end_T", (CW, 0.5), (CX, endy, 2.85))):
    plane(nm, sz, lc, (math.pi / 2, 0, 0), cwall)
frame_m = mat("Cor_winframe", (0.95, 0.95, 0.95), rough=0.3)
for nm, sz, lc in (("Cor_mull_V", (0.06, 1.8), (CX, endy - 0.02, 1.7)), ("Cor_mull_H", (2.0, 0.06), (CX, endy - 0.02, 1.7))):
    plane(nm, sz, lc, (math.pi / 2, 0, 0), frame_m)
plane("Cor_end_cover", (CW, 0.62), (CX, endy - 0.04, 2.83), (math.pi / 2, 0, math.pi), cwall)
# bright sky glow behind the end window (the transition pushes into this light)
glow_m = mat("Cor_windowglow", (1, 1, 1), emit=(0.75, 0.92, 1.0), es=6.0)
plane("Cor_windowglow", (CW + 1.0, 3.4), (CX, endy + 0.6, 1.6), (math.pi / 2, 0, 0), glow_m)
cl_m = mat("Cor_light", (1, 1, 1), emit=(1.0, 0.98, 0.95), es=5)
for i in range(7):
    plane("Cor_ceil_light%d" % i, (0.6, 1.4), (CX, -1 + i * 3.0, 3.08), (math.pi, 0, 0), cl_m)
# lockers: instance the three coloured lockers along both walls
lock_root, lock_obs = import_glb(os.path.join(SF, "lockers/lockers.glb"), "Lockers_src", target=2.0, axis=2, loc=(CX, -30, 0))
lock_meshes = [o for o in lock_obs if o.type == "MESH"]
bpy.context.view_layer.update()
lockers = []
for sd in (-1, 1):
    y = -2.6
    k = 0
    while y < endy - 1.0:
        for lm in lock_meshes:
            if y >= endy - 1.0:
                break
            c = lm.copy(); bpy.context.collection.objects.link(c)
            c.parent = None
            c.matrix_world = lm.matrix_world.copy()
            # move/rotate: the locker source faces -X; place against the wall, facing the corridor centre
            bpy.context.view_layer.update()
            M = Matrix.Translation((CX + sd * (CW / 2 - 0.27), y + 0.465, 0)) @ Matrix.Rotation(0 if sd > 0 else math.pi, 4, "Z") @ \
                Matrix.Translation(-Vector((lm.matrix_world.translation.x, lm.matrix_world.translation.y, 0)))
            c.matrix_world = M @ lm.matrix_world
            lockers.append(c)
            y += 0.93
            k += 1
lock_root.hide_render = True
LOCK_TINT = {"BLUE": (0.10, 0.38, 0.95), "RED": (1.0, 0.42, 0.10), "YELLOW": (1.0, 0.78, 0.15)}
for lm in lock_meshes:
    for m in lm.data.materials:
        key = next((k for k in LOCK_TINT if k in m.name.upper()), None)
        pp = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if key and pp and pp.inputs["Base Color"].is_linked:
            srcs = pp.inputs["Base Color"].links[0].from_socket
            hs = m.node_tree.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 0.0
            mixm = m.node_tree.nodes.new("ShaderNodeMix"); mixm.data_type = "RGBA"; mixm.blend_type = "MULTIPLY"
            mixm.inputs["Factor"].default_value = 1.0; mixm.inputs["B"].default_value = (*LOCK_TINT[key], 1)
            m.node_tree.links.new(srcs, hs.inputs["Color"]); m.node_tree.links.new(hs.outputs[0], mixm.inputs["A"])
            m.node_tree.links.new(mixm.outputs["Result"], pp.inputs["Base Color"])
            pp.inputs["Roughness"].default_value = 0.3
            if pp.inputs["Roughness"].is_linked:
                m.node_tree.links.remove(pp.inputs["Roughness"].links[0])
            pp.inputs["Metallic"].default_value = 0.3
for o in lock_obs:
    o.hide_render = True
area("Cor_fill", (CX, -2.5, 2.5), (CX, 6, 1.0), 900, 3.0, (1.0, 0.97, 0.92))
area("Cor_fill2", (CX, 8, 2.9), (CX, 8, 0), 700, 3.0, (0.95, 0.97, 1.0))
area("Cor_fill3", (CX, 14, 2.9), (CX, 14, 0), 500, 3.0, (0.95, 0.97, 1.0))
sun = bpy.data.lights.new("Sun", "SUN"); sun.energy = 3.5; sun.angle = math.radians(3); sun.color = (1.0, 0.95, 0.85)
suno = bpy.data.objects.new("Sun", sun); bpy.context.collection.objects.link(suno)
suno.rotation_euler = (math.radians(55), 0, math.radians(200))

# ---- kids (CC rigged free assets, scaled to ~1.38 m)
KID_SNAP = {}
def import_kid(name, path, loc, rotz, height=1.38):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.name.startswith("Icosphere"):
            bpy.data.objects.remove(o)
    new = [o for o in bpy.data.objects if o not in before]
    rig = next(o for o in new if o.type == "ARMATURE")
    top = next(o for o in new if o.parent is None)
    top.name = name + "_root"
    s = height / 1.655
    top.scale = (top.scale[0] * s, top.scale[1] * s, top.scale[2] * s)
    top.location = loc
    top.rotation_mode = "XYZ"
    top.rotation_euler.z = rotz
    rig.name = "RIG_" + name
    sc.frame_set(0); bpy.context.view_layer.update()
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
    KID_SNAP[rig.name] = P.snapshot(rig)
    for o in new:
        if o.type == "MESH":
            o.name = name + "_body" if len(o.data.vertices) > 8000 else name + "_face"
    bpy.context.view_layer.update()
    return rig, new

KIDS = {}
for nm, f, loc, rz in (("kid1", "boy1", (CX - 0.82, 4.6, 0), math.radians(-55)),
                       ("kid2", "boy2", (CX + 0.95, 6.35, 0), math.radians(-60)),
                       ("kid3", "boy3", (CX + 0.62, 5.95, 0), math.radians(-15))):
    KIDS[nm] = import_kid(nm, os.path.join(SF, f, f + ".glb"), loc, rz)

SET_COR = set(bpy.data.objects) - _objs0 - SET_OR
# ================================================================== SET 3: MIA'S ROOM (x = +80)
MX = 80.0
room, room_obs = import_glb(os.path.join(SF, "bedroom/bedroom.glb"), "Bedroom", target=2.7, axis=2, loc=(MX, 0, 0))
for o in room_obs:
    if o.type != "MESH":
        continue
    mn = o.data.materials[0].name if o.data.materials else ""
    if mn.startswith("Dinding"):          # walls -> bright sky-teal paint
        m = o.data.materials[0]
        pp = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        for l_ in list(pp.inputs["Base Color"].links):
            m.node_tree.links.remove(l_)
        pp.inputs["Base Color"].default_value = (0.16, 0.58, 0.72, 1)
    if mn.startswith("Jendela"):         # window glass -> fully clear (the camera enters through it)
        o.hide_render = True
    if mn.startswith("Atap"):            # ceiling: bright white
        o.data.materials[0] = mat("Room_ceiling", (0.93, 0.95, 0.97), rough=0.6)
bpy.context.view_layer.update()
area("Room_key", (MX + 1.3, -1.2, 2.2), (MX + 1.2, -0.55, 1.2), 150, 1.0, (1.0, 0.93, 0.85))
area("Room_fill", (MX + 2.0, 0.6, 1.6), (MX + 1.1, -0.5, 1.1), 60, 1.2, (0.75, 0.9, 1.0))
area("Room_window", (MX + 2.6, -0.1, 1.5), (MX + 1.0, -0.4, 1.0), 220, 2.0, (0.85, 0.95, 1.0))
area("Room_top", (MX + 0.5, 0, 2.5), (MX + 0.5, 0, 0), 150, 2.5, (1.0, 0.97, 0.92))
area("Room_rim", (MX - 0.2, -1.4, 2.0), (MX + 1.1, -0.55, 1.2), 60, 1.0, (1.0, 0.95, 0.9))

mia_obs = link_from(os.path.join(ASSETS, "mia_rig.blend"), "mia")
mia = next(o for o in mia_obs if o.type == "ARMATURE")
mia_body = next(o for o in mia_obs if o.type == "MESH")


def region_attr(body, name, test):
    """Per-vertex float attribute from a test on (rest position, {group: weight})."""
    gi = {g.index: g.name for g in body.vertex_groups}
    at = body.data.attributes.new(name, "FLOAT", "POINT")
    for v in body.data.vertices:
        w = {gi[g.group]: g.weight for g in v.groups}
        at.data[v.index].value = 1.0 if test(v.co, w) else 0.0


def recolour_masked(body, attr, sat_max, val_lo, val_hi, colour, rough=None, spec=None, keep_shading=0.35):
    """Replace texture pixels inside the vertex mask whose HSV falls in range with `colour` (shaded by the texture value)."""
    m = body.active_material
    N = m.node_tree.nodes; L = m.node_tree.links
    p = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    src = p.inputs["Base Color"].links[0].from_socket
    hsv = N.new("ShaderNodeSeparateColor"); hsv.mode = "HSV"; L.new(src, hsv.inputs[0])
    a = N.new("ShaderNodeAttribute"); a.attribute_name = attr
    s_ok = N.new("ShaderNodeMath"); s_ok.operation = "LESS_THAN"; s_ok.inputs[1].default_value = sat_max; L.new(hsv.outputs[1], s_ok.inputs[0])
    v_lo = N.new("ShaderNodeMath"); v_lo.operation = "GREATER_THAN"; v_lo.inputs[1].default_value = val_lo; L.new(hsv.outputs[2], v_lo.inputs[0])
    v_hi = N.new("ShaderNodeMath"); v_hi.operation = "LESS_THAN"; v_hi.inputs[1].default_value = val_hi; L.new(hsv.outputs[2], v_hi.inputs[0])
    m1 = N.new("ShaderNodeMath"); m1.operation = "MULTIPLY"; L.new(s_ok.outputs[0], m1.inputs[0]); L.new(v_lo.outputs[0], m1.inputs[1])
    m2 = N.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; L.new(m1.outputs[0], m2.inputs[0]); L.new(v_hi.outputs[0], m2.inputs[1])
    m3 = N.new("ShaderNodeMath"); m3.operation = "MULTIPLY"; L.new(m2.outputs[0], m3.inputs[0]); L.new(a.outputs["Fac"], m3.inputs[1])
    shade = N.new("ShaderNodeMapRange"); shade.inputs[3].default_value = 1 - keep_shading; shade.inputs[4].default_value = 1 + keep_shading
    L.new(hsv.outputs[2], shade.inputs[0])
    tint = N.new("ShaderNodeMix"); tint.data_type = "RGBA"; tint.blend_type = "MULTIPLY"; tint.inputs["Factor"].default_value = 1.0
    tint.inputs["A"].default_value = (*colour, 1); L.new(shade.outputs[0], tint.inputs["B"])
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"
    L.new(m3.outputs[0], mix.inputs["Factor"]); L.new(src, mix.inputs["A"]); L.new(tint.outputs["Result"], mix.inputs["B"])
    L.new(mix.outputs["Result"], p.inputs["Base Color"])
    for inp, val in (("Roughness", rough), ("Specular IOR Level", spec)):
        if val is None:
            continue
        old = p.inputs[inp].links[0].from_socket if p.inputs[inp].is_linked else None
        mx = N.new("ShaderNodeMix"); mx.data_type = "FLOAT"
        L.new(m3.outputs[0], mx.inputs["Factor"])
        if old is not None:
            L.new(old, mx.inputs["A"])
        else:
            mx.inputs["A"].default_value = p.inputs[inp].default_value
        mx.inputs["B"].default_value = val
        L.new(mx.outputs["Result"], p.inputs[inp])


# Mia's hair is black in the cast image: tint the dark, low-saturation pixels of the head/hair area black-brown, less shine
region_attr(mia_body, "hairmask", lambda co, w: co.z > 1.18 and sum(v for k, v in w.items() if k.startswith(("upperarm", "lowerarm", "wrist"))) < 0.3)
recolour_masked(mia_body, "hairmask", sat_max=0.30, val_lo=0.0, val_hi=0.62, colour=(0.018, 0.012, 0.010), rough=0.55, spec=0.2, keep_shading=0.5)
# kid2 hoodie print: tried a texture paint-out, the print is not in the masked texture region; left as is (known fault)


SET_ROOM = set(bpy.data.objects) - _objs0 - SET_OR - SET_COR
# ================================================================== ANIMATION
bpy.context.view_layer.update()
lid = eyed["lid"]; ctl = eyed["ctl"]; ball = eyed["ball"]
skinm, slotm, musm, slingm = eyed["skinm"], eyed["slotm"], eyed["musclem"], eyed["slingm"]
sling_cu = eyed["sling"].data

# ---- lid (rotation x: open -0.56, droop -0.03, closed +0.37)
lidk = [(1, -0.04), (25, -0.04), (45, -0.15), (55, -0.13), (62, -0.16), (70, -0.12), (88, -0.01),
        (100, -0.02), (118, -0.14), (126, -0.12), (134, -0.15), (150, 0.02), (175, 0.0),
        (420, 0.0), (445, -0.14), (455, -0.12), (462, -0.15), (480, 0.03), (500, 0.0), (512, -0.06), (530, 0.02),
        # S5: brow up pulls it open
        (1325, 0.02), (1378, -0.56), (1580, -0.56),
        # S6: relax closes it, then one quick brow blink
        (1632, -0.56), (1690, 0.37), (1745, 0.37), (1768, -0.50), (1800, -0.50), (1830, 0.37), (1880, 0.37),
        # S7: blinks using the brow
        (1935, 0.37), (1960, -0.52), (1990, -0.52), (2015, 0.36), (2050, 0.36), (2075, -0.52), (2110, -0.52), (2135, 0.30), (2165, -0.45), (2246, -0.45)]
for f, v in lidk:
    lid.rotation_euler.x = v; lid.keyframe_insert("rotation_euler", index=0, frame=f)
# ---- brow (BrowCtl z: 0 rest .. 0.04 raised); the small dip before each rise reads as effort
browk = [(1, 0), (1300, 0), (1312, -0.004), (1365, 0.04), (1580, 0.04), (1622, 0.04), (1680, 0.0), (1745, 0.0), (1758, -0.003),
         (1785, 0.036), (1805, 0.036), (1835, 0.0), (1930, 0.0), (1955, 0.038), (1990, 0.038), (2012, 0.0), (2050, 0.0),
         (2072, 0.038), (2110, 0.038), (2132, 0.004), (2162, 0.03), (2246, 0.03)]
for f, v in browk:
    ctl.location.z = v; ctl.keyframe_insert("location", index=2, frame=f)
# eyeball glances (life)
for f, rz, rx in ((1, 0, 0), (200, 0.05, 0.03), (330, -0.04, 0.02), (520, 0, 0), (1400, 0.12, 0.02), (1470, -0.10, 0.0), (1560, 0.0, 0.03),
                  (2000, 0.06, 0), (2246, 0, 0)):
    ball.rotation_euler = (rx, 0, rz); ball.keyframe_insert("rotation_euler", frame=f)
# ---- layers
key_value_node(skinm, "XRAY", [(1, 0), (108, 0), (160, 0.6), (360, 0.6), (400, 0), (840, 0), (885, 0.6), (1240, 0.6), (1300, 0.2),
                               (1600, 0.2), (1900, 0.2), (1950, 0.25), (2246, 0.25)])
key_value_node(slotm, "SLOT", [(1, 0), (140, 0), (175, 1.0), (205, 0.45), (235, 1.0), (265, 0.45), (295, 1.0), (330, 0.6), (390, 0),
                               (860, 0), (890, 0.5), (1200, 0.3), (1260, 0)])
key_value_node(musm, "MUSCLE", [(1, 0), (150, 0.3), (380, 0.3), (400, 0), (860, 0), (900, 0.4), (1180, 0.9), (1300, 0.4), (1312, 0.4), (1365, 1.4),
                                (1580, 1.0), (1680, 0.3), (1785, 1.2), (1835, 0.3), (1955, 1.4), (2012, 0.3), (2072, 1.4), (2132, 0.3), (2162, 1.0), (2246, 0.8)])
key_value_node(slingm, "SLING", [(1, 0), (880, 0), (900, 1.0), (1290, 1.0), (1365, 1.8), (1580, 1.0), (1680, 0.6), (1785, 1.5), (1835, 0.6),
                                 (1955, 1.5), (2012, 0.6), (2072, 1.5), (2132, 0.6), (2246, 1.0)])
key_value_node(bd_m, "BACKDROP", [(1, 1), (540, 1), (600, 0), (800, 0), (860, 1), (2246, 1)])
for f, v in ((1, 0.0), (900, 0.0), (1180, 1.0)):
    sling_cu.bevel_factor_end = v; sling_cu.keyframe_insert("bevel_factor_end", frame=f)
# hologram look in the OR wide: ring + beam glow only while wide
for o, fv in ((ring, [(1, 0), (520, 0), (560, 1), (840, 1), (870, 0)]), (beam, [(1, 0), (520, 0), (560, 1), (840, 1), (870, 0)])):
    for f, v in fv:
        o.hide_render = v < 0.5; o.keyframe_insert("hide_render", frame=f)

# ---- Leo gesture (f560-840)
P.reset(leo)
def leo_dir(v):
    return Matrix.Rotation(leo.rotation_euler.z, 3, "Z") @ Vector(v)
def leo_idle():
    P.reset(leo)
    P.aim(leo, "upperarm01.L", leo_dir((0.10, 0.03, -1))); P.aim(leo, "upperarm02.L", leo_dir((0.10, 0.03, -1)))
    P.aim(leo, "lowerarm01.L", leo_dir((0.06, -0.12, -1))); P.aim(leo, "lowerarm02.L", leo_dir((0.06, -0.12, -1)))
    P.aim(leo, "upperarm01.R", leo_dir((-0.10, 0.03, -1))); P.aim(leo, "upperarm02.R", leo_dir((-0.10, 0.03, -1)))
    P.aim(leo, "lowerarm01.R", leo_dir((-0.06, -0.12, -1))); P.aim(leo, "lowerarm02.R", leo_dir((-0.06, -0.12, -1)))
leo_idle(); P.key_all(leo, 1); P.key_all(leo, 590)
# head turns to the hologram
eye_pt = EYE_C + Vector((0.05, 0, 0.0))
def head_to(pt, lean=0.0):
    P.look_at(leo, "head", leo_dir((0, -1, 0)), pt, neck="neck01")
leo_idle(); head_to(eye_pt); P.key_all(leo, 625)
# right forearm rises and the open hand gestures toward the lid
def leo_gesture(lift):
    leo_idle(); head_to(eye_pt)
    P.aim(leo, "spine03", leo_dir((0, -0.08, 1)))
    ua = leo_dir((-0.18, -0.38 * lift, -0.9)); P.aim(leo, "upperarm01.R", ua); P.aim(leo, "upperarm02.R", ua)
    el = P.world_tail(leo, "upperarm02.R")
    fd = (eye_pt - el).normalized(); fd.z = min(fd.z, 0.35) * lift; fd = fd.lerp(leo_dir((-0.05, -1, -0.3)), 1 - lift).normalized()
    P.aim(leo, "lowerarm01.R", fd); P.aim(leo, "lowerarm02.R", fd); P.aim(leo, "wrist.R", fd)
leo_gesture(1.0); P.key_all(leo, 680)
leo_gesture(0.92); P.key_all(leo, 740)
leo_gesture(1.0); P.key_all(leo, 790)
leo_gesture(0.85); P.key_all(leo, 860)

# ---- kids: CC rigs, T-pose -> arms down; kid1 points, kid2 leans to whisper to kid3, kid3 looks
def kb(rig, key):
    return next(b.name for b in rig.pose.bones if key in b.name and "scaleCompensation" not in b.name and "Twist" not in b.name and "Share" not in b.name)
def kid_dir(root, v):
    return Matrix.Rotation(root.rotation_euler.z, 3, "Z") @ Vector(v)
def kid_rest(rig, root):
    P.restore(rig, KID_SNAP[rig.name])
    for sd, side in ((1, "L"), (-1, "R")):
        ua = kid_dir(root, ((0.46 if rig.name == "RIG_kid1" else 0.30) * sd, 0.04, -1))
        P.aim(rig, kb(rig, "CC_Base_%s_Upperarm" % side), ua)
        P.aim(rig, kb(rig, "CC_Base_%s_Forearm" % side), kid_dir(root, (0.24 * sd, -0.30, -1)))
def kid_head(rig, pt, up=0.6):
    hb = kb(rig, "CC_Base_Head")
    root = rig.parent if rig.parent else rig
    while root.parent:
        root = root.parent
    P.look_at(rig, hb, kid_dir(root, (0, -1, 0)), pt, yaw_max=65, pitch_max=20)
def kid_point(rig, root, pt):
    sh = P.world_head(rig, kb(rig, "CC_Base_R_Upperarm"))
    d = (Vector(pt) - sh).normalized()
    ua = d.lerp(Vector((0, 0, -1)), 0.25).normalized()
    P.aim(rig, kb(rig, "CC_Base_R_Upperarm"), ua)
    P.aim(rig, kb(rig, "CC_Base_R_Forearm"), d)
    P.aim(rig, kb(rig, "CC_Base_R_Hand"), d)
    # curl middle/ring/pinky, keep the index straight
    for b in rig.pose.bones:
        n = b.name
        if "_R_" in n and any(k in n for k in ("Mid", "Ring", "Pinky")) and "scaleCompensation" not in n and "Toe" not in n:
            P.rot_local(rig, n, "Z", -75)
CAMWALK = {}  # filled below; kids aim at the camera's position at their frame
kid1, k1o = KIDS["kid1"]; kid2, k2o = KIDS["kid2"]; kid3, k3o = KIDS["kid3"]
r1 = kid1.parent if kid1.parent else kid1
roots = {n: bpy.data.objects[n + "_root"] for n in ("kid1", "kid2", "kid3")}

def cam_corr(f):
    """Camera position in the corridor at frame f (child eye height, slow walk)."""
    t = (f - 2246) / (2600 - 2246)
    t = max(0.0, min(1.0, t))
    y = 0.2 + 3.0 * (t * t * (3 - 2 * t))
    return Vector((CX - 0.12 + 0.05 * math.sin(t * 3), y, 1.22 + 0.012 * math.sin(t * 40)))

for f in (1, 2246, 2300):
    kid_rest(kid1, roots["kid1"]); kid_head(kid1, cam_corr(f)); P.key_all(kid1, f)
for f, amt in ((2345, 0.6), (2380, 1.0), (2470, 1.0), (2540, 0.95), (2660, 0.95)):
    kid_rest(kid1, roots["kid1"]); kid_head(kid1, cam_corr(f)); kid_point(kid1, roots["kid1"], cam_corr(f) + Vector((0, 0, -0.1))); P.key_all(kid1, f)
# kid2 leans toward kid3 (spine + head), kid3 looks at the camera
sp2 = kb(kid2, "CC_Base_Spine02"); hd2 = kb(kid2, "CC_Base_Head")
for f, lean in ((1, 0), (2330, 0), (2390, 1), (2520, 1), (2580, 0.4), (2660, 0.4)):
    kid_rest(kid2, roots["kid2"])
    tgt = P.world_head(kid3, kb(kid3, "CC_Base_Head")) + Vector((0, 0, 0.05))
    if lean > 0:
        P.aim(kid2, sp2, Vector((0, 0, 1)).lerp((tgt - P.world_head(kid2, sp2)).normalized(), 0.22 * lean).normalized())
        kid_head(kid2, tgt, up=0.25)
    else:
        kid_head(kid2, cam_corr(max(f, 2300)), 0.6)
    P.key_all(kid2, f)
for f in (1, 2300, 2360, 2450, 2560, 2660):
    kid_rest(kid3, roots["kid3"]); kid_head(kid3, cam_corr(f), 0.5); P.key_all(kid3, f)

# ---- Mia at her desk (sitting, forearms resting on the desk, laptop in front)
mia.location = (MX + 1.0, -0.56, -0.29)
mia.rotation_euler = (0, 0, math.radians(90))
bpy.context.view_layer.update()
def mia_dir(v):
    return Matrix.Rotation(mia.rotation_euler.z, 3, "Z") @ Vector(v)
def mia_pose(head_up=0.0, lean=0.0, tilt=0.0):
    P.reset(mia)
    for sd, side in ((1, "L"), (-1, "R")):
        P.aim(mia, "upperleg01." + side, mia_dir((0.06 * sd, -1, -0.22)))
        P.aim(mia, "lowerleg01." + side, mia_dir((0.02 * sd, -0.12, -1)))
        P.aim(mia, "foot." + side, mia_dir((0, -1, -0.25)))
    P.aim(mia, "spine03", mia_dir((0, -0.10 - 0.05 * lean, 1)))
    P.aim(mia, "spine01", mia_dir((0, -0.06 - 0.04 * lean, 1)))
    for sd, side in ((1, "L"), (-1, "R")):
        P.aim(mia, "upperarm01." + side, mia_dir((0.16 * sd, -0.42, -0.9))); P.aim(mia, "upperarm02." + side, mia_dir((0.16 * sd, -0.42, -0.9)))
        P.aim(mia, "lowerarm01." + side, mia_dir((-0.22 * sd, -1, -0.02))); P.aim(mia, "lowerarm02." + side, mia_dir((-0.22 * sd, -1, -0.02)))
        P.aim(mia, "wrist." + side, mia_dir((-0.15 * sd, -1, -0.12)))
    P.turn(mia, "neck01", mia_dir((1, 0, 0)), -(1 - head_up) * 12)
    P.turn(mia, "head", mia_dir((1, 0, 0)), -(1 - head_up) * 16)
    if tilt:
        P.turn(mia, "head", mia_dir((0, -1, 0)), tilt * 60)
mia_pose(0.0); P.key_all(mia, 1); P.key_all(mia, 2700)
mia_pose(0.1); P.key_all(mia, 2790)
mia_pose(0.85, -0.5, 0.0); P.key_all(mia, 2880)
mia_pose(1.0, -0.6, 0.12); P.key_all(mia, 3000)
mia_pose(1.0, -0.6, 0.06); P.key_all(mia, 3180)

# ---- support bubbles: hearts and comments rising from the laptop around her
def heart_mesh():
    cu = bpy.data.curves.new("HeartC", "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"
    cu.extrude = 0.012; cu.bevel_depth = 0.008; cu.bevel_resolution = 3
    sp = cu.splines.new("BEZIER"); pts = [(0, -0.05), (0.06, 0.02), (0, 0.035), (-0.06, 0.02)]
    sp.bezier_points.add(3); sp.use_cyclic_u = True
    H = [((0.0, -0.06), (0.02, -0.04), (-0.02, -0.04)), ((0.055, 0.015), (0.06, 0.05), (0.045, -0.015)),
         ((0.0, 0.03), (0.0, 0.055), (0.0, 0.055)), ((-0.055, 0.015), (-0.045, -0.015), (-0.06, 0.05))]
    for bp, (c, hl, hr) in zip(sp.bezier_points, H):
        bp.co = (*c, 0); bp.handle_left_type = bp.handle_right_type = "FREE"
    sp.bezier_points[0].handle_left = (-0.02, -0.04, 0); sp.bezier_points[0].handle_right = (0.02, -0.04, 0)
    sp.bezier_points[1].handle_left = (0.045, -0.012, 0); sp.bezier_points[1].handle_right = (0.068, 0.045, 0)
    sp.bezier_points[2].handle_left = (0.02, 0.06, 0); sp.bezier_points[2].handle_right = (-0.02, 0.06, 0)
    sp.bezier_points[3].handle_left = (-0.068, 0.045, 0); sp.bezier_points[3].handle_right = (-0.045, -0.012, 0)
    sp.bezier_points[2].handle_left = (0.0, 0.07, 0); sp.bezier_points[2].handle_right = (0.0, 0.07, 0)
    sp.bezier_points[2].handle_left_type = sp.bezier_points[2].handle_right_type = "FREE"
    sp.bezier_points[2].handle_left = (0.012, 0.055, 0); sp.bezier_points[2].handle_right = (-0.012, 0.055, 0)
    return cu
heart_m = mat("Heart", (0.85, 0.01, 0.06), rough=0.2, emit=(1.0, 0.02, 0.08), es=0.6)
heart_m.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = 1.0
bub_m = mat("Bubble", (0.97, 0.98, 1.0), rough=0.25, emit=(1, 1, 1), es=0.35)
txt_m = mat("BubbleText", (0.03, 0.05, 0.10), rough=0.5)
hcu = heart_mesh()
rnd = random.Random(11)
LAP = Vector((MX + 1.42, -0.50, 1.12))
def rise(o, f0, f1, p0, p1, s=1.0, wob=0.04):
    o.hide_render = True; o.keyframe_insert("hide_render", frame=1)
    o.keyframe_insert("hide_render", frame=f0 - 1)
    o.hide_render = False; o.keyframe_insert("hide_render", frame=f0)
    o.scale = (0.01, 0.01, 0.01); o.location = p0; o.keyframe_insert("scale", frame=f0); o.keyframe_insert("location", frame=f0)
    o.scale = (s, s, s); o.keyframe_insert("scale", frame=f0 + 14)
    mid = p0.lerp(p1, 0.5) + Vector((rnd.uniform(-wob, wob), rnd.uniform(-wob, wob), 0))
    o.location = mid; o.keyframe_insert("location", frame=(f0 + f1) // 2)
    o.location = p1; o.keyframe_insert("location", frame=f1)
    o.scale = (s, s, s); o.keyframe_insert("scale", frame=f1 - 12)
    o.scale = (0.01, 0.01, 0.01); o.keyframe_insert("scale", frame=f1)
    o.hide_render = True; o.keyframe_insert("hide_render", frame=f1 + 1)
# hearts
for i in range(26):
    f0 = 2760 + i * 15 + rnd.randint(0, 8)
    if f0 > 3120:
        break
    o = bpy.data.objects.new("Heart%02d" % i, hcu); bpy.context.collection.objects.link(o)
    o.data.materials.append(heart_m) if not hcu.materials else None
    o.rotation_euler = (math.pi / 2, 0, math.pi / 2)
    side = rnd.choice((-1, 1))
    p0 = LAP + Vector((rnd.uniform(-0.60, -0.40), side * rnd.uniform(0.20, 0.32), rnd.uniform(0.0, 0.08)))
    p1 = p0 + Vector((rnd.uniform(-0.2, -0.05), side * rnd.uniform(0.0, 0.08), rnd.uniform(0.5, 0.75)))
    rise(o, f0, min(f0 + 150, 3178), p0, p1, s=rnd.uniform(0.45, 0.75))
# comment bubbles
COMMENTS = ["Thank you for sharing!", "You are so brave", "Beautiful eyes!", "This is inspiring", "Sending love", "So proud of you!"]
font = None
def comment(i, text, f0):
    bpy.ops.mesh.primitive_plane_add(size=1)
    b = bpy.context.active_object; b.name = "Comment%02d" % i
    w_ = 0.0135 * len(text) + 0.085
    b.scale = (w_, 0.055, 1)
    bpy.ops.object.transform_apply(scale=True)
    bev = b.modifiers.new("bev", "BEVEL"); bev.width = 0.03; bev.segments = 6; bev.affect = "VERTICES"
    so = b.modifiers.new("sol", "SOLIDIFY"); so.thickness = 0.01
    b.data.materials.append(bub_m)
    t = bpy.data.curves.new("CommentT%02d" % i, "FONT"); t.body = text; t.size = 0.021; t.align_x = "LEFT"; t.align_y = "CENTER"
    to = bpy.data.objects.new("CommentText%02d" % i, t); bpy.context.collection.objects.link(to)
    to.parent = b; to.location = (-w_ / 2 + 0.058, 0, 0.007); t.materials.append(txt_m)
    hb = bpy.data.objects.new("CommentHeart%02d" % i, hcu); bpy.context.collection.objects.link(hb)
    hb.parent = b; hb.location = (-w_ / 2 + 0.028, 0, 0.008); hb.scale = (0.26, 0.26, 0.26)
    b.rotation_euler = (math.pi / 2, 0, math.pi / 2)
    side = 1 if i % 2 else -1
    p0 = LAP + Vector((-0.55, side * 0.27, 0.12))
    p1 = p0 + Vector((-0.05, side * rnd.uniform(0.0, 0.03), 0.60))
    rise(b, f0, min(f0 + 200, 3178), p0, p1, s=1.0, wob=0.02)
    return b
hcu.materials.append(heart_m)
for i, (txt, f0) in enumerate(zip(COMMENTS, (2810, 2860, 2905, 2950, 3010, 3060))):
    comment(i, txt, f0)
# DA KRAS FILMS logo on a bubble (plan: 49.3 - 51.3 s)
logo_img = bpy.data.images.load(os.path.join(ROOT, "..", "assets", "brand", "DaKrasFilms_logo_dark.png"))
lm_ = bpy.data.materials.new("LogoBubble"); lm_.use_nodes = True
ln = lm_.node_tree.nodes; ll = lm_.node_tree.links
it = ln.new("ShaderNodeTexImage"); it.image = logo_img
lp_ = ln["Principled BSDF"]; lp_.inputs["Roughness"].default_value = 0.3
mxl = ln.new("ShaderNodeMix"); mxl.data_type = "RGBA"; mxl.inputs["A"].default_value = (0.97, 0.98, 1.0, 1)
ll.new(it.outputs["Alpha"], mxl.inputs["Factor"]); ll.new(it.outputs["Color"], mxl.inputs["B"]); ll.new(mxl.outputs["Result"], lp_.inputs["Base Color"])
asp = logo_img.size[0] / max(1, logo_img.size[1])
bpy.ops.mesh.primitive_plane_add(size=1)
lb = bpy.context.active_object; lb.name = "LogoBubble"; lb.scale = (0.16 * asp + 0.04, 0.2, 1)
bpy.ops.object.transform_apply(scale=True)
lb.data.materials.append(lm_)
bev = lb.modifiers.new("bev", "BEVEL"); bev.width = 0.03; bev.segments = 6; bev.affect = "VERTICES"
lb.rotation_euler = (math.pi / 2, 0, math.pi / 2)
rise(lb, F(49.3), F(51.6), LAP + Vector((-0.55, 0.02, 0.36)), LAP + Vector((-0.60, 0.02, 0.56)), s=0.55, wob=0.0)

# ================================================================== CAMERA (one continuous camera; whip transitions)
cam_d = bpy.data.cameras.new("Camera"); cam = bpy.data.objects.new("Camera", cam_d); bpy.context.collection.objects.link(cam)
sc.camera = cam
tgt = bpy.data.objects.new("CamTarget", None); bpy.context.collection.objects.link(tgt)
tc_ = cam.constraints.new("TRACK_TO"); tc_.target = tgt; tc_.track_axis = "TRACK_NEGATIVE_Z"; tc_.up_axis = "UP_Y"
cam_d.dof.use_dof = False
cam_d.clip_start = 0.02
E_ = EYE_C
CAM = [  # frame, cam pos, target, lens
    (1, E_ + Vector((-0.202, -1.209, 0.050)), E_ + Vector((0, 0, 0.02)), 50),
    (150, E_ + Vector((-0.242, -1.008, 0.080)), E_ + Vector((0, 0, 0.03)), 50),
    (330, E_ + Vector((-0.725, -0.846, 0.240)), E_ + Vector((0, 0.02, 0.06)), 50),
    (420, E_ + Vector((-0.081, -1.048, 0.050)), E_ + Vector((0, 0, 0.02)), 50),
    (535, E_ + Vector((0.040, -1.249, 0.040)), E_ + Vector((0, 0, 0.02)), 50),
    (650, Vector((0.75, -3.2, 1.55)), Vector((0.55, 0.15, 1.30)), 30),
    (780, Vector((0.55, -3.0, 1.55)), Vector((0.50, 0.10, 1.35)), 30),
    (870, E_ + Vector((-0.436, -0.754, 0.100)), E_ + Vector((0, 0, 0.02)), 50),
    (1000, E_ + Vector((-0.320, -0.798, 0.100)), E_ + Vector((0, 0, 0.06)), 50),
    (1200, E_ + Vector((-0.146, -0.900, 0.200)), E_ + Vector((0, 0, 0.16)), 50),
    (1290, E_ + Vector((-0.073, -1.131, 0.120)), E_ + Vector((0, 0, 0.09)), 50),
    (1600, E_ + Vector((0.261, -1.045, 0.120)), E_ + Vector((0, 0, 0.09)), 50),
    (1880, E_ + Vector((-0.146, -1.074, 0.120)), E_ + Vector((0, 0, 0.09)), 50),
    (2200, E_ + Vector((0.073, -1.524, 0.120)), E_ + Vector((0, 0, 0.08)), 50),
    (2232, E_ + Vector((0.073, -1.567, 0.120)), E_ + Vector((0, 0, 0.08)), 50),
]
for f, cp, tp, lens in CAM:
    cam.location = cp; cam.keyframe_insert("location", frame=f)
    tgt.location = tp; tgt.keyframe_insert("location", frame=f)
    cam_d.lens = lens; cam_d.keyframe_insert("lens", frame=f)
# whip 1 (eye -> corridor): the target sweeps right fast, the camera jumps on the blurred frame
tgt.location = E_ + Vector((-0.75, 0.6, 0.05)); tgt.keyframe_insert("location", frame=2245)
cam.location = E_ + Vector((0.073, -1.567, 0.12)); cam.keyframe_insert("location", frame=2245)
c0 = cam_corr(2246)
cam.location = c0; cam.keyframe_insert("location", frame=2246)
tgt.location = c0 + Vector((3.0, 2.0, -0.1)); tgt.keyframe_insert("location", frame=2246)
cam_d.lens = 28; cam_d.keyframe_insert("lens", frame=2246)
for f in range(2262, 2601, 24):
    cp = cam_corr(f); cam.location = cp; cam.keyframe_insert("location", frame=f)
    look = Vector((CX, cp.y + 6, 1.05))
    if 2320 <= f <= 2520:
        look = look.lerp(P.world_head(kid1, kb(kid1, "CC_Base_Head")), 0.35)
    tgt.location = look; tgt.keyframe_insert("location", frame=f)
# rush to the bright window
cam.location = Vector((CX - 0.12, 13.0, 1.6)); cam.keyframe_insert("location", frame=2688)
tgt.location = Vector((CX, 25, 1.7)); tgt.keyframe_insert("location", frame=2688)
# into Mia's room: start outside her window, push in
cam.location = Vector((MX + 3.6, -0.45, 1.34)); cam.keyframe_insert("location", frame=2689)
tgt.location = Vector((MX + 1.0, -0.56, 1.22)); tgt.keyframe_insert("location", frame=2689)
cam_d.lens = 30; cam_d.keyframe_insert("lens", frame=2689)
cam.location = Vector((MX + 2.25, -0.45, 1.33)); cam.keyframe_insert("location", frame=2880)
cam_d.lens = 32; cam_d.keyframe_insert("lens", frame=2880)
tgt.location = Vector((MX + 1.0, -0.50, 1.32)); tgt.keyframe_insert("location", frame=3000)
cam.location = Vector((MX + 2.0, -0.18, 1.33)); cam.keyframe_insert("location", frame=3180)
cam_d.lens = 36; cam_d.keyframe_insert("lens", frame=3180)
tgt.location = Vector((MX + 1.0, -0.48, 1.34)); tgt.keyframe_insert("location", frame=3180)

# OR room lights and world go down while the camera is on the Eye close-up (they are off-screen), up for the OR wide
CLOSE_DIM = [(1, 0.08), (530, 0.08), (590, 1.0), (810, 1.0), (870, 0.08), (2245, 0.08), (2246, 1.0)]
for ln in ("OR_key", "OR_fill", "OR_top", "OR_rim"):
    lo_ = bpy.data.objects[ln].data; e0 = lo_.energy
    for f, k in CLOSE_DIM:
        lo_.energy = e0 * k; lo_.keyframe_insert("energy", frame=f)
pn = bpy.data.materials["OR_lightpanel"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
for f, k in CLOSE_DIM:
    pn.default_value = 2.5 * max(k, 0.2); pn.keyframe_insert("default_value", frame=f)
wb = sc.world.node_tree.nodes["Background"].inputs[1]
for f, k in CLOSE_DIM:
    wb.default_value = 0.6 * max(k, 0.1); wb.keyframe_insert("default_value", frame=f)
for f, k in ((1, 1.0), (530, 1.0), (590, 0.0), (810, 0.0), (870, 1.0), (2245, 1.0), (2246, 0.0)):
    for ln in ("EYE_key", "EYE_fill", "EYE_catch"):
        lo_ = bpy.data.objects[ln].data
        if f == 1:
            lo_["e0"] = lo_.energy
        lo_.energy = lo_["e0"] * k; lo_.keyframe_insert("energy", frame=f)
# per-set visibility (faster renders, nothing from another set can leak into frame)
RANGES = {"OR": (1, 2245), "COR": (2246, 2688), "ROOM": (2689, 3180)}
for key, objs in (("OR", SET_OR), ("COR", SET_COR), ("ROOM", SET_ROOM)):
    a_, b_ = RANGES[key]
    for o in objs:
        if o.type in ("LIGHT", "CAMERA") and key == "OR" and o.name.startswith("Sun"):
            continue
        ad = o.animation_data
        if ad and ad.action and any(fc.data_path == "hide_render" for fc in P.fcurves_of(ad.action)):
            continue
        if o.hide_render:
            continue
        for f, h in ((1, a_ > 1), (a_, False), (b_ + 1, True)):
            if f > 3181:
                continue
            o.hide_render = h; o.keyframe_insert("hide_render", frame=f)
        o.hide_render = a_ > 1
sc.render.use_persistent_data = True
sc.cycles.max_bounces = 4
sc.cycles.diffuse_bounces = 2
sc.cycles.glossy_bounces = 2
sc.cycles.transmission_bounces = 4
sc.cycles.transparent_max_bounces = 10
sc.cycles.volume_bounces = 0
smooth_all()
# hard jumps: constant interpolation on the camera at the cut frames
for ob_ in (cam, tgt):
    for fc in P.fcurves_of(ob_.animation_data.action):
        for kp in fc.keyframe_points:
            if int(kp.co.x) in (2245, 2688):
                kp.interpolation = "CONSTANT"
        fc.update()
for ob_ in bpy.data.objects:
    ad = ob_.animation_data
    if ad and ad.action:
        for fc in P.fcurves_of(ad.action):
            if fc.data_path == "hide_render":
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"
for m_ in (skinm, slotm, musm, slingm, bd_m):
    ad = m_.node_tree.animation_data
    if ad and ad.action:
        for fc in P.fcurves_of(ad.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"; kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"

bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("BUILD_STAGE1_DONE")
