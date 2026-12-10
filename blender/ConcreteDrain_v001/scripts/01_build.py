"""C22 ConcreteDrain v001, stage A: world + characters + props.  blender -b --factory-startup --python 01_build.py -- OUT.blend
World: a suburban street built as a cut-away diorama. Cut plane y=0; ground/soil only at y>=0.
  y 0..1    near verge (kerb inlets of the neighbours)          z 0
  y 1..8    street (asphalt)                                    z -0.15
  y 8..9.4  far verge with HER drain (round catch basin) at (0, 8.7)
  y 9.4..10.8 sidewalk; y>10.8 lawns; houses at y~24.
Underground: trunk line along x at z=-2.0 (axis on the cut plane -> halved), her lateral (full tube) from (0,8.7) to the trunk,
risers of the neighbours' inlets on the cut face, a sunken retention pond at x 30..46 (cut open)."""
import bpy, bmesh, math, sys, os, json, random
from mathutils import Vector, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
SCR = "/tmp/claude-0/s/450225210630/scratchpad"
PH = SCR + "/ph"; MD = SCR + "/models"
LOGO_D = "/home/user/Muhammed/blender/assets/brand/DaKrasFilms_logo_dark.png"
OUT = sys.argv[sys.argv.index("--") + 1]
exec(open(os.path.join(HERE, "lib_build.py")).read())
random.seed(22)
sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
R_ = math.radians

def col(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in sc.collection.children: sc.collection.children.link(c)
    return c
def to_col(o, c):
    for cc in list(o.users_collection): cc.objects.unlink(o)
    c.objects.link(o); return o
C_SET, C_UG, C_CHAR, C_PROP, C_FX = col("Set"), col("Underground"), col("Chars"), col("Props"), col("FX")

# ------------------------------------------------------------------ PBR materials (Poly Haven CC0, box-projected)
def _img(path, nonc=False):
    im = bpy.data.images.load(path, check_existing=True)
    if nonc: im.colorspace_settings.name = 'Non-Color'
    return im
def pbr(name, folder, scale=1.0, tint=(1, 1, 1), rough_mul=1.0, bump=0.35, sat=1.15, rough_min=0.3):
    d = os.path.join(PH, folder, "textures"); fs_ = os.listdir(d)
    get = lambda k: next((os.path.join(d, f) for f in fs_ if k in f.lower()), None)
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale); nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    def tex(path, nonc):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = _img(path, nonc); t.projection = 'BOX'; t.projection_blend = 0.25
        nt.links.new(mp.outputs["Vector"], t.inputs["Vector"]); return t
    dif = tex(get("diff"), False)
    hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = sat
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs["Factor"].default_value = 1
    mx.inputs["B"].default_value = (*tint, 1)
    nt.links.new(dif.outputs["Color"], hs.inputs["Color"]); nt.links.new(hs.outputs["Color"], mx.inputs["A"])
    nt.links.new(mx.outputs["Result"], p.inputs["Base Color"])
    if get("rough"):
        rt = tex(get("rough"), True); mr = nt.nodes.new("ShaderNodeMath"); mr.operation = 'MULTIPLY_ADD'
        mr.inputs[1].default_value = rough_mul; mr.inputs[2].default_value = 0.0; mr.use_clamp = True
        mm = nt.nodes.new("ShaderNodeMath"); mm.operation = 'MAXIMUM'; mm.inputs[1].default_value = rough_min
        nt.links.new(rt.outputs["Color"], mr.inputs[0]); nt.links.new(mr.outputs[0], mm.inputs[0]); nt.links.new(mm.outputs[0], p.inputs["Roughness"])
    if get("nor_gl"):
        nmt = tex(get("nor_gl"), True); nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = bump
        nt.links.new(nmt.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], p.inputs["Normal"])
    return m

M_ASPH = pbr("asphalt", "asphalt_02", 0.35, tint=(0.62, 0.64, 0.70), bump=0.5)
M_PAVE = pbr("pavement", "concrete_pavement", 0.4, tint=(1.05, 1.0, 0.95))
M_GRASS = pbr("grass", "leafy_grass", 0.5, tint=(0.75, 1.05, 0.55), sat=1.35, bump=0.5)
M_SOIL = pbr("soil_cut", "excavated_soil_wall", 0.25, tint=(1.15, 0.78, 0.55), sat=1.35, bump=0.6)
M_MUD = pbr("mud", "brown_mud_02", 0.6, tint=(0.95, 0.7, 0.5), sat=1.3, bump=0.6)
M_SIDING = pbr("siding", "weathered_plank_siding", 0.5, tint=(0.75, 0.95, 1.15))
M_ROOF = pbr("roof", "roof_slates_02", 0.5, tint=(0.7, 0.7, 0.8))
M_KERB = pbr("kerb", "concrete_pavement", 0.9, tint=(1.15, 1.12, 1.08))
# wet concrete: brushed concrete base, glossy and lumpy while wet; ROUGH_MIX keyed 0 (wet) -> 1 (hardened)
def concrete_mat(name):
    m = pbr(name, "brushed_concrete", 1.2, tint=(1.08, 1.08, 1.1), bump=0.4, sat=0.6, rough_min=0.05)
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    src = p.inputs["Roughness"].links[0].from_socket if p.inputs["Roughness"].is_linked else None
    wet = nt.nodes.new("ShaderNodeMix"); wet.data_type = 'FLOAT'; wet.name = "WET"; wet.inputs["Factor"].default_value = 1.0
    wet.inputs["A"].default_value = 0.85
    if src: nt.links.new(src, wet.inputs["A"])
    wet.inputs["B"].default_value = 0.08; nt.links.new(wet.outputs["Result"], p.inputs["Roughness"])
    p.inputs["Coat Weight"].default_value = 0.0
    # hardening glow for beat 5 (red rim), keyed via emission strength
    p.inputs["Emission Color"].default_value = (1.0, 0.08, 0.03, 1); p.inputs["Emission Strength"].default_value = 0.0
    return m
