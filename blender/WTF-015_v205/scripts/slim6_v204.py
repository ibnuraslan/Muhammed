"""v204 size pass 6: hidden leftovers deleted outright (orbs, pin, arrow, sign brain/pedestal, logos, old book, old blanket,
tumour sphere), hologram brain 0.5."""
import bpy
names = ['OrbA', 'OrbB', 'OrbAExit', 'OrbBExit', 'Arrow', 'ArrowHead', 'Pin', 'PinHead', 'PinTip', 'PinDot', 'SignBrain', 'SignPedestal',
         'SignBand', 'LogoCarDoor', 'LogoBook', 'TumorLift', 'Book', 'Blanket']
for n in names:
    o = bpy.data.objects.get(n)
    if not o: continue
    for c in list(o.children_recursive): bpy.data.objects.remove(c, do_unlink=True)
    bpy.data.objects.remove(o, do_unlink=True)
for o in list(bpy.data.objects):
    if o.name.startswith(('OrbA', 'OrbB')): bpy.data.objects.remove(o, do_unlink=True)
o = bpy.data.objects.get('HoloBrain')
if o and o.data.users == 1:
    m = o.modifiers.new('Dec', 'DECIMATE'); m.ratio = 0.5; o.modifiers.move(o.modifiers.find('Dec'), 0)
    with bpy.context.temp_override(object=o, active_object=o): bpy.ops.object.modifier_apply(modifier='Dec')
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_mainfile(compress=True)
print('SLIM6 DONE')
