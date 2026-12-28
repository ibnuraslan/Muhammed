"""blender -b film.blend --python dump_cues.py -- OUT.json : footstep contacts, crossings (for mix_sfx.py)"""
import bpy, sys, json
sc = bpy.context.scene; out = {}
for k in sc.keys():
    if k.startswith('STEPS_') or k in ('CROSS', 'G_CROSS'):
        v = sc[k]; out[k] = list(v) if hasattr(v, '__len__') else v
json.dump(out, open(sys.argv[sys.argv.index('--') + 1], 'w'))
print('CUES', {k: (len(v) if isinstance(v, list) else v) for k, v in out.items()})