M_CONC = concrete_mat("concrete_wet")
M_PIPE = mat("pipe_orange", (0.95, 0.30, 0.06), rough=0.35, coat=0.3)
M_PIPE_IN = mat("pipe_inner", (0.80, 0.25, 0.06), rough=0.5)
M_BASIN = pbr("basin", "concrete_pavement", 1.2, tint=(0.85, 0.86, 0.9))
M_DARK = mat("drain_dark", (0.02, 0.02, 0.025), rough=0.6)
def water_mat(name, col_, emit=0.0, rough=0.06, bumpscale=6.0):
    m = mat(name, col_, rough=rough)
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    p.inputs["Specular IOR Level"].default_value = 0.45
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.name = "FLOW"
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = bumpscale; nz.inputs["Detail"].default_value = 4
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.25
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    if emit:
        # flowing bright bands along x (pulses), the mapping location is keyed in stage B
        wv = nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 0.6; wv.inputs["Distortion"].default_value = 3
        wv.bands_direction = 'X'; nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
        cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = 0.55; cr.color_ramp.elements[1].position = 0.95
        mm = nt.nodes.new("ShaderNodeMath"); mm.operation = 'MULTIPLY_ADD'; mm.inputs[1].default_value = emit * 2.5; mm.inputs[2].default_value = emit * 0.4
        nt.links.new(wv.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], mm.inputs[0])
        p.inputs["Emission Color"].default_value = (0.15, 0.55, 1.0, 1); nt.links.new(mm.outputs[0], p.inputs["Emission Strength"])
    return m
M_WPIPE = water_mat("water_pipe", (0.05, 0.35, 0.85), emit=1.0)
M_POND = water_mat("water_pond", (0.03, 0.25, 0.42), emit=0.0, rough=0.04, bumpscale=3)
M_FLOOD = water_mat("water_flood", (0.10, 0.17, 0.20), emit=0.0, rough=0.03, bumpscale=9)
M_POND.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 1.0

# ------------------------------------------------------------------ helpers
def mk(name, verts, faces, m, c=C_SET):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); c.objects.link(o); o.data.materials.append(m); return o
def slab(name, x0, x1, y0, y1, z0, z1, top_m, side_m, c=C_SET):
    o = box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), top_m, bevel=0.0)
    o.data.materials.append(side_m)
    for p in o.data.polygons:
        p.material_index = 0 if p.normal.z > 0.5 else 1
        p.use_smooth = False
    to_col(o, c); return o
def boolean(o, cutter, op='DIFFERENCE'):
    md = o.modifiers.new("bool_" + cutter.name, 'BOOLEAN'); md.object = cutter; md.operation = op; md.solver = 'EXACT'
    cutter.hide_render = True; cutter.display_type = 'WIRE'; cutter.hide_viewport = True
    return md
def apply_mods(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    for md in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)
def tube(name, p0, p1, r_out, r_in, m_out, m_in, c=C_UG, verts=48, halve=True):
    """pipe from p0 to p1 (open ends), optionally bisected by the cut plane y=0 keeping y>=0, with rim-filled thickness"""
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
    bpy.ops.mesh.primitive_cylinder_add(radius=r_out, depth=d.length, vertices=verts, end_fill_type='NOTHING',
                                        location=(p0 + p1) / 2)
    o = bpy.context.active_object; o.name = name
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    o.data.transform(Matrix.Translation(Vector((0, 0, 0))));
    if halve:
        bm = bmesh.new(); bm.from_mesh(o.data)
        for v in bm.verts: v.co += o.location
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, 0), plane_no=(0, 1, 0), clear_inner=True)
        for v in bm.verts: v.co -= o.location
        bm.to_mesh(o.data); bm.free()
    o.data.materials.append(m_out); o.data.materials.append(m_in)
    so = o.modifiers.new("wall", 'SOLIDIFY'); so.thickness = r_out - r_in; so.offset = -1; so.use_rim = True
    so.material_offset = 1; so.material_offset_rim = 0
    bpy.ops.object.shade_smooth(); to_col(o, c); return o
def cylz(name, x, y, z0, z1, r, m, c=C_UG, verts=48):
    o = cyl(name, r, z1 - z0, (x, y, (z0 + z1) / 2), m, verts=verts); to_col(o, c); return o

# ------------------------------------------------------------------ layout constants
X0, X1 = -48.0, 52.0
TRUNK_Z, TRUNK_R = -2.0, 0.42
HER = Vector((0.0, 8.7, 0.0))          # her drain centre
LAT_Z = -1.45                          # lateral centre height
RISERS = [-28.0, -14.0, -5.0, 14.0]          # neighbours' kerb inlets (near verge, on the cut face)
POND_X0, POND_X1, POND_W = 31.0, 47.0, -2.35   # pond extent, water level
json.dump(dict(HER=list(HER), TRUNK_Z=TRUNK_Z, TRUNK_R=TRUNK_R, LAT_Z=LAT_Z, RISERS=RISERS, POND=[POND_X0, POND_X1, POND_W]),
          open(os.path.join(HERE, "layout.json"), "w"))

