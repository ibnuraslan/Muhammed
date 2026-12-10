"""PenguinReturns v001 stage A (from scratch): the beach, the sea, the underwater world, the man, the penguin, props, look.
blender -b --factory-startup --python 01_build.py -- <glb_dir> <polyhaven_dir> <out.blend>

Layout (metres, Z up; rigs stay at the world origin and move by their root bones):
  SEA      z = 0 water line, the open sea toward -Y. The beach rises toward +Y (sand_h below).
  ROCKS    x -8.5..-5, y -2..1: a dark rock outcrop in the surf where the oiled penguin is found (perch at P_ROCK).
  YARD     the man's beach house at (7.5, 17), a work table in front of it at T_XY with the blue wash basin and the
           cooler box (DA KRAS FILMS on its front, facing the sea).
  BOAT     a small fishing boat pulled up on the sand at (-4.2, 6.0), DA KRAS FILMS on the hull.
  UNDERWATER  the same sea, below z=0: sloping sand, rocks, fish schools, a turtle, light shafts; a camera-only dome
           (UW_Dome) gives the deep-blue distance. The UW node group holds the water colour (keyed per season)."""
import bpy, bmesh, sys, math, random, os
from mathutils import Vector, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "lib_build.py")).read())
exec(open(os.path.join(HERE, "lib_penguin.py")).read())
a = sys.argv[sys.argv.index("--") + 1:]
GLB, PH, OUT = a[0], a[1], a[2]
PKG = os.path.dirname(HERE)
random.seed(6)
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
sc = bpy.context.scene
END = 2525
sc.render.fps = 60; sc.render.fps_base = 1.0
sc.frame_start, sc.frame_end = 1, END
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
LOGO_W = "/home/user/Muhammed/blender/assets/brand/DaKrasFilms_logo_white.png"
LOGO_D = "/home/user/Muhammed/blender/assets/brand/DaKrasFilms_logo_dark.png"

def col(name):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name); sc.collection.children.link(c)
    return c
C_SET, C_UW, C_CHAR, C_FX = col("SET"), col("UNDERWATER"), col("CHARACTERS"), col("FX")
def to_col(o, c):
    for cc in list(o.users_collection): cc.objects.unlink(o)
    c.objects.link(o)

# ================================================================== terrain (analytic, shared with 02_animate)
def sand_h(x, y):
    if y >= 0: z = 0.055 * y - 0.0006 * y * y if y < 30 else 0.0
    elif y > -2: z = 0.13 * y
    elif y > -12: z = -0.26 + 0.5 * (y + 2)
    else: z = -5.26 + 0.03 * (y + 12)
    z = max(z, -6.5) if y < 0 else min(z, 1.25)
    z += 0.025 * math.sin(x * 1.7 + y * 0.6) * math.sin(y * 2.3 - x * 0.4)
    return z
sc["SAND_FN"] = "sand_h"

bpy.ops.mesh.primitive_grid_add(x_subdivisions=280, y_subdivisions=330, size=1)
G = bpy.context.active_object; G.name = "Sand"
for v in G.data.vertices:
    x = -60 + (v.co.x + 0.5) * 120; y = -105 + (v.co.y + 0.5) * 150
    v.co = Vector((x, y, sand_h(x, y)))
for p in G.data.polygons: p.use_smooth = True
to_col(G, C_SET)

# ================================================================== materials
def img(path):
    return bpy.data.images.load(path, check_existing=True)
def ph_tex(asset, kind):
    d = os.path.join(PH, asset, "textures")
    for f in os.listdir(d):
        if kind in f.lower(): return os.path.join(d, f)
    return None

# shared underwater colour / fog: one RGB node keyed per season (stage B)
UW = bpy.data.node_groups.new("UW", 'ShaderNodeTree')
UW.interface.new_socket("Shader", in_out='INPUT', socket_type='NodeSocketShader')
UW.interface.new_socket("Shader", in_out='OUTPUT', socket_type='NodeSocketShader')
gi = UW.nodes.new("NodeGroupInput"); go = UW.nodes.new("NodeGroupOutput")
ucol = UW.nodes.new("ShaderNodeRGB"); ucol.name = "UWCOL"; ucol.outputs[0].default_value = (0.03, 0.42, 0.55, 1)
cd = UW.nodes.new("ShaderNodeCameraData"); geo = UW.nodes.new("ShaderNodeNewGeometry")
sep = UW.nodes.new("ShaderNodeSeparateXYZ"); UW.links.new(geo.outputs["Position"], sep.inputs[0])
d1 = UW.nodes.new("ShaderNodeMath"); d1.operation = 'MULTIPLY'; d1.inputs[1].default_value = -1 / 13.0
UW.links.new(cd.outputs["View Distance"], d1.inputs[0])
ex = UW.nodes.new("ShaderNodeMath"); ex.operation = 'EXPONENT'; UW.links.new(d1.outputs[0], ex.inputs[0])
inv = UW.nodes.new("ShaderNodeMath"); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; UW.links.new(ex.outputs[0], inv.inputs[1])
under = UW.nodes.new("ShaderNodeMapRange"); under.inputs["From Min"].default_value = 0.05; under.inputs["From Max"].default_value = -0.25
UW.links.new(sep.outputs["Z"], under.inputs["Value"])
fac = UW.nodes.new("ShaderNodeMath"); fac.operation = 'MULTIPLY'; UW.links.new(inv.outputs[0], fac.inputs[0]); UW.links.new(under.outputs[0], fac.inputs[1])
fac2 = UW.nodes.new("ShaderNodeMapRange"); fac2.inputs["To Min"].default_value = 0.0; fac2.inputs["To Max"].default_value = 0.94; UW.links.new(fac.outputs[0], fac2.inputs["Value"])
flo = UW.nodes.new("ShaderNodeMath"); flo.operation = 'MULTIPLY_ADD'; flo.inputs[1].default_value = 0.14; flo.inputs[2].default_value = 0.0; UW.links.new(under.outputs[0], flo.inputs[0])
fmx = UW.nodes.new("ShaderNodeMath"); fmx.operation = 'MAXIMUM'; UW.links.new(fac2.outputs[0], fmx.inputs[0]); UW.links.new(flo.outputs[0], fmx.inputs[1])
em = UW.nodes.new("ShaderNodeEmission"); UW.links.new(ucol.outputs[0], em.inputs["Color"]); em.inputs["Strength"].default_value = 1.0
mx_ = UW.nodes.new("ShaderNodeMixShader"); UW.links.new(fmx.outputs[0], mx_.inputs[0]); UW.links.new(gi.outputs[0], mx_.inputs[1]); UW.links.new(em.outputs[0], mx_.inputs[2])
# underwater tint on lit surfaces (bluish) too
UW.links.new(mx_.outputs[0], go.inputs[0])

def fog(m):
    """route a material's surface through the UW fog group (only acts below z=0)"""
    nt = m.node_tree; out = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]
    lk = out.inputs["Surface"].links
    if not lk: return
    src = lk[0].from_socket; g = nt.nodes.new("ShaderNodeGroup"); g.node_tree = UW
    nt.links.new(src, g.inputs[0]); nt.links.new(g.outputs[0], out.inputs["Surface"])

def texmat(name, diff, nor=None, rough=None, scale=1.0, tint=(1, 1, 1), rmin=0.45, sat=1.15, coords="Object"):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale, scale)
    nt.links.new(tc.outputs[coords], mp.inputs[0])
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = img(diff); nt.links.new(mp.outputs[0], t.inputs[0])
    hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = sat
    nt.links.new(t.outputs["Color"], hs.inputs["Color"])
    mu = nt.nodes.new("ShaderNodeMix"); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs["Factor"].default_value = 1.0
    mu.inputs["B"].default_value = (*tint, 1); nt.links.new(hs.outputs["Color"], mu.inputs["A"]); nt.links.new(mu.outputs["Result"], p.inputs["Base Color"])
    if nor:
        tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = img(nor); tn.image.colorspace_settings.name = "Non-Color"
        nt.links.new(mp.outputs[0], tn.inputs[0]); nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 0.35
        nt.links.new(tn.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], p.inputs["Normal"])
    p.inputs["Roughness"].default_value = max(rmin, 0.6)
    return m

