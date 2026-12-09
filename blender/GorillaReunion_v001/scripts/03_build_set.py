"""Jungle clearing + field-station porch, characters appended, materials.  blender -b --python 03_build_set.py -- set.blend
Layout (m): reunion spot (0,0), keeper faces +Y toward the jungle wall at y~11; porch at (-7,-2) facing +X; release gap at (7.5,9.5)."""
import bpy, sys, math, random, os, glob
from mathutils import Vector as V, Euler
SCR = "/tmp/claude-0/s/763277142753/scratchpad/"; PH = SCR + "ph/"; W = SCR + "work/"
BRAND = "/home/user/Muhammed/blender/assets/brand/"
out = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; rnd = random.Random(17)
def coll(name, parent=None):
    c = bpy.data.collections.new(name); (parent or sc.collection).children.link(c); return c
SET = coll("SET"); LIB = coll("LIB"); CH = coll("CHARS")
# ---------------- world
wd = bpy.data.worlds.new("World"); sc.world = wd; wd.use_nodes = True; nt = wd.node_tree
env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(PH + "hdri/kloofendal_48d_partly_cloudy_2k.hdr")
mp = nt.nodes.new("ShaderNodeMapping"); tc = nt.nodes.new("ShaderNodeTexCoord"); mp.inputs["Rotation"].default_value[2] = math.radians(140)
nt.links.new(tc.outputs["Generated"], mp.inputs[0]); nt.links.new(mp.outputs[0], env.inputs[0])
bg = nt.nodes["Background"]; nt.links.new(env.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.0
# ---------------- PBR helper
def pbr(name, folder, scale=1.0, sat=1.0, tint=None, bump=0.35):
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links
    b = n["Principled BSDF"]; tc_ = n.new("ShaderNodeTexCoord"); mp_ = n.new("ShaderNodeMapping"); mp_.inputs["Scale"].default_value = (scale,) * 3
    l.new(tc_.outputs["UV"], mp_.inputs[0])
    fs = glob.glob(PH + folder + "/textures/*") + glob.glob(PH + folder + "/*.jpg") + glob.glob(PH + folder + "/*.png") + glob.glob(PH + folder + "/*.exr")
    def tex(key, nonc=True):
        f = [x for x in fs if key in os.path.basename(x)]
        if not f: return None
        t = n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f[0])
        if nonc: t.image.colorspace_settings.name = "Non-Color"
        l.new(mp_.outputs[0], t.inputs[0]); return t
    d = tex("_diff", False)
    if d:
        hs = n.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = sat
        l.new(d.outputs[0], hs.inputs["Color"])
        if tint:
            mx = n.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.0
            mx.inputs[7].default_value = tint; l.new(hs.outputs[0], mx.inputs[6]); l.new(mx.outputs[2], b.inputs["Base Color"])
        else: l.new(hs.outputs[0], b.inputs["Base Color"])
    r = tex("_rough")
    if r: l.new(r.outputs[0], b.inputs["Roughness"])
    nr = tex("_nor_gl")
    if nr:
        nm = n.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = bump; l.new(nr.outputs[0], nm.inputs["Color"]); l.new(nm.outputs[0], b.inputs["Normal"])
    return m
# ---------------- ground (gentle relief, flat walk zone r<6 around the reunion spot and the path)
bpy.ops.mesh.primitive_grid_add(x_subdivisions=160, y_subdivisions=160, size=120); gr = bpy.context.object; gr.name = "Ground"
for v in gr.data.vertices:
    x, y = v.co.x, v.co.y; r = math.hypot(x, y)
    h = 0.35 * math.sin(x * 0.21) * math.cos(y * 0.17) + 0.2 * math.sin(x * 0.53 + y * 0.31)
    flat = min(1.0, max(0.0, (r - 9.0) / 6.0))
    v.co.z = h * flat
bpy.ops.object.shade_smooth()
gr.data.materials.append(pbr("M_Ground", "brown_mud_leaves_01", scale=40, sat=1.25, tint=(0.95, 0.85, 0.7, 1)))
for o in list(sc.collection.objects):
    if o.name == "Ground": sc.collection.objects.unlink(o); SET.objects.link(o)