# ------------------------------------------------------------------ ground: soil block (cut face at y=0) + surfaces
soil = slab("Soil", X0, X1, 0.0, 34.0, -9.5, -0.15, M_SOIL, M_SOIL, C_SET)
# cutters: trunk, lateral, her shaft, risers, pond bowl
cut = []
def ccyl(name, p0, p1, r):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d.length, vertices=48, location=(p0 + p1) / 2)
    o = bpy.context.active_object; o.name = name; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); cut.append(o); return o
ccyl("cut_trunk", (X0 - 1, 0, TRUNK_Z), (POND_X0 + 1.7, 0, TRUNK_Z), TRUNK_R + 0.002)
ccyl("cut_lat", (0, 8.75, LAT_Z), (0, -0.1, LAT_Z), 0.30)
ccyl("cut_shaft", (0, 8.7, LAT_Z - 0.3), (0, 8.7, 0.5), 0.46)
for i, x in enumerate(RISERS): ccyl("cut_riser%d" % i, (x, 0.0, TRUNK_Z), (x, 0.0, 0.5), 0.34)
# pond bowl: a squashed sphere
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=64, ring_count=32, location=((POND_X0 + POND_X1) / 2, 6.0, 0.1))
pb_ = bpy.context.active_object; pb_.name = "cut_pond"; pb_.scale = ((POND_X1 - POND_X0) / 2, 9.0, 3.9); cut.append(pb_)
for c_ in cut: boolean(soil, c_)
apply_mods(soil)
for c_ in cut: bpy.data.objects.remove(c_, do_unlink=True)
for p in soil.data.polygons: p.material_index = 1

# surfaces (thin slabs on top of the soil); the street sits 0.15 lower
def surface(name, x0, x1, y0, y1, z1, m, holes=()):
    o = slab(name, x0, x1, y0, y1, -0.15, z1, m, M_SOIL)
    for i, (hx, hy, hr) in enumerate(holes):
        bpy.ops.mesh.primitive_cylinder_add(radius=hr, depth=2, vertices=48, location=(hx, hy, 0)); hc = bpy.context.active_object
        hc.name = name + "_hole%d" % i; boolean(o, hc); apply_mods(o); bpy.data.objects.remove(hc, do_unlink=True)
    return o
surface("Street", X0, X1, 1.15, 7.85, -0.149, M_ASPH)
surface("VergeNear", X0, X1, 0.0, 0.85, 0.0, M_GRASS, holes=[(x, 0.0, 0.34) for x in RISERS])
surface("KerbNear", X0, X1, 0.85, 1.15, 0.0, M_KERB)
surface("KerbFar", X0, X1, 7.85, 8.15, 0.0, M_KERB)
surface("VergeFar", X0, X1, 8.15, 9.4, 0.0, M_GRASS, holes=[(HER.x, HER.y, 0.47)])
surface("Sidewalk", X0, X1, 9.4, 10.8, 0.01, M_PAVE)
lawn = surface("Lawns", X0, X1, 10.8, 34.0, 0.0, M_GRASS)
for o in [o for o in C_SET.objects if o.name in ("Street", "VergeNear", "KerbNear", "KerbFar", "VergeFar", "Sidewalk", "Lawns")]:
    if o.name == "Lawns" or o.name.startswith("Verge"):
        # the pond bowl cuts the surfaces too
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=64, ring_count=32, location=((POND_X0 + POND_X1) / 2, 6.0, 0.1))
        pc = bpy.context.active_object; pc.scale = ((POND_X1 - POND_X0) / 2, 9.0, 3.9); boolean(o, pc); apply_mods(o)
        bpy.data.objects.remove(pc, do_unlink=True)
    elif o.name != "Lawns":
        # street, kerbs and sidewalk stop at the pond's banks
        pass
for nm in ("Street", "KerbNear", "KerbFar", "Sidewalk"):
    o = bpy.data.objects[nm]
    bpy.ops.mesh.primitive_cube_add(size=1, location=(POND_X0 - 0.5 + 20, 10, 0)); kc = bpy.context.active_object; kc.scale = (40, 40, 4)
    boolean(o, kc); apply_mods(o); bpy.data.objects.remove(kc, do_unlink=True)

