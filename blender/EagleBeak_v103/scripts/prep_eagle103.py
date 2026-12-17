# EagleBeak_v103 step 0: import the Sketchfab "Bald Eagle" (Alauddin_Rabbi, CC-BY 4.0, uid 43402bac773e47a7803c5ce4f0aca878),
# join it into one Eagle_body in the v102 eagle-local units (toes at z=0, height 0.98, legs centred where the old scan's were),
# split its stump base off as Eagle_perch, store per-vertex beak / eye-ring flags (attribute "M": R=head, G=beak, B=eye ring).
#   blender -b --factory-startup --python prep_eagle103.py -- eagle.glb out.blend
import bpy, sys, numpy as np
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index("--") + 1:]; glb, out = a
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
sc = bpy.context.scene
ms = {o.name: o for o in sc.objects if o.type == 'MESH'}
for o in ms.values():
    mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
for o in list(sc.objects):
    if o.type == 'EMPTY': bpy.data.objects.remove(o)
bpy.context.view_layer.update()
for o in ms.values():
    o.data.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4)
base = ms.pop("Eagle_GEO_lambert2_0")
allp = np.concatenate([np.array([v.co[:] for v in o.data.vertices]) for o in ms.values()])
z0, z1 = allp[:, 2].min(), allp[:, 2].max()
leg = np.array([v.co[:] for v in ms["Eagle_GEO_Leg_texture_0"].data.vertices])
lc = (leg.min(0) + leg.max(0)) / 2
S = 0.98 / (z1 - z0)
M = Matrix.Translation((-0.131, 0.175, 0.0)) @ Matrix.Scale(S, 4) @ Matrix.Translation((-lc[0], -lc[1], -z0))
for o in list(ms.values()) + [base]:
    o.data.transform(M)
# beak / eye flags on the body mesh (texture colour + position)
body = ms["Eagle_GEO_Body_texture_0"]
mat = body.data.materials[0]; tex = next(n for n in mat.node_tree.nodes if n.type == 'TEX_IMAGE').image
W, H = tex.size; px = np.array(tex.pixels[:]).reshape(H, W, 4)
uv = body.data.uv_layers.active.data
col = np.zeros((len(body.data.vertices), 3)); cnt = np.zeros(len(body.data.vertices))
for l in body.data.loops:
    u, v = uv[l.index].uv; col[l.vertex_index] += px[int((v % 1) * (H - 1)), int((u % 1) * (W - 1))][:3]; cnt[l.vertex_index] += 1
col /= np.maximum(cnt, 1)[:, None]
co = np.array([v.co[:] for v in body.data.vertices])
yel = (col[:, 0] > 0.45) & (col[:, 1] > 0.35) & (col[:, 2] < 0.25) & (col[:, 0] - col[:, 2] > 0.3)
zt = co[:, 2].max(); head = co[:, 2] > zt - 0.2 * zt
hc = co[head].mean(0); d = np.array([-0.25, -0.968, 0.0]); proj = (co - hc) @ d
beak = yel & head & (proj > 12 * S); eye = yel & head & (proj < 8 * S)
attr = body.data.attributes.new("M", 'FLOAT_COLOR', 'POINT')
for i in range(len(co)):
    attr.data[i].color = (1.0 if head[i] else 0.0, 1.0 if beak[i] else 0.0, 1.0 if eye[i] else 0.0, 1.0)
# join everything except the base
for o in sc.objects: o.select_set(False)
for o in ms.values(): o.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
body.name = "Eagle_body"; body.data.name = "Eagle_body"
base.name = "Eagle_perch"; base.data.name = "Eagle_perch"
for p in body.data.polygons: p.use_smooth = True
B = co[beak]; E = co[eye]
print("PREP scale", S, "beak n", len(B), "cen", B.mean(0).round(4), "min", B.min(0).round(4), "max", B.max(0).round(4))
print("PREP headc", hc.round(4), "tip", B[np.argmax((B - hc) @ d)].round(4))
fw = B.mean(0) - hc; fw[2] = 0; fw /= np.linalg.norm(fw); sv = np.cross(fw, [0, 0, 1])
for nm, sel in (("EYE+", (E - hc) @ sv > 0), ("EYE-", (E - hc) @ sv <= 0)):
    print("PREP", nm, int(sel.sum()), E[sel].mean(0).round(4))
print("PREP fwd", fw.round(4), "verts", len(body.data.vertices))
bpy.ops.wm.save_as_mainfile(filepath=out)
