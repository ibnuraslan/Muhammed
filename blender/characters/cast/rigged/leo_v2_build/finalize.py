import bpy, sys
out = sys.argv[sys.argv.index('--') + 1]
arm = bpy.data.objects['Leo_Rig']; lo = bpy.data.objects['Leo_Body']
S = 1.85 / 0.98119
arm.scale = (S, S, S)
for kb in lo.data.shape_keys.key_blocks[1:]:
    kb.slider_max = 1.6; kb.value = 0.0
for p in arm.pose.bones:
    p.rotation_mode = 'QUATERNION'; p.rotation_quaternion = (1, 0, 0, 0); p.location = (0, 0, 0); p.scale = (1, 1, 1)
arm['leo_rig_notes'] = arm.get('leo_rig_notes', '').replace('scaled 1.0000', 'scaled %.4f' % S)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print('FINAL saved', out, 'scale', S)
