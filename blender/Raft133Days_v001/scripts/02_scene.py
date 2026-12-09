import bpy, sys, math, random, os
sys.path.insert(0, os.path.abspath("scripts")); from c23lib import *
from mathutils import Vector, Matrix, Euler
R = math.radians; random.seed(7)
out = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
PH = os.path.abspath("ph"); BR = "/home/user/Muhammed/blender/assets/brand/"
sc.render.fps = 60; sc.frame_start = 1; sc.frame_end = 3324
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.engine = 'CYCLES'
coll = sc.collection
def link(o): coll.objects.link(o); return o
def img(p, non_color=False):
    i = bpy.data.images.load(p, check_existing=True)
    if non_color: i.colorspace_settings.name = 'Non-Color'
    return i
def pbr(name, base, tint=(1,1,1), uvscale=1.0, bump=0.35, rough_min=0.35, sat=1.2):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    bs = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (uvscale,)*3
    L.new(tc.outputs["UV"], mp.inputs[0])
    tdir = f"{PH}/{base}/textures/"; fs = os.listdir(tdir)
    def tex(key, nc):
        f = [x for x in fs if key in x]
        if not f: return None
        t = N.new("ShaderNodeTexImage"); t.image = img(tdir + f[0], nc); L.new(mp.outputs[0], t.inputs[0]); return t
    d = tex("_diff_", False) or tex("_col_", False)
    hs = N.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = sat
    mix = N.new("ShaderNodeMix"); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs[0].default_value = 1.0
    L.new(d.outputs[0], hs.inputs["Color"]); L.new(hs.outputs[0], mix.inputs[6]); mix.inputs[7].default_value = (*tint, 1)
    L.new(mix.outputs[2], bs.inputs["Base Color"])
    r = tex("_rough_", True)
    if r:
        mr = N.new("ShaderNodeMapRange"); mr.inputs[3].default_value = rough_min; L.new(r.outputs[0], mr.inputs[0]); L.new(mr.outputs[0], bs.inputs["Roughness"])
    n = tex("_nor_gl_", True)
    if n:
        nm = N.new("ShaderNodeNormalMap"); nm.inputs[0].default_value = bump; L.new(n.outputs[0], nm.inputs[1]); L.new(nm.outputs[0], bs.inputs["Normal"])
    return m
def simple(name, col, rough=0.5, metal=0.0, emit=None, es=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit: b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = es
    return m
def box(name, size, loc, mat=None, rot=(0,0,0), bevel=0.006):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.name = name
    o.scale = size; bpy.ops.object.transform_apply(scale=True)
    if bevel:
        bm = o.modifiers.new("bev", 'BEVEL'); bm.width = bevel; bm.segments = 2
    if mat: o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return o
def cyl(name, r, h, loc, mat=None, rot=(0,0,0), verts=24):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, rotation=rot, vertices=verts); o = bpy.context.object; o.name = name
    if mat: o.data.materials.append(mat)
    bpy.ops.object.shade_smooth(); return o

