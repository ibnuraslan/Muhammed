"""Package the film for the farm: bake the client sky (same maths as sky_comp.py) into the world camera rays,
turn Film Transparent off, final render settings, VO strip, purge + pack.
blender -b film.blend --python 08_package.py -- VO.mp3 OUT.blend"""
import bpy, sys, os
argv = sys.argv[sys.argv.index('--') + 1:]
VO, OUT = argv[0], argv[1]
sc = bpy.context.scene

def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)
DAY_H, DAY_T, NIGHT_H, NIGHT_T = 'B8D8E0', '2CD3D9', '506A72', '115F66'   # keep in sync with sky_comp.py

w = sc.world; nt = w.node_tree; N, L = nt.nodes, nt.links
nightv = N['NIGHT']
# find the camera-ray background (the one fed into Mix Shader input 2) and rebuild its colour network
mixsh = next(n for n in N if n.type == 'MIX_SHADER')
bg = mixsh.inputs[2].links[0].from_node
tc = N.new('ShaderNodeTexCoord')
sg = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sg.inputs[0])
sw = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Window'], sw.inputs[0])
def m(op, a, b=None, clamp=False):
    n = N.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: L.new(v, n.inputs[i])
    return n.outputs[0]
# elevation term: clip(dz / 0.32)
elev = m('DIVIDE', sg.outputs['Z'], 0.32, clamp=True)
# radial window term: clip((sqrt(((x-.5)/.5)^2 + ((y-.42)/.58)^2) - .22) / .55)
dx = m('DIVIDE', m('SUBTRACT', sw.outputs['X'], 0.5), 0.5)
dy = m('DIVIDE', m('SUBTRACT', sw.outputs['Y'], 0.42), 0.58)
r = m('SQRT', m('ADD', m('MULTIPLY', dx, dx), m('MULTIPLY', dy, dy)))
rad = m('DIVIDE', m('SUBTRACT', r, 0.22), 0.55, clamp=True)
t = m('MAXIMUM', elev, rad)
def mix(a, b, fac):
    n = N.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.clamp_factor = True
    L.new(fac, n.inputs[0]); n.inputs[6].default_value = (*a, 1); n.inputs[7].default_value = (*b, 1)
    return n
day = mix(lin(DAY_H), lin(DAY_T), t); nig = mix(lin(NIGHT_H), lin(NIGHT_T), t)
dn = N.new('ShaderNodeMix'); dn.data_type = 'RGBA'
L.new(nightv.outputs[0], dn.inputs[0]); L.new(day.outputs[2], dn.inputs[6]); L.new(nig.outputs[2], dn.inputs[7])
for lk in list(bg.inputs['Color'].links): L.remove(lk)
L.new(dn.outputs[2], bg.inputs['Color']); bg.inputs['Strength'].default_value = 1.0

# final render settings
r_ = sc.render
r_.film_transparent = False
r_.resolution_x, r_.resolution_y, r_.resolution_percentage = 1080, 1920, 100
r_.fps, r_.fps_base = 60, 1.0
sc.frame_start, sc.frame_end = 1, 2574
r_.image_settings.file_format = 'PNG'; r_.image_settings.color_mode = 'RGB'
r_.filepath = '//render/HighwayHouse_v102_'
r_.use_stamp = False
cy = sc.cycles; cy.samples = 64; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.04
cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transmission_bounces = 6; cy.transparent_max_bounces = 12
r_.use_persistent_data = True

# VO strip
if not sc.sequence_editor: sc.sequence_editor_create()
se = sc.sequence_editor
strips = getattr(se, 'strips', None) or se.sequences
for s in list(strips): strips.remove(s)
strips.new_sound('VO', VO, 1, 1)

bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('PACKAGE_OK', os.path.getsize(OUT) / 1e6, 'MB')
