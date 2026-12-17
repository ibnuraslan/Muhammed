import bpy, sys, math, os, json
from mathutils import Vector, Quaternion
a = sys.argv[sys.argv.index('--') + 1:]
OUT = a[0]; VIEW = a[1] if len(a) > 1 else 'front'; SAMPLES = int(a[2]) if len(a) > 2 else 32
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene
for o in list(sc.objects):
    if o.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(o)
for o in bpy.data.objects:
    if o.name.startswith('Leo_HI') or o.name.startswith('BAKE'): o.hide_render = True
lo = bpy.data.objects['Leo_Body']; arm = bpy.data.objects['Leo_Rig']
info = json.loads(lo['leo_face_info'])
Y0 = 0.5 * (info['eye_L'][1] + info['eye_R'][1])
sc.render.engine = 'CYCLES'; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
sc.render.resolution_x = 600; sc.render.resolution_y = 700; sc.view_settings.view_transform = 'Standard'
sc.render.use_stamp = False
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
o_ = nt.nodes.new('ShaderNodeOutputWorld'); tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ')
rp = nt.nodes.new('ShaderNodeValToRGB')
def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c] + [1]
rp.color_ramp.elements[0].color = srgb('0E8FCF'); rp.color_ramp.elements[1].color = srgb('5CCFF5')
lp = nt.nodes.new('ShaderNodeLightPath'); amb = nt.nodes.new('ShaderNodeBackground'); amb.inputs[0].default_value = (0.75, 0.85, 0.95, 1); amb.inputs[1].default_value = 0.55
bg = nt.nodes.new('ShaderNodeBackground'); mx = nt.nodes.new('ShaderNodeMixShader')
nt.links.new(tc.outputs['Window'], sp.inputs[0]); nt.links.new(sp.outputs['Y'], rp.inputs[0]); nt.links.new(rp.outputs[0], bg.inputs[0])
nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); nt.links.new(amb.outputs[0], mx.inputs[1]); nt.links.new(bg.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o_.inputs[0])
C = Vector((0.03, Y0, 0.893))
def area(name, loc, size, e):
    l = bpy.data.lights.new(name, 'AREA'); l.size = size; l.energy = e; ob = bpy.data.objects.new(name, l); sc.collection.objects.link(ob); ob.location = loc
    ob.rotation_euler = (C - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
area('Key', (1.2, 0.5, 1.2), 1.2, 40); area('Fill', (1.2, -0.6, 0.95), 1.5, 18); area('Rim', (-0.8, 0.0, 1.2), 1.0, 15)
cd = bpy.data.cameras.new('c'); cd.lens = 120; cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam
ang = {'front': 0, 'q34': 35}[VIEW]
d = Vector((math.cos(math.radians(ang)), math.sin(math.radians(ang)), 0))
cam.location = C + d * 0.62; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
cd.dof.use_dof = False
keys = lo.data.shape_keys.key_blocks
EXPR = [('neutral', {}), ('happy', {'happy': 1}), ('sad', {'sad': 1}),
        ('angry', {'angry': 1}), ('surprised', {'brows_up': 1, 'eyes_wide': 1, 'vis_A': 0.6}),
        ('blink', {'blink_L': 1, 'blink_R': 1}), ('A', {'vis_A': 1}), ('E', {'vis_E': 1}), ('O', {'vis_O': 1}),
        ('M', {'vis_M': 1}), ('sly_grin', {'smile_L': 1, 'brows_up': 0.2}), ('look_left', {}), ('jaw_bone', {})]
only = a[3].split(',') if len(a) > 3 and a[3] else None
for name, vals in EXPR:
    if only and name not in only: continue
    for kb in keys[1:]: kb.value = 0
    for k, v in vals.items(): keys[k].value = v
    for side in ('L', 'R'):
        pb = arm.pose.bones[side + '_Eye']; pb.rotation_mode = 'XYZ'
        pb.rotation_euler = (0, 0, 0)
        if name == 'look_left':
            pb.rotation_euler = (0, 0, 0)
            from mathutils import Matrix; M3 = arm.data.bones[side + '_Eye'].matrix_local.to_3x3(); pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (M3.inverted() @ Matrix.Rotation(math.radians(25), 3, 'Z') @ M3).to_quaternion()
    jp = arm.pose.bones['Jaw']; jp.rotation_mode = 'QUATERNION'; jp.rotation_quaternion = (1, 0, 0, 0)
    if name == 'jaw_bone':
        from mathutils import Matrix; M3 = arm.data.bones['Jaw'].matrix_local.to_3x3()
        jp.rotation_quaternion = (M3.inverted() @ Matrix.Rotation(math.radians(14), 3, 'Y') @ M3).to_quaternion()
    bpy.context.view_layer.update()
    sc.render.filepath = os.path.join(OUT, 'face_%s_%s.png' % (name, VIEW)); bpy.ops.render.render(write_still=True)
    print('FACE', name, flush=True)
