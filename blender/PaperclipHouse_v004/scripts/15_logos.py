"""PaperclipHouse_v004 logo placements. blender -b in.blend --python 15_logos.py -- LOGO_WHITE.png out.blend

In v003 the van side (f980-1031, 0.85 s) was the only readable logo; the garage logo box never reads in frame, and
every shot change (now a whip or flash) breaks a run, so no set surface holds one view for 1.5 s. Added:
- The hero's T-shirt: a white DA KRAS FILMS print on the chest of his purple top (same top all film). It reads large
  and front-on behind the counter in S02 (about 2 s), and again in the S11 and S24 close-ups. The print is placed in
  the shirt's own UV space (front-chest UVs fitted to the rest-pose chest, so it deforms with the cloth).
- Studio: the white logo on the magenta acoustic panels 1 (seen in S14) and 5 (S21, S22), above head height.
Every frame is checked: sample points across each logo must be inside the frame and visible by ray test (nothing in
front). The longest fully readable run per placement is printed.
"""
import bpy, sys
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
a = sys.argv[sys.argv.index("--") + 1:]; LOGO, OUT = a[0], a[1]
sc = bpy.context.scene; O = bpy.data.objects
img = bpy.data.images.get("DaKrasFilms_logo_white.png") or bpy.data.images.load(LOGO)
if not img.packed_file: img.pack()
ASPECT = img.size[0] / img.size[1]

def logo_mat(name, backing=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    p = nt.nodes["Principled BSDF"]; tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = img; tx.interpolation = 'Cubic'
    p.inputs["Roughness"].default_value = 0.6
    if backing is None:                                   # logo only: transparent around the letters
        nt.links.new(tx.outputs["Color"], p.inputs["Base Color"]); nt.links.new(tx.outputs["Alpha"], p.inputs["Alpha"])
    else:                                                 # white letters on a solid backing colour
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = 'RGBA'
        mix.inputs[6].default_value = backing; nt.links.new(tx.outputs["Color"], mix.inputs[7])
        nt.links.new(tx.outputs["Alpha"], mix.inputs["Factor"]); nt.links.new(mix.outputs[2], p.inputs["Base Color"])
    return m

def plane(name, centre, w, h, mat, coll):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)])
    me.uv_layers.new(name="UVMap")
    for loop, uv in zip(me.uv_layers[0].data, [(0, 0), (1, 0), (1, 1), (0, 1)]): loop.uv = uv
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me); o.location = centre; coll.objects.link(o)   # plane faces -Y (toward the sets' cameras)
    return o

stu = bpy.data.collections["SET_STUDIO"]
lw = 0.86
p1 = plane("STU_PanelLogo1", (97.0, 303.412, 2.26), lw, lw / ASPECT, logo_mat("LogoPanel"), stu)
p5 = plane("STU_PanelLogo5", (105.0, 303.412, 2.26), lw, lw / ASPECT, logo_mat("LogoPanel2"), stu)
for o in (p1, p5):
    o.visible_shadow = False

