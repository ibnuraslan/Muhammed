"""warp scene['joins'] (camera framing ends) through the VO anchors: blender -b film.blend --python warp_joins.py -- anchors.json"""
import bpy, sys, json
cfg = json.load(open(sys.argv[sys.argv.index('--') + 1])); AN = [(o, n) for o, n, t in cfg['anchors']]
def warp(x):
    if x <= AN[0][0]: return AN[0][1] + (x - AN[0][0])
    for (a0, b0), (a1, b1) in zip(AN, AN[1:]):
        if x <= a1: return b0 + (x - a0) * (b1 - b0) / (a1 - a0)
    return AN[-1][1] + (x - AN[-1][0])
sc = bpy.context.scene
J = [int(round(warp(j))) for j in sc['joins']]; J[-1] = sc.frame_end; sc['joins'] = J
print('JOINS', J[:6], '...', J[-3:]); bpy.ops.wm.save_mainfile()
