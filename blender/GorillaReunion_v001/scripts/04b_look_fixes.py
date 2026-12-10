# C17 look fixes applied after 04_animate (build order: 03 -> 04 -> 04b -> 05).
# 1. Silver saddle reads grey (direct neutral colour; melanin read tan/brown) under the warm sun key.
# 2. Dust puffs: soft spherical falloff x noise instead of a uniform-density sphere (read as hard tan discs).
import bpy, sys
from mathutils import Vector as V
out = sys.argv[sys.argv.index("--") + 1]
h = [n for n in bpy.data.materials["M_FurSilver"].node_tree.nodes if n.type == 'BSDF_HAIR_PRINCIPLED'][0]
h.parametrization = 'COLOR'; h.inputs["Color"].default_value = (0.20, 0.205, 0.22, 1)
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
print("LOOKFIX ok")
bpy.ops.wm.save_as_mainfile(filepath=out)
