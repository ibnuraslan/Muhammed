"""MosquitoPrinter v201 stage 2: the film.  blender -b set.blend --python film.py -- RIG.blend OUT.blend
MAIN (lead scientist) + glove recolour, performance, prop animation on every stage, devices, camera (one camera,
hard cuts between set-ups), compositor grade, render settings. Then exec perf.py / props_anim.py / devices.py / camera.py."""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix, Euler, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from hlib import *
from mlib import *
import char as CH
from char import add_ik, key_ik, key_pose, grip, face_beats, blinks, EXPR
import hairfix
A = sys.argv[sys.argv.index('--') + 1:]
RIG, OUT = os.path.abspath(A[0]), os.path.abspath(A[1])
FEND = 2220        # v205: no end card (client rule Dec 28); the final push-in runs to 2220 so the credit has its last 2 s
sc = bpy.context.scene; vl = bpy.context.view_layer; OB = bpy.data.objects; V = Vector
sc.frame_start, sc.frame_end = 1, FEND; sc.render.fps = 60
ST = {k[3:]: V(sc[k]) for k in sc.keys() if k.startswith('ST_')}
TOP, FRONT = sc['BENCH_TOP'], sc['BENCH_FRONT']
MP0 = V(sc['MP0'])
C_CH = coll('CHAR'); C_DEV = coll('DEVICES')

# ================================================================== MAIN
with bpy.data.libraries.load(RIG, link=False) as (src, dst):
    dst.collections = [c for c in src.collections if c == 'Main']
cm = bpy.data.collections['Main']; C_CH.children.link(cm)
RIGO = OB['Main_Rig']; BODY = OB['Main_Body']
GROOT = OB.new('Main_ROOT', None); C_CH.objects.link(GROOT); GROOT.empty_display_size = 0.3
off = RIGO.location.copy(); RIGO.parent = GROOT; RIGO.location = off
hairfix.apply()
# blue nitrile gloves: a mask from the hand / finger bone weights -> colour attribute -> mix in Main_Skin
vg_hand = [g.index for g in BODY.vertex_groups if 'Hand' in g.name]
me = BODY.data
att = me.color_attributes.new('GloveMask', 'FLOAT_COLOR', 'POINT')
for v in me.vertices:
    w = sum(g.weight for g in v.groups if g.group in vg_hand)
    w = 1.0 if w > 0.35 else (w / 0.35) ** 2
    att.data[v.index].color = (w, w, w, 1)
msk = bpy.data.materials['Main_Skin']; Nn = msk.node_tree.nodes; Ln = msk.node_tree.links; Pn = Nn['Principled BSDF']
at = Nn.new('ShaderNodeAttribute'); at.attribute_name = 'GloveMask'
gmr = Nn.new('ShaderNodeMapRange'); gmr.inputs['From Min'].default_value = 0.45; gmr.inputs['From Max'].default_value = 0.6; Ln.new(at.outputs['Fac'], gmr.inputs['Value'])
srcc = Pn.inputs['Base Color'].links[0].from_socket
gmx = Nn.new('ShaderNodeMix'); gmx.data_type = 'RGBA'; Ln.new(gmr.outputs['Result'], gmx.inputs['Factor'])
Ln.new(srcc, gmx.inputs[6]); gmx.inputs[7].default_value = (*srgb('#3E7BE6'), 1); Ln.new(gmx.outputs[2], Pn.inputs['Base Color'])
grr = Nn.new('ShaderNodeMix'); grr.data_type = 'FLOAT'; Ln.new(gmr.outputs['Result'], grr.inputs['Factor'])
rsrc = Pn.inputs['Roughness'].links[0].from_socket if Pn.inputs['Roughness'].links else None
if rsrc: Ln.new(rsrc, grr.inputs[2])
else: grr.inputs[2].default_value = Pn.inputs['Roughness'].default_value
grr.inputs[3].default_value = 0.42; Ln.new(grr.outputs[0], Pn.inputs['Roughness'])
IKT = add_ik(RIGO, C_CH)
RIGO.pass_index = 0

exec(open(os.path.join(HERE, 'perf.py')).read())
exec(open(os.path.join(HERE, 'woman.py')).read())
exec(open(os.path.join(HERE, 'props_anim.py')).read())
exec(open(os.path.join(HERE, 'devices.py')).read())
exec(open(os.path.join(HERE, 'credit.py')).read())
exec(open(os.path.join(HERE, 'camera.py')).read())

# ================================================================== render settings
r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
sc.cycles.samples = 128; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 6
sc.cycles.transparent_max_bounces = 12; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
sc.cycles.blur_glossy = 1.0
r.use_motion_blur = True; r.motion_blur_shutter = 0.5; r.motion_blur_position = 'START'   # never mixes two set-ups at a cut
r.image_settings.file_format = 'PNG'; r.filepath = '//render/f_'
r.use_persistent_data = True
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('FILM_SAVED', OUT)
