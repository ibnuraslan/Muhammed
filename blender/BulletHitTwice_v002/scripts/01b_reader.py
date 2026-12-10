"""BulletHitTwice v002 stage A2 (director round 1: a person in the ending): the reader in the newspaper room.
blender -b a.blend --python 01b_reader.py -- <out.blend>        (no --factory-startup: MPFB must load)
A young woman (ONE MPFB model, real MakeHuman garments) reads the 1905 page at the desk's left end, then steps to the
corkboard and studies the red-string "?". The page moves to the desk's left end, turned to read upright from her spot."""
import bpy, sys, os, math
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "lib_build.py")).read())
OUT = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
NEWS = Vector((300.0, 0.0, 0.0))
def at(v): return NEWS + Vector(v)
C_NEWS = bpy.data.collections["NEWS"]
RR, RB = human("Reader", 0.0, 0.5, {"asian": 0.10, "caucasian": 0.70, "african": 0.20}, "ponytail01/ponytail01.mhclo",
               "young_caucasian_female/young_caucasian_female.mhmat", "eyebrow001/eyebrow001.mhclo", height=0.45, weight=0.45,
               muscle=0.45, clothes=["female_casualsuit01/female_casualsuit01.mhclo", "shoes01/shoes01.mhclo"])
bake_keys(RB); eye_fix(RR); eye_group_fix()
for c in RR.children:
    if c.type != 'MESH': continue
    nl = c.name.lower()
    if "high-poly" in nl:
        for m in c.data.materials:
            for n in m.node_tree.nodes:
                if n.type == 'GROUP' and "IrisMajorColor" in n.inputs:
                    n.inputs["IrisMajorColor"].default_value = (0.25, 0.15, 0.06, 1); n.inputs["IrisMinorColor"].default_value = (0.10, 0.06, 0.02, 1)
    if "ponytail" in nl or "eyebrow" in nl:
        for m in c.data.materials: tint(m, (0.55, 0.30, 0.15))       # warm auburn, reads against the teal wall
    if c.name.endswith(".body"):
        for m in c.data.materials: tint(m, (1.0, 0.86, 0.74))
    if "casualsuit" in nl:
        c.name = "Reader.clothes"
        for m in c.data.materials: tint(m, (1.35, 1.05, 0.55))       # mustard top: warm against the teal wall
    if "casualsuit" in nl or "shoes" in nl:
        so = c.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.003; so.offset = 1.0; so.use_rim = True
        i = c.modifiers.find("solid")
        while i > c.modifiers.find("Armature") + 1:
            c.modifiers.move(i, i - 1); i -= 1
    for cc in list(c.users_collection): cc.objects.unlink(c)
    C_NEWS.objects.link(c)
for cc in list(RR.users_collection): cc.objects.unlink(RR)
C_NEWS.objects.link(RR)
# the desk and its lamp slide 0.5 m right, so she can stand at the board's left half, close to the "?"
for o in bpy.data.objects:
    if o.name.startswith(("NEWS_Desk", "NEWS_Lamp")): o.location.x += 0.5
# the 1905 page: to the desk's left end, its top toward +x, so it reads upright for her (and over her shoulder)
NP = bpy.data.objects["NEWS_Paper1905"]
NPOS = at((-0.10, -0.10, 0.777))
NP.matrix_world = Matrix.Translation(NPOS) @ Matrix.Rotation(math.radians(-86), 4, 'Z')
sc["NEWS_PAPER"] = tuple(NPOS)
# director's finger check: the 16 mm matchbox put his knuckles into the crate lid when he picked and struck the match;
# a kitchen-size box (x2) sits ON the lid, so the pinch and the strike stay ~3 cm higher. sc["MBOX"] = 8 mm under its top
MB = bpy.data.objects["Matchbox"]; lid = bpy.data.objects["CrateLid"]
lid_top = max((lid.matrix_world @ Vector(c)).z for c in lid.bound_box)
MB.scale = MB.scale * 2.0; bpy.context.view_layer.update()
bot = min((MB.matrix_world @ Vector(c)).z for c in MB.bound_box); MB.location.z += (lid_top + 0.001) - bot; bpy.context.view_layer.update()
top = max((MB.matrix_world @ Vector(c)).z for c in MB.bound_box)
sc["MBOX"] = (MB.matrix_world.translation.x, MB.matrix_world.translation.y, top - 0.008)
print("MATCHBOX", tuple(round(x, 3) for x in MB.dimensions), "top", round(top, 3))
# director's finger check: the wrapped left palm sat 3-7 mm inside the 24 mm handle; a slimmer handle (x0.8 across its axis)
AXH = bpy.data.objects["AxeHandle"]; AXH.scale = (AXH.scale.x * 0.8, AXH.scale.y * 0.8, AXH.scale.z)
# her marks (room-local): reading at the desk's left end facing +x; then beside the board, turned to the "?"
sc["READ_POS"] = tuple(at((-0.72, -0.10, 0.0))); sc["BOARD_POS"] = tuple(at((-0.68, 0.49, 0.0)))
sc["QMARK"] = tuple(at((0.0, 0.715, 1.58)))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("READER_OK", OUT, [c.name for c in RR.children])
