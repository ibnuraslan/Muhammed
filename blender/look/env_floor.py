"""Real-environment floor for an HDRI shot: a large plane that carries the HDRI's own ground
(projected from the HDRI capture point), lit by the same HDRI, so the character gets a real
contact shadow and glossy floor reflections that match the background.

Albedo = HDRI(dir from capture point) * pi / E_up, where E_up is the HDRI's irradiance on an
upward-facing surface, so an unshadowed floor renders at the HDRI's own ground brightness."""
import bpy, math
import numpy as np

def irradiance_up(img, step=8):
    w, h = img.size
    a = np.empty(w * h * 4, np.float32); img.pixels.foreach_get(a); a = a.reshape(h, w, 4)[::step, ::step, :3]
    hh, ww = a.shape[:2]
    # equirect: row 0 = bottom (Blender pixel order); elevation from -90 (row 0) to +90
    el = (np.arange(hh) + 0.5) / hh * math.pi - math.pi / 2
    up = el > 0
    wgt = np.cos(el) * np.sin(el)              # solid-angle (cos el) x cosine to the up normal (sin el)
    dA = (math.pi / hh) * (2 * math.pi / ww)
    E = (a[up] * (wgt[up][:, None, None] * dA)).sum((0, 1))
    return E   # rgb

def build(img, rot_deg, cap_h=1.6, floor_z=0.0, strength=1.0, size=80.0, rough=0.22, coat=0.35):
    E = irradiance_up(img) * strength
    k = math.pi / max(float(E @ np.array([0.2126, 0.7152, 0.0722])), 1e-4)
    me = bpy.data.meshes.new('EnvFloor'); h = size / 2
    me.from_pydata([(-h, -h, 0), (h, -h, 0), (h, h, 0), (-h, h, 0)], [], [(0, 1, 2, 3)])
    o = bpy.data.objects.new('EnvFloor', me); bpy.context.scene.collection.objects.link(o); o.location.z = floor_z
    m = bpy.data.materials.new('EnvFloor'); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    sub = nt.nodes.new('ShaderNodeVectorMath'); sub.operation = 'SUBTRACT'
    sub.inputs[1].default_value = (0, 0, floor_z + cap_h)
    nt.links.new(geo.outputs['Position'], sub.inputs[0])
    nrm = nt.nodes.new('ShaderNodeVectorMath'); nrm.operation = 'NORMALIZE'; nt.links.new(sub.outputs[0], nrm.inputs[0])
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, math.radians(rot_deg))
    nt.links.new(nrm.outputs[0], mp.inputs['Vector'])
    env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = img; nt.links.new(mp.outputs[0], env.inputs['Vector'])
    mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1
    nt.links.new(env.outputs['Color'], mul.inputs['A']); mul.inputs['B'].default_value = (k, k, k, 1)
    # albedo must stay < 1 for energy conservation; clamp keeps hot spots (windows) sane
    cl = nt.nodes.new('ShaderNodeMix'); cl.data_type = 'RGBA'; cl.blend_type = 'DARKEN'; cl.inputs['Factor'].default_value = 1
    nt.links.new(mul.outputs['Result'], cl.inputs['A']); cl.inputs['B'].default_value = (0.9, 0.9, 0.9, 1)
    nt.links.new(cl.outputs['Result'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = 0.5
    b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = 0.06
    me.materials.append(m)
    print('[env_floor] E_up', np.round(E, 3).tolist(), 'albedo scale k %.3f' % k)
    return o
