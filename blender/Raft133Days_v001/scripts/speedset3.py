import bpy
bpy.context.scene.cycles.samples=16
n=0
for m in bpy.data.materials:
    if m.node_tree:
        for nd in m.node_tree.nodes:
            if nd.type=='BSDF_PRINCIPLED' and hasattr(nd,'subsurface_method'): nd.subsurface_method='BURLEY'; n+=1
for g in bpy.data.node_groups:
    for nd in g.nodes:
        if nd.type=='BSDF_PRINCIPLED' and hasattr(nd,'subsurface_method'): nd.subsurface_method='BURLEY'; n+=1
print("BURLEY",n)
