# exec'd from film.py: scene, world, set, cast (MAIN squatter, OLDER neighbour, WOMAN mother)
bpy.ops.wm.read_factory_settings(use_empty=True)
from hlib import *
import char as CH, cast4, actor as ACT
sc = bpy.context.scene; vl = bpy.context.view_layer; V = Vector; OB = bpy.data.objects; OBJ = bpy.data.objects
FEND = 2172
sc.frame_start = 1; sc.frame_end = FEND; sc.render.fps = 60
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception: pass
exec(open(os.path.join(HERE, 'sets.py')).read())
# world: the partly cloudy sky (visible: the camera sees sky behind the house) + sun
w = bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True; N = w.node_tree.nodes; L = w.node_tree.links
env = N.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(SKY_IMG)
mp_ = N.new('ShaderNodeMapping'); tc_ = N.new('ShaderNodeTexCoord'); L.new(tc_.outputs['Generated'], mp_.inputs['Vector']); L.new(mp_.outputs[0], env.inputs['Vector'])
mp_.inputs['Rotation'].default_value = (0, 0, math.radians(200))
L.new(env.outputs['Color'], N['Background'].inputs['Color']); N['Background'].inputs['Strength'].default_value = 1.0
sun = bpy.data.lights.new('Sun', 'SUN'); sun.energy = 3.2; sun.angle = math.radians(3); sun.color = srgb('#FFF1DC')
so = OB.new('Sun', sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(50), 0, math.radians(-35))
C_CAST = coll('CAST')
MAIN = cast4.load_main(C_CAST); WOM = cast4.load_nl('Woman', C_CAST); OLD = cast4.load_nl('Older', C_CAST)
ACTORS = {}
for a in (MAIN, WOM, OLD):
    ACTORS[a['name']] = ACT.Actor(a['name'], a['root'], a['rig'], a['body'], a['ikt'], FEND)
print('SETUP_DONE')
