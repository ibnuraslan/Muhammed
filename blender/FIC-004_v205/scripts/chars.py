"""FIC-004 cast loaders.
FATHER = MAIN (the Grafter, Tripo 01a29ec3, C27 rig + C32 hair/skin fix): mustard tee, off-white chinos, grey slides.
RICH   = SECOND (cast_nl, Tripo 01a2a2e3-fa13): hoodie recoloured to a deep navy cashmere look, glossy slicked hair.
Both are Mixamo skeletons with the same 22 face keys, so char.py / perf.py work on both."""
import bpy, math
from mathutils import Vector
from hlib import srgb
import char as CH, hairfix, wardrobe


def father(rig_blend, coll_):
    root, rig, body = CH.append_grafter(rig_blend, coll_)
    hairfix.apply()
    wardrobe.add_restpos(bpy.data.objects['Main_Body']); wardrobe.add_restpos(bpy.data.objects['Main_Shirt'])
    wardrobe.lead()
    ikt = CH.add_ik(rig, coll_)
    for s_ in ('R', 'L'): ikt[s_][2].pole_angle = 0.0
    return root, rig, body, ikt


def _unparent_keep(o):
    mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw


def rich(rig_blend, coll_, name='Rich'):
    with bpy.data.libraries.load(rig_blend, link=False) as (s, d):
        d.collections = ['Second']
    c = bpy.data.collections['Second']; c.name = name; coll_.children.link(c)
    rig = bpy.data.objects['Second_Rig']; body = bpy.data.objects['Second_Body']
    root = bpy.data.objects.new(name + '_ROOT', None); c.objects.link(root); root.empty_display_size = 0.3
    bpy.context.view_layer.update()
    h = rig.matrix_world @ rig.pose.bones['mixamorig:Hips'].head
    rig.location.x -= h.x; rig.location.y -= h.y
    off = rig.location.copy(); rig.parent = root; rig.location = off
    # IK: reuse the rig's own constraints; targets/poles to world space so key_ik's world coordinates are exact
    T = {}
    for s, S in (('R', 'Right'), ('L', 'Left')):
        tgt = bpy.data.objects['Second_IK_' + s]; pole = bpy.data.objects['Second_Pole_' + s]
        _unparent_keep(tgt); _unparent_keep(pole)
        ik = rig.pose.bones['mixamorig:' + S + 'ForeArm'].constraints['IK']; cr = rig.pose.bones['mixamorig:' + S + 'Hand'].constraints['HandRot']
        ik.pole_angle = 0.0
        T[s] = (tgt, pole, ik, cr)
    # wardrobe: navy cashmere (recolour multiply in Second_Shirt), slicked glossy hair, dark trousers, black shoes
    sh = bpy.data.materials['Second_Shirt']; N = sh.node_tree.nodes
    for n in N:
        if n.type == 'MIX' and n.data_type == 'RGBA' and n.blend_type == 'MULTIPLY':
            for i in (6, 7):
                if not n.inputs[i].is_linked:
                    n.inputs[i].default_value = (*srgb('#1B2440'), 1)
        if n.label.startswith('Recolour') or n.name.startswith('Recolour'):
            pass
    try:
        wardrobe._tint(bpy.data.materials['Second_Trousers'], '#2B2E36', rough=0.7)
        wardrobe._tint(bpy.data.materials['Second_Footwear'], '#18181B', rough=0.3)
    except Exception as e:
        print('RICH tint fail', e)
    h = bpy.data.materials['Second_Hair'].node_tree.nodes.get('Principled BSDF')
    if h:
        h.inputs['Coat Weight'].default_value = 0.5; h.inputs['Coat Roughness'].default_value = 0.2
    return root, rig, body, T


def swap_ikt(T):
    """perf.Actor expects the char.add_ik tuple layout (tgt, pole, ik, cr)."""
    return T
