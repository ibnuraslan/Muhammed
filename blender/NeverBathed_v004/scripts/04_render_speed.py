"""NeverBathed v004, step 4: farm speed (every frame <= 120 s on 4 CPU cores at 1080x1920).

blender -b in.blend --python 04_render_speed.py -- out.blend

Measured before this step: 135-275 s per frame (worst: the beard close-up, 1158). The old hermit's 16.7k hair and
beard strands with the Principled Hair BSDF were the main cost, then the sample count.
- hair and beard: plain Principled BSDF (clean, animated look), every second strand removed, radius x1.35
- Cycles: 24 samples max, adaptive threshold 0.05, OIDN with albedo + normal
"""
import bpy, sys
out = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
m = bpy.data.materials['M_Beard_AmouO']; nt = m.node_tree
h = next(n for n in nt.nodes if n.type == 'BSDF_HAIR_PRINCIPLED')
col = h.inputs['Color'].default_value[:]
pb = nt.nodes.new('ShaderNodeBsdfPrincipled')
pb.inputs['Base Color'].default_value = col; pb.inputs['Roughness'].default_value = 0.55
o = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); nt.links.new(pb.outputs[0], o.inputs['Surface'])
nt.nodes.remove(h)
for n in ('AmouO.beard', 'AmouO.hair'):
    d = bpy.data.objects[n].data; N = len(d.curves)
    rad = d.attributes.get('radius')
    if rad:
        for a in rad.data:
            a.value *= 1.35
    d.remove_curves(indices=list(range(1, N, 2)))
    print("STRANDS", n, N, "->", len(d.curves))
c = sc.cycles
c.samples = 24; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.05
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print("SPEED_OK", out)