M_SAND = texmat("Sand", ph_tex("coast_sand_01", "diff"), ph_tex("coast_sand_01", "nor_gl"), scale=0.35, tint=(1.12, 0.98, 0.78), sat=1.25)
# wet sand: darker + glossier below z 0.18 (the wash line)
nt = M_SAND.node_tree; p = nt.nodes["Principled BSDF"]
geo = nt.nodes.new("ShaderNodeNewGeometry"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Position"], sp.inputs[0])
wet = nt.nodes.new("ShaderNodeMapRange"); wet.inputs["From Min"].default_value = 0.06; wet.inputs["From Max"].default_value = -0.08
nt.links.new(sp.outputs["Z"], wet.inputs["Value"])
dry_ = nt.nodes.new("ShaderNodeMapRange"); dry_.inputs["From Min"].default_value = -0.05; dry_.inputs["From Max"].default_value = -0.3
dry_.inputs["To Min"].default_value = 1.0; dry_.inputs["To Max"].default_value = 0.0; nt.links.new(sp.outputs["Z"], dry_.inputs["Value"])
wetm = nt.nodes.new("ShaderNodeMath"); wetm.operation = 'MULTIPLY'; nt.links.new(wet.outputs[0], wetm.inputs[0]); nt.links.new(dry_.outputs[0], wetm.inputs[1])
dk = nt.nodes.new("ShaderNodeMix"); dk.data_type = 'RGBA'; dk.blend_type = 'MULTIPLY'; dk.inputs["B"].default_value = (0.62, 0.55, 0.45, 1)
mu = [n for n in nt.nodes if n.type == 'MIX' and n.blend_type == 'MULTIPLY' and n != dk][0]
nt.links.new(mu.outputs["Result"], dk.inputs["A"]); nt.links.new(wetm.outputs[0], dk.inputs["Factor"]); nt.links.new(dk.outputs["Result"], p.inputs["Base Color"])
rr = nt.nodes.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = 0.78; rr.inputs["To Max"].default_value = 0.55
nt.links.new(wetm.outputs[0], rr.inputs["Value"]); nt.links.new(rr.outputs[0], p.inputs["Roughness"])
cv = nt.nodes.new("ShaderNodeTexVoronoi"); cv.voronoi_dimensions = '4D'; cv.feature = 'DISTANCE_TO_EDGE'; cv.inputs["Scale"].default_value = 0.9
cv.name = "CAUSTIC"; tcs = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tcs.outputs["Object"], cv.inputs["Vector"])
cv.inputs["W"].default_value = 0.0; cv.inputs["W"].keyframe_insert("default_value", frame=1); cv.inputs["W"].default_value = END / 60.0 * 0.4; cv.inputs["W"].keyframe_insert("default_value", frame=END)
cr_ = nt.nodes.new("ShaderNodeMapRange"); cr_.inputs["From Min"].default_value = 0.06; cr_.inputs["From Max"].default_value = 0.0
cr_.inputs["To Min"].default_value = 1.0; cr_.inputs["To Max"].default_value = 1.45; nt.links.new(cv.outputs["Distance"], cr_.inputs["Value"])
und = nt.nodes.new("ShaderNodeMapRange"); und.inputs["From Min"].default_value = -0.1; und.inputs["From Max"].default_value = -0.5
nt.links.new(sp.outputs["Z"], und.inputs["Value"])
cmix = nt.nodes.new("ShaderNodeMix"); cmix.data_type = 'FLOAT'; cmix.inputs[2].default_value = 1.0
nt.links.new(und.outputs[0], cmix.inputs[0]); nt.links.new(cr_.outputs[0], cmix.inputs[3])
cmul = nt.nodes.new("ShaderNodeMix"); cmul.data_type = 'RGBA'; cmul.blend_type = 'MULTIPLY'; cmul.inputs["Factor"].default_value = 1.0
nt.links.new(dk.outputs["Result"], cmul.inputs["A"]); nt.links.new(cmix.outputs[0], cmul.inputs["B"]); nt.links.new(cmul.outputs["Result"], p.inputs["Base Color"])
fog(M_SAND); G.data.materials.append(M_SAND)

