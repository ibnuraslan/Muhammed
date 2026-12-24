"""FIC-002 cast loader: MAIN (C27 Grafter rig + C32 hair fix), and the cast_nl rigs WOMAN / OLDER / SECOND.
Every actor gets a ROOT empty (stances key the root), world-space IK targets (tgt, pole, ik, hand-rot) for actor.Actor."""
import bpy, math, os
from mathutils import Vector, Matrix
from hlib import srgb, coll
import char as CH

RIGS = os.environ.get('FM_RIGS', '/home/user/work/rigs')

def load_main(parent):
    root, rig, body = CH.append_grafter(os.path.join(RIGS, 'Main_rig.blend'), parent)
    ikt = CH.add_ik(rig, bpy.data.collections['Grafter'])
    return dict(name='MAIN', root=root, rig=rig, body=body, ikt=ikt, coll=bpy.data.collections['Grafter'])

def load_nl(key, parent):
    """key: Woman / Older / Second"""
    with bpy.data.libraries.load(os.path.join(RIGS, key + '_rig.blend'), link=False) as (s, d):
        d.collections = [key]
    c = bpy.data.collections[key]; parent.children.link(c)
    rig = bpy.data.objects[key + '_Rig']; body = bpy.data.objects[key + '_Body']
    root = bpy.data.objects.new(key + '_ROOT', None); c.objects.link(root); root.empty_display_size = 0.3
    off = rig.location.copy(); rig.parent = root; rig.location = off
    ikt = {}
    bpy.context.view_layer.update()
    for s, S in (('R', 'Right'), ('L', 'Left')):
        tgt = bpy.data.objects[f'{key}_IK_{s}']; pole = bpy.data.objects[f'{key}_Pole_{s}']
        for o in (tgt, pole):
            mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
        ik = rig.pose.bones['mixamorig:' + S + 'ForeArm'].constraints['IK']
        cr = rig.pose.bones['mixamorig:' + S + 'Hand'].constraints['HandRot']
        ik.influence = 0.0; cr.influence = 0.0
        ikt[s] = (tgt, pole, ik, cr)
    return dict(name=key.upper(), root=root, rig=rig, body=body, ikt=ikt, coll=c)

def shirt_colour(prefix, hexc):
    m = bpy.data.materials.get(prefix + '_Shirt')
    if not m: return False
    for n in m.node_tree.nodes:
        if n.type == 'GROUP' and n.node_tree and n.node_tree.name.startswith('ShirtSwap'):
            n.inputs['Use Original'].default_value = 0.0
            n.inputs['Shirt Colour'].default_value = (*srgb(hexc), 1); return True
    return False
