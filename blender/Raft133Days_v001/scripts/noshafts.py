import bpy
for o in bpy.data.objects:
    if o.name.startswith("Shaft") or o.name=="Plankton": o.hide_render=True
