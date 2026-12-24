# exec'd from film.py: scene, world, sets, cast
bpy.ops.wm.read_factory_settings(use_empty=True)
from hlib import *
import char as CH, cast4, actor as ACT
sc = bpy.context.scene; vl = bpy.context.view_layer; V = Vector; OB = bpy.data.objects
FEND = 3510
sc.frame_start = 1; sc.frame_end = FEND; sc.render.fps = 60
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception: pass
# world: soft studio HDRI for fill (camera sees no world: every set is closed or has its own sky)
w = bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True; N = w.node_tree.nodes; L = w.node_tree.links
env = N.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load('/home/user/work/assets/ph/hdri/brown_photostudio_02_1k.hdr')
L.new(env.outputs['Color'], N['Background'].inputs['Color']); N['Background'].inputs['Strength'].default_value = 0.35
exec(open(os.path.join(HERE, 'sets.py')).read())
C_CAST = coll('CAST')
MAIN = cast4.load_main(C_CAST); WOM = cast4.load_nl('Woman', C_CAST); OLD = cast4.load_nl('Older', C_CAST); SEC = cast4.load_nl('Second', C_CAST)
ACTORS = {}
for a in (MAIN, WOM, OLD, SEC):
    ACTORS[a['name']] = ACT.Actor(a['name'], a['root'], a['rig'], a['body'], a['ikt'], FEND)
print('SETUP_DONE')
