"""FIC-003: photo textures. (1) studio headshots of YOUNG, OLDER, SECOND (the 'missing' people; static rest pose, head +
shoulders only); (2) the family photo: MAIN (civilian, mustard tee) + YOUNG as his son on the lawn in front of the yellow
childhood home (rendered in the set, daylight sky). Post (vintage fade, date stamp) is done in photo_post.py.
blender -b set.blend --python portraits.py -- ASSETS OUTDIR"""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector, Matrix, Euler
from clib import *
A = sys.argv[sys.argv.index('--') + 1:]; AS, OD = A[0], A[1]; os.makedirs(OD, exist_ok=True)
sc = bpy.context.scene; V = Vector
sc.cycles.samples = 64; sc.cycles.use_denoising = True
P = 'mixamorig:'

def append(blend, cname):
    with bpy.data.libraries.load(blend, link=False) as (s, d): d.collections = [cname]
    c = d.collections[0]; sc.collection.children.link(c); return c

def face(body, vals):
    kb = body.data.shape_keys.key_blocks
    for k, v in vals.items():
        if k in kb: kb[k].value = v

def arms_down(rig, side_names=('Left', 'Right')):
    # A-pose rest -> lower the upper arms ~35 deg toward the body (local Z on Mixamo-style arm bones)
    for s, sg in (('Left', 1), ('Right', -1)):
        for bn, ang in (('Arm', 38), ('ForeArm', 8)):
            pb = rig.pose.bones.get(P + s + bn)
            if pb is None: continue
            pb.rotation_mode = 'XYZ'; pb.rotation_euler = (0, 0, 0)
    bpy.context.view_layer.update()

# hide the whole orbit/set for the studio headshots
set_colls = [c for c in sc.collection.children]
def set_vis(show):
    for c in set_colls: c.hide_render = not show
camd = bpy.data.cameras.new('PCam'); cam = bpy.data.objects.new('PCam', camd); sc.collection.objects.link(cam); sc.camera = cam
tg = bpy.data.objects.new('PT', None); sc.collection.objects.link(tg); tt = cam.constraints.new('TRACK_TO'); tt.target = tg
world_space = sc.world
wsky = bpy.data.worlds.new('Sky'); wsky.use_nodes = True; N = wsky.node_tree.nodes; L = wsky.node_tree.links
env = N.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(f'{AS}/ph/hdri/kloofendal_48d_partly_cloudy_puresky_2k.hdr')
L.new(env.outputs['Color'], N['Background'].inputs['Color']); N['Background'].inputs['Strength'].default_value = 1.0
wstudio = bpy.data.worlds.new('Studio'); wstudio.use_nodes = True; wstudio.node_tree.nodes['Background'].inputs[0].default_value = (0.5, 0.5, 0.52, 1)
wstudio.node_tree.nodes['Background'].inputs[1].default_value = 0.6

# studio backdrop + lights
bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, 0)); bd = bpy.context.active_object; bd.name = 'Backdrop'
bd.rotation_euler = (0, math.radians(90), 0); bd.location = (-0.9, 0, 1.5)
m = bpy.data.materials.new('BackdropM'); m.use_nodes = True; Nn = m.node_tree.nodes; Ll = m.node_tree.links; Pb = Nn['Principled BSDF']
nz = Nn.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.5; nz.inputs['Detail'].default_value = 6
cr = Nn.new('ShaderNodeValToRGB'); Ll.new(nz.outputs['Fac'], cr.inputs[0]); Ll.new(cr.outputs[0], Pb.inputs['Base Color'])
cr.color_ramp.elements[0].color = (*srgb('#5E7590'), 1); cr.color_ramp.elements[1].color = (*srgb('#A9BCCF'), 1)
Pb.inputs['Roughness'].default_value = 0.9; bd.data.materials.append(m)
lights = []
for nm, loc, e, sz in (('Key', (1.3, -0.9, 1.9), 220, 1.0), ('Fill', (1.4, 1.0, 1.6), 80, 1.4), ('Rim', (-0.5, 0.8, 2.1), 120, 0.6)):
    ld = bpy.data.lights.new(nm, 'AREA'); ld.energy = e; ld.size = sz; o = bpy.data.objects.new(nm, ld); sc.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (V((0, 0, 1.55)) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); lights.append(o)
studio = [bd] + lights

