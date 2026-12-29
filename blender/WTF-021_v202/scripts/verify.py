"""blender --factory-startup -b PACKED.blend --python verify.py : no libraries, nothing missing, settings as delivered."""
import bpy, os
sc = bpy.context.scene
bad = []
if bpy.data.libraries: bad.append(('libraries', [l.filepath for l in bpy.data.libraries]))
for i in bpy.data.images:
    if i.source == 'FILE' and not i.packed_file: bad.append(('image not packed', i.name))
for s in bpy.data.sounds:
    if not s.packed_file: bad.append(('sound not packed', s.name))
se = sc.sequence_editor
strips = list(getattr(se, 'strips_all', None) or getattr(se, 'sequences_all', [])) if se else []
print('CHECK camera', sc.camera.name if sc.camera else None, 'res', sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage,
      'fps', sc.render.fps, 'range', sc.frame_start, sc.frame_end, 'engine', sc.render.engine, 'out', sc.render.filepath, 'strips', [s.name for s in strips])
print('CHECK problems', bad if bad else 'NONE')