# ---- T-shirt print: logo-space coordinates from the shirt UVs.
# Rest-pose fit on the front-chest vertices: x = 1.7854 u - 1.0007, z = 1.7871 v - 0.1471 (max error 5 mm).
shirt = O["Hero.male_casualsuit02"]; sm = shirt.active_material
X0, X1, ZC = -0.10, 0.10, 1.30; LH = (X1 - X0) / ASPECT
au, bu = 1.7854 / (X1 - X0), (-1.0007 - X0) / (X1 - X0)                 # logo u = au * uv.u + bu
av, bv = 1.7871 / LH, (-0.1471 - (ZC - LH / 2)) / LH                    # logo v = av * uv.v + bv
nt = sm.node_tree; pr = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
src = pr.inputs["Base Color"].links[0].from_socket
uvn = nt.nodes.new("ShaderNodeUVMap"); uvn.uv_map = "UVMap"
sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(uvn.outputs["UV"], sep.inputs[0])
mu = nt.nodes.new("ShaderNodeMath"); mu.operation = 'MULTIPLY_ADD'; mu.inputs[1].default_value = au; mu.inputs[2].default_value = bu
mv = nt.nodes.new("ShaderNodeMath"); mv.operation = 'MULTIPLY_ADD'; mv.inputs[1].default_value = av; mv.inputs[2].default_value = bv
nt.links.new(sep.outputs["X"], mu.inputs[0]); nt.links.new(sep.outputs["Y"], mv.inputs[0])
cb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(mu.outputs[0], cb.inputs["X"]); nt.links.new(mv.outputs[0], cb.inputs["Y"])
tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = img; tx.extension = 'CLIP'; tx.interpolation = 'Cubic'
nt.links.new(cb.outputs[0], tx.inputs["Vector"])
mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.name = "LogoPrint"
nt.links.new(src, mx.inputs[6]); nt.links.new(tx.outputs["Color"], mx.inputs[7]); nt.links.new(tx.outputs["Alpha"], mx.inputs["Factor"])
nt.links.new(mx.outputs[2], pr.inputs["Base Color"])
# the back of the shirt must not share these UVs (the print would show on his back too)
uvd = shirt.data.uv_layers["UVMap"].data; back = 0
for poly in shirt.data.polygons:
    for li in poly.loop_indices:
        u, v = uvd[li].uv; lu, lv = au * u + bu, av * v + bv
        if 0 <= lu <= 1 and 0 <= lv <= 1 and (shirt.matrix_world @ shirt.data.vertices[shirt.data.loops[li].vertex_index].co).y > -0.05:
            back += 1
print("LOGO shirt print: UV loops of the print area on the back of the shirt:", back)

# ---- readability check: sample points across each logo in frame and unblocked, every frame
def shirt_pts(dg):
    e = shirt.evaluated_get(dg); me = e.to_mesh(); uvd = me.uv_layers["UVMap"].data; pts = {}
    for poly in me.polygons:
        for li in poly.loop_indices:
            u, v = uvd[li].uv; lu, lv = au * u + bu, av * v + bv
            if 0.0 <= lu <= 1.0 and 0.0 <= lv <= 1.0: pts[me.loops[li].vertex_index] = e.matrix_world @ me.vertices[me.loops[li].vertex_index].co
    e.to_mesh_clear(); return list(pts.values())
def readable(o, dg):
    if o is shirt:
        if shirt.hide_render: return False
        pts = shirt_pts(dg)
        if len(pts) < 4: return False
        own = {c.name for c in shirt.parent.children}
    else:
        pts = [o.matrix_world @ v.co for v in o.data.vertices]; pts.append(sum(pts, Vector()) / 4); own = {o.name}
    cam = sc.camera; org = cam.matrix_world.translation
    card = O.get("FlashCard")
    if card is not None and not card.hide_render: return False
    for p in pts:
        v = world_to_camera_view(sc, cam, p)
        if not (0.02 <= v.x <= 0.98 and 0.02 <= v.y <= 0.98 and v.z > 0): return False
        d = p - org; hit, loc, n, i, ob, m = sc.ray_cast(dg, org, d.normalized(), distance=d.length + 0.01)
        if hit and ob.name not in own and (loc - org).length < d.length - 0.02: return False
    return True
for o, rng in ((shirt, (1, 2001)), (p1, (1025, 1105)), (p5, (1245, 1425))):
    run = best = 0; first = None; spans = []; total = 0
    for f in range(*rng):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        if readable(o, dg):
            run += 1; total += 1; first = f if run == 1 else first
            if run > best: best = run; spans = [first, f]
        else: run = 0
    print("LOGO", o.name, "longest fully readable run", best, "frames (%.2f s)" % (best / 60), "frames %s-%s" % tuple(spans) if spans else "", "| readable frames in total", total)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("LOGOS saved", OUT)
