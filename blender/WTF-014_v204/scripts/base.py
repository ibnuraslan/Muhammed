"""Stage 2a (imported by film.py): world, lights, MAIN appended (hair fix already in the rig file), gloves, IK."""
import bpy, math
from mathutils import Vector as V, Euler
from lib import *
import char

P = 'mixamorig:'

def world():
    sc = bpy.context.scene
    w = bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True; N = w.node_tree.nodes; L = w.node_tree.links
    bg = N['Background']; bg.inputs['Color'].default_value = (*srgb('#B8D8E0'), 1); bg.inputs['Strength'].default_value = 0.4

def light(name, kind, loc, tgt, energy, col='#FFFFFF', size=1.0, c=None):
    l = bpy.data.lights.new(name, kind); l.energy = energy; l.color = srgb(col)
    if kind == 'AREA': l.size = size
    else: l.shadow_soft_size = size
    o = bpy.data.objects.new(name, l); (c or bpy.context.scene.collection).objects.link(o); o.location = loc
    o.rotation_euler = (V(tgt) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); return o

def lights():
    C = coll('LIGHTS')
    light('Key', 'AREA', (-1.6, -2.2, 2.7), (0, 0.4, 1.2), 300, '#FFF1E0', 2.2, C)       # big soft warm key front-left
    light('Fill', 'AREA', (2.0, -2.0, 1.8), (0, 0.3, 1.0), 120, '#E6F6FF', 2.5, C)        # cool fill front-right
    light('Rim', 'AREA', (0.6, 1.4, 2.6), (0, 0.6, 1.4), 160, '#BFF2FF', 1.2, C)          # rim behind MAIN
    light('Ceil', 'AREA', (0, 0.2, 2.9), (0, 0.2, 0), 150, '#FFFFFF', 2.5, C)             # ceiling fixtures
    light('BenchTop', 'AREA', (0.2, -0.6, 1.55), (0.1, 0, 0.8), 70, '#FFFFFF', 0.9, C)    # soft macro light over the bench
    for o in bpy.data.objects:   # fluorescent tubes glow
        if o.name.startswith('mounted_fluorescent_lights') and o.type == 'MESH':
            for s in o.material_slots:
                if s.material and 'tube' in s.material.name.lower():
                    p = s.material.node_tree.nodes.get('Principled BSDF')
                    if p: p.inputs['Emission Color'].default_value = (1, 1, 1, 1); p.inputs['Emission Strength'].default_value = 6

def append_main(rig_blend):
    with bpy.data.libraries.load(rig_blend, link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c == 'Grafter']
    c = bpy.data.collections['Grafter']; bpy.context.scene.collection.children.link(c)
    rig = bpy.data.objects['Main_Rig']; body = bpy.data.objects['Main_Body']; root = bpy.data.objects['Grafter_ROOT']
    return root, rig, body

def gloves(body, hexc='#3D8BFF'):
    """latex gloves: hand + finger vertex-group weight -> colour attribute 'glove' -> mix in Main_Skin."""
    me = body.data
    gi = {vg.index for vg in body.vertex_groups if ('Hand' in vg.name)}
    att = me.color_attributes.new('glove', 'FLOAT_COLOR', 'POINT')
    for v in me.vertices:
        w = sum(g.weight for g in v.groups if g.group in gi)
        w = 1.0 if w > 0.5 else 0.0
        att.data[v.index].color = (w, w, w, 1)
    # dilate a ring up the wrist (cuff): any vertex with ForeArm weight within 4 cm of a glove vertex
    m = bpy.data.materials['Main_Skin']; N = m.node_tree.nodes; L = m.node_tree.links; Pb = N['Principled BSDF']
    a = N.new('ShaderNodeAttribute'); a.attribute_name = 'glove'
    src = Pb.inputs['Base Color'].links[0].from_socket
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[7].default_value = (*srgb(hexc), 1)
    L.new(a.outputs['Fac'], mx.inputs['Factor']); L.new(src, mx.inputs[6]); L.new(mx.outputs[2], Pb.inputs['Base Color'])
    # gloves: smoother, glossier
    rsrc = Pb.inputs['Roughness'].links[0].from_socket if Pb.inputs['Roughness'].links else None
    mr = N.new('ShaderNodeMix'); mr.data_type = 'FLOAT'; mr.inputs[3].default_value = 0.28
    if rsrc: L.new(rsrc, mr.inputs[2])
    else: mr.inputs[2].default_value = Pb.inputs['Roughness'].default_value
    L.new(a.outputs['Fac'], mr.inputs['Factor']); L.new(mr.outputs[0], Pb.inputs['Roughness'])
