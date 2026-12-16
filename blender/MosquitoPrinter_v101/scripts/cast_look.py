"""Cast material fixes: soft spec, no metal, and the hair tint (the Tripo textures bake a pale-blue sheen into the
dark hair; the cast images show near-black (Mia) / dark-brown (Adam) hair). Hair mask = head region (Generated Z above
the neck) AND blue hue, so faces, tees and jeans keep their texture colours."""
import bpy
from common import srgb

HAIR = {"Mia_Body": (0.80, "#1A1716"), "Adam_Body": (0.86, "#2B1F18")}


def fix(ob):
    zmin, tint = HAIR.get(ob.name, (2.0, "#000000"))
    for m in ob.data.materials:
        if not m or not m.use_nodes or m.get("c26look"):
            continue
        m["c26look"] = 1
        nt = m.node_tree; N = nt.nodes; L = nt.links
        for b in [n for n in N if n.type == 'BSDF_PRINCIPLED']:
            for l in list(b.inputs["Metallic"].links):
                L.remove(l)
            b.inputs["Metallic"].default_value = 0.0
            b.inputs["Specular IOR Level"].default_value = 0.35
            rin = b.inputs["Roughness"]
            if rin.links:
                src = rin.links[0].from_socket
                mx = N.new("ShaderNodeMath"); mx.operation = 'MAXIMUM'; mx.inputs[1].default_value = 0.55
                L.new(src, mx.inputs[0]); L.new(mx.outputs[0], rin)
            bc = b.inputs["Base Color"]
            if not bc.links:
                continue
            src = bc.links[0].from_socket
            sep = N.new("ShaderNodeSeparateColor"); sep.mode = 'HSV'; L.new(src, sep.inputs[0])
            tc = N.new("ShaderNodeTexCoord"); gz = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], gz.inputs[0])
            def cmp(sock, op, v):
                n = N.new("ShaderNodeMath"); n.operation = op; n.inputs[1].default_value = v; L.new(sock, n.inputs[0]); return n.outputs[0]
            def mul(a, b_):
                n = N.new("ShaderNodeMath"); n.operation = 'MULTIPLY'; L.new(a, n.inputs[0]); L.new(b_, n.inputs[1]); return n.outputs[0]
            mask = mul(mul(cmp(gz.outputs[2], 'GREATER_THAN', zmin), cmp(sep.outputs[0], 'GREATER_THAN', 0.45)),
                       mul(cmp(sep.outputs[0], 'LESS_THAN', 0.85), cmp(sep.outputs[2], 'LESS_THAN', 0.85)))
            # tinted hair keeps strand detail: tint * (0.6 + value)
            v = cmp(sep.outputs[2], 'ADD', 0.6)
            tin = N.new("ShaderNodeMix"); tin.data_type = 'RGBA'; tin.blend_type = 'MULTIPLY'; tin.inputs["Factor"].default_value = 1.0
            tin.inputs[6].default_value = srgb(tint)
            cv = N.new("ShaderNodeCombineColor"); L.new(v, cv.inputs[0]); L.new(v, cv.inputs[1]); L.new(v, cv.inputs[2])
            L.new(cv.outputs[0], tin.inputs[7])
            mx2 = N.new("ShaderNodeMix"); mx2.data_type = 'RGBA'
            L.new(mask, mx2.inputs["Factor"]); L.new(src, mx2.inputs[6]); L.new(tin.outputs[2], mx2.inputs[7])
            L.new(mx2.outputs[2], bc)


def apply():
    for n in HAIR:
        ob = bpy.data.objects.get(n)
        if ob:
            fix(ob)