# ------------------------------------------------------------------ pipes (orange, halved by the cut plane)
trunk = tube("Trunk", (X0 - 0.5, 0, TRUNK_Z), (POND_X0 + 1.6, 0, TRUNK_Z), TRUNK_R, TRUNK_R - 0.05, M_PIPE, M_PIPE_IN)
# her lateral: full tube from the basin to the back wall of the trunk
M_LAT_IN = mat("lateral_inner", (0.34, 0.31, 0.28), rough=0.7)
_ln = M_LAT_IN.node_tree; _lp = _ln.nodes["Principled BSDF"]; _ltc = _ln.nodes.new("ShaderNodeTexCoord"); _lw = _ln.nodes.new("ShaderNodeTexWave")
_lw.bands_direction = 'Y'; _lw.inputs["Scale"].default_value = 3.0; _lb = _ln.nodes.new("ShaderNodeBump"); _lb.inputs["Strength"].default_value = 0.6
_ln.links.new(_ltc.outputs["Object"], _lw.inputs["Vector"]); _ln.links.new(_lw.outputs["Fac"], _lb.inputs["Height"]); _ln.links.new(_lb.outputs["Normal"], _lp.inputs["Normal"])
lat = tube("Lateral", (0, 8.33, LAT_Z), (0, 0.25, LAT_Z), 0.28, 0.24, M_PIPE, M_LAT_IN, halve=False)
# her catch basin: a round concrete shaft from the lateral up to the surface, with a rim
shaft = tube("HerShaft", (0, 8.7, LAT_Z - 0.32), (0, 8.7, -0.02), 0.45, 0.38, M_BASIN, M_BASIN, halve=False)
bpy.ops.mesh.primitive_cylinder_add(radius=0.45, depth=0.06, vertices=48, location=(0, 8.7, LAT_Z - 0.35))
sb = bpy.context.active_object; sb.name = "HerShaftFloor"; sb.data.materials.append(M_BASIN); to_col(sb, C_UG)
bpy.ops.mesh.primitive_torus_add(major_radius=0.465, minor_radius=0.05, location=(0, 8.7, 0.0))
rim = bpy.context.active_object; rim.name = "HerRim"; rim.scale.z = 0.6; rim.data.materials.append(M_BASIN); bpy.ops.object.shade_smooth(); to_col(rim, C_SET)
# elbow hole: the lateral meets the shaft, cut the shaft wall where the lateral enters
bpy.ops.mesh.primitive_cylinder_add(radius=0.25, depth=0.6, vertices=48, location=(0, 8.45, LAT_Z), rotation=(R_(90), 0, 0))
eh = bpy.context.active_object; boolean(shaft, eh); apply_mods(shaft); bpy.data.objects.remove(eh, do_unlink=True)
# hole in the trunk's back wall where the lateral joins
bpy.ops.mesh.primitive_cylinder_add(radius=0.25, depth=0.8, vertices=48, location=(0, 0.35, LAT_Z), rotation=(R_(90), 0, 0))
th = bpy.context.active_object; boolean(trunk, th); apply_mods(trunk); bpy.data.objects.remove(th, do_unlink=True)
# risers: halved vertical pipes from the trunk to the near verge, a small grate frame at the top
riser_objs = []
for i, x in enumerate(RISERS):
    r = tube("Riser%d" % i, (x, 0, TRUNK_Z + TRUNK_R - 0.06), (x, 0, -0.02), 0.32, 0.27, M_PIPE, M_PIPE_IN)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.30, depth=0.8, vertices=48, location=(x, 0.0, TRUNK_Z + 0.3))
    rh = bpy.context.active_object; boolean(trunk, rh); apply_mods(trunk); bpy.data.objects.remove(rh, do_unlink=True)
    riser_objs.append(r)
CONN = []
for i, x in enumerate(CONN):
    tube("Conn%d" % i, (x - 1.2, 0, -0.35), (x, 0, TRUNK_Z + TRUNK_R - 0.04), 0.17, 0.13, M_PIPE, M_PIPE_IN)
json.dump(dict(HER=list(HER), TRUNK_Z=TRUNK_Z, TRUNK_R=TRUNK_R, LAT_Z=LAT_Z, RISERS=RISERS, CONN=CONN, POND=[POND_X0, POND_X1, POND_W]),
          open(os.path.join(HERE, "layout.json"), "w"))
# trunk end caps upstream (left) - closed so the left end of the network reads as continuing off frame
# outfall: a concrete headwall at the pond bank
# the underground void in front of the cut face: a dark backdrop far away (never sky below ground level)
bd_m = bpy.data.materials.new("void_backdrop"); bd_m.use_nodes = True; bnt = bd_m.node_tree; bnt.nodes.clear()
bem = bnt.nodes.new("ShaderNodeEmission"); bem.inputs["Strength"].default_value = 1.0
btc = bnt.nodes.new("ShaderNodeTexCoord"); bsx = bnt.nodes.new("ShaderNodeSeparateXYZ"); bnt.links.new(btc.outputs["Generated"], bsx.inputs[0])
bcr = bnt.nodes.new("ShaderNodeValToRGB"); bcr.color_ramp.elements[0].color = (0.015, 0.012, 0.01, 1); bcr.color_ramp.elements[1].color = (0.09, 0.075, 0.06, 1)
bnt.links.new(bsx.outputs["Z"], bcr.inputs["Fac"]); bnt.links.new(bcr.outputs["Color"], bem.inputs["Color"])
bout = bnt.nodes.new("ShaderNodeOutputMaterial"); bnt.links.new(bem.outputs["Emission"], bout.inputs["Surface"])
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -40.0, -30.4), rotation=(R_(90), 0, 0))
VOIDB = bpy.context.active_object; VOIDB.name = "VoidBackdrop"; VOIDB.scale = (260, 60, 1); VOIDB.data.materials.append(bd_m); to_col(VOIDB, C_SET)
VOIDB.visible_shadow = False
# ------------------------------------------------------------------ pond: water body (cut open at y=0) + reeds
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=64, ring_count=32, location=((POND_X0 + POND_X1) / 2, 6.0, 0.1))
pw = bpy.context.active_object; pw.name = "PondWater"; pw.scale = ((POND_X1 - POND_X0) / 2 - 0.05, 8.95, 3.85)
bpy.ops.object.transform_apply(scale=True)
bm = bmesh.new(); bm.from_mesh(pw.data)
for v in bm.verts: v.co += pw.location
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, POND_W), plane_no=(0, 0, 1), clear_outer=True)
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0.0, 0), plane_no=(0, 1, 0), clear_inner=True)
bmesh.ops.holes_fill(bm, edges=bm.edges[:], sides=0)
for v in bm.verts: v.co -= pw.location
bm.to_mesh(pw.data); bm.free(); pw.data.materials.append(M_POND); to_col(pw, C_UG)
for p in pw.data.polygons: p.use_smooth = False
# reeds: thin tapered blades on the pond banks (above ground)
reed_m = mat("reed", (0.25, 0.42, 0.10), rough=0.6)
def reed_clump(name, x, y, z, n=14):
    vs, fs = [], []
    for k in range(n):
        a = random.uniform(0, 6.28); rr = random.uniform(0, 0.25); h = random.uniform(0.7, 1.3)
        bx, by = x + rr * math.cos(a), y + rr * math.sin(a); lean = Vector((random.uniform(-.15, .15), random.uniform(-.15, .15), 0))
        w = 0.018; i0 = len(vs)
        vs += [(bx - w, by, z), (bx + w, by, z), (bx + lean.x + 0.002, by + lean.y, z + h)]
        fs.append((i0, i0 + 1, i0 + 2))
    return mk(name, vs, fs, reed_m, C_SET)
