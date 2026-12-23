"""print the camera framing joins of a built film as JSON: blender -b film.blend --python joins.py -- OUT.json"""
import bpy, sys, json
json.dump(list(bpy.context.scene.get('joins', [])), open(sys.argv[sys.argv.index('--') + 1], 'w')); print('JOINS_SAVED')
