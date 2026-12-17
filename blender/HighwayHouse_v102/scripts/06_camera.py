"""Scene camera from cam_keys.json (PCHIP, keyed every frame, level horizon). blender -b in.blend --python 06_camera.py -- OUT.blend"""
import bpy, sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from lib_anim import *
OUT = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene
cam = bpy.data.objects.get('CAM')
if cam is None:
    cam = bpy.data.objects.new('CAM', bpy.data.cameras.new('CAM')); sc.collection.objects.link(cam)
cam.data.clip_start = 0.05; cam.data.clip_end = 3000; cam.data.sensor_fit = 'AUTO'
sc.camera = cam
K = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cam_keys.json')))
camera_from_keys(cam, [(k[0], k[1], k[2], k[3]) for k in K])
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('CAMERA_OK')
