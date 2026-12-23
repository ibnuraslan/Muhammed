import bpy, math, sys
from mathutils import Vector as V
out=sys.argv[sys.argv.index('--')+1]
sc=bpy.context.scene; sc.frame_set(2250)
for lc in bpy.context.view_layer.layer_collection.children: lc.exclude = lc.name not in ('S7','CHAR','FX','DEVICES') and lc.name!='LIB' and lc.name.startswith('S')
fr=bpy.data.objects['Father_Rig']; hips=fr.matrix_world@fr.pose.bones['mixamorig:Hips'].head
cd=bpy.data.cameras.new('chk'); cam=bpy.data.objects.new('chk',cd); sc.collection.objects.link(cam); sc.camera=cam; cd.lens=35
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.cycles.samples=24
desk=bpy.data.objects['Desk7']
for nm, off, hide in (('front', V((0,1.15,0.1)), True), ('side', V((1.9,0,0.15)), False), ('threequarter', V((-1.4,-1.3,0.5)), False)):
    desk.hide_render = hide
    for o in bpy.data.objects:
        if o.name in ('SketchPage','Inkwell7','Books7','DeskLamp7','Teddy7') or o.name.startswith('Loose'): o.hide_render = hide
    cam.location = hips+off; cam.rotation_euler=(hips+V((0,0,-0.05))-cam.location).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=f'{out}/seat_{nm}.png'; bpy.ops.render.render(write_still=True); print('STILL', nm)
