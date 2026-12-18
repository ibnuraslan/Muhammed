"""Zack-look stage: lights, camera, render + colour settings and the compositor
(transparent film over the #B8D8E0 -> #2CD3D9 radial glow, saturation, bloom, lens).

  blender -b char.blend --python blender/look/look_scene.py -- SHOT out.png [--upgrade] [--res 1080x1920]
          [--samples 256] [--hdri path.hdr] [--save out.blend]
SHOT: hero | closeup | face | env | clip   (clip = the 10 s test animation, see clip_anim.py)

All values are in STAGE / the functions below and in LOOK_RECIPE.md.
"""
import bpy, sys, os, math
import numpy as np
from mathutils import Vector, Matrix, Quaternion, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

STAGE = dict(
    look='AgX - Medium High Contrast', exposure=0.0,
    sat=1.2, bloom_threshold=0.9, bloom_size=0.5, bloom_strength=0.35,
    lens_distortion=0.015, lens_dispersion=0.02,
    bg_center='#B8D8E0', bg_edge='#2CD3D9',
    key_w=40.0, key_size=1.6, key_dist=1.2, key_color=(1.0, 0.94, 0.86),  # v2: bigger, softer key (no harsh spec)
    fill_ratio=0.40, fill_size=1.5, fill_color=(0.92, 0.97, 1.0),
    rim_w=55.0, rim_color=(0.95, 0.98, 1.0),
    world_color=(0.62, 0.80, 0.86), world_strength=0.35,
    samples=256, noise_threshold=0.01,
)

def hex2lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]

def P_():
    import zack_look; return zack_look.detect_prefix()

# ------------------------------------------------------------------ render settings
def render_settings(res=(1080, 1920), samples=None, transparent=True, fps=30):
    s = bpy.context.scene
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'
    s.render.compositor_device = 'CPU'  # default GPU aborts headless (no libEGL)
    s.render.resolution_x, s.render.resolution_y = res; s.render.resolution_percentage = 100
    s.render.fps = fps; s.render.fps_base = 1.0
    s.cycles.samples = samples or STAGE['samples']
    s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = STAGE['noise_threshold']
    s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'
    s.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; s.cycles.denoising_prefilter = 'ACCURATE'
    s.cycles.max_bounces = 10; s.cycles.diffuse_bounces = 4; s.cycles.glossy_bounces = 4
    s.cycles.transmission_bounces = 8; s.cycles.transparent_max_bounces = 24
    s.cycles.caustics_reflective = False; s.cycles.caustics_refractive = False
    s.cycles.blur_glossy = 1.0; s.cycles.sample_clamp_indirect = 8.0
    s.render.film_transparent = transparent
    s.view_settings.view_transform = 'AgX'
    try: s.view_settings.look = STAGE['look']
    except TypeError:
        looks = [i.identifier for i in s.view_settings.bl_rna.properties['look'].enum_items]
        s.view_settings.look = next(l for l in looks if 'Medium High' in l)
    s.view_settings.exposure = STAGE['exposure']; s.view_settings.gamma = 1.0
    s.render.use_motion_blur = False

# ------------------------------------------------------------------ world
def world_soft():
    w = bpy.data.worlds.get('ZackWorld') or bpy.data.worlds.new('ZackWorld')
    w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']
    for l in list(bg.inputs['Color'].links): nt.links.remove(l)
    bg.inputs['Color'].default_value = (*STAGE['world_color'], 1); bg.inputs['Strength'].default_value = STAGE['world_strength']
    bpy.context.scene.world = w

def world_hdri(path, rot_deg=0.0, strength=1.0):
    w = bpy.data.worlds.new('HDRIWorld'); w.use_nodes = True; nt = w.node_tree
    bg = nt.nodes['Background']; bg.inputs['Strength'].default_value = strength
    env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(path, check_existing=True)
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Rotation'].default_value = (0, 0, math.radians(rot_deg))
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector']); nt.links.new(mp.outputs[0], env.inputs['Vector'])
    nt.links.new(env.outputs['Color'], bg.inputs['Color'])
    bpy.context.scene.world = w
    return env.image

