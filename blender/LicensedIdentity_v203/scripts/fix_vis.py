import bpy, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vis
vis.apply()
bpy.context.scene.cycles.texture_limit_render = '2048'
bpy.ops.wm.save_mainfile()
