import bpy, os
sc=bpy.context.scene; r=sc.render
miss=[i.name for i in bpy.data.images if i.source=='FILE' and not i.packed_file]
fonts=[f.name for f in bpy.data.fonts if f.filepath and not f.packed_file and f.name!='Bfont Regular']
snd=[(s.name, bool(s.packed_file)) for s in bpy.data.sounds]
strips=[s.name for s in (sc.sequence_editor.strips_all if sc.sequence_editor else [])]
print('CHECK libraries', len(bpy.data.libraries), 'unpacked_images', miss[:5], 'unpacked_fonts', fonts, 'sounds', snd, 'strips', strips)
print('CHECK camera', sc.camera.name if sc.camera else None, 'res', r.resolution_x, r.resolution_y, r.resolution_percentage, 'fps', r.fps, 'range', sc.frame_start, sc.frame_end,
      'out', r.filepath, r.image_settings.file_format, 'engine', r.engine, 'samples', sc.cycles.samples, 'view', sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.use_curve_mapping)
drv_err=[]
for o in list(bpy.data.objects)+list(bpy.data.materials)+list(bpy.data.worlds)+list(bpy.data.scenes):
    ad=getattr(o,'animation_data',None)
    trees=[ad] + ([o.node_tree.animation_data] if getattr(o,'node_tree',None) and o.node_tree.animation_data else [])
    for a in trees:
        if a:
            for d in a.drivers:
                if not d.driver.is_valid or not d.driver.is_simple_expression: drv_err.append((o.name, d.data_path, d.driver.expression, d.driver.is_simple_expression))
print('CHECK drivers_not_simple_or_invalid', drv_err[:6], len(drv_err))