def headshot(cname, blend, out, expr, yaw=0.0):
    c = append(blend, cname); rig = bpy.data.objects[cname + '_Rig']; body = bpy.data.objects[cname + '_Body']
    rig.location = (0, 0, 0); rig.rotation_euler = (0, 0, math.radians(yaw)); bpy.context.view_layer.update()
    head = rig.matrix_world @ rig.pose.bones[P + 'Head'].head
    face(body, expr)
    for o in studio: o.location.z += head.z - 1.55
    bd.location = (-0.9, 0, head.z)
    cam.location = (2.3, -0.25, head.z + 0.02); tg.location = (0, 0, head.z - 0.02); camd.lens = 85
    sc.render.resolution_x, sc.render.resolution_y = 600, 760
    sc.render.filepath = out; bpy.ops.render.render(write_still=True)
    for o in studio: o.location.z -= head.z - 1.55
    for o in list(c.objects): bpy.data.objects.remove(o)
    bpy.data.collections.remove(c)

set_vis(False); sc.world = wstudio
if not os.path.exists(f'{OD}/portrait_second.png'):
  headshot('Young', f'{AS}/Young_rig.blend', f'{OD}/portrait_young.png', {'smile': 0.45, 'brows_up': 0.25})
  headshot('Older', f'{AS}/Older_rig.blend', f'{OD}/portrait_older.png', {'smile': 0.35, 'brows_up': 0.2})
  headshot('Second', f'{AS}/Second_rig.blend', f'{OD}/portrait_second.png', {'smile': 0.4, 'brows_up': 0.2})
for o in studio: o.hide_render = True

# ---------------- family photo at the childhood home (daylight)
set_vis(True); sc.world = wsky
for nm in ('ORBIT', 'STATION', 'LOTS', 'MINT', 'INTERIOR'):
    if nm in bpy.data.collections: bpy.data.collections[nm].hide_render = True
bpy.data.objects['Sun'].hide_render = False
sun = bpy.data.objects['Sun']; sun.users_collection[0].hide_render = False
for o in bpy.data.collections['ORBIT'].objects: o.hide_render = (o.name != 'Sun')
bpy.data.collections['ORBIT'].hide_render = False
sc['HOME_T'] = 1.3; sc['STATION_T'] = 1.3
HF = bpy.data.objects['HomeFrame']; bpy.context.view_layer.update(); HFM = HF.matrix_world.copy()
for nm in ('PorchKey', 'PorchFill'): bpy.data.objects[nm].data.energy *= 0.5
cm = append(f'{AS}/Main_rig.blend', 'Main'); cy = append(f'{AS}/Young_rig.blend', 'Young')
rm = bpy.data.objects['Main_Rig']; ry = bpy.data.objects['Young_Rig']
# mustard tee
msh = bpy.data.materials['Main_Shirt']
for n in msh.node_tree.nodes:
    if n.type == 'GROUP' and n.node_tree and n.node_tree.name.startswith('ShirtSwap'):
        n.inputs['Use Original'].default_value = 0.0; n.inputs['Shirt Colour'].default_value = (*srgb('#C9961E'), 1)
import hairfix
try: hairfix.apply()
except Exception as e: print('hairfix', e)
def ik_down(rig, root_m):
    made = []
    for s_, sg in (('Left', 1), ('Right', -1)):
        fa = rig.pose.bones[P + s_ + 'ForeArm']
        ik = next((c for c in fa.constraints if c.type == 'IK'), None)
        t = bpy.data.objects.new(rig.name + '_pt' + s_, None); sc.collection.objects.link(t)
        pl = bpy.data.objects.new(rig.name + '_pp' + s_, None); sc.collection.objects.link(pl)
        if ik is None:
            ik = fa.constraints.new('IK'); ik.chain_count = 2
        ik.target = t; ik.pole_target = pl; ik.pole_angle = 0.0; ik.influence = 1.0; ik.use_tail = True; ik.chain_count = 2
        for c in rig.pose.bones[P + s_ + 'Hand'].constraints: c.influence = 0.0
        t.location = root_m @ V((0.06, sg * 0.24, 0.86)); pl.location = root_m @ V((-0.5, sg * 0.35, 1.15))
        made += [t, pl]
    return made
for r, (x, y) in ((rm, (8.3, 0.52)), (ry, (8.62, 1.06))):
    mw = HFM @ Matrix.Translation(V((x, y, 0.1)))
    r.matrix_world = mw; bpy.context.view_layer.update(); ik_down(r, mw)
bpy.context.view_layer.update()
face(bpy.data.objects['Main_Body'], {'smile': 0.8, 'happy': 0.35, 'brows_up': 0.45})
face(bpy.data.objects['Young_Body'], {'smile': 0.75, 'brows_up': 0.4})
cam.location = HFM @ V((11.3, 0.80, 1.62)); tg.location = HFM @ V((8.5, 0.80, 1.58)); camd.lens = 36
sc.render.resolution_x, sc.render.resolution_y = 1200, 900
sc.render.filepath = f'{OD}/family_photo.png'; bpy.ops.render.render(write_still=True)
print('PORTRAITS DONE')
