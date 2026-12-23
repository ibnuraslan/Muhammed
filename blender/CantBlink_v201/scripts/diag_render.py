"""Pre-render the eye diagrams shown on the exam monitor / tablet.  blender -b set.blend --python diag_render.py -- TEX_DIR"""
import bpy, sys, os
from mathutils import Vector
out = sys.argv[sys.argv.index('--') + 1].rstrip('/') + '/'
sc = bpy.context.scene; OB = bpy.data.objects
for c in ('EXAM', 'OR', 'CORR', 'BED'): bpy.data.collections[c].hide_render = True
def val(m, l): return bpy.data.materials[m].node_tree.nodes[l].outputs[0]
cam = OB.new('DiagCam', bpy.data.cameras.new('DiagCam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 60; cam.location = (0.0, -1.75, 1.63); cam.rotation_euler = (Vector((0, 0, 1.62)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.cycles.samples = 32; sc.cycles.use_denoising = True; sc.render.resolution_percentage = 100
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
for nm, res, lid, brow, win, slot, ghost in (('diag_normal', (1600, 920), -0.50, 0.03, 1, 0, 1.0), ('diag_ptosis', (1450, 1000), -0.07, 0.0, 1, 1, 0.0)):
    OB['EyeLidUpper'].rotation_euler.x = lid; OB['BrowCtl'].location.z = brow; OB['BrowCtl'].location.y = -0.12 * brow
    val('EyeSkin', 'WINDOW').default_value = win; val('SlotGlow', 'SLOT').default_value = slot; val('SlotRecess', 'RECESS').default_value = slot
    val('GhostLevator', 'GHOST').default_value = ghost; val('Frontalis', 'MUSCLE').default_value = 0.0
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = out + nm + '.png'; sc.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True)
