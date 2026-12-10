"""LoveCanal v004 late look tweaks (materials only), applied after the finger fix.
blender -b in.blend -P 13_polish.py -- out.blend"""
import bpy, sys
out = sys.argv[sys.argv.index("--") + 1:][0]
M = bpy.data.materials
def lin(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1.0,)
def P(m): return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
# toxic pocket: the cavity walls glow faintly warm so the pocket reads bright, not murky olive
p = P(M["CaveRock"]); p.inputs["Emission Color"].default_value = lin("#C8642E"); p.inputs["Emission Strength"].default_value = 0.6
# kitchen units: light lemon instead of cream/white (no plain neutral backgrounds behind the father)
for n in ("mat_1", "mat2", "mat3", "mat4"):
    m = M[n]
    for nd in m.node_tree.nodes:
        if nd.type == 'MIX' and getattr(nd, "blend_type", "") == 'MULTIPLY' and not nd.inputs[6].is_linked:
            nd.inputs[6].default_value = lin("#FFD23C")
# kitchen: less fill so the room has contrast (not milky)
for n in ("K_light", "K_fill"):
    bpy.data.lights[n].energy /= 1.45
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print("[polish] saved", out)