# ---------------------------------------------------------------- world: HDRI sky + night mix + stars
w = bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True; nt = w.node_tree; N = nt.nodes; L = nt.links
bg = N["Background"]; env = N.new("ShaderNodeTexEnvironment"); env.image = img(f"{PH}/hdri/kloofendal_48d_partly_cloudy_puresky_2k.hdr")
mpw = N.new("ShaderNodeMapping"); tcw = N.new("ShaderNodeTexCoord"); L.new(tcw.outputs["Generated"], mpw.inputs[0]); L.new(mpw.outputs[0], env.inputs[0])
mpw.inputs["Rotation"].default_value = (0, 0, R(200))
hsw = N.new("ShaderNodeHueSaturation"); hsw.inputs["Saturation"].default_value = 1.35; L.new(env.outputs[0], hsw.inputs["Color"])
# stars
vor = N.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 420; vor.feature = 'F1'
L.new(tcw.outputs["Generated"], vor.inputs["Vector"])
st = N.new("ShaderNodeMapRange"); st.inputs[1].default_value = 0.05; st.inputs[2].default_value = 0.0; st.inputs[3].default_value = 0; st.inputs[4].default_value = 1.0
L.new(vor.outputs["Distance"], st.inputs[0])
pw = N.new("ShaderNodeMath"); pw.operation = 'POWER'; pw.inputs[1].default_value = 8; L.new(st.outputs[0], pw.inputs[0])
nightcol = N.new("ShaderNodeMix"); nightcol.data_type = 'RGBA'; nightcol.inputs[0].default_value = 1
# gradient night sky: z of generated
sep = N.new("ShaderNodeSeparateXYZ"); L.new(tcw.outputs["Generated"], sep.inputs[0])  # note: generated for world = view dir
nightcol.inputs[6].default_value = (0.004, 0.008, 0.03, 1); nightcol.inputs[7].default_value = (0.02, 0.05, 0.16, 1)
L.new(sep.outputs[2], nightcol.inputs[0])
addst = N.new("ShaderNodeMix"); addst.data_type = 'RGBA'; addst.blend_type = 'ADD'; addst.inputs[0].default_value = 1
L.new(nightcol.outputs[2], addst.inputs[6]); L.new(pw.outputs[0], addst.inputs[7])
night = N.new("ShaderNodeMix"); night.data_type = 'RGBA'; night.name = "NIGHT"; night.label = "NIGHT"
L.new(hsw.outputs[0], night.inputs[6]); L.new(addst.outputs[2], night.inputs[7]); night.inputs[0].default_value = 0.0
L.new(night.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = 1.0

# ---------------------------------------------------------------- sea
bpy.ops.mesh.primitive_plane_add(size=2, location=(0, 0, 0)); sea = bpy.context.object; sea.name = "Sea"
oc = sea.modifiers.new("Ocean", 'OCEAN'); oc.geometry_mode = 'GENERATE'; oc.resolution = 10; oc.spatial_size = 40
oc.repeat_x = oc.repeat_y = 6; oc.wave_scale = 0.55; oc.choppiness = 0.9; oc.wind_velocity = 9; oc.wave_alignment = 0.3
oc.use_foam = True; oc.foam_layer_name = "foam"; oc.foam_coverage = 0.1; oc.random_seed = 3
oc.time = 0.0; oc.keyframe_insert("time", frame=1); oc.time = 3400/60*0.9; oc.keyframe_insert("time", frame=3401)
for fc in (sea.animation_data.action.fcurves if hasattr(sea.animation_data.action,'fcurves') else []):
    for k in fc.keyframe_points: k.interpolation = 'LINEAR'
sea.location = (-120, -120, 0)   # ocean generates from 0..size*repeat; centre it
bpy.ops.object.shade_smooth()
far = bpy.data.meshes.new("SeaFar"); farv = [(-3000,-3000,-0.03),(3000,-3000,-0.03),(3000,3000,-0.03),(-3000,3000,-0.03)]
far.from_pydata(farv, [], [(0,1,2,3)]); seafar = link(bpy.data.objects.new("SeaFar", far))
# hole in the far plane under the ocean patch not needed: it sits 3 cm below and is hidden by the ocean
wm = bpy.data.materials.new("Water"); wm.use_nodes = True; nt = wm.node_tree; N = nt.nodes; L = nt.links
bs = N["Principled BSDF"]; bs.inputs["Base Color"].default_value = (0.005, 0.09, 0.24, 1); bs.inputs["Roughness"].default_value = 0.06
bs.inputs["IOR"].default_value = 1.33; bs.inputs["Specular IOR Level"].default_value = 0.6
lw = N.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = 0.35
cm = N.new("ShaderNodeMix"); cm.data_type = 'RGBA'; cm.inputs[6].default_value = (0.01, 0.30, 0.42, 1); cm.inputs[7].default_value = (0.004, 0.07, 0.2, 1)
L.new(lw.outputs["Facing"], cm.inputs[0])
at = N.new("ShaderNodeAttribute"); at.attribute_name = "foam"
fr = N.new("ShaderNodeMapRange"); fr.inputs[1].default_value = 0.35; fr.inputs[2].default_value = 1.0; L.new(at.outputs["Fac"], fr.inputs[0])
cm2 = N.new("ShaderNodeMix"); cm2.data_type = 'RGBA'; L.new(fr.outputs[0], cm2.inputs[0]); L.new(cm.outputs[2], cm2.inputs[6]); cm2.inputs[7].default_value = (0.75, 0.85, 0.9, 1)
L.new(cm2.outputs[2], bs.inputs["Base Color"])
# underside: bright emissive ceiling; shadow rays pass (so underwater things are lit)
geo = N.new("ShaderNodeNewGeometry"); lp = N.new("ShaderNodeLightPath")
em = N.new("ShaderNodeEmission"); em.inputs[0].default_value = (0.35, 0.8, 1.0, 1); em.inputs[1].default_value = 1.6
tr = N.new("ShaderNodeBsdfTransparent")
under = N.new("ShaderNodeMixShader"); under.inputs[0].default_value = 0.25; L.new(em.outputs[0], under.inputs[1]); L.new(tr.outputs[0], under.inputs[2])
m1 = N.new("ShaderNodeMixShader"); L.new(geo.outputs["Backfacing"], m1.inputs[0]); L.new(bs.outputs[0], m1.inputs[1]); L.new(under.outputs[0], m1.inputs[2])
m2 = N.new("ShaderNodeMixShader"); L.new(lp.outputs["Is Shadow Ray"], m2.inputs[0]); L.new(m1.outputs[0], m2.inputs[1]); L.new(tr.outputs[0], m2.inputs[2])
L.new(m2.outputs[0], N["Material Output"].inputs[0])
sea.data.materials.append(wm); seafar.data.materials.append(wm)
# underwater dome + volume
bpy.ops.mesh.primitive_uv_sphere_add(radius=300, location=(0,0,0), segments=48, ring_count=24); dome = bpy.context.object; dome.name = "UnderDome"
import bmesh
bm = bmesh.new(); bm.from_mesh(dome.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > 1], context='VERTS'); bm.to_mesh(dome.data); bm.free()
dm = bpy.data.materials.new("UnderDome"); dm.use_nodes = True; nt = dm.node_tree; N = nt.nodes; L = nt.links
for n in list(N):
    if n.type == 'BSDF_PRINCIPLED': N.remove(n)
tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0])
mr = N.new("ShaderNodeMapRange"); mr.inputs[1].default_value = -120; mr.inputs[2].default_value = 0; L.new(sp.outputs[2], mr.inputs[0])
cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.0, 0.03, 0.12, 1); cr.color_ramp.elements[1].color = (0.06, 0.42, 0.7, 1)
L.new(mr.outputs[0], cr.inputs[0]); e2 = N.new("ShaderNodeEmission"); L.new(cr.outputs[0], e2.inputs[0]); e2.inputs[1].default_value = 1.0
L.new(e2.outputs[0], N["Material Output"].inputs[0]); dome.data.materials.append(dm)
dome.visible_shadow = False
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -40)); vol = bpy.context.object; vol.name = "UnderVolume"; vol.scale = (160, 160, 79.9)
vm = bpy.data.materials.new("UnderVolume"); vm.use_nodes = True; nt = vm.node_tree; N = nt.nodes
N.remove(N["Principled BSDF"]); pv = N.new("ShaderNodeVolumePrincipled"); pv.inputs["Color"].default_value = (0.2, 0.6, 0.9, 1)
pv.inputs["Density"].default_value = 0.035; pv.inputs["Absorption Color"].default_value = (0.05, 0.35, 0.6, 1)
nt.links.new(pv.outputs[0], N["Material Output"].inputs["Volume"]); vol.data.materials.append(vm); vol.visible_shadow = False
# light shafts: emissive transparent cards under the surface, angled like the sun
shm = bpy.data.materials.new("Shaft"); shm.use_nodes = True; nt = shm.node_tree; N = nt.nodes; L = nt.links
N.remove(N["Principled BSDF"]); tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["UV"], sp.inputs[0])
g1 = N.new("ShaderNodeMath"); g1.operation = 'SINE'; mul = N.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = math.pi
L.new(sp.outputs[0], mul.inputs[0]); L.new(mul.outputs[0], g1.inputs[0])
g2 = N.new("ShaderNodeMath"); g2.operation = 'MULTIPLY'; L.new(g1.outputs[0], g2.inputs[0]); L.new(sp.outputs[1], g2.inputs[1])
g3 = N.new("ShaderNodeMath"); g3.operation = 'MULTIPLY'; g3.inputs[1].default_value = 0.55; L.new(g2.outputs[0], g3.inputs[0])
em = N.new("ShaderNodeEmission"); em.inputs[0].default_value = (0.6, 0.9, 1.0, 1); em.inputs[1].default_value = 1.0
tr = N.new("ShaderNodeBsdfTransparent"); ad = N.new("ShaderNodeAddShader"); L.new(em.outputs[0], ad.inputs[0]); L.new(tr.outputs[0], ad.inputs[1])
mx = N.new("ShaderNodeMixShader"); L.new(g3.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(ad.outputs[0], mx.inputs[2])
L.new(mx.outputs[0], N["Material Output"].inputs[0])
shafts = bpy.data.objects.new("Shafts", None); link(shafts)
for i in range(22):
    bpy.ops.mesh.primitive_plane_add(size=1); p = bpy.context.object; p.name = "Shaft%02d" % i
    p.scale = (random.uniform(0.3, 1.2), 14, 1); bpy.ops.object.transform_apply(scale=True)
    p.location = (random.uniform(-9, 9), random.uniform(-12, 10), -7.2); p.rotation_euler = (R(90), R(random.uniform(-25, -15)), R(random.uniform(0, 180)))
    p.data.materials.append(shm); p.parent = shafts; p.visible_shadow = False; p.visible_diffuse = False; p.visible_glossy = False
# drifting particles (plankton) near the raft, underwater only
pm = simple("Plankton", (0.8, 0.95, 1.0), emit=(0.7, 0.9, 1.0), es=0.6)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.006); pk = bpy.context.object; pk.name = "PlanktonSrc"
pk.data.materials.append(pm)
bm = bmesh.new()
for i in range(900):
    c = Vector((random.uniform(-6, 6), random.uniform(-6, 6), random.uniform(-6, -0.25)))
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=random.uniform(0.003, 0.009), matrix=Matrix.Translation(c))
me = bpy.data.meshes.new("Plankton"); bm.to_mesh(me); bm.free(); plank = link(bpy.data.objects.new("Plankton", me)); me.materials.append(pm)
bpy.data.objects.remove(pk, do_unlink=True)

