import bpy
v=bpy.data.objects["UnderVolume"]; v.scale=(9,9,4); v.location=(0,-1.5,-2.0)
bpy.context.scene.cycles.samples=24