# ------------------------------------------------------------------ lights
def _area(name, loc, target, power, size, color, shape='SQUARE', size_y=None):
    d = bpy.data.lights.get(name) or bpy.data.lights.new(name, 'AREA')
    d.energy = power; d.color = color; d.shape = shape; d.size = size
    if size_y: d.size_y = size_y
    o = bpy.data.objects.get(name) or bpy.data.objects.new(name, d)
    if o.name not in bpy.context.scene.collection.objects: bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o

def light_rig(target, dist=None, scale=1.0, key_az=40.0, key_el=28.0):
    """Key 40 W / 1 m at key_dist (power scaled by distance^2 for wider shots), soft fill
    opposite, rim from behind on the key's far side. Character faces +X."""
    dist = dist or STAGE['key_dist']; k = (dist / STAGE['key_dist']) ** 2
    T = Vector(target)
    def pos(az, el, r):
        a, e = math.radians(az), math.radians(el)
        return T + Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * r
    key = _area('Key', pos(key_az, key_el, dist), T, STAGE['key_w'] * k, STAGE['key_size'] * scale, STAGE['key_color'])
    fill = _area('Fill', pos(-key_az - 15, 8, dist * 1.3), T, STAGE['key_w'] * k * 1.69 * STAGE['fill_ratio'],
                 STAGE['fill_size'] * scale, STAGE['fill_color'])
    rim = _area('Rim', pos(-150, 30, dist * 1.1), T + Vector((0, 0, 0.05)), STAGE['rim_w'] * k * 1.21,
                0.5 * scale, STAGE['rim_color'], 'RECTANGLE', 1.4 * scale)
    return key, fill, rim

# ------------------------------------------------------------------ camera
def camera(loc, target, lens=75.0, fstop=None, focus=None):
    c = bpy.data.objects.get('ZackCam')
    if not c:
        c = bpy.data.objects.new('ZackCam', bpy.data.cameras.new('ZackCam'))
        bpy.context.scene.collection.objects.link(c)
    c.data.lens = lens; c.data.sensor_fit = 'AUTO'; c.data.sensor_width = 36.0
    c.data.clip_start = 0.02; c.data.clip_end = 200
    c.location = loc
    c.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    c.data.dof.use_dof = fstop is not None
    if fstop:
        c.data.dof.aperture_fstop = fstop; c.data.dof.focus_distance = focus or (Vector(target) - Vector(loc)).length
    bpy.context.scene.camera = c
    return c

# ------------------------------------------------------------------ compositor
def _hex(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)

def _bg_image(res):
    """Radial glow written directly in display sRGB (8-bit PNG, colourspace sRGB): the output
    view is Standard, so these pixels come out exactly as the hex values."""
    W, H = res
    name = f'ZackGlow_{W}x{H}'
    if name in bpy.data.images: return bpy.data.images[name]
    c0, c1 = _hex(STAGE['bg_center']), _hex(STAGE['bg_edge'])
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    dx = (x + 0.5 - W / 2) / (W / 2); dy = (y + 0.5 - H / 2) / (H / 2)
    # vertical-ish ellipse filling the 9:16 frame: corners and side edges = full edge colour
    r = np.sqrt(dx * dx * 0.75 + dy * dy * 0.6); t = np.clip(r / 1.05, 0, 1); t = t * t * (3 - 2 * t)
    px = np.ones((H, W, 4), np.float32); px[..., :3] = c0 * (1 - t[..., None]) + c1 * t[..., None]
    img = bpy.data.images.new(name, W, H, alpha=True)
    img.pixels.foreach_set(px.ravel())
    import tempfile
    tmp = os.path.join(tempfile.mkdtemp(), name + '.png')
    img.filepath_raw = tmp; img.file_format = 'PNG'; img.save()
    bpy.data.images.remove(img)
    img = bpy.data.images.load(tmp); img.name = name; img.colorspace_settings.name = 'sRGB'
    img.pack()
    return img

