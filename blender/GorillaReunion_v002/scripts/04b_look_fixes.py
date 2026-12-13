# C17 look fixes applied after 04_animate (build order: 03 -> 04 -> 04b -> 05).
# 1. Silver saddle reads grey (direct neutral colour; melanin read tan/brown) under the warm sun key.
# 2. Dust puffs: soft spherical falloff x noise instead of a uniform-density sphere (read as hard tan discs).
import bpy, sys
from mathutils import Vector as V, Matrix as M
out = sys.argv[sys.argv.index("--") + 1]
h = [n for n in bpy.data.materials["M_FurSilver"].node_tree.nodes if n.type == 'BSDF_HAIR_PRINCIPLED'][0]
h.parametrization = 'MELANIN'; h.inputs["Melanin"].default_value = 0.62; h.inputs["Melanin Redness"].default_value = 0.02   # r3: COLOR mode blew out grey-white under the fill (Chiang sheen)
h.inputs["Roughness"].default_value = 0.45; h.inputs["Coat"].default_value = 0.25
# 1b. Gorilla fur read pure black (melanin 0.9): lift to a deep brown-black so strands, sheen and shape read
for mn, mel, red in (("M_FurDark", 0.82, 0.05), ("M_FurBaby", 0.80, 0.08)):
    hb = [n for n in bpy.data.materials[mn].node_tree.nodes if n.type == 'BSDF_HAIR_PRINCIPLED'][0]
    hb.inputs["Melanin"].default_value = mel; hb.inputs["Melanin Redness"].default_value = red
    hb.inputs["Coat"].default_value = 0.25; hb.inputs["Roughness"].default_value = 0.40
dm = bpy.data.materials["M_Dust"]; nt = dm.node_tree; N = nt.nodes; L = nt.links
for n in list(N):
    if n.type != 'OUTPUT_MATERIAL': N.remove(n)
tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / 0.12,) * 3
gr = N.new("ShaderNodeTexGradient"); gr.gradient_type = 'SPHERICAL'
pw = N.new("ShaderNodeMath"); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.0
nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 30.0; nz.inputs["Detail"].default_value = 4.0
ml = N.new("ShaderNodeMath"); ml.operation = 'MULTIPLY'
dn = N.new("ShaderNodeMath"); dn.operation = 'MULTIPLY'; dn.inputs[1].default_value = 2.5
vp = N.new("ShaderNodeVolumePrincipled"); vp.inputs["Color"].default_value = (0.55, 0.42, 0.30, 1)
L.new(tc.outputs["Object"], mp.inputs[0]); L.new(mp.outputs[0], gr.inputs[0]); L.new(gr.outputs["Fac"], pw.inputs[0])
L.new(tc.outputs["Object"], nz.inputs[0]); L.new(pw.outputs[0], ml.inputs[0]); L.new(nz.outputs["Fac"], ml.inputs[1])
L.new(ml.outputs[0], dn.inputs[0]); L.new(dn.outputs[0], vp.inputs["Density"])
L.new(vp.outputs[0], [n for n in N if n.type == 'OUTPUT_MATERIAL'][0].inputs["Volume"])
# saddle confined to the lower back (rest pose faces -Y: back is +y), soft edges so silver mixes with black
def saddle(co):
    x, y, z = co
    c = lambda t: max(0.0, min(1.0, t))
    return c((y - 0.0) / 0.12) * c((z - 0.55) / 0.12) * c((1.0 - z) / 0.12) * c((0.30 - abs(x)) / 0.1)
for on in ("Silverback.mesh", "SilverbackOpen.mesh"):
    o = bpy.data.objects[on]; vd, vs = o.vertex_groups["fur_dark"], o.vertex_groups["fur_silver"]
    va = o.vertex_groups["fur_all"].index
    for v in o.data.vertices:
        wa = next((g.weight for g in v.groups if g.group == va), 0.0)
        if wa <= 0: continue
        up = max(0.0, min(1.0, (v.normal.dot(V((0, 0.6, 0.8)).normalized()) - 0.15) / 0.35))   # only up/back-facing skin (no belly)
        s_ = saddle(v.co) * up; vs.add([v.index], s_, 'REPLACE'); vd.add([v.index], 1.0 - s_, 'REPLACE')
    for m in o.modifiers:
        if m.type == 'PARTICLE_SYSTEM':
            st = m.particle_system.settings; n_ = st.count; st.count = n_ + 1; st.count = n_
            if "fur_len" in st: st.hair_length = st["fur_len"]
