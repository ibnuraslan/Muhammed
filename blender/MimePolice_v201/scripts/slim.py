"""Size pass for the <95 MB package (exec'd by package.py before packing). Nothing visible changes:
- drop build-time mesh attributes (rigid_w, jaw_w, vpart, part, mouth_dark) the shaders never read;
- remove shape keys that are never animated above 0 (keeps everything keyed, blinks and the drivers' shoulder correctives);
- decimate shape-key-free character meshes (hair, trousers, shoes) to 50% (they deform through the armature only);
- character textures: MAIN colour stays 4K, every other cast colour/normal map 4K -> 2K (supporting faces never fill
  more than ~40% of the frame height);
- Sketchfab prop textures >512 px -> 512 (small props), except the taxi (1024);
- the world-lighting HDRI 2K -> 1K (camera rays see the client gradient, not the HDRI);
- decimate the iron balcony and the fruit stall meshes (instanced 40x / 1x, seen at distance)."""
import bpy, bmesh, re
CH = [c for c in bpy.data.collections if c.name in ('MAIN', 'SECOND', 'OLDER', 'WOMAN', 'YOUNG')]
DROP = ('rigid_w', 'jaw_w', 'vpart', 'part', 'mouth_dark')
DRIVEN = set()                    # every shape key that any driver in the file reads (jaw drivers, correctives)
for idb in list(bpy.data.objects) + list(bpy.data.shape_keys) + list(bpy.data.armatures):
    ad = getattr(idb, 'animation_data', None)
    if not ad: continue
    for d in ad.drivers:
        for v in d.driver.variables:
            for t in v.targets:
                m = re.search(r'key_blocks\["(.+?)"\]', t.data_path or '')
                if m: DRIVEN.add(m.group(1))
print('SLIM driven keys', sorted(DRIVEN))
seen = set()
for c in CH:
    for o in c.all_objects:
        if o.type != 'MESH' or o.data in seen: continue
        seen.add(o.data); me = o.data
        for n in DROP:
            a = me.attributes.get(n)
            if a: me.attributes.remove(a)
        sk = me.shape_keys
        if sk:
            used = set()
            ad = sk.animation_data
            if ad and ad.action:
                try:
                    fcs = [fc for l in ad.action.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
                except AttributeError:
                    fcs = list(ad.action.fcurves)
                for fc in fcs:
                    m = re.search(r'key_blocks\["(.+?)"\]', fc.data_path)
                    if m and any(abs(k.co.y) > 1e-4 for k in fc.keyframe_points): used.add(m.group(1))
            if ad:
                for d in ad.drivers:
                    m = re.search(r'key_blocks\["(.+?)"\]', d.data_path)
                    if m: used.add(m.group(1))
            for kb in list(sk.key_blocks)[1:]:
                if kb.name not in used and kb.name not in DRIVEN and not kb.name.startswith('shoulder_corr'):
                    o.shape_key_remove(kb)
        elif len(me.vertices) > 8000 and any(w in o.name for w in ('Hair', 'Trousers', 'Footwear')):
            vis = [(m, m.show_viewport, m.show_render) for m in o.modifiers]
            for m, _, _ in vis: m.show_viewport = False
            d = o.modifiers.new('SlimDec', 'DECIMATE'); d.ratio = 0.5
            dg = bpy.context.evaluated_depsgraph_get()
            new = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
            o.modifiers.remove(d)
            for m, v, r in vis: m.show_viewport = v
            for mt in me.materials: pass
            o.data = new
# textures
for im in bpy.data.images:
    n = im.name
    if im.size[0] == 0: continue
    if any(n.startswith(p) for p in ('Second_', 'Older_', 'Woman_', 'Young_')) and im.size[0] >= 4096:
        im.scale(2048, 2048); im.pack()
    elif n.startswith('Main_normal') and im.size[0] >= 4096:
        im.scale(2048, 2048); im.pack()
    elif n.startswith('Image_') and im.size[0] > 512:
        users = [m for m in bpy.data.materials if m.use_nodes and any(getattr(nd, 'image', None) == im for nd in m.node_tree.nodes)]
        taxi = any(any(k in m.name for k in ('Taxi', 'GEN4DR', 'UCB', 'RIMSTOCK', 'Numberplates', 'GENERIC_LIGHT')) for m in users)
        if not taxi: im.scale(512, 512); im.pack()
    elif n.endswith('.hdr') and im.size[0] > 1024:
        im.scale(1024, 512); im.pack()
# heavy set meshes
for me in list(bpy.data.meshes):
    if len(me.vertices) > 40000 and not me.shape_keys and not any(me.name.startswith(k) for k in ('Main_', 'Second_', 'Older_', 'Woman_', 'Young_')):
        bm = bmesh.new(); bm.from_mesh(me)
        tmp = bpy.data.objects.new('slim_tmp', me); bpy.context.scene.collection.objects.link(tmp)
        d = tmp.modifiers.new('Dec', 'DECIMATE'); d.ratio = 0.3
        dg = bpy.context.evaluated_depsgraph_get(); new = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
        n0 = len(me.vertices); me.clear_geometry(); bm2 = bmesh.new(); bm2.from_mesh(new); bm2.to_mesh(me); bm2.free(); bm.free()
        bpy.data.meshes.remove(new); bpy.data.objects.remove(tmp); print('SLIM set mesh', me.name, n0, '->', len(me.vertices))
print('SLIM_DONE')