# ---------------------------------------------------------------- raft
RAFT = bpy.data.objects.new("Raft", None); link(RAFT)
wood = pbr("Planks", "weathered_planks", tint=(1.0, 0.82, 0.62), uvscale=1.0, sat=1.25)
wood2 = pbr("Beams", "wood_planks_grey", tint=(0.75, 0.55, 0.38), sat=1.2)
DECK = 0.34
for i in range(10):
    y = -1.17 + i * 0.26
    p = box("Plank%02d" % i, (2.7 + random.uniform(-0.06, 0.06), 0.25, 0.055), (random.uniform(-0.03, 0.03), y, DECK - 0.0275), wood,
            rot=(R(random.uniform(-1, 1)), 0, R(random.uniform(-0.8, 0.8))))
    p.parent = RAFT
    # UV: smart project for the texture
    bpy.context.view_layer.objects.active = p; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.cube_project(cube_size=1.6); bpy.ops.object.mode_set(mode='OBJECT')
for x in (-1.05, 0.0, 1.05):
    b = box("Beam%.0f" % (x*10), (0.12, 2.6, 0.1), (x, 0, DECK - 0.105), wood2); b.parent = RAFT
    bpy.context.view_layer.objects.active = b; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.cube_project(cube_size=1.6); bpy.ops.object.mode_set(mode='OBJECT')
drum = simple("Drum", (0.55, 0.12, 0.05), rough=0.55, metal=0.6)
for (x, y) in ((-0.75, -0.85), (0.75, -0.85), (-0.75, 0.85), (0.75, 0.85)):
    d = cyl("Drum", 0.27, 0.85, (x, y, DECK - 0.42), drum, rot=(0, R(90), 0), verts=32); d.parent = RAFT
    for dx in (-0.3, 0.3):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.275, minor_radius=0.012, location=(x + dx, y, DECK - 0.42), rotation=(0, R(90), 0))
        t = bpy.context.object; t.data.materials.append(drum); t.parent = RAFT