# ================================================================== sea (ocean modifier, opaque top, bright underside)
bpy.ops.mesh.primitive_grid_add(x_subdivisions=330, y_subdivisions=300, size=1, location=(0, -112, 0))
SEA = bpy.context.active_object; SEA.name = "Sea"; SEA.scale = (330, 240, 1); bpy.ops.object.transform_apply(scale=True); SEA.location.z = -0.08
oc = SEA.modifiers.new("Ocean", 'OCEAN'); oc.geometry_mode = 'DISPLACE'; oc.resolution = 9; oc.viewport_resolution = 4
oc.spatial_size = 40; oc.wave_scale = 0.3; oc.choppiness = 0.9; oc.wind_velocity = 9
oc.wave_scale_min = 0.02; oc.depth = 60; oc.random_seed = 6; oc.use_normals = True
oc.time = 0.0; oc.keyframe_insert("time", frame=1); oc.time = END / 60.0 * 0.9; oc.keyframe_insert("time", frame=END)
for fc in SEA.animation_data.action.layers[0].strips[0].channelbags[0].fcurves if hasattr(SEA.animation_data.action, "layers") else SEA.animation_data.action.fcurves:
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
M_SEA = bpy.data.materials.new("Sea"); M_SEA.use_nodes = True; nt = M_SEA.node_tree; p = nt.nodes["Principled BSDF"]
p.inputs["Base Color"].default_value = (0.01, 0.30, 0.42, 1); p.inputs["Roughness"].default_value = 0.08
p.inputs["Coat Weight"].default_value = 0.3; p.inputs["Specular IOR Level"].default_value = 0.45
# depth tint toward the shore (turquoise shallows) + moving foam band at the wash line
tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0])
# object coords: plane origin at y=-112 -> world y = obj y - 112 ; GENERATE size is in object space (scale 1)
addy = nt.nodes.new("ShaderNodeMath"); addy.operation = 'ADD'; addy.inputs[1].default_value = -112.0; nt.links.new(sp.outputs["Y"], addy.inputs[0])
sh = nt.nodes.new("ShaderNodeMapRange"); sh.inputs["From Min"].default_value = -18; sh.inputs["From Max"].default_value = -1.0
nt.links.new(addy.outputs[0], sh.inputs["Value"])
cm = nt.nodes.new("ShaderNodeMix"); cm.data_type = 'RGBA'; cm.inputs["A"].default_value = (0.01, 0.22, 0.40, 1); cm.inputs["B"].default_value = (0.05, 0.62, 0.62, 1)
nt.links.new(sh.outputs[0], cm.inputs["Factor"])
nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.2; nz.inputs["Detail"].default_value = 6
nz.noise_dimensions = '4D'; nz.name = "FOAMNOISE"
nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
nz.inputs["W"].default_value = 0.0; nz.inputs["W"].keyframe_insert("default_value", frame=1)
nz.inputs["W"].default_value = END / 60.0 * 0.35; nz.inputs["W"].keyframe_insert("default_value", frame=END)
band = nt.nodes.new("ShaderNodeMapRange"); band.inputs["From Min"].default_value = -3.2; band.inputs["From Max"].default_value = -0.2
nt.links.new(addy.outputs[0], band.inputs["Value"])
fm = nt.nodes.new("ShaderNodeMath"); fm.operation = 'MULTIPLY'; nt.links.new(band.outputs[0], fm.inputs[0]); nt.links.new(nz.outputs["Fac"], fm.inputs[1])
fth = nt.nodes.new("ShaderNodeMapRange"); fth.inputs["From Min"].default_value = 0.42; fth.inputs["From Max"].default_value = 0.6
nt.links.new(fm.outputs[0], fth.inputs["Value"])
# ocean foam attribute (whitecaps)
oc.use_foam = True; oc.foam_layer_name = "foam"; oc.foam_coverage = 0.15
fa = nt.nodes.new("ShaderNodeAttribute"); fa.attribute_name = "foam"
fa2 = nt.nodes.new("ShaderNodeMapRange"); fa2.inputs["From Min"].default_value = 0.4; fa2.inputs["From Max"].default_value = 1.0
nt.links.new(fa.outputs["Fac"], fa2.inputs["Value"])
fsum = nt.nodes.new("ShaderNodeMath"); fsum.operation = 'MAXIMUM'; nt.links.new(fth.outputs[0], fsum.inputs[0]); nt.links.new(fa2.outputs[0], fsum.inputs[1])
fcol = nt.nodes.new("ShaderNodeMix"); fcol.data_type = 'RGBA'; fcol.inputs["B"].default_value = (0.92, 0.97, 1.0, 1)
nt.links.new(cm.outputs["Result"], fcol.inputs["A"]); nt.links.new(fsum.outputs[0], fcol.inputs["Factor"])
nt.links.new(fcol.outputs["Result"], p.inputs["Base Color"])
rip = nt.nodes.new("ShaderNodeTexNoise"); rip.noise_dimensions = '4D'; rip.inputs["Scale"].default_value = 3.5; rip.inputs["Detail"].default_value = 8
nt.links.new(tc.outputs["Object"], rip.inputs["Vector"])
rip.inputs["W"].default_value = 0.0; rip.inputs["W"].keyframe_insert("default_value", frame=1); rip.inputs["W"].default_value = END / 60.0 * 0.6; rip.inputs["W"].keyframe_insert("default_value", frame=END)
rbp = nt.nodes.new("ShaderNodeBump"); rbp.inputs["Strength"].default_value = 0.6; rbp.inputs["Distance"].default_value = 0.08
nt.links.new(rip.outputs["Fac"], rbp.inputs["Height"]); nt.links.new(rbp.outputs["Normal"], p.inputs["Normal"])
rmix = nt.nodes.new("ShaderNodeMapRange"); rmix.inputs["To Min"].default_value = 0.06; rmix.inputs["To Max"].default_value = 0.6
nt.links.new(fsum.outputs[0], rmix.inputs["Value"]); nt.links.new(rmix.outputs[0], p.inputs["Roughness"])
# underside (seen from below): bright rippled surface light
geo = nt.nodes.new("ShaderNodeNewGeometry"); vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.feature = 'SMOOTH_F1'
vor.inputs["Scale"].default_value = 0.8; nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
vr = nt.nodes.new("ShaderNodeMapRange"); vr.inputs["To Min"].default_value = 0.9; vr.inputs["To Max"].default_value = 2.2
nt.links.new(vor.outputs["Distance"], vr.inputs["Value"])
uem = nt.nodes.new("ShaderNodeEmission"); uem.name = "UNDERSIDE"; uem.inputs["Color"].default_value = (0.25, 0.80, 0.92, 1)
nt.links.new(vr.outputs[0], uem.inputs["Strength"])
mxs = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(geo.outputs["Backfacing"], mxs.inputs[0])
out = nt.nodes["Material Output"]; nt.links.new(p.outputs["BSDF"], mxs.inputs[1]); nt.links.new(uem.outputs[0], mxs.inputs[2])
nt.links.new(mxs.outputs[0], out.inputs["Surface"])
SEA.data.materials.append(M_SEA); to_col(SEA, C_SET)
SEA.visible_shadow = False
SEA.location.z = -0.12
# calm the waves toward the shore so the water never climbs onto the sand the characters stand on
sg = bpy.data.node_groups.new("ShoreCalm", 'GeometryNodeTree')
sg.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
sg.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
N_ = sg.nodes; L_ = sg.links
gi_ = N_.new("NodeGroupInput"); go_ = N_.new("NodeGroupOutput"); ps_ = N_.new("GeometryNodeInputPosition")
se_ = N_.new("ShaderNodeSeparateXYZ"); L_.new(ps_.outputs[0], se_.inputs[0])
wy = N_.new("ShaderNodeMath"); wy.operation = 'ADD'; wy.inputs[1].default_value = -112.0; L_.new(se_.outputs["Y"], wy.inputs[0])
kk = N_.new("ShaderNodeMapRange"); kk.inputs["From Min"].default_value = -1.5; kk.inputs["From Max"].default_value = -7.0
kk.inputs["To Min"].default_value = 0.1; kk.inputs["To Max"].default_value = 1.0; L_.new(wy.outputs[0], kk.inputs["Value"])
km = N_.new("ShaderNodeMath"); km.operation = 'SUBTRACT'; L_.new(kk.outputs[0], km.inputs[0]); km.inputs[1].default_value = 1.0
oz = N_.new("ShaderNodeMath"); oz.operation = 'MULTIPLY'; L_.new(se_.outputs["Z"], oz.inputs[0]); L_.new(km.outputs[0], oz.inputs[1])
nz_ = N_.new("ShaderNodeMath"); nz_.operation = 'ADD'; L_.new(se_.outputs["Z"], nz_.inputs[0]); L_.new(oz.outputs[0], nz_.inputs[1])
lim = N_.new("ShaderNodeMath"); lim.operation = 'MULTIPLY_ADD'; L_.new(wy.outputs[0], lim.inputs[0]); lim.inputs[1].default_value = 0.13; lim.inputs[2].default_value = 0.12 - 0.04
cl_ = N_.new("ShaderNodeMath"); cl_.operation = 'MINIMUM'; L_.new(nz_.outputs[0], cl_.inputs[0]); L_.new(lim.outputs[0], cl_.inputs[1])
dz_ = N_.new("ShaderNodeMath"); dz_.operation = 'SUBTRACT'; L_.new(cl_.outputs[0], dz_.inputs[0]); L_.new(se_.outputs["Z"], dz_.inputs[1])
cz_ = N_.new("ShaderNodeCombineXYZ"); L_.new(dz_.outputs[0], cz_.inputs["Z"])
sp_ = N_.new("GeometryNodeSetPosition"); L_.new(gi_.outputs[0], sp_.inputs["Geometry"]); L_.new(cz_.outputs[0], sp_.inputs["Offset"])
L_.new(sp_.outputs[0], go_.inputs[0])
SEA.modifiers.new("ShoreCalm", 'NODES').node_group = sg

# ================================================================== underwater dome (camera only), light shafts, rocks
bpy.ops.mesh.primitive_cylinder_add(radius=150, depth=60, location=(0, -60, -30.06), vertices=64)
DOME = bpy.context.active_object; DOME.name = "UW_Dome"
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.flip_normals(); bpy.ops.object.mode_set(mode='OBJECT')
M_DOME = bpy.data.materials.new("UW_Dome"); M_DOME.use_nodes = True; nt = M_DOME.node_tree; nt.nodes.remove(nt.nodes["Principled BSDF"])
g = nt.nodes.new("ShaderNodeGroup"); g.node_tree = UW
# the dome is pure fog colour, darker with depth
geo = nt.nodes.new("ShaderNodeNewGeometry"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Incoming"], sp.inputs[0])
dr = nt.nodes.new("ShaderNodeMapRange"); dr.inputs["From Min"].default_value = 0.6; dr.inputs["From Max"].default_value = -0.6
dr.inputs["To Min"].default_value = 0.35; dr.inputs["To Max"].default_value = 1.25
nt.links.new(sp.outputs["Z"], dr.inputs["Value"])
uc = nt.nodes.new("ShaderNodeRGB"); uc.name = "DOMECOL"
e = nt.nodes.new("ShaderNodeEmission"); nt.links.new(dr.outputs[0], e.inputs["Strength"]); nt.links.new(uc.outputs[0], e.inputs["Color"])
uc.outputs[0].default_value = (0.03, 0.42, 0.55, 1)
nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
DOME.data.materials.append(M_DOME)
for attr in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter", "visible_shadow"):
    setattr(DOME, attr, False)
to_col(DOME, C_UW)
sc["DOME_DRIVE"] = "UW.UWCOL -> dome emission colour (driver-free: keyed in both, stage B)"

# light shafts under the surface: soft emissive planes with a vertical fade
M_SHAFT = bpy.data.materials.new("Shaft"); M_SHAFT.use_nodes = True; nt = M_SHAFT.node_tree; nt.nodes.remove(nt.nodes["Principled BSDF"])
tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["UV"], sp.inputs[0])
gr = nt.nodes.new("ShaderNodeMapRange"); gr.inputs["From Min"].default_value = 0.0; gr.inputs["From Max"].default_value = 1.0
gr.inputs["To Min"].default_value = 0.0; gr.inputs["To Max"].default_value = 0.34; nt.links.new(sp.outputs["Y"], gr.inputs["Value"])
ed = nt.nodes.new("ShaderNodeMapRange"); ed.inputs["From Min"].default_value = 0.0; ed.inputs["From Max"].default_value = 0.5
nt.links.new(sp.outputs["X"], ed.inputs["Value"]); ed.clamp = True
pp = nt.nodes.new("ShaderNodeMath"); pp.operation = 'PINGPONG'; pp.inputs[1].default_value = 0.5; nt.links.new(sp.outputs["X"], pp.inputs[0])
ml = nt.nodes.new("ShaderNodeMath"); ml.operation = 'MULTIPLY'; nt.links.new(gr.outputs[0], ml.inputs[0]); nt.links.new(pp.outputs[0], ml.inputs[1])
ml2 = nt.nodes.new("ShaderNodeMath"); ml2.operation = 'MULTIPLY'; ml2.inputs[1].default_value = 2.0; nt.links.new(ml.outputs[0], ml2.inputs[0])
tr = nt.nodes.new("ShaderNodeBsdfTransparent"); em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.75, 0.97, 1.0, 1); em.inputs["Strength"].default_value = 1.0
ad = nt.nodes.new("ShaderNodeAddShader"); mxs = nt.nodes.new("ShaderNodeMixShader")
nt.links.new(ml2.outputs[0], mxs.inputs[0]); nt.links.new(tr.outputs[0], mxs.inputs[1]); nt.links.new(em.outputs[0], mxs.inputs[2])
nt.links.new(mxs.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
M_SHAFT.blend_method = 'BLEND' if hasattr(M_SHAFT, "blend_method") else None
rs = random.Random(3)
for i in range(0):   # light-shaft quads removed (read as pale rectangles); caustics carry the light
    pass
for i in range(0):
    x = rs.uniform(-14, 14); y = rs.uniform(-70, -8); z0 = -0.15
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y, z0 - 7))
    sh_ = bpy.context.active_object; sh_.name = "Shaft.%02d" % i
    sh_.scale = (rs.uniform(0.35, 0.9), 1, 14); sh_.rotation_euler = (math.radians(90), math.radians(rs.uniform(-12, 12)), math.radians(rs.uniform(0, 180)))
    sh_.data.materials.append(M_SHAFT); to_col(sh_, C_UW)
    for attr in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_shadow"): setattr(sh_, attr, False)

