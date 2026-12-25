import bpy, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import speedfix; speedfix.apply(); bpy.ops.wm.save_mainfile()