# 2b. Bare chest patches read as blue-grey holes in the fur (preview r2): grow dark fur over chest/belly skin on every gorilla
for on in ("Silverback.mesh", "SilverbackOpen.mesh", "Female.mesh", "Kid.mesh", "Juvenile.mesh"):
    o = bpy.data.objects.get(on)
    if not o or "fur_dark" not in o.vertex_groups: continue
    vd = o.vertex_groups["fur_dark"]; idx = {o.vertex_groups[n].index for n in ("chest", "spine", "hips") if n in o.vertex_groups}
    va = o.vertex_groups["fur_all"].index if "fur_all" in o.vertex_groups else -1
    filled = []
    for v in o.data.vertices:
        wt = sum(g.weight for g in v.groups if g.group in idx)
        wd = next((g.weight for g in v.groups if g.group == vd.index), 0.0)
        if wt > 0.5 and wd < 0.7: filled.append(v.index)
    vd.add(filled, 1.0, 'REPLACE')
    if va >= 0: o.vertex_groups["fur_all"].add(filled, 1.0, 'REPLACE')
    for m in o.modifiers:
        if m.type == 'PARTICLE_SYSTEM':
            st = m.particle_system.settings; n_ = st.count; st.count = n_ + 1; st.count = n_
    print("CHESTFUR", on, len(filled))
# 3. Mouth interior reads when he calls: ivory teeth, pink tongue, a tiny warm light inside each man's mouth
for who in ("Old", "Young"):
    for part, col, rough in (("teeth_base", (0.62, 0.57, 0.48, 1), 0.35), ("tongue01", (0.12, 0.035, 0.035, 1), 0.55)):
        o = bpy.data.objects.get(who + "." + part)
        if not o: continue
        m = bpy.data.materials.new(who + "_" + part + "_look"); m.use_nodes = True; pb = m.node_tree.nodes["Principled BSDF"]
        pb.inputs["Base Color"].default_value = col; pb.inputs["Roughness"].default_value = rough
        pb.inputs["Subsurface Weight"].default_value = 0.15
        o.data.materials.clear(); o.data.materials.append(m)
    rig = bpy.data.objects[who]; tb = bpy.data.objects[who + ".teeth_base"]
    rig.data.pose_position = 'REST'; bpy.context.view_layer.update()     # teeth bound box is rest-space: place the light in rest
    bb = [tb.matrix_world @ V(c) for c in tb.bound_box]; ctr = sum(bb, V()) / 8
    hb = rig.pose.bones["head"]; ml = bpy.data.lights.new(who + "_MouthLight", 'POINT'); ml.energy = 0.012;   # 0.05 made the open mouth glow pink (preview r2)
    ml.shadow_soft_size = 0.004
    ml.color = (1.0, 0.82, 0.7); lo = bpy.data.objects.new(who + "_MouthLight", ml); bpy.context.scene.collection.objects.link(lo)
    lo.parent = rig; lo.parent_type = 'BONE'; lo.parent_bone = "head"
    lo.matrix_world = M.Translation(ctr + V((0, 0, -0.005)))
    rig.data.pose_position = 'POSE'; bpy.context.view_layer.update()
    print("MOUTHLIGHT", who, ctr)
# 4. Leaf-burst cards read as leaves (not flat green discs): two greens + per-leaf variation, midrib and veins, translucency
lm = bpy.data.materials["M_LeafCard"]; nt = lm.node_tree; N = nt.nodes; L = nt.links
for n in list(N):
    if n.type != 'OUTPUT_MATERIAL': N.remove(n)
