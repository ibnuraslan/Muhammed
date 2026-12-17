import bpy
for m in bpy.data.materials:
    if not m.node_tree: continue
    for l in list(m.node_tree.links):
        if l.to_node.type=='BSDF_PRINCIPLED' and l.to_socket.name=='Normal': m.node_tree.links.remove(l)