rope = simple("Rope", (0.62, 0.48, 0.28), rough=0.85)
for (x, y) in ((-1.05, -0.85), (1.05, -0.85), (-1.05, 0.85), (1.05, 0.85), (0, -0.85), (0, 0.85)):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.16, minor_radius=0.014, location=(x, y, DECK - 0.17), rotation=(0, 0, 0))
    t = bpy.context.object; t.scale = (0.5, 1, 1.6); t.rotation_euler = (R(90), 0, R(90)); t.data.materials.append(rope); t.parent = RAFT
# mast + shade + drying line
pole = pbr("Pole", "wood_planks_grey", tint=(0.6, 0.42, 0.28))
m1 = cyl("Mast", 0.04, 1.9, (1.15, 1.05, DECK + 0.95), pole); m1.parent = RAFT
m2 = cyl("Post", 0.035, 1.5, (-1.15, 1.05, DECK + 0.75), pole); m2.parent = RAFT
bpy.ops.mesh.primitive_grid_add(x_subdivisions=24, y_subdivisions=12, size=1); can = bpy.context.object; can.name = "Canvas"
can.scale = (2.35, 0.9, 1); bpy.ops.object.transform_apply(scale=True); can.location = (0, 0.75, DECK + 1.62); can.rotation_euler = (R(-12), 0, 0)
cm_ = pbr("Canvas", "fabric_pattern_07", tint=(1.0, 0.92, 0.78), uvscale=3, sat=0.6); can.data.materials.append(cm_); can.parent = RAFT
wv = can.modifiers.new("wave", 'WAVE'); wv.height = 0.03; wv.width = 0.6; wv.speed = 0.04; wv.use_normal = False
bpy.ops.object.shade_smooth()
# drying line between mast and post at y=1.05, z=DECK+1.25
crv = bpy.data.curves.new("DryLine", 'CURVE'); crv.dimensions = '3D'; crv.bevel_depth = 0.004
sp_ = crv.splines.new('BEZIER'); sp_.bezier_points.add(2)
for i, (x, z) in enumerate(((-1.15, 1.25), (0, 1.16), (1.15, 1.25))):
    bp = sp_.bezier_points[i]; bp.co = (x, 1.05, DECK + z); bp.handle_left_type = bp.handle_right_type = 'AUTO'
dl = link(bpy.data.objects.new("DryLine", crv)); crv.materials.append(rope); dl.parent = RAFT
# crate with logo
crw = pbr("Crate", "wood_planks_grey", tint=(0.42, 0.26, 0.15), uvscale=1.5, sat=1.3)
crate = box("Crate", (0.6, 0.42, 0.42), (-0.85, 0.55, DECK + 0.21), crw, bevel=0.012); crate.parent = RAFT
bpy.context.view_layer.objects.active = crate; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.cube_project(cube_size=1); bpy.ops.object.mode_set(mode='OBJECT')
def logo_decal(name, parent, size_w, loc, rot, white=True):
    li = img(BR + ("DaKrasFilms_logo_white.png" if white else "DaKrasFilms_logo_dark.png")); asp = li.size[1] / li.size[0]
    bpy.ops.mesh.primitive_plane_add(size=1); p = bpy.context.object; p.name = name; p.scale = (size_w, size_w * asp, 1)
    bpy.ops.object.transform_apply(scale=True); p.rotation_euler = rot; p.location = loc
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    t = N.new("ShaderNodeTexImage"); t.image = li; b = N["Principled BSDF"]
    L.new(t.outputs["Color"], b.inputs["Base Color"]); L.new(t.outputs["Alpha"], b.inputs["Alpha"]); b.inputs["Roughness"].default_value = 0.7
    p.data.materials.append(m); p.parent = parent; p.visible_shadow = False
    return p