for i in range(14):
    a = random.uniform(0.2, 2.9); x = (POND_X0 + POND_X1) / 2 + math.cos(a) * 7.2; y = 6.0 + math.sin(a) * 8.3
    if y < 1.0: continue
    reed_clump("Reeds%d" % i, x, y, -0.2)

# ------------------------------------------------------------------ houses, trees, hedges, lamp, car (CC models)
def place(o, loc, rotz=0.0, c=C_SET):
    o.location = loc; o.rotation_euler = (0, 0, R_(rotz)); to_col(o, c); return o
H_her = place(imp(MD + "/house_c.glb", "HouseHer", 8.0, axis=2), (0, 25.0, 0.0), 180)
H_a = place(imp(MD + "/house_a.glb", "HouseA", 6.5, axis=2), (-15.5, 24.0, 0.0), 180)
H_b = place(imp(MD + "/house_a.glb", "HouseB", 6.8, axis=2), (15.0, 24.0, 0.0), 180)
H_c = place(imp(MD + "/house_c.glb", "HouseC", 8.0, axis=2), (-31.0, 24.5, 0.0), 180)
for h in (H_her, H_a, H_b, H_c): soften(h, rough_min=0.45)
print("HOUSE dims", [(h.name, tuple(round(v, 2) for v in h.dimensions)) for h in (H_her, H_a, H_b, H_c)])
car = place(imp(MD + "/car.glb", "Car", 5.2, axis=None), (-20.0, 6.6, -0.15), 90)
soften(car, rough_min=0.15)
hedge_src = imp(MD + "/hedge.glb", "HedgeSrc", 1.4, axis=2)
for i, (x, y) in enumerate([]):
    h = hedge_src.copy(); h.data = hedge_src.data; h.name = "Hedge%d" % i; place(h, (x, y, 0.0), random.uniform(0, 360))
    h.scale = (1.0, 1.0, random.uniform(0.85, 1.1))
bpy.data.objects.remove(hedge_src, do_unlink=True)
def ph_blend(asset, name):
    d = os.path.join(PH, asset); bf = [f for f in os.listdir(d) if f.endswith(".blend")][0]
    with bpy.data.libraries.load(os.path.join(d, bf), link=False) as (src, dst): dst.objects = src.objects
    objs = [o for o in dst.objects if o is not None]
    for o in objs: C_PROP.objects.link(o)
    return objs
trees = []
for asset, locs in (("jacaranda_tree", [(-9.5, 19.0), (11.0, 20.0)]), ("island_tree_02", [(-23.0, 18.0), (24.0, 18.5)])):
    objs = ph_blend(asset, asset)
    base = [o for o in objs if o.parent is None]
    for k, (x, y) in enumerate(locs):
        if k == 0:
            for o in base: o.location = (x, y, 0.0)
        else:
            for o in base:
                n = o.copy(); n.location = (x, y, 0.0); n.rotation_euler.z = R_(120); C_PROP.objects.link(n)
lamp = ph_blend("street_lamp_01", "lamp")
for o in lamp:
    if o.parent is None: o.location = (6.0, 8.6, 0.0); o.rotation_euler.z = R_(180)
bag = ph_blend("cement_bag", "bag")
BAG = [o for o in bag if o.type == 'MESH'][0]; BAG.name = "CementBag"
for o in bag:
    if o.parent is None: o.location = (-1.35, 9.95, 0.01); o.rotation_euler = (0, 0, R_(-75))
print("BAG dims", tuple(BAG.dimensions))
# the DA KRAS FILMS logo printed on the bag's face: a decal plane on the bag's front
lgd = bpy.data.images.load(LOGO_D); lgd.name = "DaKrasFilms_logo_dark"
lm = bpy.data.materials.new("logo_bag"); lm.use_nodes = True; nt = lm.node_tree; p = nt.nodes["Principled BSDF"]
ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = lgd; ti.extension = 'CLIP'
nt.links.new(ti.outputs["Color"], p.inputs["Base Color"]); nt.links.new(ti.outputs["Alpha"], p.inputs["Alpha"]); p.inputs["Roughness"].default_value = 0.7
lm.blend_method = 'HASHED' if hasattr(lm, "blend_method") else None
LOGO_BAG = None  # placed in stage B once the bag's front face is measured

# grate lid lying on the grass beside her drain (she lifted it off)
grate = imp(MD + "/grate.glb", "Grate", 0.84, axis=None); place(grate, (1.05, 9.05, 0.0), 20, C_PROP)
soften(grate, rough_min=0.4)
wb = imp(MD + "/wheelbarrow.glb", "Wheelbarrow", 1.45, axis=None); place(wb, (0, 9.87, 0.0), 0, C_PROP)
soften(wb, rough_min=0.35)
print("WB dims", tuple(wb.dimensions))