# ---- Poly Haven rocks (append)
def ph_obj(asset):
    path = [os.path.join(PH, asset, f) for f in os.listdir(os.path.join(PH, asset)) if f.endswith(".blend")][0]
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.objects = list(src.objects)
    obs = [o for o in dst.objects if o and o.type == 'MESH']
    for o in obs: sc.collection.objects.link(o)
    return obs
ROCKS = []
for asset in ("boulder_01", "coast_land_rocks_03"):
    for o in ph_obj(asset):
        o.name = "PH_" + asset; ROCKS.append(o)
        for m in o.data.materials:
            if m and m.use_nodes:
                for n in m.node_tree.nodes:
                    if n.type == 'BSDF_PRINCIPLED' and not n.inputs["Roughness"].is_linked: n.inputs["Roughness"].default_value = 0.5
                    if n.type == 'NORMAL_MAP': n.inputs["Strength"].default_value = 0.35
                    if n.type == 'DISPLACEMENT': n.inputs["Scale"].default_value = 0.0
for o in ROCKS:
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    print("ROCK", o.name, [round(max(v[i] for v in bb) - min(v[i] for v in bb), 2) for i in range(3)])
# dims normalise: origin at bottom centre
for o in ROCKS:
    me = o.data; pts = [v.co for v in me.vertices]
    mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
    me.transform(Matrix.Translation(-Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z))))
    o.location = (0, 0, 0); o.rotation_euler = (0, 0, 0); o.scale = (1, 1, 1)
RK = {o.name.split(".")[0]: o for o in ROCKS}
def place_rock(src, loc, size, rotz, h=None, name=None):
    o = src.copy(); o.data = src.data; sc.collection.objects.link(o)
    pts = [v.co for v in src.data.vertices]; d = max(max(p[i] for p in pts) - min(p[i] for p in pts) for i in (0, 1))
    s = size / d; o.scale = (s, s, s if h is None else h / max(p.z for p in pts))
    o.rotation_euler = (0, 0, math.radians(rotz)); o.location = (loc[0], loc[1], sand_h(loc[0], loc[1]) - 0.15)
    if name: o.name = name
    to_col(o, C_SET); return o
# the surf outcrop + the perch rock (flat top about 0.45 m above the wet sand)
P_ROCK = Vector((-6.2, 0.15, 0.0))
PERCH = place_rock(RK["PH_coast_land_rocks_03"], (P_ROCK.x, P_ROCK.y), 1.4, 20, h=0.52, name="PerchRock")
place_rock(RK["PH_boulder_01"], (-7.6, -1.6), 2.4, 60, h=1.4, name="Rock_A")
place_rock(RK["PH_coast_land_rocks_03"], (-8.6, 0.2), 3.0, 10, h=1.0, name="Rock_B")
place_rock(RK["PH_boulder_01"], (-5.0, -2.4), 1.6, 140, h=0.8, name="Rock_C")
place_rock(RK["PH_boulder_01"], (-9.8, -3.2), 3.2, 200, h=1.9, name="Rock_D")
# underwater rocks along the swim
rs = random.Random(11)
for i in range(34):
    y = rs.uniform(-95, -6); x = rs.uniform(-16, 16)
    if abs(x) < 2.5 and y > -20: x += 5
    src = RK[rs.choice(["PH_boulder_01", "PH_coast_land_rocks_03"])]
    SWP = [(2.05, -2.6), (1.6, -5.5), (0.8, -10.0), (-1.2, -18.0), (-0.5, -27.0), (2.6, -31.0), (5.6, -26.5), (5.0, -16.0), (3.2, -7.0), (2.2, -2.8)]
    dmin = min(((x - a_) ** 2 + (y - b_) ** 2) ** 0.5 for a_, b_ in SWP)
    if dmin < 4.5: x += (4.5 - dmin + 1.0) * (1 if x >= 0 else -1)
    o = place_rock(src, (x, y), rs.uniform(1.5, 5.5), rs.uniform(0, 360), h=rs.uniform(0.8, 3.2), name="UWRock.%02d" % i)
    to_col(o, C_UW)
for o in ROCKS: bpy.data.objects.remove(o, do_unlink=True)
for m in bpy.data.materials:
    if m.use_nodes and any(n.type == 'TEX_IMAGE' and n.image and ("rock" in n.image.name or "boulder" in n.image.name) for n in m.node_tree.nodes):
        fog(m)

# ================================================================== props (glb)
def gl(name, target, axis=2, keep=None):
    return imp(os.path.join(GLB, name + ".glb"), name.capitalize(), target_dim=target, axis=axis, keep=keep)
HOUSE = gl("house", 4.6); HOUSE.location = (7.6, 17.2, sand_h(7.6, 17.2) - 0.1); HOUSE.rotation_euler = (0, 0, math.radians(0)); to_col(HOUSE, C_SET)
TABLE = gl("table", 0.80); T_XY = Vector((4.4, 10.2)); TABLE.location = (T_XY.x, T_XY.y, sand_h(T_XY.x, T_XY.y) - 0.02); to_col(TABLE, C_SET)
TABLE.rotation_euler = (0, 0, 0)
bpy.context.view_layer.update()
tb = [TABLE.matrix_world @ Vector(c) for c in TABLE.bound_box]
T_TOP = max(v.z for v in tb); T_DX = max(v.x for v in tb) - min(v.x for v in tb); T_DY = max(v.y for v in tb) - min(v.y for v in tb)
if T_DY > T_DX:
    TABLE.rotation_euler = (0, 0, math.radians(90)); T_DX, T_DY = T_DY, T_DX
print("TABLE top", T_TOP, "dx", T_DX, "dy", T_DY)
sc["T_TOP"] = T_TOP; sc["T_X"] = T_XY.x; sc["T_Y"] = T_XY.y; sc["T_DX"] = T_DX; sc["T_DY"] = T_DY
B_XY = Vector((T_XY.x - 0.2, T_XY.y + 0.2))
BASIN = gl("basin", 0.52, axis=0); BASIN.location = (B_XY.x, B_XY.y, T_TOP); to_col(BASIN, C_SET)
bpy.context.view_layer.update()
bb = [BASIN.matrix_world @ Vector(c) for c in BASIN.bound_box]; B_H = max(v.z for v in bb) - T_TOP
print("BASIN h", B_H)
sc["B_X"] = B_XY.x; sc["B_Y"] = B_XY.y; sc["B_H"] = B_H
for m in BASIN.data.materials:
    if m and m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED' and not n.inputs["Base Color"].is_linked: n.inputs["Base Color"].default_value = (0.02, 0.25, 0.85, 1)
        tint(m, (0.35, 0.65, 1.6))