# ---------------- vegetation library (Poly Haven CC0), instanced
def load_assets(blend):
    with bpy.data.libraries.load(blend) as (src, dst): dst.objects = list(src.objects)
    return [o for o in dst.objects if o is not None]
def variants(asset, group_fn, exclude=()):
    objs = load_assets(glob.glob(PH + asset + "/*.blend")[0]); groups = {}
    for o in objs:
        if any(e in o.name for e in exclude) or o.type not in ('MESH',): continue
        groups.setdefault(group_fn(o.name), []).append(o)
    cols = []
    for k, os_ in sorted(groups.items()):
        c = bpy.data.collections.new("V_" + k); LIB.children.link(c)
        cx = sum((o.matrix_world.translation for o in os_), V()) / len(os_)
        for o in os_:
            c.objects.link(o); o.location -= V((cx.x, cx.y, 0)) if o.parent is None else V()
        cols.append(c)
    return cols
CAL = variants("calathea_orbifolia_01", lambda n: n)
FERN = variants("fern_02", lambda n: n)
ANT = variants("anthurium_botany_01", lambda n: n)
PACH = variants("pachira_aquatica_01", lambda n: "pach_" + n[-1])
TREE = variants("island_tree_02", lambda n: "tree", exclude=("LOD0",))
GRASS = variants("grass_medium_01", lambda n: n, exclude=("LOD0", "LOD2", "geonodes"))
BOULD = variants("boulder_01", lambda n: n, exclude=("LOD0", "LOD2", "LOD3"))
TRUNK = variants("dead_tree_trunk_02", lambda n: n, exclude=("LOD0", "LOD2", "LOD3"))
LIB.hide_render = True; bpy.context.view_layer.layer_collection.children["LIB"].exclude = True
VEG = coll("VEG", SET)
def inst(c, loc, s=1.0, rz=None, name=None, colx=VEG):
    e = bpy.data.objects.new(name or ("I_" + c.name), None); e.instance_type = 'COLLECTION'; e.instance_collection = c
    e.location = loc; e.scale = (s, s, s); e.rotation_euler = (0, 0, rnd.uniform(0, 6.283) if rz is None else rz); colx.objects.link(e); return e
def gz(x, y):
    r = math.hypot(x, y); flat = min(1.0, max(0.0, (r - 9.0) / 6.0))
    return (0.35 * math.sin(x * 0.21) * math.cos(y * 0.17) + 0.2 * math.sin(x * 0.53 + y * 0.31)) * flat
def free(x, y):
    # keep clear: reunion arena, porch, the release path and the camera lanes
    if math.hypot(x, y) < 6.5: return False
    if -11 < x < -3 and -5.5 < y < 1.5: return False
    if 1 < x < 9 and -1 < y < 9: return False
    if -1.2 < x < 1.2 and 6 < y < 13: return False      # silverback lane
    return True
# understory wall ring
for i in range(1400):
    a = rnd.uniform(0, 6.283); r = rnd.uniform(8.0, 26.0); x, y = r * math.cos(a), r * math.sin(a)
    if not free(x, y): continue
    pick = rnd.random(); s = rnd.uniform(1.6, 3.2)
    c = rnd.choice(CAL) if pick < 0.35 else rnd.choice(FERN) if pick < 0.65 else rnd.choice(ANT) if pick < 0.8 else rnd.choice(PACH)
    if c in PACH: s = rnd.uniform(2.0, 3.5)
    inst(c, (x, y, gz(x, y) - 0.05), s)
# trees
for i in range(70):
    a = rnd.uniform(0, 6.283); r = rnd.uniform(13.0, 42.0); x, y = r * math.cos(a), r * math.sin(a)
    if not free(x, y): continue
    inst(TREE[0], (x, y, gz(x, y) - 0.2), rnd.uniform(0.9, 1.4))
for i in range(25):
    a = rnd.uniform(0, 6.283); r = rnd.uniform(10.0, 30.0); x, y = r * math.cos(a), r * math.sin(a)
    if free(x, y): inst(rnd.choice(BOULD), (x, y, gz(x, y) - 0.3), rnd.uniform(0.6, 1.4))
for i in range(10):
    a = rnd.uniform(0, 6.283); r = rnd.uniform(9.0, 20.0); x, y = r * math.cos(a), r * math.sin(a)
    if free(x, y): inst(rnd.choice(TRUNK), (x, y, gz(x, y)), rnd.uniform(0.8, 1.3))