# ------------------------------------------------------------------ characters (MPFB, real MakeHuman garments)
EB = "eyebrow001/eyebrow001.mhclo"
for m_ in bpy.data.materials: m_.use_fake_user = True      # MPFB purges orphan data when it builds a human
SHE, SHE_B = human("Ruth", 0.0, 0.78, {"caucasian": 0.9, "asian": 0.05, "african": 0.05}, "ponytail01/ponytail01.mhclo",
                   "old_caucasian_female/old_caucasian_female.mhmat", "eyebrow010/eyebrow010.mhclo", height=0.45, weight=0.55,
                   muscle=0.45, clothes=["female_casualsuit01/female_casualsuit01.mhclo", "shoes01/shoes01.mhclo"])
NB, NB_B = human("Neighbour", 1.0, 0.5, {"african": 0.75, "caucasian": 0.2, "asian": 0.05}, "short01/short01.mhclo",
                 "middleage_african_male/middleage_african_male.mhmat", "eyebrow003/eyebrow003.mhclo", height=0.6, weight=0.55,
                 muscle=0.55, clothes=["male_casualsuit04/male_casualsuit04.mhclo", "shoes04/shoes04.mhclo"])
OF, OF_B = human("Official", 1.0, 0.62, {"caucasian": 0.6, "asian": 0.3, "african": 0.1}, "short02/short02.mhclo",
                 "middleage_caucasian_male/middleage_caucasian_male.mhmat", "eyebrow002/eyebrow002.mhclo", height=0.6, weight=0.6,
                 muscle=0.55, clothes=["male_worksuit01/male_worksuit01.mhclo", "shoes03/shoes03.mhclo"])
GLOVE = mat("glove_yellow", (0.95, 0.72, 0.05), rough=0.3, coat=0.4)
for rig, body in ((SHE, SHE_B), (NB, NB_B), (OF, OF_B)):
    bake_keys(body); eye_fix(rig)
    for c in rig.children:
        if c.type != 'MESH': continue
        nl = c.name.lower()
        if "suit" in nl or "shoes" in nl:
            so = c.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.003; so.offset = 1.0; so.use_rim = True
            i = c.modifiers.find("solid")
            while i > c.modifiers.find("Armature") + 1: c.modifiers.move(i, i - 1); i -= 1
        if "teeth" in nl:
            for m in c.data.materials: tint(m, (1.5, 1.45, 1.4))
        to_col(c, C_CHAR)
    to_col(rig, C_CHAR)
eye_group_fix()
def tint_kw(rig, kw, mult):
    for c in rig.children:
        if c.type == 'MESH' and any(k in c.name.lower() for k in kw):
            for m in c.data.materials: tint(m, mult)
# silver hair: desaturate + lift the hair and brow textures (keeps the strand shading)
for c in SHE.children:
    if c.type == 'MESH' and any(k in c.name.lower() for k in ("ponytail", "eyebrow")):
        for m in c.data.materials:
            nt_ = m.node_tree
            for nd in [n for n in nt_.nodes if n.type == 'TEX_IMAGE' and n.image and "diffuse" in n.image.name.lower()]:
                for lk in list(nd.outputs['Color'].links):
                    hs_ = nt_.nodes.new("ShaderNodeHueSaturation"); hs_.inputs["Saturation"].default_value = 0.08; hs_.inputs["Value"].default_value = 2.6
                    nt_.links.new(nd.outputs['Color'], hs_.inputs['Color']); nt_.links.new(hs_.outputs['Color'], lk.to_socket)
tint_kw(SHE, ("casualsuit",), (0.55, 0.85, 1.35))            # dusty blue

def recolour(rig, kw, hue, sat, val):
    for c in rig.children:
        if c.type == 'MESH' and any(k in c.name.lower() for k in kw):
            for m in c.data.materials:
                nt_ = m.node_tree
                for nd in [n for n in nt_.nodes if n.type == 'TEX_IMAGE' and n.image and "diffuse" in n.image.name.lower()]:
                    for lk in list(nd.outputs['Color'].links):
                        hs_ = nt_.nodes.new("ShaderNodeHueSaturation"); hs_.inputs["Hue"].default_value = hue
                        hs_.inputs["Saturation"].default_value = sat; hs_.inputs["Value"].default_value = val
                        nt_.links.new(nd.outputs['Color'], hs_.inputs['Color']); nt_.links.new(hs_.outputs['Color'], lk.to_socket)
recolour(NB, ("casualsuit",), 0.9, 1.3, 1.0)     # blue tee -> red, so he never reads as her costume
# (d) the official's hi-vis vest: a sleeveless torso shell over the coverall, fluorescent with two silver reflective bands
vest_m = bpy.data.materials.new("hivis_vest"); vest_m.use_nodes = True; vnt = vest_m.node_tree; vp = vnt.nodes["Principled BSDF"]
vp.inputs["Base Color"].default_value = (0.72, 1.0, 0.04, 1); vp.inputs["Roughness"].default_value = 0.55
vp.inputs["Emission Color"].default_value = (0.72, 1.0, 0.04, 1); vp.inputs["Emission Strength"].default_value = 0.12
vtc = vnt.nodes.new("ShaderNodeTexCoord"); vsx = vnt.nodes.new("ShaderNodeSeparateXYZ"); vnt.links.new(vtc.outputs["Object"], vsx.inputs[0])
band = None
for zc in (1.06, 1.27):
    cmp_ = vnt.nodes.new("ShaderNodeMath"); cmp_.operation = 'COMPARE'; cmp_.inputs[1].default_value = zc; cmp_.inputs[2].default_value = 0.028
    vnt.links.new(vsx.outputs["Z"], cmp_.inputs[0])
    if band is None: band = cmp_
    else:
        mxm = vnt.nodes.new("ShaderNodeMath"); mxm.operation = 'MAXIMUM'; vnt.links.new(band.outputs[0], mxm.inputs[0]); vnt.links.new(cmp_.outputs[0], mxm.inputs[1]); band = mxm
