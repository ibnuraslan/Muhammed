"""Portrait renders of the LEAD (and the 'other man' for the passport) for the UI/ad textures, plus flat city backdrops
cut from Poly Haven HDRIs.  blender -b --python render_portraits.py -- RIG.blend OUTDIR"""
import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from mathutils import Vector
import hairfix, wardrobe, char as CH, perf, assets as A
from hlib import srgb, coll
RIG, OUT = sys.argv[sys.argv.index('--') + 1:][:2]
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; vl = bpy.context.view_layer
C_CH = coll('CHAR')
root, rig, body = CH.append_grafter(RIG, C_CH)
hairfix.apply(); wardrobe.add_restpos(bpy.data.objects['Main_Body']); wardrobe.add_restpos(bpy.data.objects['Main_Shirt']); wardrobe.lead()
import apt_look; apt_look.darken_hair(0.2); bpy.context.scene.view_settings.exposure -= 0.5   # v203: near-black hair, not a pale face
sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.use_denoising = True
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.render.film_transparent = True
sc.render.resolution_x = sc.render.resolution_y = 512
def area(nm, loc, e, size, col):
    l = bpy.data.objects.new(nm, bpy.data.lights.new(nm, 'AREA')); sc.collection.objects.link(l); l.location = loc
    l.data.energy = e; l.data.size = size; l.data.color = srgb(col); l.rotation_euler = (Vector((0, 0, 1.6)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
area('K', (1.5, 0.9, 2.0), 160, 1.0, '#FFF0E0'); area('F', (1.6, -1.2, 1.5), 50, 1.5, '#E8F0FF'); area('Rm', (-1.2, 0.8, 2.0), 120, 0.8, '#BFEFFF')
cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 85
kb = body.data.shape_keys.key_blocks
def setface(d):
    for k in kb: 
        if k.name != 'Basis': k.value = 0.0
    for k, v in d.items():
        if k in kb: kb[k].value = v
head = rig.pose.bones['mixamorig:Head']; neck = rig.pose.bones['mixamorig:Neck']
def shot(name, face, yaw=0, pitch=0, camyaw=0, dist=0.95, z=1.62):
    setface(face); head.rotation_mode = 'XYZ'; head.rotation_euler = (math.radians(pitch), math.radians(yaw), 0)
    a = math.radians(camyaw); cam.location = (dist * math.cos(a), dist * math.sin(a), z)
    cam.rotation_euler = (Vector((0.05, 0, z - 0.02)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    vl.update(); sc.render.filepath = os.path.join(OUT, name); bpy.ops.render.render(write_still=True)
E = CH.EXPR
shot('p_smile.png', {'happy': 0.9, 'smile': 0.4, 'brows_up': 0.3}, 0, 0, 8)
shot('p_grin34.png', {'happy': 1.1, 'brows_up': 0.5}, 0, 0, 30)
shot('p_neutral.png', {}, 0, 0, 0)
shot('p_cool.png', {'smile_L': 0.6, 'brows_up': 0.2}, 0, -4, -25)
shot('p_wow.png', {'surprised': 1.0, 'eyes_wide': 0.6, 'brows_up': 0.6}, 0, 0, 12)
shot('p_serious.png', {'stubborn': 0.5, 'brows_down': 0.4}, 0, 3, -10)
shot('p_cold.png', {'stubborn': 0.4, 'smile': 0.3}, 0, 0, 20)
shot('p_wide.png', {'happy': 0.6, 'smile': 0.3}, 0, 0, 0, dist=1.6, z=1.45)
# the OTHER MAN (passport photo): blond, no moustache (skin over the moustache pixels), glasses-free flat print later
m = bpy.data.materials['Main_Hair']; P = m.node_tree.nodes['Principled BSDF']
hs = m.node_tree.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Hue'].default_value = 0.58; hs.inputs['Saturation'].default_value = 0.7; hs.inputs['Value'].default_value = 2.6
src = P.inputs['Base Color'].links[0].from_socket; m.node_tree.links.new(src, hs.inputs['Color']); m.node_tree.links.new(hs.outputs['Color'], P.inputs['Base Color'])
sk = bpy.data.materials['Main_Skin']; N = sk.node_tree.nodes; L = sk.node_tree.links; Ps = N['Principled BSDF']
src = Ps.inputs['Base Color'].links[0].from_socket
bw = N.new('ShaderNodeRGBToBW'); L.new(N['TEX_color'].outputs['Color'], bw.inputs[0])
mr = N.new('ShaderNodeMapRange'); L.new(bw.outputs[0], mr.inputs['Value']); mr.inputs['From Min'].default_value = 0.12; mr.inputs['From Max'].default_value = 0.25
mr.inputs['To Min'].default_value = 1.0; mr.inputs['To Max'].default_value = 0.0
mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(mr.outputs['Result'], mx.inputs['Factor']); L.new(src, mx.inputs[6]); mx.inputs[7].default_value = (*srgb('#C99A84'), 1)
L.new(mx.outputs[2], Ps.inputs['Base Color'])
bpy.data.objects['Main_Hair'].scale = (1.0, 1.04, 0.98)
shot('p_other.png', {'smile': 0.15}, 0, 0, 0)
shot('p_other34.png', {'smile': 0.25, 'brows_up': 0.2}, 0, 0, 25)
# flat city backdrops from the HDRIs (render the equirect world through a camera, no characters)
for o in list(C_CH.objects): o.hide_render = True
sc.render.film_transparent = False
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; Nw = w.node_tree.nodes
t = Nw.new('ShaderNodeTexEnvironment'); w.node_tree.links.new(t.outputs[0], Nw['Background'].inputs[0])
sc.render.resolution_x, sc.render.resolution_y = 2400, 900; cam.data.lens = 18; cam.location = (0, 0, 0)
for nm, yaw, pitch in (('canary_wharf', 0, 92), ('potsdamer_platz', 40, 92), ('modern_evening_street', 200, 90), ('urban_street_01', 120, 92)):
    t.image = bpy.data.images.load(os.path.join(A.PH, 'hdri', nm + '_2k.hdr'))
    cam.rotation_euler = (math.radians(pitch), 0, math.radians(yaw)); sc.cycles.samples = 4
    sc.render.filepath = os.path.join(OUT, f'city_{nm}.png'); bpy.ops.render.render(write_still=True)
