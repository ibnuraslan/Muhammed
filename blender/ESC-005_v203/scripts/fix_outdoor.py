"""v4 patch on the v3 package: outdoor look fixes found while watching range 1 (f761-911).
- oak leaf cards (11% alpha coverage) ran out of transparent bounces -> trees rendered black: transparent_max_bounces 64
- apron blew out to flat white (read as snow): mid concrete grey with a slight noise variation
- grass/fields were neon: calmer, less saturated greens
Run:  blender -b IN.blend --python fix_outdoor.py -- OUT.blend   (no OUT = patch scene only, used by qrender tests)"""
import bpy, sys
def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)
sc = bpy.context.scene
sc.cycles.transparent_max_bounces = 64
M = bpy.data.materials
import os
TEX = os.environ.get('OUT_TEX', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets_out_tex'))
def tex(nt, fn, scale):
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / scale, 1 / scale, 1)
    im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.join(TEX, fn), check_existing=True)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], im.inputs['Vector']); return im
ap = M['Apron']; nt = ap.node_tree; p = nt.nodes['Principled BSDF']
if not p.inputs['Base Color'].links:   # Poly Haven CC0 concrete_pavement, slabs ~4 x 2 m
    im = tex(nt, 'concrete_pavement_diff_1k.jpg', 12.0)
    hs = nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 0.35; hs.inputs['Value'].default_value = 0.95
    nt.links.new(im.outputs['Color'], hs.inputs['Color']); nt.links.new(hs.outputs['Color'], p.inputs['Base Color'])
p.inputs['Roughness'].default_value = 0.85
gr = M['Grass'].node_tree; pg = gr.nodes['Principled BSDF']
for n in gr.nodes:
    if n.type == 'VALTORGB':   # large-scale variation, now a multiplier around 1
        n.color_ramp.elements[0].color = (*srgb('#8FB070'), 1); n.color_ramp.elements[1].color = (*srgb('#E4F0C8'), 1); ramp = n
if not any(n.type == 'TEX_IMAGE' for n in gr.nodes):   # Poly Haven CC0 grass_ground, tinted greener
    im = tex(gr, 'grass_ground_diff_1k.jpg', 6.0)
    hs = gr.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Hue'].default_value = 0.55; hs.inputs['Saturation'].default_value = 1.3; hs.inputs['Value'].default_value = 1.35
    mx = gr.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
    gr.links.new(im.outputs['Color'], hs.inputs['Color']); gr.links.new(hs.outputs['Color'], mx.inputs['A']); gr.links.new(ramp.outputs['Color'], mx.inputs['B'])
    gr.links.new(mx.outputs['Result'], pg.inputs['Base Color'])
FIELD = {'#78C043': '#6E9650', '#A6D35A': '#94A867', '#D8C35A': '#C2AE70', '#5FA845': '#5C8A4A', '#8FCB4F': '#82A058', '#C9D86A': '#ABB071'}
PAL = ['#78C043', '#A6D35A', '#D8C35A', '#5FA845', '#8FCB4F', '#C9D86A']
nf = 0
for m in M:
    b = m.name.split('.')[0]
    if b.startswith('Field') and b[5:].isdigit() and int(b[5:]) < len(PAL):
        m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*srgb(FIELD[PAL[int(b[5:])]]), 1); nf += 1
print('fields recoloured', nf)
v = M.get('Verge')
if v: v.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*srgb('#B9B3A4'), 1)
# leaves: lift the dull 0.17 albedo a little more so canopies read green, not dark
lf = M.get('branches_projection')
if lf:
    for n in lf.node_tree.nodes:
        if n.type == 'HUE_SAT': n.inputs['Value'].default_value = 2.2; n.inputs['Saturation'].default_value = 1.2
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if argv and argv[0].endswith('.blend'):
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=argv[0], compress=True); print('SAVED', argv[0])