vmix = vnt.nodes.new("ShaderNodeMix"); vmix.data_type = 'RGBA'; vmix.inputs["A"].default_value = (0.72, 1.0, 0.04, 1); vmix.inputs["B"].default_value = (0.86, 0.87, 0.9, 1)
vnt.links.new(band.outputs[0], vmix.inputs["Factor"]); vnt.links.new(vmix.outputs["Result"], vp.inputs["Base Color"])
vem = vnt.nodes.new("ShaderNodeMath"); vem.operation = 'MULTIPLY_ADD'; vem.inputs[1].default_value = -0.12; vem.inputs[2].default_value = 0.12
vnt.links.new(band.outputs[0], vem.inputs[0]); vnt.links.new(vem.outputs[0], vp.inputs["Emission Strength"])
vest_m.use_fake_user = True
# official: the whole work suit desaturated, then multiplied to hi-vis orange (reads as a city crew coverall)
for c in OF.children:
    if c.type == 'MESH' and "worksuit" in c.name.lower():
        for m in c.data.materials:
            nt_ = m.node_tree
            for nd in [n for n in nt_.nodes if n.type == 'TEX_IMAGE' and n.image and "diffuse" in n.image.name.lower()]:
                for lk in list(nd.outputs['Color'].links):
                    hs_ = nt_.nodes.new("ShaderNodeHueSaturation"); hs_.inputs["Saturation"].default_value = 0.0; hs_.inputs["Value"].default_value = 1.5
                    mx_ = nt_.nodes.new("ShaderNodeMix"); mx_.data_type = 'RGBA'; mx_.blend_type = 'MULTIPLY'; mx_.inputs["Factor"].default_value = 1.0
                    mx_.inputs["B"].default_value = (1.0, 0.33, 0.02, 1)
                    nt_.links.new(nd.outputs['Color'], hs_.inputs['Color']); nt_.links.new(hs_.outputs['Color'], mx_.inputs['A']); nt_.links.new(mx_.outputs['Result'], lk.to_socket)
            pb_ = nt_.nodes.get("Principled BSDF")
            if pb_ and pb_.inputs["Base Color"].is_linked:
                src_ = pb_.inputs["Base Color"].links[0].from_socket
                tc_ = nt_.nodes.new("ShaderNodeTexCoord"); sx_ = nt_.nodes.new("ShaderNodeSeparateXYZ"); nt_.links.new(tc_.outputs["Object"], sx_.inputs[0])
                bd_ = None
                for zc in (0.45, 1.06, 1.27):
                    c_ = nt_.nodes.new("ShaderNodeMath"); c_.operation = 'COMPARE'; c_.inputs[1].default_value = zc; c_.inputs[2].default_value = 0.024
                    nt_.links.new(sx_.outputs["Z"], c_.inputs[0])
                    if bd_ is None: bd_ = c_
                    else:
                        m2 = nt_.nodes.new("ShaderNodeMath"); m2.operation = 'MAXIMUM'; nt_.links.new(bd_.outputs[0], m2.inputs[0]); nt_.links.new(c_.outputs[0], m2.inputs[1]); bd_ = m2
                sm_ = nt_.nodes.new("ShaderNodeMix"); sm_.data_type = 'RGBA'; sm_.inputs["B"].default_value = (0.9, 0.9, 0.93, 1)
                nt_.links.new(src_, sm_.inputs["A"]); nt_.links.new(bd_.outputs[0], sm_.inputs["Factor"]); nt_.links.new(sm_.outputs["Result"], pb_.inputs["Base Color"])
for b, t in ((SHE_B, (1.0, 0.86, 0.76)), (NB_B, (1.0, 0.9, 0.82)), (OF_B, (1.0, 0.86, 0.76))):
    for m in b.data.materials: tint(m, t)
# her yellow rubber gloves: the hand faces of her body get the latex material (a real MPFB hand, no sausage glove)
names = bone_names(SHE); i2n = {vg.index: vg.name for vg in SHE_B.vertex_groups if vg.name in names}
SHE_B.data.materials.append(GLOVE); gi = len(SHE_B.data.materials) - 1
hand_v = set()
for v in SHE_B.data.vertices:
    bn = dom_bone(((g.group, g.weight) for g in v.groups), i2n)
    if in_region(bn, HANDS) or (bn and bn.startswith("lowerarm02")): hand_v.add(v.index)
for p in SHE_B.data.polygons:
    if all(vi in hand_v for vi in p.vertices): p.material_index = gi
print("glove faces", sum(1 for p in SHE_B.data.polygons if p.material_index == gi))
SHE.location = (0, 10.75, 0); NB.location = (-10, 4.2, -0.15); OF.location = (2.0, 16.0, 0.0)

