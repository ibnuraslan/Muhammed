"""Face sheet: neutral + expressions + blink + visemes, front and 3/4, radial sky gradient.
args: blend PREFIX outdir views(front,q34) samples [only] [res]"""
import bpy, sys, math, os, json
from mathutils import Vector, Matrix, Quaternion
a = sys.argv[sys.argv.index('--') + 1:]
BL, P, OUT = a[0], a[1], a[2]; VIEWS = a[3].split(','); SAMPLES = int(a[4])
ONLY = a[5].split(',') if len(a) > 5 and a[5] else None
RES = int(a[6]) if len(a) > 6 else 600
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=BL)
sc = bpy.context.scene
for o in list(sc.objects):
    if o.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(o)
body = bpy.data.objects[P + '_Body']; arm = bpy.data.objects.get(P + '_Rig')
info = json.loads(body['face_info'])
sk_objs = [o for o in sc.objects if o.type == 'MESH' and o.data.shape_keys]
def setkey(name, v):
    for o in sk_objs:
        kb = o.data.shape_keys.key_blocks.get(name)
        if kb: kb.value = v
eL, eR = Vector(info['eye_L']), Vector(info['eye_R'])
if arm and 'model_scale' in arm:
    S = arm['model_scale']; Z0 = arm.get('model_zmin', 0.0); eL = Vector((eL.x * S, eL.y * S, (eL.z - Z0) * S)); eR = Vector((eR.x * S, eR.y * S, (eR.z - Z0) * S))
C = (eL + eR) / 2; sc_ = (eL - eR).length / 0.034
C = C + Vector((0, 0, -0.012 * sc_ / 1.0))
sc.render.engine = 'CYCLES'; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True; sc.cycles.device = 'CPU'
sc.render.resolution_x = RES; sc.render.resolution_y = int(RES * 7 / 6); sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = -0.2; sc.render.use_stamp = False
def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c] + [1]
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
o_ = nt.nodes.new('ShaderNodeOutputWorld'); tc = nt.nodes.new('ShaderNodeTexCoord')
# radial gradient in window space: light #5CCFF5 behind the subject -> deep #0E8FCF at the edges
mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Location'].default_value = (-0.5, -0.5, 0)
mp.inputs['Scale'].default_value = (sc.render.resolution_x / sc.render.resolution_y, 1, 1)
nt.links.new(tc.outputs['Window'], mp.inputs['Vector'])
ln = nt.nodes.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; nt.links.new(mp.outputs[0], ln.inputs[0])
sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Window'], sep.inputs[0])
mx_ = nt.nodes.new('ShaderNodeMath'); mx_.operation = 'MULTIPLY'; mx_.inputs[1].default_value = 1.55; nt.links.new(ln.outputs['Value'], mx_.inputs[0])
rp = nt.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.interpolation = 'EASE'
rp.color_ramp.elements[0].color = srgb('5CCFF5'); rp.color_ramp.elements[1].color = srgb('0E8FCF'); rp.color_ramp.elements[0].position = 0.05
nt.links.new(mx_.outputs[0], rp.inputs[0])
lp = nt.nodes.new('ShaderNodeLightPath'); amb = nt.nodes.new('ShaderNodeBackground'); amb.inputs[0].default_value = (0.75, 0.85, 0.95, 1); amb.inputs[1].default_value = 0.55
bg = nt.nodes.new('ShaderNodeBackground'); mx = nt.nodes.new('ShaderNodeMixShader')
nt.links.new(rp.outputs[0], bg.inputs[0])
nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); nt.links.new(amb.outputs[0], mx.inputs[1]); nt.links.new(bg.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o_.inputs[0])
def area(name, loc, size, e):
    l = bpy.data.lights.new(name, 'AREA'); l.size = size * sc_; l.energy = e * sc_ * sc_; ob = bpy.data.objects.new(name, l); sc.collection.objects.link(ob); ob.location = C + Vector(loc) * sc_
    ob.rotation_euler = (-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
area('Key', (1.2, 0.5, 0.35), 1.2, 40); area('Fill', (1.2, -0.6, 0.1), 1.5, 18); area('Rim', (-0.8, 0.0, 0.35), 1.0, 15)
cd = bpy.data.cameras.new('c'); cd.lens = 85; cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam
cd.clip_start = 0.01
EXPR = [('neutral', {}), ('blink', {'blink_L': 1, 'blink_R': 1}), ('halfclosed', {'blink_L': 0.5, 'blink_R': 0.5}), ('brows_up', {'brows_up': 1}),
        ('smile', {'smile': 1}), ('happy', {'happy': 1}), ('sad', {'sad': 1}), ('surprised', {'surprised': 1}), ('angry', {'angry': 1}),
        ('A', {'vis_A': 1}), ('O', {'vis_O': 1}), ('M', {'vis_M': 1})]
allkeys = set(kb.name for o in sk_objs for kb in o.data.shape_keys.key_blocks[1:])
for view in VIEWS:
    ang = {'front': 0, 'q34': 35}[view]
    d = Vector((math.cos(math.radians(ang)), math.sin(math.radians(ang)), 0))
    cam.location = C + d * float(os.environ.get("FACEDIST", "0.26")) * sc_; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    for name, vals in EXPR:
        if ONLY and name not in ONLY: continue
        for k in allkeys: setkey(k, 0)
        for k, v in vals.items(): setkey(k, v * float(os.environ.get('FACEMULT', '1')))
        bpy.context.view_layer.update()
        sc.render.filepath = os.path.join(OUT, 'face_%s_%s%s.png' % (name, view, os.environ.get('FACETAG', ''))); bpy.ops.render.render(write_still=True)
        print('FACE', name, view, flush=True)
