"""v12 patch on v11 (ESC-005_v202), after the director review of v201:
1) FIXED SKY RULE: every ray that SEES the sky (camera, through glass, reflections: diffuse depth 0) now gets the aqua
   no-cloud gradient (#B8D8E0 glow at the horizon -> #2CD3D9 above); diffuse lighting still comes from the original HDRI,
   so the light on people and sets is unchanged (no teal cast) and no cloud is visible. Globe-stage gradient untouched.
   The window glass reflects much less (its mirrored ceiling panels read as flat clouds on the plain sky).
2) NEAR-EMPTY FRAMES at the camera whips (sky, ceiling, blank gradient): the camera holds the nearest good framing on
   each side of the hidden cuts (Copy Transforms to a keyed empty, influence 1 only inside the windows), and the
   board->ceiling whip f1533-1545 becomes a hold on the board and a cut to the hall.
blender -b IN --python fix_v12.py -- [OUT.blend]"""
import bpy, sys, math
import numpy as np
sc = bpy.context.scene
def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)
# ---- 1) sky
nt = sc.world.node_tree; N = nt.nodes; L = nt.links
env = N['Environment Texture']; im = env.image
W_, H_ = im.size; px = np.array(im.pixels[:], dtype=np.float32).reshape(H_, W_, 4)[:, :, :3]
lat = (np.arange(H_) + 0.5) / H_ * math.pi - math.pi / 2          # row 0 = bottom (-90 deg)
up = lat > 0; wgt = np.cos(lat)[up]
lum = (px[up] @ np.array([0.2126, 0.7152, 0.0722])).mean(axis=1)
hdri_mean = float((lum * wgt).sum() / wgt.sum())
c0, c1 = np.array(srgb('#B8D8E0')), np.array(srgb('#2CD3D9'))
z = np.sin(lat[up]); t = np.clip(z / 0.3, 0, 1)[:, None]
grad_lum = ((c0 * (1 - t) + c1 * t) @ np.array([0.2126, 0.7152, 0.0722]))
grad_mean = float((grad_lum * wgt).sum() / wgt.sum())
K = hdri_mean / grad_mean
print('SKY hdri_mean', round(hdri_mean, 4), 'grad_mean', round(grad_mean, 4), 'K', round(K, 3))
sep = N['Separate XYZ']
mr = N.new('ShaderNodeMapRange'); mr.name = 'AquaRange'; mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 0.3
L.new(sep.outputs['Z'], mr.inputs['Value'])
rp = N.new('ShaderNodeValToRGB'); rp.name = 'AquaRamp'
rp.color_ramp.elements[0].color = (*srgb('#B8D8E0'), 1); rp.color_ramp.elements[1].color = (*srgb('#2CD3D9'), 1)
L.new(mr.outputs['Result'], rp.inputs['Fac'])
mul = N.new('ShaderNodeMix'); mul.name = 'AquaGain'; mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
L.new(rp.outputs['Color'], mul.inputs[6]); mul.inputs[7].default_value = (K, K, K, 1)
lp = N.new('ShaderNodeLightPath'); cmp = N.new('ShaderNodeMath'); cmp.operation = 'LESS_THAN'; cmp.inputs[1].default_value = 0.5
L.new(lp.outputs['Diffuse Depth'], cmp.inputs[0])                  # 1 for rays that see the sky, 0 for diffuse lighting
sel = N.new('ShaderNodeMix'); sel.name = 'AquaSelect'; sel.data_type = 'RGBA'
L.new(cmp.outputs[0], sel.inputs['Factor']); L.new(env.outputs['Color'], sel.inputs[6]); L.new(mul.outputs[2], sel.inputs[7])
sky = N['SkyMix']; L.new(sel.outputs[2], sky.inputs[6])
# 1b) the glass curtain wall mirrored the ceiling light panels; against the plain aqua sky those white rectangles read as
# flat clouds -> much weaker reflection (IOR 1.5 -> 1.1, specular level 0.5 -> 0.15), the view through stays clear
gp = bpy.data.materials['WindowGlass'].node_tree.nodes['Principled BSDF']
gp.inputs['IOR'].default_value = 1.1; gp.inputs['Specular IOR Level'].default_value = 0.15
# ---- 2) camera holds
cam = sc.camera
hold = bpy.data.objects.new('CamHold', None); sc.collection.objects.link(hold); hold.hide_render = True; hold.hide_viewport = True
con = cam.constraints.new('COPY_TRANSFORMS'); con.name = 'HoldShot'; con.target = hold; con.influence = 0.0
con.keyframe_insert('influence', frame=1)
HOLDS = [  # (first frame held, last frame held, frame whose framing is held)
    (824, 828, 823), (829, 838, 839),        # road -> sky whip | blank globe-stage gradient before the globe rises
    (984, 998, 983),                         # globe drops out of frame (grey)
    (1532, 1545, 1531),                      # board -> ceiling whip: hold on the board, cut to the hall at f1546
    (2172, 2188, 2171),                      # empty glass wall / floor before the concourse
    (2450, 2456, 2449),                      # ceiling on the fly-out of the concourse
    (2758, 2763, 2757), (2764, 2770, 2771),  # tail -> sky whip | blank gradient before the globe
    (3372, 3375, 3371),                      # dive into the globe surface
]
for a, b, src in HOLDS:
    sc.frame_set(src); M = cam.matrix_world.copy()
    hold.matrix_world = M; hold.keyframe_insert('location', frame=a); hold.keyframe_insert('rotation_euler', frame=a)
    con.influence = 1.0; con.keyframe_insert('influence', frame=a)
    con.influence = 0.0; con.keyframe_insert('influence', frame=b + 1)
def fcs(o):
    a = o.animation_data.action
    try: return list(a.fcurves)
    except Exception: pass
    out = []
    for l in a.layers:
        for s in l.strips:
            for cb in s.channelbags: out += list(cb.fcurves)
    return out
for o in (hold, cam):
    for c in fcs(o):
        if o is hold or 'HoldShot' in c.data_path:
            for k in c.keyframe_points: k.interpolation = 'CONSTANT'
sc.frame_set(1)
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if argv and argv[0].endswith('.blend'):
    bpy.ops.wm.save_as_mainfile(filepath=argv[0], compress=True); print('SAVED', argv[0])