# grass tufts everywhere incl. the arena (low, below the knee)
for i in range(2600):
    x, y = rnd.uniform(-22, 22), rnd.uniform(-16, 24)
    if -10.6 < x < -4.2 and -4.6 < y < 0.6: continue
    inst(rnd.choice(GRASS), (x, y, gz(x, y)), rnd.uniform(0.8, 1.6))
# the silverback's burst bush and the release leaf wall: named hero plants (animated later)
HERO = coll("HERO_PLANTS", SET)
for i, (x, y, c, s) in enumerate([(-0.9, 10.6, CAL[0], 3.4), (0.8, 10.8, CAL[1], 3.2), (0.0, 11.6, PACH[0], 3.0), (-1.8, 11.0, FERN[0], 3.0), (1.9, 10.9, FERN[1], 3.0)]):
    inst(c, (x, y, 0), s, name="BurstBush_%d" % i, colx=HERO)
for i, (x, y, c, s) in enumerate([(6.4, 9.6, CAL[2], 3.4), (8.6, 9.8, CAL[3], 3.4), (7.5, 10.7, PACH[1], 3.4), (5.6, 10.4, FERN[2], 3.0), (9.6, 10.6, FERN[3], 3.0)]):
    inst(c, (x, y, gz(x, y)), s, name="ReleaseWall_%d" % i, colx=HERO)
# ---------------- porch of the field station (planks, posts, steps, wall, roof) at (-7,-2), facing +X
POR = coll("PORCH", SET)
mw = pbr("M_Planks", "weathered_planks", scale=1.0, sat=1.2, tint=(1.0, 0.85, 0.7, 1))
mg = pbr("M_PlanksGrey", "wood_planks_grey", scale=1.0, sat=1.1, tint=(0.75, 0.55, 0.38, 1))
def box(name, loc, dim, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.name = name; o.scale = dim
    bpy.ops.object.transform_apply(scale=True); bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.02) if False else None
    bv = o.modifiers.new("bv", 'BEVEL'); bv.width = 0.006; bv.segments = 2
    o.data.materials.append(mat); sc.collection.objects.unlink(o); POR.objects.link(o)
    # cube UVs: box-project via generated coords is enough for planks
    return o
PX, PY = -7.0, -2.0
for i in range(14):   # deck boards along Y, 0.2 wide
    box("Deck_%02d" % i, (PX - 1.5 + i * 0.205, PY, 0.43), (0.19, 4.2, 0.035), mw)
for j in (-1.9, -0.6, 0.6, 1.9):
    box("Joist_%d" % j, (PX - 0.1, PY + j, 0.2), (3.0, 0.08, 0.4), mg)
for k, z in ((0, 0.14), (1, 0.29)):   # two steps on the +X side
    box("Step_%d" % k, (PX + 1.45 + 0.3 * (1 - k), PY, z), (0.3, 1.6, 0.04), mw)
    box("StepRiser_%d" % k, (PX + 1.45 + 0.3 * (1 - k) + 0.14, PY, z / 2), (0.03, 1.6, z), mg)
for yy in (-2.0, 2.0):
    box("Post_%d" % yy, (PX + 1.3, PY + yy, 1.5), (0.12, 0.12, 2.2), mg)
for i in range(16):   # back wall vertical boards
    box("Wall_%02d" % i, (PX - 1.55, PY - 2.1 + i * 0.28, 1.6), (0.05, 0.26, 2.4), mg)
for i in range(18):   # roof boards, tilted
    box("Roof_%02d" % i, (PX - 0.1, PY - 2.4 + i * 0.28, 2.75), (3.4, 0.27, 0.04), mg, rot=(0, math.radians(-12), 0))
