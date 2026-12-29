"""v204 size pass (package must stay < 95 MB, plain git): SECOND's unused face shape keys removed (keeps Basis + blinks),
SECOND's 4K maps scaled to 2K, the Poly Haven props' normal maps dropped (1k props, close-ups unaffected)."""
import bpy
o = bpy.data.objects.get('Second_Body')
if o and o.data.shape_keys:
    for kb in list(o.data.shape_keys.key_blocks)[1:]:
        if not kb.name.lower().startswith('blink'): o.shape_key_remove(kb)
for n in ('Second_color.png', 'Second_normal.png'):
    im = bpy.data.images.get(n)
    if im and im.size[0] > 2048:
        im.scale(2048, 2048); im.pack()
for m in bpy.data.materials:
    if not m.node_tree: continue
    for nd in list(m.node_tree.nodes):
        if nd.type == 'TEX_IMAGE' and nd.image and ('nor_gl' in nd.image.name) and any(k in nd.image.name for k in ('suitcase', 'Armchair', 'clipboard')):
            m.node_tree.nodes.remove(nd)
for im in list(bpy.data.images):
    if im.users == 0: bpy.data.images.remove(im)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_mainfile(compress=False)
print('SLIM DONE')