lg1 = logo_decal("Logo_Crate", RAFT, 0.5, (-0.85, 0.55 - 0.212, DECK + 0.22), (R(90), 0, 0), white=True)
# tally marks on the front-right plank (shader-revealed by keyed TALLY value)
tm = bpy.data.materials.new("Tally"); tm.use_nodes = True; nt = tm.node_tree; N = nt.nodes; L = nt.links
b = N["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.12, 0.07, 0.04, 1); b.inputs["Roughness"].default_value = 0.9
at = N.new("ShaderNodeAttribute"); at.attribute_name = "idx"; at.attribute_type = 'GEOMETRY'
val = N.new("ShaderNodeValue"); val.name = "TALLY"; val.label = "TALLY"; val.outputs[0].default_value = 0
lt = N.new("ShaderNodeMath"); lt.operation = 'LESS_THAN'; L.new(at.outputs["Fac"], lt.inputs[0]); L.new(val.outputs[0], lt.inputs[1])
tr = N.new("ShaderNodeBsdfTransparent"); mxs = N.new("ShaderNodeMixShader"); L.new(lt.outputs[0], mxs.inputs[0]); L.new(tr.outputs[0], mxs.inputs[1]); L.new(b.outputs[0], mxs.inputs[2])
L.new(mxs.outputs[0], N["Material Output"].inputs[0])
bm = bmesh.new(); idxs = []
x0, y0 = -0.45, -0.95; k = 0
for g in range(27):
    gx = x0 + (g % 9) * 0.1; gy = y0 + (g // 9) * 0.075
    for j in range(5):
        if k >= 133: break
        if j < 4: M = Matrix.Translation((gx + j * 0.016, gy, DECK + 0.0005)) @ Matrix.Rotation(R(random.uniform(-6, 6)), 4, 'Z')
        else: M = Matrix.Translation((gx + 0.024, gy, DECK + 0.0008)) @ Matrix.Rotation(R(62), 4, 'Z')
        r_ = bmesh.ops.create_cube(bm, size=1, matrix=M @ Matrix.Diagonal((0.0035, 0.055 if j < 4 else 0.075, 0.002, 1)))
        idxs += [k] * len(r_["verts"]); k += 1
me = bpy.data.meshes.new("Tally"); bm.to_mesh(me); bm.free()
a = me.attributes.new("idx", 'FLOAT', 'POINT'); a.data.foreach_set("value", [float(i) for i in idxs])
tal = link(bpy.data.objects.new("Tally", me)); me.materials.append(tm); tal.parent = RAFT

# ---------------------------------------------------------------- props (models)
M = "models/"
def place(root, loc, rot):
    root.location = loc; root.rotation_euler = [R(a) for a in rot]
torch, tms, _, _ = import_glb(M + "flashlight.glb", "Torch", 0.24)
can_r, cms, _, _ = import_glb(M + "watercan.glb", "WaterCan", 0.42)
smallf, sfm, _, _ = import_glb(M + "smallfish.glb", "SmallFish", 0.2)
tuna, tum, tua, _ = import_glb(M + "tuna.glb", "Tuna", 0.95)
shark, shm_, sha, _ = import_glb(M + "shark_swim.glb", "Shark", 1.9)
gull, gm, _, _ = import_glb(M + "gull.glb", "Gull", 0.5)
gullf, gfm, gfa, _ = import_glb(M + "gullfly.glb", "GullFly", 0.85)
ship, spm, _, _ = import_glb(M + "ship.glb", "Ship", 95)
boat, bom, _, _ = import_glb(M + "rescueboat.glb", "Boat", 9)
torp, tom, _, _ = import_glb(M + "torpedo.glb", "Torpedo", 4.5)
for r in (torch, can_r, smallf, tuna, shark, gull, gullf, ship, boat, torp): print("ROOT", r.name, [c.name for c in r.children_recursive if c.type == 'ARMATURE'])
place(can_r, (0.95, -0.05, DECK), (0, 0, -20))
place(ship, (-30, 230, -3.0), (0, 0, 15)); place(boat, (40, 60, -0.6), (0, 0, 0)); place(torp, (0, 300, -2), (0, 0, 0))
place(tuna, (5, -5, -3), (0, 0, 0)); place(shark, (-5, -6, -4), (0, 0, 0)); place(smallf, (3, -4, -2), (0, 0, 0))
place(gull, (0.9, -1.0, DECK), (0, 0, 30)); place(gullf, (-10, 10, 8), (0, 0, 0))
place(torch, (0.3, -0.45, DECK + 0.03), (0, 0, 30))
sc["DECK"] = DECK
bpy.ops.wm.save_as_mainfile(filepath=out)
print("SAVED", out)