def compositor(backdrop=True, res=None):
    s = bpy.context.scene; res = res or (s.render.resolution_x, s.render.resolution_y)
    s.render.compositor_device = 'CPU'
    t = bpy.data.node_groups.new('ZackComp', 'CompositorNodeTree'); s.compositing_node_group = t
    t.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    rl = t.nodes.new('CompositorNodeRLayers'); out = t.nodes.new('NodeGroupOutput')
    # The grade is applied INSIDE the compositor so the backdrop can be laid in display space
    # (AgX cannot reproduce a saturated #2CD3D9). Scene view = Standard (sRGB encode only):
    # render -> straight alpha -> AgX "Medium High Contrast" -> back to linear -> saturation
    # (character only) -> premultiply -> over the glow -> bloom -> lens.
    s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'; s.view_settings.exposure = 0.0
    pk = t.nodes.new('CompositorNodePremulKey'); pk.inputs['Type'].default_value = 'To Straight'
    t.links.new(rl.outputs['Image'], pk.inputs['Image'])
    cd = t.nodes.new('CompositorNodeConvertToDisplay')
    cd.view_settings.view_transform = 'AgX'; cd.view_settings.look = STAGE['look']
    t.links.new(pk.outputs[0], cd.inputs['Image'])
    cs = t.nodes.new('CompositorNodeConvertColorSpace'); cs.from_color_space = 'sRGB'; cs.to_color_space = 'Linear Rec.709'
    t.links.new(cd.outputs[0], cs.inputs[0])
    hs = t.nodes.new('CompositorNodeHueSat'); hs.inputs['Saturation'].default_value = STAGE['sat']
    t.links.new(cs.outputs[0], hs.inputs['Image'])
    graded = hs.outputs[0]
    skin_ix = STAGE.get('skin_pass_index', 7)
    if any(o.pass_index == skin_ix for o in s.objects):
        # keep the global saturation off the skin object (pass index), anti-aliased mask
        s.view_layers[0].use_pass_object_index = True
        idm = t.nodes.new('CompositorNodeIDMask'); idm.inputs['Index'].default_value = skin_ix
        idm.inputs['Anti-Alias'].default_value = True
        t.links.new(rl.outputs['Object Index'], idm.inputs['ID value'])
        mx = t.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
        t.links.new(idm.outputs['Alpha'], mx.inputs['Factor'])
        t.links.new(hs.outputs[0], mx.inputs['A']); t.links.new(cs.outputs[0], mx.inputs['B'])
        graded = mx.outputs['Result']
    sa = t.nodes.new('CompositorNodeSetAlpha')
    t.links.new(graded, sa.inputs['Image']); t.links.new(rl.outputs['Alpha'], sa.inputs['Alpha'])
    pm = t.nodes.new('CompositorNodePremulKey'); pm.inputs['Type'].default_value = 'To Premultiplied'
    t.links.new(sa.outputs[0], pm.inputs['Image'])
    img = pm.outputs[0]
    if backdrop:
        bi = t.nodes.new('CompositorNodeImage'); bi.image = _bg_image(res)
        ao = t.nodes.new('CompositorNodeAlphaOver')
        t.links.new(bi.outputs['Image'], ao.inputs['Background']); t.links.new(img, ao.inputs['Foreground'])
        img = ao.outputs['Image']
    gl = t.nodes.new('CompositorNodeGlare')
    gl.inputs['Type'].default_value = 'Bloom'; gl.inputs['Quality'].default_value = 'High'
    gl.inputs['Threshold'].default_value = STAGE['bloom_threshold']; gl.inputs['Size'].default_value = STAGE['bloom_size']
    gl.inputs['Strength'].default_value = STAGE['bloom_strength']
    t.links.new(img, gl.inputs['Image']); img = gl.outputs['Image']
    ld = t.nodes.new('CompositorNodeLensdist')
    ld.inputs['Distortion'].default_value = STAGE['lens_distortion']; ld.inputs['Dispersion'].default_value = STAGE['lens_dispersion']
    ld.inputs['Fit'].default_value = True
    t.links.new(img, ld.inputs['Image']); img = ld.outputs['Image']
    t.links.new(img, out.inputs[0])
    s.render.use_compositing = True
    return t

# ------------------------------------------------------------------ posing helpers
def rot_world(rig, bone, axis, deg):
    """Rotate a pose bone by `deg` about a WORLD axis (character rest frame)."""
    pb = rig.pose.bones[bone]; B = pb.bone.matrix_local.to_3x3()
    R = Matrix.Rotation(math.radians(deg), 3, Vector(axis))
    q = (B.inverted() @ R @ B).to_quaternion()
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = q @ pb.rotation_quaternion
    return pb

