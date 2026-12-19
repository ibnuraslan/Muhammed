"""Package: blender -b film.blend --python s05_package.py -- STAGE OUT.blend SLIMDIR
STAGE=list  -> writes SLIMDIR/list.json of used image files
STAGE=pack  -> purge orphans, decimate meshes > 120k verts, repoint images to slimmed files, pack everything, save compressed."""
import bpy, sys, os, json
a = sys.argv[sys.argv.index("--") + 1:]
STAGE, OUT, SLIM = a[0], a[1], a[2]
D = bpy.data
for _ in range(3):
    D.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
if STAGE == "list":
    os.makedirs(SLIM, exist_ok=True)
    L = []
    EXR = {}
    for im in D.images:
        if im.source == 'FILE' and im.filepath.lower().endswith(".exr") and os.path.exists(bpy.path.abspath(im.filepath)):
            src = bpy.path.abspath(im.filepath)
            if im.size[0] > 1024: im.scale(1024, 1024)
            dst = os.path.join(SLIM, "exr_%s.png" % bpy.path.clean_name(im.name))
            im.filepath_raw = dst; im.file_format = 'PNG'
            try:
                im.save(); EXR[src] = dst; L.append((dst, im.name))
            except Exception as e:
                print("EXRFAIL", im.name, e)
    json.dump(EXR, open(os.path.join(SLIM, "exr_map.json"), "w"))
    for im in D.images:
        if im.source in ('FILE',) and im.filepath and not im.packed_file and not im.filepath.lower().endswith(".exr"):
            p = bpy.path.abspath(im.filepath)
            if os.path.exists(p) and not p.startswith(SLIM): L.append((p, im.name))
    json.dump(L, open(os.path.join(SLIM, "list.json"), "w")); print("LISTED", len(L))
else:
    mp = json.load(open(os.path.join(SLIM, "map.json")))
    ex = json.load(open(os.path.join(SLIM, "exr_map.json")))
    for k, v in ex.items():
        if v in mp: mp[k] = mp[v]
    n = 0
    for im in D.images:
        if im.source == 'FILE' and im.filepath:
            p = bpy.path.abspath(im.filepath)
            if p in mp:
                cs = im.colorspace_settings.name
                im.filepath = mp[p]; im.reload(); im.colorspace_settings.name = cs; n += 1
    for me in list(D.meshes):
        if len(me.vertices) > 120000 and me.users and not me.shape_keys:
            users = [o for o in D.objects if o.data == me]
            if not users: continue
            o = users[0]
            hv, hr = o.hide_viewport, o.hide_render
            if o.animation_data: o.animation_data.action = None
            o.hide_viewport = False
            ratio = 90000 / len(me.vertices)
            dm = o.modifiers.new("slim", 'DECIMATE'); dm.ratio = ratio
            bpy.context.view_layer.objects.active = o
            dg = bpy.context.evaluated_depsgraph_get()
            new = D.meshes.new_from_object(o.evaluated_get(dg))
            o.modifiers.remove(dm)
            o.hide_viewport = hv
            for u in users: u.data = new
            print("DECIMATED", me.name, len(me.vertices), "->", len(new.vertices))
    for _ in range(3):
        D.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    bpy.ops.file.pack_all()
    for s in (bpy.context.scene.sequence_editor.strips if hasattr(bpy.context.scene.sequence_editor, "strips") else []):
        if s.type == 'SOUND' and s.sound and not s.sound.packed_file: s.sound.pack()
    bpy.context.scene.render.filepath = "//frames/LicensedIdentity_v101_"
    bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
    print("PACKED", OUT, n, "images repointed", os.path.getsize(OUT) // 1048576, "MB")