# supply crate with the DA KRAS FILMS logo (white logo on dark green paint) beside the steps
crate_m = bpy.data.materials.new("M_CrateLogo"); crate_m.use_nodes = True; n = crate_m.node_tree.nodes; l = crate_m.node_tree.links
b = n["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.05, 0.16, 0.07, 1); b.inputs["Roughness"].default_value = 0.55
lt = n.new("ShaderNodeTexImage"); lt.image = bpy.data.images.load(BRAND + "DaKrasFilms_logo_white.png"); lt.extension = 'CLIP'
tc_ = n.new("ShaderNodeTexCoord"); mp_ = n.new("ShaderNodeMapping")
l.new(tc_.outputs["Generated"], mp_.inputs[0])
# crate front face is +X; generated (y,z) -> logo (u,v); logo 967x414 ~ 2.34:1 on a 0.8 x 0.55 face
mp_.vector_type = 'POINT'
sep = n.new("ShaderNodeSeparateXYZ"); comb = n.new("ShaderNodeCombineXYZ"); l.new(tc_.outputs["Generated"], sep.inputs[0])
mu = n.new("ShaderNodeMath"); mu.operation = 'MULTIPLY_ADD'; mu.inputs[1].default_value = 1.12; mu.inputs[2].default_value = -0.06
mv = n.new("ShaderNodeMath"); mv.operation = 'MULTIPLY_ADD'; mv.inputs[1].default_value = 1.75; mv.inputs[2].default_value = -0.42
l.new(sep.outputs[1], mu.inputs[0]); l.new(sep.outputs[2], mv.inputs[0]); l.new(mu.outputs[0], comb.inputs[0]); l.new(mv.outputs[0], comb.inputs[1])
l.new(comb.outputs[0], lt.inputs[0])
mx = n.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (0.05, 0.16, 0.07, 1)
l.new(lt.outputs["Alpha"], mx.inputs[0]); l.new(lt.outputs["Color"], mx.inputs[7]); l.new(mx.outputs[2], b.inputs["Base Color"])
cr = box("LogoCrate", (PX + 2.35, PY - 1.35, 0.3), (0.6, 0.85, 0.6), crate_m, rot=(0, 0, math.radians(-25)))
# feeding bottle (Sketchfab CC-BY, Arline Tjandra)
bpy.ops.import_scene.gltf(filepath=SCR + "assets/bottle.glb")
bm = [o for o in bpy.context.selected_objects if o.type == 'MESH']
bpy.ops.object.select_all(action='DESELECT')
for o in bm: o.select_set(True)
bpy.context.view_layer.objects.active = bm[0]
if len(bm) > 1: bpy.ops.object.join()
bot = bpy.context.object; mwb = bot.matrix_world.copy(); bot.parent = None; bot.matrix_world = mwb
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
d = bot.dimensions; k = 0.18 / max(d); bot.scale = (k, k, k); bpy.ops.object.transform_apply(scale=True)
bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS'); bot.name = "Bottle"; bot.location = (PX + 2.2, PY - 0.5, 0.48)
for o in list(bpy.data.objects):
    if o.type == 'EMPTY' and o.name.startswith(("Sketchfab", "Root", "Baby")) and not o.children: bpy.data.objects.remove(o)
for c in bot.users_collection: c.objects.unlink(bot)
POR.objects.link(bot)
print("BOTTLE dims", bot.dimensions)
# ---------------- characters
def app(path, names=None):
    with bpy.data.libraries.load(path) as (src, dst): dst.objects = [n for n in src.objects if names is None or n in names]
    for o in dst.objects: CH.objects.link(o)
    return dst.objects
app(W + "men.blend")
g = app(W + "gorilla_rig.blend")
rig = bpy.data.objects["Gorilla"]; rig.name = "Silverback"
gm = bpy.data.objects["GorillaMesh"]; gm.name = "Silverback.mesh"; bpy.data.objects["GorillaSphere"].name = "Silverback.eyes"
def dup_gorilla(name, scale):
    r2 = rig.copy(); r2.name = name; r2.animation_data_clear() if r2.animation_data else None; CH.objects.link(r2); r2.scale = (scale,) * 3
    for ch in (bpy.data.objects["Silverback.mesh"], bpy.data.objects["Silverback.eyes"]):
        c2 = ch.copy(); c2.name = name + ch.name[len("Silverback"):]; CH.objects.link(c2); c2.parent = r2
        for m in c2.modifiers:
            if m.type == 'ARMATURE': m.object = r2
    return r2
dup_gorilla("SilverbackOpen", 1.0)
dup_gorilla("Baby", 0.26)
dup_gorilla("Juvenile", 0.6)
dup_gorilla("Female", 0.82)
dup_gorilla("Kid", 0.52)
bpy.ops.wm.save_as_mainfile(filepath=out)
print("SET_SAVED", out)