def relaxed_stance(rig):
    """A-pose -> relaxed: arms 14 deg closer to the body, soft elbows."""
    for side, sgn in (('Left', 1), ('Right', -1)):
        rot_world(rig, f'mixamorig:{side}Arm', (1, 0, 0), sgn * 14)
        rot_world(rig, f'mixamorig:{side}ForeArm', (0, 0, 1), sgn * 10)

def shadow_catcher(size=12):
    if 'ShadowFloor' in bpy.data.objects: return bpy.data.objects['ShadowFloor']
    me = bpy.data.meshes.new('ShadowFloor')
    h = size / 2; me.from_pydata([(-h, -h, 0), (h, -h, 0), (h, h, 0), (-h, h, 0)], [], [(0, 1, 2, 3)])
    o = bpy.data.objects.new('ShadowFloor', me); bpy.context.scene.collection.objects.link(o)
    o.is_shadow_catcher = True
    return o

def foot_z(P):
    b = bpy.data.objects[f'{P}_Body']
    for n in (f'{P}_Footwear', f'{P}_Body'):
        o = bpy.data.objects.get(n)
        if o:
            co = [o.matrix_world @ v.co for v in o.data.vertices]
            return min(c.z for c in co)
    return 0.0

def calibrate_backdrop(res=(108, 192), iters=3):
    """Solve linear bg colours so that after AgX MHC + saturation the output pixels land on
    the target hex values (centre and edge)."""
    s = bpy.context.scene
    tgt = {'bg_center': np.array([int(STAGE['bg_center'][i:i + 2], 16) for i in (1, 3, 5)], float),
           'bg_edge': np.array([int(STAGE['bg_edge'][i:i + 2], 16) for i in (1, 3, 5)], float)}
    cur = {k: np.array(hex2lin(STAGE[k])) for k in tgt}
    saved = (s.render.resolution_x, s.render.resolution_y, s.cycles.samples, s.render.filepath,
             s.render.image_settings.file_format, s.camera)
    hidden = [o for o in s.objects if not o.hide_render]
    for o in hidden: o.hide_render = True
    out = '/tmp/_bgcal.png'
    for it in range(iters):
        STAGE['bg_center_lin'], STAGE['bg_edge_lin'] = list(cur['bg_center']), list(cur['bg_edge'])
        for im in [i for i in bpy.data.images if i.name.startswith('ZackGlow_')]: bpy.data.images.remove(im)
        s.render.resolution_x, s.render.resolution_y = res; s.cycles.samples = 1
        compositor(True, res); s.render.filepath = out; s.render.image_settings.file_format = 'PNG'
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(out); a = np.array(im.pixels[:]).reshape(res[1], res[0], 4)[..., :3] * 255
        bpy.data.images.remove(im)
        got = {'bg_center': a[res[1] // 2 - 2:res[1] // 2 + 2, res[0] // 2 - 2:res[0] // 2 + 2].reshape(-1, 3).mean(0),
               'bg_edge': np.concatenate([a[1:4, 1:4].reshape(-1, 3), a[-4:-1, -4:-1].reshape(-1, 3)]).mean(0)}
        print('[calib]', it, {k: np.round(got[k]).astype(int).tolist() for k in got}, 'target', {k: tgt[k].astype(int).tolist() for k in tgt})
        for k in tgt:
            g = np.clip(got[k], 1, 255) / 255; t_ = tgt[k] / 255
            lin = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
            cur[k] = np.clip(cur[k] * (lin(t_) / lin(g)) ** 0.9, 1e-4, 50)
    STAGE['bg_center_lin'], STAGE['bg_edge_lin'] = list(cur['bg_center']), list(cur['bg_edge'])
    for im in [i for i in bpy.data.images if i.name.startswith('ZackGlow_')]: bpy.data.images.remove(im)
    for o in hidden: o.hide_render = False
    (s.render.resolution_x, s.render.resolution_y, s.cycles.samples, s.render.filepath,
     s.render.image_settings.file_format, s.camera) = saved
    print('[calib] linear centre', np.round(cur['bg_center'], 4).tolist(), 'edge', np.round(cur['bg_edge'], 4).tolist())