COOLER = gl("cooler", 0.42); COOLER.location = (B_XY.x + 0.62, T_XY.y + 0.22, T_TOP); to_col(COOLER, C_SET)
COOLER.rotation_euler = (0, 0, math.radians(0))
BOAT = gl("boat", 4.2, axis=0); BOAT.location = (-4.2, 6.0, sand_h(-4.2, 6.0) - 0.08); BOAT.rotation_euler = (0, math.radians(-4), math.radians(28)); to_col(BOAT, C_SET)
TURTLE = gl("turtle", 1.1, axis=0); TURTLE.location = (6, -40, -3); to_col(TURTLE, C_UW)
for o in (HOUSE, TABLE, BASIN, COOLER, BOAT, TURTLE): soften(o, rough_min=0.4)
M_BOAT = fabric("BoatPaint", (0.05, 0.30, 0.62), scale=60, bump=0.15); M_BOAT.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.45
BOAT.data.materials.clear(); BOAT.data.materials.append(M_BOAT)
fog(TURTLE.data.materials[0]) if TURTLE.data.materials else None

# logo decals (DA KRAS FILMS) on the cooler front and the boat hull
def decal(name, parent, path, loc_w, normal_w, up_w, width):
    im = img(path); ar = im.size[1] / im.size[0]
    bpy.ops.mesh.primitive_plane_add(size=1)
    o = bpy.context.active_object; o.name = name; o.scale = (width, width * ar, 1)
    N = Vector(normal_w).normalized(); U = Vector(up_w); U = (U - N * U.dot(N)).normalized(); X = U.cross(N)
    M = Matrix((X, U, N)).transposed().to_4x4(); M.translation = Vector(loc_w)
    o.matrix_world = M @ Matrix.Diagonal((width, width * ar, 1, 1))
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = im; t.extension = 'CLIP'
    nt.links.new(t.outputs["Color"], p.inputs["Base Color"]); nt.links.new(t.outputs["Alpha"], p.inputs["Alpha"])
    p.inputs["Roughness"].default_value = 0.5
    o.data.materials.append(m)
    mw = o.matrix_world.copy(); o.parent = parent; o.matrix_world = mw
    to_col(o, C_SET); return o
bpy.context.view_layer.update()
cb = [COOLER.matrix_world @ Vector(c) for c in COOLER.bound_box]
cmin = Vector([min(v[i] for v in cb) for i in range(3)]); cmax = Vector([max(v[i] for v in cb) for i in range(3)])
print("COOLER bb", cmin, cmax)
sc["COOLER_MIN"] = list(cmin); sc["COOLER_MAX"] = list(cmax)
LOGO1 = decal("Logo_Cooler", COOLER, LOGO_W, ((cmin.x + cmax.x) / 2, cmin.y - 0.004, cmin.z + (cmax.z - cmin.z) * 0.45), (0, -1, 0), (0, 0, 1), (cmax.x - cmin.x) * 0.82)
bb = [BOAT.matrix_world @ Vector(c) for c in BOAT.bound_box]
# the hull side that faces the sea/camera (-Y side, rotated 28 deg): ray-cast the hull from outside
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
side = Matrix.Rotation(math.radians(28), 3, 'Z') @ Vector((0, -1, 0))
org = BOAT.matrix_world.translation + Vector((0, 0, 0.42)) + side * 4.0
hit, loc, nrm, idx, ob_, mw_ = sc.ray_cast(dg, org, -side)
print("BOAT hull hit", hit, loc, nrm, ob_.name if ob_ else None)
# (no hull logo: the curved hull cropped it to 'DA FI'; the cooler carries the logo)

# ================================================================== fish (feeding sardine + school), splash/bubble/drip systems
SARD = imp(os.path.join(GLB, "sardine.glb"), "Sardine", target_dim=0.17, axis=None); to_col(SARD, C_CHAR)
SARD_SRC = imp(os.path.join(GLB, "sardine.glb"), "SardineSrc", target_dim=0.16, axis=None); to_col(SARD_SRC, C_UW)
for o in (SARD, SARD_SRC):
    soften(o, rough_min=0.3)
wv = SARD_SRC.modifiers.new("swim", 'WAVE'); wv.use_x = True; wv.use_y = False; wv.height = 0.012; wv.width = 0.12; wv.speed = 0.02; wv.narrowness = 1.0
for m in SARD_SRC.data.materials: fog(m)
SARD_SRC.location = (0, 0, -60)   # source mesh parked far below (instanced by the schools)

def school(name, n, rad, stretch=(1.0, 2.5, 0.6), seed=1):
    rs = random.Random(seed)
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    for i in range(n):
        while True:
            v = Vector((rs.uniform(-1, 1), rs.uniform(-1, 1), rs.uniform(-1, 1)))
            if v.length < 1: break
        bm.verts.new(Vector((v.x * rad * stretch[0], v.y * rad * stretch[1], v.z * rad * stretch[2])))
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); C_UW.objects.link(o)
    gm = o.modifiers.new("inst", 'NODES'); ng = bpy.data.node_groups.get("SchoolGN")
    if not ng:
        ng = bpy.data.node_groups.new("SchoolGN", 'GeometryNodeTree')
        ng.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
        ng.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
        gi = ng.nodes.new("NodeGroupInput"); go = ng.nodes.new("NodeGroupOutput")
        oi = ng.nodes.new("GeometryNodeObjectInfo"); oi.inputs["Object"].default_value = SARD_SRC; oi.transform_space = 'ORIGINAL'
        ii = ng.nodes.new("GeometryNodeInstanceOnPoints")
        rv = ng.nodes.new("FunctionNodeRandomValue"); rv.data_type = 'FLOAT_VECTOR'
        rv.inputs["Min"].default_value = (-0.08, -0.08, -0.25); rv.inputs["Max"].default_value = (0.08, 0.08, 0.25)
        rs_ = ng.nodes.new("FunctionNodeRandomValue"); rs_.data_type = 'FLOAT'; fv = [s_ for s_ in rs_.inputs if s_.type == 'VALUE' and s_.enabled]; fv[0].default_value = 0.8; fv[1].default_value = 1.2
        ng.links.new(gi.outputs[0], ii.inputs["Points"]); ng.links.new(oi.outputs["Geometry"], ii.inputs["Instance"])
        ng.links.new(rv.outputs["Value"], ii.inputs["Rotation"]); ng.links.new([o_ for o_ in rs_.outputs if o_.type == 'VALUE' and o_.enabled][0], ii.inputs["Scale"])
        ng.links.new(ii.outputs[0], go.inputs[0])
    gm.node_group = ng
    return o
SCHOOLS = [school("School.%d" % i, 420 if i < 2 else 260, 1.6 if i < 2 else 1.1, seed=i + 3) for i in range(4)]
for i, o in enumerate(SCHOOLS): o.location = (0, -60 - 10 * i, -3.0)