oi = N.new("ShaderNodeObjectInfo"); tc = N.new("ShaderNodeTexCoord")
ramp = N.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].color = (0.05, 0.20, 0.03, 1); ramp.color_ramp.elements[1].color = (0.22, 0.42, 0.07, 1)
L.new(oi.outputs["Random"], ramp.inputs[0])
sx = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sx.inputs[0])
rib = N.new("ShaderNodeMath"); rib.operation = 'ABSOLUTE'; L.new(sx.outputs["X"], rib.inputs[0])
ribm = N.new("ShaderNodeMapRange"); ribm.inputs["From Min"].default_value = 0.0; ribm.inputs["From Max"].default_value = 0.004
ribm.inputs["To Min"].default_value = 1.0; ribm.inputs["To Max"].default_value = 0.0; L.new(rib.outputs[0], ribm.inputs["Value"])
wv = N.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 60.0; wv.inputs["Distortion"].default_value = 2.0; L.new(tc.outputs["Object"], wv.inputs["Vector"])
vein = N.new("ShaderNodeMath"); vein.operation = 'MAXIMUM'; L.new(ribm.outputs[0], vein.inputs[0])
vw = N.new("ShaderNodeMath"); vw.operation = 'MULTIPLY'; vw.inputs[1].default_value = 0.35; L.new(wv.outputs["Fac"], vw.inputs[0]); L.new(vw.outputs[0], vein.inputs[1])
mix = N.new("ShaderNodeMix"); mix.data_type = 'RGBA'; mix.blend_type = 'MIX'
L.new(vein.outputs[0], mix.inputs["Factor"]); L.new(ramp.outputs["Color"], mix.inputs["A"]); mix.inputs["B"].default_value = (0.55, 0.65, 0.25, 1)
pb = N.new("ShaderNodeBsdfPrincipled"); pb.inputs["Roughness"].default_value = 0.45; L.new(mix.outputs["Result"], pb.inputs["Base Color"])
tr = N.new("ShaderNodeBsdfTranslucent"); L.new(ramp.outputs["Color"], tr.inputs["Color"])
ms = N.new("ShaderNodeMixShader"); ms.inputs["Fac"].default_value = 0.3; L.new(pb.outputs[0], ms.inputs[1]); L.new(tr.outputs[0], ms.inputs[2])
L.new(ms.outputs[0], [n for n in N if n.type == 'OUTPUT_MATERIAL'][0].inputs["Surface"])
# >>> SKINDARK (r3): bare torso skin read mid-grey between fur clumps at full res; darken chest/spine/hips skin (face untouched)
def _skin_dark():
    m = bpy.data.materials["Gorilla"]; nt = m.node_tree; b = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    src = b.inputs["Base Color"].links[0].from_socket
    def att(n):
        a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = n; a.attribute_type = 'GEOMETRY'; return a.outputs["Fac"]
    # r4: grey patches also sat between groups (arm/shoulder seams) -> invert the mask: darken ALL skin except face (head/jaw) and hands/feet
    k = att("head")
    for g in ("jaw", "hand.L", "hand.R", "foot.L", "foot.R"):
        mm = nt.nodes.new("ShaderNodeMath"); mm.operation = 'MAXIMUM'; nt.links.new(k, mm.inputs[0]); nt.links.new(att(g), mm.inputs[1]); k = mm.outputs[0]
    k2 = nt.nodes.new("ShaderNodeMath"); k2.operation = 'MULTIPLY'; k2.use_clamp = True; k2.inputs[1].default_value = 2.0; nt.links.new(k, k2.inputs[0])
    cl = nt.nodes.new("ShaderNodeMath"); cl.operation = 'SUBTRACT'; cl.use_clamp = True; cl.inputs[0].default_value = 1.0; nt.links.new(k2.outputs[0], cl.inputs[1])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.inputs[7].default_value = (0.018, 0.010, 0.0055, 1)   # r4: warm dark brown; neutral 0.02 read blue-grey under sky light
    nt.links.new(cl.outputs[0], mx.inputs[0]); nt.links.new(src, mx.inputs[6]); nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    # r4: the leftover grey on body patches was metallic+specular sheen (base colour alone did not hide it); kill both on body masks, face keeps its look
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; nt.links.new(cl.outputs[0], inv.inputs[1])
    if b.inputs["Metallic"].links:
        mt = nt.nodes.new("ShaderNodeMath"); mt.operation = 'MULTIPLY'; nt.links.new(b.inputs["Metallic"].links[0].from_socket, mt.inputs[0]); nt.links.new(inv.outputs[0], mt.inputs[1]); nt.links.new(mt.outputs[0], b.inputs["Metallic"])
    sp = nt.nodes.new("ShaderNodeMath"); sp.operation = 'MULTIPLY'; sp.inputs[0].default_value = b.inputs["Specular IOR Level"].default_value; nt.links.new(inv.outputs[0], sp.inputs[1]); nt.links.new(sp.outputs[0], b.inputs["Specular IOR Level"])
    print("SKINDARK ok")
_skin_dark()
# <<< SKINDARK
print("LOOKFIX ok")
bpy.ops.wm.save_as_mainfile(filepath=out)
