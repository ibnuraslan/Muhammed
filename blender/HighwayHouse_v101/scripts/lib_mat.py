"""Material helpers (exec with AS defined)."""
import bpy, glob, os
def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(x/12.92 if x <= 0.04045 else ((x+0.055)/1.055)**2.4 for x in c)
# ---------- materials
def tex_dir(key):
    d = sorted(glob.glob(f'{AS}/tex_{key}*')) or sorted(glob.glob(f'{AS}/{key}*'))
    return d[0] if d else None
def find(d, *keys):
    for k in keys:
        f = [x for x in glob.glob(d+'/**/*', recursive=True) if k in os.path.basename(x).lower() and x.lower().endswith(('.jpg', '.png', '.exr'))]
        if f: return sorted(f)[0]
def pbr(name, key, scale=1.0, tint=None, rough_mult=1.0, fallback='#808080', coords='UV', sat=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    p = N['Principled BSDF']
    d = tex_dir(key) if key else None
    if d:
        tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale, scale, scale)
        L.new(tc.outputs[coords], mp.inputs[0])
        def img(f, cs):
            t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f); t.image.colorspace_settings.name = cs
            t.projection = 'BOX' if coords == 'Object' else 'FLAT'; t.projection_blend = 0.3
            L.new(mp.outputs[0], t.inputs[0]); return t
        df = find(d, 'diff', 'col', 'albedo', 'basecolor')
        if df:
            t = img(df, 'sRGB'); out = t.outputs[0]
            if tint or sat != 1.0:
                hs = N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = sat; L.new(out, hs.inputs['Color']); out = hs.outputs[0]
            if tint:
                mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
                L.new(out, mx.inputs[6]); mx.inputs[7].default_value = (*srgb(tint), 1); out = mx.outputs[2]
            L.new(out, p.inputs['Base Color'])
        rf = find(d, 'rough')
        if rf:
            t = img(rf, 'Non-Color'); mth = N.new('ShaderNodeMath'); mth.operation = 'MULTIPLY'; mth.inputs[1].default_value = rough_mult
            L.new(t.outputs[0], mth.inputs[0]); L.new(mth.outputs[0], p.inputs['Roughness'])
        nf = find(d, 'nor_gl', 'normal', 'nrm')
        if nf:
            t = img(nf, 'Non-Color'); nm = N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 0.35
            L.new(t.outputs[0], nm.inputs['Color']); L.new(nm.outputs[0], p.inputs['Normal'])
    else:
        p.inputs['Base Color'].default_value = (*srgb(tint or fallback), 1); p.inputs['Roughness'].default_value = 0.6
    return m
def flat(name, hexc, rough=0.5, emit=0.0, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*srgb(hexc), 1); p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    if emit: p.inputs['Emission Color'].default_value = (*srgb(hexc), 1); p.inputs['Emission Strength'].default_value = emit
    return m
def soften(m, hexc, fac):
    """blend the base colour toward a clean flat colour (removes heavy stains)"""
    nt = m.node_tree; p = nt.nodes['Principled BSDF']; bc = p.inputs['Base Color']
    if not bc.links: return
    src = bc.links[0].from_socket
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs['Factor'].default_value = fac
    nt.links.new(src, mx.inputs[6]); mx.inputs[7].default_value = (*srgb(hexc), 1); nt.links.new(mx.outputs[2], bc)