def ballistic_group():
    ng = bpy.data.node_groups.new("Ballistic", 'GeometryNodeTree')
    for nm, t in (("Geometry", 'NodeSocketGeometry'),):
        ng.interface.new_socket(nm, in_out='INPUT', socket_type=t)
    for nm, dflt in (("T", 0.0), ("Gravity", -9.8), ("Life", 1.0), ("Size", 0.012), ("Drag", 0.0)):
        s = ng.interface.new_socket(nm, in_out='INPUT', socket_type='NodeSocketFloat'); s.default_value = dflt
    s = ng.interface.new_socket("Drop", in_out='INPUT', socket_type='NodeSocketObject')
    s = ng.interface.new_socket("Material", in_out='INPUT', socket_type='NodeSocketMaterial')
    ng.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = ng.nodes; L = ng.links
    gi = N.new("NodeGroupInput"); go = N.new("NodeGroupOutput")
    m2p = N.new("GeometryNodeMeshToPoints"); L.new(gi.outputs["Geometry"], m2p.inputs["Mesh"])
    vel = N.new("GeometryNodeInputNamedAttribute"); vel.data_type = 'FLOAT_VECTOR'; vel.inputs["Name"].default_value = "vel"
    dl = N.new("GeometryNodeInputNamedAttribute"); dl.data_type = 'FLOAT'; dl.inputs["Name"].default_value = "delay"
    # local time per particle: t = T - delay
    tt = N.new("ShaderNodeMath"); tt.operation = 'SUBTRACT'; L.new(gi.outputs["T"], tt.inputs[0]); L.new(dl.outputs["Attribute"], tt.inputs[1])
    tc = N.new("ShaderNodeMath"); tc.operation = 'MAXIMUM'; tc.inputs[1].default_value = 0.0; L.new(tt.outputs[0], tc.inputs[0])
    sv = N.new("ShaderNodeVectorMath"); sv.operation = 'SCALE'; L.new(vel.outputs["Attribute"], sv.inputs[0]); L.new(tc.outputs[0], sv.inputs["Scale"])
    t2 = N.new("ShaderNodeMath"); t2.operation = 'MULTIPLY'; L.new(tc.outputs[0], t2.inputs[0]); L.new(tc.outputs[0], t2.inputs[1])
    g2 = N.new("ShaderNodeMath"); g2.operation = 'MULTIPLY'; L.new(t2.outputs[0], g2.inputs[0]); L.new(gi.outputs["Gravity"], g2.inputs[1])
    g3 = N.new("ShaderNodeMath"); g3.operation = 'MULTIPLY'; g3.inputs[1].default_value = 0.5; L.new(g2.outputs[0], g3.inputs[0])
    gz = N.new("ShaderNodeCombineXYZ"); L.new(g3.outputs[0], gz.inputs["Z"])
    off = N.new("ShaderNodeVectorMath"); off.operation = 'ADD'; L.new(sv.outputs[0], off.inputs[0]); L.new(gz.outputs[0], off.inputs[1])
    stp = N.new("GeometryNodeSetPosition"); L.new(m2p.outputs[0], stp.inputs["Geometry"]); L.new(off.outputs[0], stp.inputs["Offset"])
    # alive: 0 < t < life
    a1 = N.new("FunctionNodeCompare"); a1.data_type = 'FLOAT'; a1.operation = 'LESS_EQUAL'; L.new(tt.outputs[0], a1.inputs[0]); a1.inputs[1].default_value = 0.0
    a2 = N.new("FunctionNodeCompare"); a2.data_type = 'FLOAT'; a2.operation = 'GREATER_THAN'; L.new(tt.outputs[0], a2.inputs[0]); L.new(gi.outputs["Life"], a2.inputs[1])
    orr = N.new("FunctionNodeBooleanMath"); orr.operation = 'OR'; L.new(a1.outputs[0], orr.inputs[0]); L.new(a2.outputs[0], orr.inputs[1])
    dele = N.new("GeometryNodeDeleteGeometry"); dele.domain = 'POINT'; L.new(stp.outputs[0], dele.inputs["Geometry"]); L.new(orr.outputs[0], dele.inputs["Selection"])
    # size shrinks over life
    fr = N.new("ShaderNodeMath"); fr.operation = 'DIVIDE'; L.new(tc.outputs[0], fr.inputs[0]); L.new(gi.outputs["Life"], fr.inputs[1])
    sh = N.new("ShaderNodeMapRange"); sh.inputs["To Min"].default_value = 1.0; sh.inputs["To Max"].default_value = 0.35; L.new(fr.outputs[0], sh.inputs["Value"])
    rr = N.new("GeometryNodeInputNamedAttribute"); rr.data_type = 'FLOAT'; rr.inputs["Name"].default_value = "r"
    s1 = N.new("ShaderNodeMath"); s1.operation = 'MULTIPLY'; L.new(sh.outputs[0], s1.inputs[0]); L.new(rr.outputs["Attribute"], s1.inputs[1])
    s2 = N.new("ShaderNodeMath"); s2.operation = 'MULTIPLY'; L.new(s1.outputs[0], s2.inputs[0]); L.new(gi.outputs["Size"], s2.inputs[1])
    oi = N.new("GeometryNodeObjectInfo"); L.new(gi.outputs["Drop"], oi.inputs["Object"])
    ip = N.new("GeometryNodeInstanceOnPoints"); L.new(dele.outputs[0], ip.inputs["Points"]); L.new(oi.outputs["Geometry"], ip.inputs["Instance"])
    L.new(s2.outputs[0], ip.inputs["Scale"])
    rl = N.new("GeometryNodeRealizeInstances"); L.new(ip.outputs[0], rl.inputs[0])
    sm = N.new("GeometryNodeSetMaterial"); L.new(rl.outputs[0], sm.inputs["Geometry"]); L.new(gi.outputs["Material"], sm.inputs["Material"])
    L.new(sm.outputs[0], go.inputs[0])
    return ng
BALL = ballistic_group()
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0, location=(0, 0, -80)); DROP = bpy.context.active_object; DROP.name = "DropShape"
bpy.ops.object.shade_smooth(); to_col(DROP, C_FX); DROP.hide_render = True
M_WATERDROP = mat("WaterDrop", (0.75, 0.93, 1.0), rough=0.05, coat=0.5)
M_OILDROP = mat("OilDrop", (0.006, 0.005, 0.004), rough=0.08, coat=1.0)
M_FOAM = mat("Foam", (0.96, 0.98, 1.0), rough=0.55, sss=0.2)
M_BUBBLE = mat("Bubble", (0.8, 0.97, 1.0), rough=0.05, emit=((0.6, 0.9, 1.0), 0.6))
fog(M_BUBBLE)
def emitter(name, n, center, spread, vmin, vmax, delay=0.25, rmin=0.6, rmax=1.4, gravity=-9.8, life=1.0, size=0.012, material=None, seed=1, disc=True):
    rs = random.Random(seed)
    me = bpy.data.meshes.new(name); me.vertices.add(n)
    vel = me.attributes.new("vel", 'FLOAT_VECTOR', 'POINT'); dly = me.attributes.new("delay", 'FLOAT', 'POINT'); rr = me.attributes.new("r", 'FLOAT', 'POINT')
    for i in range(n):
        a_ = rs.uniform(0, 2 * math.pi); r_ = math.sqrt(rs.random()) * spread
        p = Vector((math.cos(a_) * r_, math.sin(a_) * r_, rs.uniform(-0.02, 0.02) if disc else rs.uniform(-spread, spread)))
        me.vertices[i].co = p
        v = Vector([rs.uniform(vmin[k], vmax[k]) for k in range(3)])
        if disc: v.x += p.x * 2.0; v.y += p.y * 2.0
        vel.data[i].vector = v; dly.data[i].value = rs.uniform(0, delay); rr.data[i].value = rs.uniform(rmin, rmax)
    o = bpy.data.objects.new(name, me); C_FX.objects.link(o); o.location = center
    gm = o.modifiers.new("ballistic", 'NODES'); gm.node_group = BALL
    ids = {it.name: it.identifier for it in BALL.interface.items_tree if getattr(it, "in_out", "") == 'INPUT'}
    PI = gm.properties.inputs
    for k, v in (("Gravity", gravity), ("Life", life), ("Size", size), ("Drop", DROP), ("Material", material or M_WATERDROP), ("T", 0.0)):
        getattr(PI, ids[k]).value = v
    o["T_ID"] = ids["T"]
    return o
# splashes (keyed T in stage B)
SPL_ROCK = emitter("Spl_Rock", 520, (-6.9, -1.7, 0.2), 0.9, (-0.6, -0.4, 2.5), (0.6, 1.6, 5.5), delay=0.3, size=0.0065, seed=2)
SPL_ROCK2 = emitter("Spl_Rock2", 520, (-5.6, -1.9, 0.15), 0.7, (-0.8, -0.2, 2.0), (0.8, 1.8, 4.8), delay=0.3, size=0.0065, seed=7)
SPL_DIVE = emitter("Spl_Dive", 420, (0.0, 0.0, 0.0), 0.25, (-0.8, -0.8, 1.5), (0.8, 0.8, 3.8), delay=0.12, size=0.006, seed=3)
SPL_DIVE2 = emitter("Spl_Dive2", 420, (0.0, 0.0, 0.0), 0.25, (-0.8, -0.8, 1.5), (0.8, 0.8, 3.8), delay=0.12, size=0.006, seed=31)
SPL_BURST = emitter("Spl_Burst", 520, (0.0, 0.0, 0.0), 0.3, (-1.2, -0.8, 2.0), (1.2, 1.4, 4.5), delay=0.1, size=0.0065, seed=4)
SPL_BREACH = emitter("Spl_Breach", 520, (0.0, 0.0, 0.0), 0.3, (-1.2, -0.8, 2.0), (1.2, 1.4, 4.5), delay=0.1, size=0.0065, seed=5)
SPL_TUB = emitter("Spl_Tub", 160, (0.0, 0.0, 0.0), 0.18, (-0.5, -0.5, 0.8), (0.5, 0.5, 1.8), delay=1.2, size=0.006, life=0.7, seed=6, material=M_FOAM)
BUB_DIVE = emitter("Bub_Dive", 220, (0.0, 0.0, 0.0), 0.25, (-0.3, -0.3, 0.2), (0.3, 0.3, 0.9), delay=0.8, size=0.007, gravity=2.0, life=1.4, seed=8, material=M_BUBBLE, disc=False)
for o in (SPL_ROCK, SPL_ROCK2, SPL_DIVE, SPL_DIVE2, SPL_BURST, SPL_BREACH, SPL_TUB, BUB_DIVE):
    for attr in ("visible_shadow",): setattr(o, attr, False)

