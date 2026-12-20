"""Face images for the in-film UI (ads, license, WANTED, passport, game hero, face-mesh). blender -b cast.blend --python s01_portraits.py -- OUTDIR"""
import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "li.py")).read())
OUT = sys.argv[sys.argv.index("--") + 1]; os.makedirs(OUT, exist_ok=True)
S = sc
S.render.engine = 'CYCLES'; S.cycles.samples = 32; S.cycles.use_denoising = True
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Punchy'; S.render.film_transparent = True
w = D.worlds.new("pw"); S.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.7
for nm, loc, e in (("key", (1.0, -1.8, 2.2), 260), ("fill", (-1.5, -1.4, 1.6), 90), ("rim", (0.6, 1.4, 2.2), 160)):
    l = D.lights.new(nm, 'AREA'); l.energy = e; l.size = 1.2
    o = link(D.objects.new(nm, l)); o.location = loc
    tc = o.constraints.new('TRACK_TO'); tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'
    t = link(D.objects.new(nm + "_t", None)); t.location = (0, 0, 1.5); tc.target = t
cd = D.cameras.new("PC"); cam = link(D.objects.new("PC", cd)); S.camera = cam
tc = cam.constraints.new('TRACK_TO'); tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'
ct = link(D.objects.new("PC_t", None)); tc.target = ct
names = ["LEAD", "DBL", "EMP", "G1", "G2", "STRANGER"]
A = {n: Actor(n) for n in names}
prime_faces(A.values())
f = 1
for n, a in A.items():
    a.stand(1, (0, 0), 0); a.arms_idle(1); a.spine(1); a.face(1)
    a.stand(2, (0, 0), 0); a.arms_idle(2); a.spine(2); a.face(2, smile=0.9, brow=0.3)
    a.stand(3, (0, 0), 0); a.spine(3); a.face(3, smile=1.0, jaw=0.25, brow=0.5)
    a.hand(3, "R", (a.sh["R"].x - 0.12, -0.12, a.sh["R"].z + 0.32), (0, -0.2, 1), (0, -1, 0), pose="power_fist")
    a.hand(3, "L", (a.sh["L"].x + 0.10, 0.02, a.sh["L"].z - 0.45), (0, 0, -1), (-1, 0, 0), pose="relaxed")


def g1_iris():
    """license photo: G1 has the default grey iris (reads as white eyes in a close portrait) -> dark brown here."""
    for c in bpy.data.objects["G1"].children:
        if c.type == 'MESH' and "high-poly" in c.name.lower():
            for m in c.data.materials:
                for n in m.node_tree.nodes:
                    if n.type == 'GROUP' and "IrisMajorColor" in n.inputs:
                        n.inputs["IrisMajorColor"].default_value = (0.12, 0.06, 0.03, 1)
                    if n.type == 'GROUP' and "IrisMinorColor" in n.inputs:
                        n.inputs["IrisMinorColor"].default_value = (0.05, 0.03, 0.02, 1)


def shot(name, who, frame, dist=1.25, lens=85, res=(600, 600), z=None, full=False):
    for n, a in A.items():
        for o in a.objs: o.hide_render = (n != who)
    a = A[who]; S.frame_set(frame)
    hz = a.head_h + 0.02 if z is None else z
    if full:
        cam.location = (0.4, -4.4, 1.0); ct.location = (0, 0, 0.95)
    else:
        cam.location = (0.12, -dist, hz + 0.02); ct.location = (0, 0, hz - 0.03)
    cd.lens = lens; S.render.resolution_x, S.render.resolution_y = res
    S.render.filepath = os.path.join(OUT, name + ".png"); bpy.ops.render.render(write_still=True)


shot("lead_neutral", "LEAD", 1); shot("lead_smile", "LEAD", 2); shot("lead_cold", "DBL", 1)
shot("friend_neutral", "G2", 1); g1_iris()
shot("g1_neutral", "G1", 1, z=A["G1"].head_h + 0.1); shot("stranger_smile", "STRANGER", 2); shot("emp_smile", "EMP", 2)
shot("lead_full_victory", "LEAD", 3, res=(600, 900), lens=50, full=True)
holo = D.materials.new("PW_holo"); holo.use_nodes = True; nt = holo.node_tree
for nd in list(nt.nodes): nt.nodes.remove(nd)
o_ = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (0.25, 0.95, 1.0, 1); em.inputs[1].default_value = 3
wf = nt.nodes.new("ShaderNodeWireframe"); wf.inputs[0].default_value = 0.004; tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
nt.links.new(wf.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o_.inputs[0])
for o in A["LEAD"].objs:
    if o.type == 'MESH':
        for s_ in o.material_slots: s_.link = 'OBJECT'; s_.material = holo
shot("lead_facemesh", "LEAD", 1)
print("PORTRAITS_DONE")
