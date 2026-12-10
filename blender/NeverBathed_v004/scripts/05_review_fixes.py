"""NeverBathed v004, step 5: fixes from watching the full preview.

blender -b in.blend --python 05_review_fixes.py -- out.blend
- 6a (761-841): the road ground's far edge drew a dark line on the horizon -> road ground 3x wider and deeper and the
  rut strip 3x longer (edges beyond the horizon), its texture scale kept by scaling the texture coordinates back.
- 6a: the village ground's far edge also showed on that horizon -> V_Ground hidden for 6a (756-845).
- 7a (851-876): dry-grass blades of D_Shrub21 crossed the lens at the start of the move -> hidden for 7a/7b only.
- 5a/5b: the rolled blanket at the pit read as pink -> deep brick red-brown.
"""
import bpy, sys
out = sys.argv[sys.argv.index("--") + 1]
OB = bpy.data.objects
done = set()
for name, k in (("R_Ground", (3.0, 3.0)), ("R_Track", (1.0, 3.0))):
    g = OB[name]
    g.scale = (g.scale[0] * k[0], g.scale[1] * k[1], g.scale[2])
    for sl in g.material_slots:
        m = sl.material
        if m is None or m.name in done:
            continue
        done.add(m.name)
        for n in list(m.node_tree.nodes):
            if n.type == 'TEX_COORD':
                for l in list(n.outputs["Object"].links) + list(n.outputs["Generated"].links):
                    mp = m.node_tree.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (k[0], k[1], 1.0)
                    m.node_tree.links.new(l.from_socket, mp.inputs["Vector"]); m.node_tree.links.new(mp.outputs["Vector"], l.to_socket)
# the village ground's far edge (120-150 m behind the road set) drew the dark line on the 6a horizon
v = OB["V_Ground"]
for f, hide in ((1, False), (756, True), (846, False)):
    v.hide_render = v.hide_viewport = hide
    v.keyframe_insert("hide_render", frame=f); v.keyframe_insert("hide_viewport", frame=f)
s = OB["D_Shrub21"]
for f, hide in ((1, False), (846, True), (1005, False)):
    s.hide_render = s.hide_viewport = hide
    s.keyframe_insert("hide_render", frame=f); s.keyframe_insert("hide_viewport", frame=f)
b = bpy.data.materials["M_Blanket"]
for n in b.node_tree.nodes:
    if n.type == 'MIX' and n.data_type == 'RGBA':
        n.inputs[6].default_value = (0.20, 0.045, 0.025, 1); n.inputs[7].default_value = (0.26, 0.06, 0.03, 1)
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print("REVIEW_FIX_OK", out)