# ================================================================== the man (one model; ages at the end via AGE_MIX)
MAN, MAN_B = human("Man", 1.0, 0.62, {"african": 0.35, "caucasian": 0.55, "asian": 0.10}, "short02/short02.mhclo",
                   "middleage_caucasian_male/middleage_caucasian_male.mhmat", "eyebrow002/eyebrow002.mhclo", height=0.52, weight=0.55,
                   muscle=0.55, clothes=["male_casualsuit06/male_casualsuit06.mhclo", "shoes03/shoes03.mhclo"])
bake_keys(MAN_B)
tee = bpy.data.images.load(os.path.join(PKG, "assets/man_tee_diffuse.png")); tee.name = "man_tee_diffuse"
CL = [c for c in MAN.children if c.type == 'MESH' and "casualsuit06" in c.name][0]; CL.name = "Man.clothes"
for m in CL.data.materials:
    for nd in m.node_tree.nodes:
        if nd.type == 'TEX_IMAGE' and nd.image and "diffuse" in nd.image.name.lower(): nd.image = tee
        if nd.type == 'NORMAL_MAP': nd.inputs["Strength"].default_value = 0.5
for c in MAN.children:
    if c.type != 'MESH': continue
    nl = c.name.lower()
    if "teeth" in nl:
        for m in c.data.materials: tint(m, (1.5, 1.45, 1.4))
    if c.name.endswith(".body"):
        for m in c.data.materials: tint(m, (1.0, 0.80, 0.64))     # sun-tanned
    if "suit" in nl or "shoes" in nl or "clothes" in nl:
        so = c.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.003; so.offset = 1.0; so.use_rim = True
        i = c.modifiers.find("solid")
        while i > c.modifiers.find("Armature") + 1:
            c.modifiers.move(i, i - 1); i -= 1
    to_col(c, C_CHAR)
to_col(MAN, C_CHAR)
eye_group_fix()
for m in [m for c in MAN.children if c.type == 'MESH' and "high-poly" in c.name for m in c.data.materials]:
    for n in m.node_tree.nodes:
        if n.type == 'GROUP' and "IrisMajorColor" in n.inputs:
            n.inputs["IrisMajorColor"].default_value = (0.13, 0.07, 0.03, 1); n.inputs["IrisMinorColor"].default_value = (0.05, 0.03, 0.01, 1)
for c in MAN.children:
    if c.type == 'MESH' and any(k in c.name.lower() for k in ("short", "eyebrow")):
        for m in c.data.materials: tint(m, (0.26, 0.17, 0.10))
# hair + brows grey at the end: AGE_MIX (keyed in stage B)
GREY = []
for c in MAN.children:
    if c.type == 'MESH' and any(k in c.name.lower() for k in ("short", "eyebrow")):
        for m in c.data.materials:
            for nd in [n_ for n_ in m.node_tree.nodes if n_.type == 'MIX' and n_.data_type == 'RGBA' and n_.blend_type == 'MULTIPLY'][:1]:
                if nd.type == 'MIX' and nd.data_type == 'RGBA' and nd.blend_type == 'MULTIPLY':
                    mx = m.node_tree.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'SCREEN'
                    mx.inputs['B'].default_value = (0.40, 0.39, 0.38, 1); mx.inputs['Factor'].default_value = 0.0
                    o_ = list(nd.outputs['Result'].links)
                    m.node_tree.links.new(nd.outputs['Result'], mx.inputs['A'])
                    for lk in o_: m.node_tree.links.new(mx.outputs['Result'], lk.to_socket)
                    mx.name = "AGE_MIX"; GREY.append(m.name)
print("GREY mats", GREY)
sc["GREY"] = GREY

# ================================================================== the penguin (one model; oil coat keyed in stage B)
PENG_B, mn_, mx_ = import_penguin(os.path.join(GLB, "pengA.glb"), "Peng", height=0.62)
PENG = build_rig(PENG_B, mn_, mx_, "Peng")
to_col(PENG, C_CHAR); to_col(PENG_B, C_CHAR)
sd = PENG_B.modifiers.new("subd", 'SUBSURF'); sd.levels = 0; sd.render_levels = 1
pm = PENG_B.data.materials[0]; nt = pm.node_tree; p = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
src = p.inputs["Base Color"].links[0].from_socket if p.inputs["Base Color"].is_linked else None
# brighter, cleaner feathers + the OIL coat: noise-masked glossy black, OIL value 1 -> covered, 0 -> clean
hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Value"].default_value = 1.12; hs.inputs["Saturation"].default_value = 1.1
if src: nt.links.new(src, hs.inputs["Color"])
oil = nt.nodes.new("ShaderNodeValue"); oil.name = "OIL"; oil.outputs[0].default_value = 0.0
ra = PENG_B.data.attributes.new("restp", 'FLOAT_VECTOR', 'POINT')
for i_, v_ in enumerate(PENG_B.data.vertices): ra.data[i_].vector = v_.co
tc = nt.nodes.new("ShaderNodeAttribute"); tc.attribute_name = "restp"; tc.outputs.foreach_get if False else None
nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 9.0; nz.inputs["Detail"].default_value = 4
nt.links.new(tc.outputs["Vector"], nz.inputs["Vector"])
sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Vector"], sp.inputs[0])
# wipe from the head down as OIL drops (cleaning reveals white top to bottom), noise-broken edge
zz = nt.nodes.new("ShaderNodeMath"); zz.operation = 'MULTIPLY_ADD'; zz.inputs[1].default_value = 0.55; zz.inputs[2].default_value = 0.0
nt.links.new(nz.outputs["Fac"], zz.inputs[0])
zn = nt.nodes.new("ShaderNodeMath"); zn.operation = 'MULTIPLY'; zn.inputs[1].default_value = 1.0 / 0.62; nt.links.new(sp.outputs["Z"], zn.inputs[0])
inv_ = nt.nodes.new("ShaderNodeMath"); inv_.operation = 'SUBTRACT'; inv_.inputs[0].default_value = 1.0; nt.links.new(zn.outputs[0], inv_.inputs[1])
mixz = nt.nodes.new("ShaderNodeMath"); mixz.operation = 'ADD'; nt.links.new(zz.outputs[0], mixz.inputs[0]); nt.links.new(inv_.outputs[0], mixz.inputs[1])
scl = nt.nodes.new("ShaderNodeMath"); scl.operation = 'MULTIPLY'; scl.inputs[1].default_value = 1.0 / 1.55; nt.links.new(mixz.outputs[0], scl.inputs[0])
thr = nt.nodes.new("ShaderNodeMath"); thr.operation = 'SUBTRACT'; nt.links.new(oil.outputs[0], thr.inputs[0]); nt.links.new(scl.outputs[0], thr.inputs[1])
mask = nt.nodes.new("ShaderNodeMapRange"); mask.inputs["From Min"].default_value = -0.03; mask.inputs["From Max"].default_value = 0.03
nt.links.new(thr.outputs[0], mask.inputs["Value"])
oc_ = nt.nodes.new("ShaderNodeMix"); oc_.data_type = 'RGBA'; oc_.inputs["B"].default_value = (0.012, 0.010, 0.008, 1)
nt.links.new(hs.outputs["Color"], oc_.inputs["A"]); nt.links.new(mask.outputs[0], oc_.inputs["Factor"]); nt.links.new(oc_.outputs["Result"], p.inputs["Base Color"])
ro = nt.nodes.new("ShaderNodeMapRange"); ro.inputs["To Min"].default_value = 0.55; ro.inputs["To Max"].default_value = 0.30
nt.links.new(mask.outputs[0], ro.inputs["Value"]); nt.links.new(ro.outputs[0], p.inputs["Roughness"])
cw = nt.nodes.new("ShaderNodeMapRange"); cw.inputs["To Min"].default_value = 0.0; cw.inputs["To Max"].default_value = 0.2
nt.links.new(mask.outputs[0], cw.inputs["Value"]); nt.links.new(cw.outputs[0], p.inputs["Coat Weight"])
for n in nt.nodes:
    if n.type == 'NORMAL_MAP': n.inputs["Strength"].default_value = 0.35
