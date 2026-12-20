"""Two ID-photo faces (license, passport): men of LEAD's age and skin tone but clearly not him (client note: the read
must be "not him", not race). Built with the cast's own MPFB helpers, portraits lit like s01_portraits.
blender -b --factory-startup --python s01b_idfaces.py -- OUTDIR"""
import bpy, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
OUTD = sys.argv[sys.argv.index("--") + 1]; os.makedirs(OUTD, exist_ok=True)
src = open(os.path.join(HERE, "s00_cast.py")).read()
src = src[:src.index("LEAD_PH = ")].replace('OUT = sys.argv[sys.argv.index("--") + 1]', 'OUT = None')
exec(src)
A_ = make("IDA", 1.0, 0.47, {"asian": 0.08, "caucasian": 0.72, "african": 0.20}, "short04", "young_caucasian_male", "eyebrow005",
          ["male_casualsuit01"], height=0.5, weight=0.7, muscle=0.4, prop=0.5)
finish(A_, hair_tint=(0.16, 0.11, 0.08), garments=[("casualsuit01", (0.55, 0.7, 0.85), (0.3, 0.3, 0.35), 0.57)], iris=(0.22, 0.13, 0.06))
B_ = make("IDB", 1.0, 0.40, {"asian": 0.05, "caucasian": 0.8, "african": 0.15}, "short03", "young_caucasian_male", "eyebrow004",
          ["male_elegantsuit01"], height=0.55, weight=0.3, muscle=0.6, prop=0.6)
finish(B_, hair_tint=(0.5, 0.33, 0.2), garments=[("elegantsuit01", (0.5, 0.52, 0.56), None)], iris=(0.12, 0.2, 0.28))
eye_group_fix()
S = bpy.context.scene
S.render.engine = 'CYCLES'; S.cycles.samples = 32; S.cycles.use_denoising = True
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Punchy'; S.render.film_transparent = True
w = D.worlds.new("pw"); S.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.7
for nm, loc, e in (("key", (1.0, -1.8, 2.2), 260), ("fill", (-1.5, -1.4, 1.6), 90), ("rim", (0.6, 1.4, 2.2), 160)):
    l = D.lights.new(nm, 'AREA'); l.energy = e; l.size = 1.2
    o = D.objects.new(nm, l); S.collection.objects.link(o); o.location = loc
    tc = o.constraints.new('TRACK_TO'); tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'
    t = D.objects.new(nm + "_t", None); S.collection.objects.link(t); t.location = (0, 0, 1.5); tc.target = t
cd = D.cameras.new("PC"); cam = D.objects.new("PC", cd); S.collection.objects.link(cam); S.camera = cam
tc = cam.constraints.new('TRACK_TO'); tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'
ct = D.objects.new("PC_t", None); S.collection.objects.link(ct); tc.target = ct
for rig, name in ((A_, "id_license"), (B_, "id_passport")):
    for r2 in (A_, B_):
        for o in [r2] + list(r2.children): o.hide_render = (r2 is not rig)
    bpy.context.view_layer.update()
    hz = (rig.matrix_world @ rig.pose.bones["head"].tail).z - 0.04
    cam.location = (0.08, -0.95, hz - 0.1); ct.location = (0, 0, hz - 0.13); cd.lens = 85
    S.render.resolution_x = S.render.resolution_y = 600
    S.render.filepath = os.path.join(OUTD, name + ".png"); bpy.ops.render.render(write_still=True)
print("IDFACES_DONE")