# ------------------------------------------------------------------ the notice (paper with logo header) and the LED sign
NOTICE_PNG = os.path.join(PKG, "assets", "notice.png")   # made by 00_notice.py (system python, PIL)
nm_ = bpy.data.materials.new("notice"); nm_.use_nodes = True; nt = nm_.node_tree; p = nt.nodes["Principled BSDF"]
ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(NOTICE_PNG); nt.links.new(ti.outputs["Color"], p.inputs["Base Color"])
p.inputs["Roughness"].default_value = 0.55; p.inputs["Subsurface Weight"].default_value = 0.0
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); NOTICE = bpy.context.active_object; NOTICE.name = "Notice"
NOTICE.scale = (0.216, 0.302, 1); bpy.ops.object.transform_apply(scale=True)
NOTICE.data.materials.append(nm_); to_col(NOTICE, C_PROP)
# LED fine sign on a trailer at the kerb by her lawn (faces her porch / the street diagonal)
sign_m = mat("sign_body", (0.95, 0.55, 0.05), rough=0.45); panel_m = mat("sign_panel", (0.01, 0.01, 0.012), rough=0.35)
led = lambda nm, c_: mat(nm, (0, 0, 0), rough=0.4, emit=(c_, 9.0))
SIGN = bpy.data.objects.new("Sign", None); C_PROP.objects.link(SIGN); SIGN.location = (4.2, 9.9, 0.0); SIGN.rotation_euler.z = R_(160)
parts = [box("SignTrailer", (1.8, 0.9, 0.35), (0, 0, 0.55), sign_m), box("SignMast", (0.12, 0.12, 1.9), (0, 0.1, 1.4), sign_m),
         box("SignPanel", (1.9, 0.12, 1.15), (0, 0.0, 2.45), sign_m), box("SignFace", (1.75, 0.02, 1.0), (0, -0.065, 2.45), panel_m)]
for x in (-0.75, 0.75):
    w = cyl("SignWheel", 0.28, 0.16, (x, 0, 0.28), mat("tyre", (0.02, 0.02, 0.02), rough=0.8), rot=(0, R_(90), 0)); parts.append(w)
def text_obj(name, s, size, loc, m, parent):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = s; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = 0.004
    o = bpy.data.objects.new(name, cu); C_PROP.objects.link(o); o.data.materials.append(m)
    o.parent = parent; o.location = loc; o.rotation_euler = (R_(90), 0, 0); return o
LEDM = led("led_amber", (1.0, 0.45, 0.02)); LEDR = led("led_red", (1.0, 0.05, 0.02))
SIGN_TXT = [text_obj("SignLine1", "FINE $300/DAY", 0.22, (0, -0.08, 2.72), LEDM, SIGN)]
for k, v in enumerate(["$300", "$600", "$900", "$1,200", "$1,500", "$1,800"]):
    SIGN_TXT.append(text_obj("SignTotal%d" % k, "TOTAL " + v, 0.25, (0, -0.08, 2.3), LEDR, SIGN))
for pt in parts: pt.parent = SIGN; to_col(pt, C_PROP)

# ------------------------------------------------------------------ concrete pieces (animated in stage B)
def cfill(name, p0, p1, r, halve=False, verts=40):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d.length, vertices=verts, location=(0, 0, d.length / 2))
    o = bpy.context.active_object; o.name = name
    bpy.ops.object.transform_apply(location=True)          # origin at the start (p0), grows along local +Z
    o.location = p0; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    if halve:
        bpy.context.view_layer.update(); Mw = o.matrix_world.copy()
        bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(Mw)
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0.0005, 0), plane_no=(0, 1, 0), clear_inner=True)
        bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
        bm.transform(Mw.inverted()); bm.to_mesh(o.data); bm.free()
    d2 = o.modifiers.new("lumps", 'DISPLACE'); tx = bpy.data.textures.new(name + "_lumps", 'CLOUDS'); tx.noise_scale = 0.08
    d2.texture = tx; d2.strength = 0.012; d2.texture_coords = 'GLOBAL'
    o.data.materials.append(M_CONC); bpy.ops.object.shade_smooth(); to_col(o, C_UG); return o
cfill("ConcShaft", (0, 8.7, LAT_Z - 0.32), (0, 8.7, -0.12), 0.375)
cfill("ConcLat", (0, 8.6, LAT_Z), (0, 0.3, LAT_Z), 0.235)
cfill("ConcTrunkL", (0.12, 0, TRUNK_Z), (-1.6, 0, TRUNK_Z), TRUNK_R - 0.055, halve=True)
cfill("ConcTrunkR", (-0.12, 0, TRUNK_Z), (1.6, 0, TRUNK_Z), TRUNK_R - 0.055, halve=True)
# the pour stream: a lumpy tube from the wheelbarrow lip into the drain mouth (shape animated in stage B)
bpy.ops.curve.primitive_bezier_curve_add(location=(0, 0, 0)); st = bpy.context.active_object; st.name = "PourStream"
st.data.bevel_depth = 0.06; st.data.bevel_resolution = 4; st.data.use_fill_caps = True; st.data.materials.append(M_CONC); to_col(st, C_FX)
for m_ in bpy.data.materials: m_.use_fake_user = True    # stage B uses some materials not yet assigned; package purges
# boolean applies leave empty material slots: fill them with the object's first material
for o in bpy.data.objects:
    if o.type == 'MESH' and o.data.materials and any(m is None for m in o.data.materials):
        first = next((m for m in o.data.materials if m), None)
        for i, m in enumerate(o.data.materials):
            if m is None: o.data.materials[i] = M_SOIL if o.name in ("Soil",) else first
# the MakeHuman shirt prints painted out (00_textures.py): no stray logos
for rig, base in ((SHE, "female_casualsuit01"), (NB, "male_casualsuit04")):
    for c in rig.children:
        if c.type == 'MESH' and "casualsuit" in c.name:
            for m in c.data.materials:
                for nd in m.node_tree.nodes:
                    if nd.type == 'TEX_IMAGE' and nd.image and "diffuse" in nd.image.name.lower():
                        nd.image = bpy.data.images.load(os.path.join(PKG, "assets/tex/prot_%s_diffuse.png" % base), check_existing=True)
                        print("PRINT removed", c.name)
sc["layout"] = json.dumps(dict(HER=list(HER)))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("BUILD_DONE", OUT)