# stylized feather streaks (low bump) on top of the scan normal
fnz = nt.nodes.new("ShaderNodeTexNoise"); fnz.inputs["Scale"].default_value = 60.0; fnz.inputs["Detail"].default_value = 3
fmp = nt.nodes.new("ShaderNodeMapping"); fmp.inputs["Scale"].default_value = (1.0, 1.0, 0.25)
nt.links.new(tc.outputs["Vector"], fmp.inputs[0]); nt.links.new(fmp.outputs[0], fnz.inputs["Vector"])
fbp = nt.nodes.new("ShaderNodeBump"); fbp.inputs["Strength"].default_value = 0.18; fbp.inputs["Distance"].default_value = 0.002
# oil strings: stretched streak noise, only where the oil mask is on
osn = nt.nodes.new("ShaderNodeTexNoise"); osn.inputs["Scale"].default_value = 30.0; osn.inputs["Detail"].default_value = 4
osm = nt.nodes.new("ShaderNodeMapping"); osm.inputs["Scale"].default_value = (1.0, 1.0, 0.12); nt.links.new(tc.outputs["Vector"], osm.inputs[0]); nt.links.new(osm.outputs[0], osn.inputs["Vector"])
osh = nt.nodes.new("ShaderNodeMath"); osh.operation = 'MULTIPLY'; nt.links.new(osn.outputs["Fac"], osh.inputs[0]); nt.links.new(mask.outputs[0], osh.inputs[1])
ofb = nt.nodes.new("ShaderNodeMath"); ofb.operation = 'ADD'; nt.links.new(fnz.outputs["Fac"], ofb.inputs[0]); nt.links.new(osh.outputs[0], ofb.inputs[1])
nt.links.new(ofb.outputs[0], fbp.inputs["Height"]); fbp.inputs["Strength"].default_value = 0.3
if p.inputs["Normal"].is_linked: nt.links.new(p.inputs["Normal"].links[0].from_socket, fbp.inputs["Normal"])
nt.links.new(fbp.outputs["Normal"], p.inputs["Normal"])
p.inputs["Sheen Weight"].default_value = 0.25; p.inputs["Sheen Roughness"].default_value = 0.4
fog(pm)
# wet eyes: small glossy domes over the painted eyes (catchlights), riding the head bone
M_EYE = mat("PengEye", (0.01, 0.008, 0.006), rough=0.03, coat=1.0)
for sx in (1, -1):
    ok, loc, nrm, idx = PENG_B.closest_point_on_mesh(Vector((0.033 * sx, -0.048, 0.526)))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0075, segments=16, ring_count=8, location=loc + nrm * 0.001)
    e_ = bpy.context.active_object; e_.name = "PengEye." + ("L" if sx > 0 else "R"); e_.scale = (1, 1, 0.8)
    bpy.ops.object.shade_smooth(); e_.data.materials.append(M_EYE)
    mw = e_.matrix_world.copy(); e_.parent = PENG; e_.parent_type = 'BONE'; e_.parent_bone = "head"; e_.matrix_world = mw
    to_col(e_, C_CHAR)
# eye catchlight helper (camera-only small sphere is not needed: the beak/eye read in daylight)

# man skin/clothes fog (underwater never sees him, cheap anyway) - skip

# ================================================================== tub water + foam
bpy.ops.mesh.primitive_circle_add(vertices=48, radius=0.22, fill_type='NGON', location=(B_XY.x, B_XY.y, T_TOP + B_H * 0.55))
TW = bpy.context.active_object; TW.name = "TubWater"; to_col(TW, C_SET)
M_TW = mat("TubWater", (0.02, 0.02, 0.02), rough=0.05, coat=0.6); TW.data.materials.append(M_TW)
M_TW.node_tree.nodes["Principled BSDF"].name = "TWB"
# foam blobs on the water surface (instanced spheres, FOAM scale keyed in stage B)
FOAM = emitter("TubFoam", 120, (B_XY.x, B_XY.y, T_TOP + B_H * 0.56), 0.20, (0, 0, 0), (0, 0, 0), delay=0.0, size=0.035, gravity=0.0, life=1e6, material=M_FOAM, seed=9)

# ================================================================== look
w = bpy.data.worlds.new("Sky"); sc.world = w; w.use_nodes = True; nt = w.node_tree
bg = nt.nodes["Background"]
lp = nt.nodes.new("ShaderNodeLightPath"); geo = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ")
nt.links.new(geo.outputs["Generated"], sp.inputs[0])
cz = nt.nodes.new("ShaderNodeMapRange"); cz.inputs["From Min"].default_value = 0.0; cz.inputs["From Max"].default_value = 0.6
nt.links.new(sp.outputs["Z"], cz.inputs["Value"])
H_ = nt.nodes.new("ShaderNodeRGB"); H_.name = "HORIZON"; H_.outputs[0].default_value = (0.70, 0.90, 1.0, 1)
Z_ = nt.nodes.new("ShaderNodeRGB"); Z_.name = "ZENITH"; Z_.outputs[0].default_value = (0.08, 0.45, 0.95, 1)
gm_ = nt.nodes.new("ShaderNodeMix"); gm_.data_type = 'RGBA'; nt.links.new(cz.outputs[0], gm_.inputs["Factor"])
nt.links.new(H_.outputs[0], gm_.inputs["A"]); nt.links.new(Z_.outputs[0], gm_.inputs["B"])
# soft clouds
cn = nt.nodes.new("ShaderNodeTexNoise"); cn.inputs["Scale"].default_value = 2.5; cn.inputs["Detail"].default_value = 5
nt.links.new(geo.outputs["Generated"], cn.inputs["Vector"])
cr = nt.nodes.new("ShaderNodeMapRange"); cr.inputs["From Min"].default_value = 0.55; cr.inputs["From Max"].default_value = 0.75
nt.links.new(cn.outputs["Fac"], cr.inputs["Value"])
cup = nt.nodes.new("ShaderNodeMapRange"); cup.inputs["From Min"].default_value = 0.03; cup.inputs["From Max"].default_value = 0.2
nt.links.new(sp.outputs["Z"], cup.inputs["Value"])
cm2 = nt.nodes.new("ShaderNodeMath"); cm2.operation = 'MULTIPLY'; nt.links.new(cr.outputs[0], cm2.inputs[0]); nt.links.new(cup.outputs[0], cm2.inputs[1])
CC = nt.nodes.new("ShaderNodeRGB"); CC.name = "CLOUD"; CC.outputs[0].default_value = (1.0, 1.0, 1.0, 1)
cmx = nt.nodes.new("ShaderNodeMix"); cmx.data_type = 'RGBA'; nt.links.new(cm2.outputs[0], cmx.inputs["Factor"])
nt.links.new(gm_.outputs["Result"], cmx.inputs["A"]); nt.links.new(CC.outputs[0], cmx.inputs["B"])
nt.links.new(cmx.outputs["Result"], bg.inputs["Color"])
SKYS = nt.nodes.new("ShaderNodeValue"); SKYS.name = "SKYSTR"; SKYS.outputs[0].default_value = 1.0
nt.links.new(SKYS.outputs[0], bg.inputs["Strength"])
rl = bpy.data.lights.new("Rim", 'SUN'); rl.energy = 2.2; rl.angle = math.radians(4); rl.color = (0.72, 0.86, 1.0)
RIM = bpy.data.objects.new("Rim", rl); sc.collection.objects.link(RIM); RIM.rotation_euler = (math.radians(68), 0, math.radians(20))
sl = bpy.data.lights.new("Sun", 'SUN'); sl.energy = 4.2; sl.angle = math.radians(2.5); sl.color = (1.0, 0.95, 0.86)
SUN = bpy.data.objects.new("Sun", sl); sc.collection.objects.link(SUN); SUN.rotation_euler = (math.radians(42), 0, math.radians(-150))
# the sun disc in the sky (camera-only emissive sphere far away, keyed with the sun in stage B)
bpy.ops.mesh.primitive_uv_sphere_add(radius=9, location=(0, -400, 60)); SD = bpy.context.active_object; SD.name = "SunDisc"
M_SD = mat("SunDisc", (1, 1, 1), emit=((1.0, 0.85, 0.55), 12.0)); SD.data.materials.append(M_SD)
for attr in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_shadow"): setattr(SD, attr, False)
to_col(SD, C_SET)

sc.render.engine = 'CYCLES'; cy = sc.cycles
cy.samples = 24; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.05; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transmission_bounces = 6; cy.transparent_max_bounces = 12
cy.caustics_reflective = False; cy.caustics_refractive = False
sc.render.use_persistent_data = True
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 2
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception: sc.view_settings.look = 'Punchy'
sc.render.image_settings.file_format = 'PNG'
sc.render.filepath = "//render/PenguinReturns_v001_####"
sc["LAYOUT"] = {"P_ROCK": list(P_ROCK), "T_XY": list(T_XY)}
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("BUILD_DONE", OUT)
