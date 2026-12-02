"""Midnight Climax kit (Seldom style v2, 1950s San Francisco). Core: scene setup, materials, Poly Haven CC0 assets,
lights, camera, grade, render + luma check, and the cast (MakeHuman CC0 bodies, CC0 period wardrobe, faceless clay heads).

Paths: lib/ holds the shared human library (from the Antwerp kit); assets/ (git-ignored) holds makehuman/ (compiled
MakeHuman CC0 data, see tools/setup_assets.sh) and polyhaven/ (downloaded on first use).
"""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(HERE, "lib")
if LIB not in sys.path:
    sys.path.insert(0, LIB)
os.environ.setdefault("MH_DATA", os.path.join(HERE, "assets", "makehuman"))
import bpy
import numpy as np
from mathutils import Vector, Matrix, Euler
import human as H
import poses as P
import ph

V = Vector
STATE = dict(mats={}, figs=[], accent=[], ph={})

# ---------------------------------------------------------------------------------------------------------------- palette
AMBER = (1.0, 0.52, 0.12)        # warm world light: the house yellow lives in the light, not the albedo
GOLD = (1.0, 0.78, 0.25)
YEL = (0.78, 1.0, 0.0)           # Seldom #E3FF00 (hottest highlights / explainer key object)
COOL = (0.9, 0.95, 1.0)          # neutral cool key on the figures
RIM = (1.0, 0.6, 0.2)
RED = (0.8, 0.03, 0.02)          # the single accent


# ---------------------------------------------------------------------------------------------------------------- setup
def setup(res=(960, 540), spp=16, fps=24):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.resolution_percentage = 100
    sc.cycles.samples = spp; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.04
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    sc.cycles.max_bounces = 10; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 12; sc.cycles.transparent_max_bounces = 12; sc.cycles.volume_bounces = 0
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
    sc.cycles.sample_clamp_indirect = 4.0; sc.cycles.blur_glossy = 1.0
    sc.view_settings.view_transform = 'AgX'
    try:
        sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception:
        pass
    sc.render.fps = fps
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_depth = '8'
    w = bpy.data.worlds.new("void"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs['Color'].default_value = (0, 0, 0, 1)
    STATE.update(mats={}, figs=[], accent=[], ph={})
    return sc


def world(rgb=(0.0, 0.0, 0.0), strength=1.0):
    bg = bpy.context.scene.world.node_tree.nodes["Background"]
    bg.inputs['Color'].default_value = (*rgb, 1); bg.inputs['Strength'].default_value = strength


def world_hdri(aid="dikhololo_night", strength=0.15, rot=0.0, camera_black=True):
    """An HDRI for reflections only (the camera still sees the void when camera_black)."""
    path = ph.hdri(aid, res="1k")
    w = bpy.context.scene.world; N = w.node_tree.nodes; L = w.node_tree.links
    env = N.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(path)
    mp = N.new("ShaderNodeMapping"); tc = N.new("ShaderNodeTexCoord"); mp.inputs['Rotation'].default_value[2] = rot
    L.new(tc.outputs['Generated'], mp.inputs['Vector']); L.new(mp.outputs[0], env.inputs['Vector'])
    bg = N["Background"]; L.new(env.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = strength
    if camera_black:
        lp = N.new("ShaderNodeLightPath"); mix = N.new("ShaderNodeMixShader"); blk = N.new("ShaderNodeBackground")
        blk.inputs['Color'].default_value = (0, 0, 0, 1)
        out = N["World Output"]
        L.new(lp.outputs['Is Camera Ray'], mix.inputs['Fac']); L.new(bg.outputs[0], mix.inputs[1]); L.new(blk.outputs[0], mix.inputs[2])
        L.new(mix.outputs[0], out.inputs['Surface'])


# ---------------------------------------------------------------------------------------------------------------- materials
def mat(name, c, rough=0.6, metal=0.0, coat=0.0, emit=None, estr=0.0, alpha=1.0, sss=0.0, spec=0.5, trans=0.0):
    key = (name, tuple(c), rough, metal, coat, emit, estr, alpha, sss, spec, trans)
    if key in STATE["mats"]:
        return STATE["mats"][key]
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]
    p.inputs['Base Color'].default_value = (*c, 1); p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal; p.inputs['Coat Weight'].default_value = coat
    p.inputs['Specular IOR Level'].default_value = spec
    if emit:
        p.inputs['Emission Color'].default_value = (*emit, 1); p.inputs['Emission Strength'].default_value = estr
    if alpha < 1.0:
        p.inputs['Alpha'].default_value = alpha
    if sss:
        p.inputs['Subsurface Weight'].default_value = sss; p.inputs['Subsurface Radius'].default_value = (0.3, 0.2, 0.15)
        p.inputs['Subsurface Scale'].default_value = 0.02
    if trans:
        p.inputs['Transmission Weight'].default_value = trans
    STATE["mats"][key] = m
    return m


def emission(name, c, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; N.remove(N["Principled BSDF"])
    e = N.new("ShaderNodeEmission"); e.inputs['Color'].default_value = (*c, 1); e.inputs['Strength'].default_value = strength
    m.node_tree.links.new(e.outputs[0], N["Material Output"].inputs['Surface'])
    return m


def glass(name="glass", tint=(0.9, 0.9, 0.88), rough=0.02, ior=1.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]
    p.inputs['Base Color'].default_value = (*tint, 1); p.inputs['Roughness'].default_value = rough
    p.inputs['Transmission Weight'].default_value = 1.0; p.inputs['IOR'].default_value = ior
    return m


def liquid(name="whisky", tint=(0.75, 0.35, 0.08)):
    """Readable liquid: glossy amber with a little transmission and subsurface glow (pure glass-in-glass reads black)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]
    p.inputs['Base Color'].default_value = (*tint, 1); p.inputs['Roughness'].default_value = 0.05
    p.inputs['Transmission Weight'].default_value = 0.35; p.inputs['IOR'].default_value = 1.33
    p.inputs['Subsurface Weight'].default_value = 0.6; p.inputs['Subsurface Radius'].default_value = tint
    p.inputs['Subsurface Scale'].default_value = 0.05
    p.inputs['Emission Color'].default_value = (*tint, 1); p.inputs['Emission Strength'].default_value = 0.15
    return m


def mirror_glass(name="one_way_mirror", refl=0.9, see=0.0):
    """One-way mirror: from the bright room it is a mirror; `see` > 0 lets the camera read through (observer side)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    out = N["Material Output"]; N.remove(N["Principled BSDF"])
    g = N.new("ShaderNodeBsdfGlossy"); g.inputs['Roughness'].default_value = 0.02; g.inputs['Color'].default_value = (refl, refl, refl * 0.97, 1)
    t = N.new("ShaderNodeBsdfTransparent"); t.inputs['Color'].default_value = (0.82, 0.82, 0.78, 1)
    g2 = N.new("ShaderNodeBsdfGlossy"); g2.inputs['Roughness'].default_value = 0.05; g2.inputs['Color'].default_value = (0.12, 0.12, 0.12, 1)
    back = N.new("ShaderNodeAddShader"); L.new(t.outputs[0], back.inputs[0]); L.new(g2.outputs[0], back.inputs[1])
    geo = N.new("ShaderNodeNewGeometry")
    mx = N.new("ShaderNodeMixShader")
    # front (room side): a mirror; back (observer side): dark see-through glass with a faint reflection
    L.new(geo.outputs['Backfacing'], mx.inputs['Fac'])
    L.new(g.outputs[0], mx.inputs[1]); L.new(back.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs['Surface'])
    if see:
        mx2 = N.new("ShaderNodeMixShader"); mx2.inputs['Fac'].default_value = see
        L.new(mx.outputs[0], mx2.inputs[1]); L.new(back.outputs[0], mx2.inputs[2]); L.new(mx2.outputs[0], out.inputs['Surface'])
    return m


def tex_mat(aid, scale=1.0, tint=None, name=None, rough_mul=None):
    """Poly Haven CC0 PBR texture as a material (cached per id/scale/tint)."""
    key = ("tex", aid, scale, tint)
    if key in STATE["mats"]:
        return STATE["mats"][key]
    m = ph.texture(aid, scale=scale, res="1k", name=name or aid, tint=tint)
    STATE["mats"][key] = m
    return m


def paper_mat(name, img_path, rough=0.85, tint=(1, 1, 1)):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; p = N["Principled BSDF"]
    t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(img_path, check_existing=True); t.extension = 'CLIP'
    mul = N.new("ShaderNodeMix"); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1
    L.new(t.outputs['Color'], mul.inputs[6]); mul.inputs[7].default_value = (*tint, 1)
    L.new(mul.outputs[2], p.inputs['Base Color']); p.inputs['Roughness'].default_value = rough
    p.inputs['Specular IOR Level'].default_value = 0.3
    return m


def fade_to_void(mats, center=(0, 0), r0=3.0, r1=5.0):
    """Darken set materials radially away from `center` so the set's edges fall off into black (style v2)."""
    for m_ in mats:
        if m_ is None or not m_.use_nodes:
            continue
        N2 = m_.node_tree.nodes; L2 = m_.node_tree.links; p2 = N2.get("Principled BSDF")
        if p2 is None or N2.get("void_fade"):
            continue
        geo = N2.new("ShaderNodeNewGeometry"); sep = N2.new("ShaderNodeSeparateXYZ"); L2.new(geo.outputs['Position'], sep.inputs[0])
        ax = N2.new("ShaderNodeMath"); ax.operation = 'SUBTRACT'; ax.inputs[1].default_value = center[0]; L2.new(sep.outputs['X'], ax.inputs[0])
        ay = N2.new("ShaderNodeMath"); ay.operation = 'SUBTRACT'; ay.inputs[1].default_value = center[1]; L2.new(sep.outputs['Y'], ay.inputs[0])
        cx = N2.new("ShaderNodeCombineXYZ"); L2.new(ax.outputs[0], cx.inputs[0]); L2.new(ay.outputs[0], cx.inputs[1])
        ln2 = N2.new("ShaderNodeVectorMath"); ln2.operation = 'LENGTH'; L2.new(cx.outputs[0], ln2.inputs[0])
        fr = N2.new("ShaderNodeMapRange"); fr.name = "void_fade"
        fr.inputs['From Min'].default_value = r0; fr.inputs['From Max'].default_value = r1
        fr.inputs['To Min'].default_value = 1.0; fr.inputs['To Max'].default_value = 0.0; fr.interpolation_type = 'SMOOTHSTEP'
        L2.new(ln2.outputs['Value'], fr.inputs['Value'])
        src = p2.inputs['Base Color'].links[0].from_socket if p2.inputs['Base Color'].links else None
        mx2 = N2.new("ShaderNodeMix"); mx2.data_type = 'RGBA'; mx2.blend_type = 'MULTIPLY'; mx2.inputs['Factor'].default_value = 1.0
        if src is not None:
            L2.new(src, mx2.inputs[6])
        else:
            mx2.inputs[6].default_value = p2.inputs['Base Color'].default_value
        L2.new(fr.outputs[0], mx2.inputs[7])
        L2.new(mx2.outputs[2], p2.inputs['Base Color'])
        sp_ = N2.new("ShaderNodeMath"); sp_.operation = 'MULTIPLY'; L2.new(fr.outputs[0], sp_.inputs[0]); sp_.inputs[1].default_value = 0.5
        L2.new(sp_.outputs[0], p2.inputs['Specular IOR Level'])


# ---------------------------------------------------------------------------------------------------------------- geometry
def box(name, c, size, m, rot=(0, 0, 0), bevel=0.0, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c, rotation=rot)
    o = bpy.context.active_object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        b = o.modifiers.new("bev", "BEVEL"); b.width = bevel; b.segments = 3; b.limit_method = 'ANGLE'
    if m is not None:
        o.data.materials.append(m)
    if parent is not None:
        o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o


def cyl(name, p0, p1, r, m, verts=32, caps=True, bevel=0.0):
    p0, p1 = V(p0), V(p1); d = p1 - p0
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d.length, location=(p0 + p1) / 2,
                                        end_fill_type='NGON' if caps else 'NOTHING')
    o = bpy.context.active_object; o.name = name
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    for p in o.data.polygons:
        p.use_smooth = True
    if bevel:
        b = o.modifiers.new("bev", "BEVEL"); b.width = bevel; b.segments = 2; b.limit_method = 'ANGLE'
    if m is not None:
        o.data.materials.append(m)
    return o


def sphere(name, c, r, m, scale=(1, 1, 1), seg=32):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=c, segments=seg, ring_count=seg // 2)
    o = bpy.context.active_object; o.name = name; o.scale = scale
    for p in o.data.polygons:
        p.use_smooth = True
    if m is not None:
        o.data.materials.append(m)
    return o


def lathe(name, profile, m, loc=(0, 0, 0), seg=48, smooth=True):
    """Surface of revolution about Z from a (r, z) profile list (open at both ends unless r=0)."""
    import bmesh
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    rings = []
    for r, z in profile:
        ring = [bm.verts.new((r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), z)) for i in range(seg)]
        rings.append(ring)
    for a, b in zip(rings[:-1], rings[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            try:
                bm.faces.new((a[i], a[j], b[j], b[i]))
            except ValueError:
                pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.location = loc
    for p in me.polygons:
        p.use_smooth = smooth
    if m is not None:
        me.materials.append(m)
    return o


def plane(name, c, size, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=c, rotation=rot)
    o = bpy.context.active_object; o.name = name; o.scale = (size[0], size[1], 1)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if m is not None:
        o.data.materials.append(m)
    return o


def empty(name, loc=(0, 0, 0), rz=0.0):
    o = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler.z = rz
    return o


def group(name, objs, loc=(0, 0, 0), rz=0.0, s=1.0):
    g = empty(name)
    for o in objs:
        if o.parent is None:
            o.parent = g
    g.location = loc; g.rotation_euler.z = rz; g.scale = (s, s, s)
    bpy.context.view_layer.update()
    return g


def solidify(o, t, offset=0.0):
    s = o.modifiers.new("solid", "SOLIDIFY"); s.thickness = t; s.offset = offset
    return o


# ---------------------------------------------------------------------------------------------------------------- Poly Haven
def asset(aid, loc=(0, 0, 0), rz=0.0, height=None, width=None, s=1.0, tint=None, keep=None):
    """Import a Poly Haven CC0 model (2k textures cached), parented to an empty; optional scale to a height/width (m).
    rz in degrees. Returns (root, meshes)."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=ph.fetch_model(aid, res="1k"))
    new = [o for o in bpy.data.objects if o not in before]
    if keep:
        import re as _re
        base = lambda n: _re.sub(r"\.\d{3}$", "", n)
        kill = [o for o in new if o.type == 'MESH' and not any(k == base(o.name) or (k.endswith("*") and o.name.startswith(k[:-1])) for k in keep)]
        for o in kill:
            new.remove(o); bpy.data.objects.remove(o, do_unlink=True)
    root = empty("ph_" + aid)
    for o in new:
        if o.parent is None:
            o.parent = root
    bpy.context.view_layer.update()
    ms = [o for o in new if o.type == 'MESH']
    pts = [o.matrix_world @ V(c) for o in ms for c in o.bound_box]
    lo = V((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = V((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    k = s
    if height:
        k = height / max(hi.z - lo.z, 1e-6)
    elif width:
        k = width / max(hi.x - lo.x, 1e-6)
    # recentre: footprint centre at origin, bottom at z=0
    off = V(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    for o in new:
        if o.parent is root:
            o.location -= off
    root.scale = (k, k, k); root.location = loc; root.rotation_euler.z = math.radians(rz)
    if tint:
        for o in ms:
            for sl in o.material_slots:
                if sl.material and sl.material.use_nodes:
                    p = sl.material.node_tree.nodes.get("Principled BSDF")
                    if p and not p.inputs['Base Color'].links:
                        p.inputs['Base Color'].default_value = (*tint, 1)
    bpy.context.view_layer.update()
    return root, ms


def dims(ms):
    pts = [o.matrix_world @ V(c) for o in ms for c in o.bound_box]
    lo = V((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = V((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


# ---------------------------------------------------------------------------------------------------------------- lights
def area(name, loc, target, size, energy, color=(1, 1, 1), shape='DISK', size_y=None):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.color = color; ld.size = size; ld.shape = shape
    if size_y:
        ld.shape = 'RECTANGLE'; ld.size_y = size_y
    o = bpy.data.objects.new(name, ld); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (V(target) - V(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


def spot(name, loc, target, energy, color=(1, 1, 1), size_deg=30, blend=0.4, radius=0.05):
    ld = bpy.data.lights.new(name, 'SPOT'); ld.energy = energy; ld.color = color
    ld.spot_size = math.radians(size_deg); ld.spot_blend = blend; ld.shadow_soft_size = radius
    o = bpy.data.objects.new(name, ld); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (V(target) - V(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


def point(name, loc, energy, color=(1, 1, 1), radius=0.05):
    ld = bpy.data.lights.new(name, 'POINT'); ld.energy = energy; ld.color = color; ld.shadow_soft_size = radius
    o = bpy.data.objects.new(name, ld); bpy.context.scene.collection.objects.link(o); o.location = loc
    return o


def fig_lights(target, key_from=(-1.6, -2.2, 2.0), rim_from=(1.4, 2.0, 1.8), key=120.0, rim=160.0):
    """Cool key + warm rim, light-linked to the cast only (style v2: the figures pop against the amber world)."""
    figc = bpy.data.collections.get("figures")
    if figc is None:
        return
    t = V(target)
    k = area("fig_key", t + V(key_from), t, 1.6, key, COOL); k.light_linking.receiver_collection = figc
    r = area("fig_rim", t + V(rim_from), t, 0.8, rim, RIM); r.light_linking.receiver_collection = figc
    return k, r


def accent(at, energy=200.0, size_deg=14, offset=(-0.5, -0.9, 1.8), color=(1.0, 0.18, 0.12)):
    at = at.matrix_world.translation.copy() if hasattr(at, "matrix_world") else V(at)
    return spot("accent", at + V(offset), at, energy, color, size_deg)


# ---------------------------------------------------------------------------------------------------------------- camera
def camera(loc, target, lens=35, fstop=None, focus=None, roll=0.0, sensor=36):
    cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    bpy.context.scene.collection.objects.link(cam); bpy.context.scene.camera = cam
    cam.location = loc; cam.data.lens = lens; cam.data.sensor_width = sensor
    q = (V(target) - V(loc)).to_track_quat('-Z', 'Y')
    if roll:
        from mathutils import Quaternion
        q = q @ Quaternion((0, 0, 1), math.radians(roll))
    cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = q
    cam.data.clip_start = 0.02; cam.data.clip_end = 500
    if fstop:
        cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = fstop
        cam.data.dof.focus_distance = focus if focus else (V(target) - V(loc)).length
    return cam


def orbit_cam(target, az_deg, el_deg, dist, lens=35, **kw):
    t = V(target); az, el = math.radians(az_deg), math.radians(el_deg)
    loc = t + V((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el))) * dist
    return camera(loc, t, lens=lens, **kw)


# ---------------------------------------------------------------------------------------------------------------- grade / render
def grade(expo=0.0, vig=0.75, bloom=0.3, contrast=1.1, sat=1.05):
    import grade as G
    sc = bpy.context.scene
    G.add_grade(sc, bloom=bloom, vignette=vig, look="cinematic",
                cine={"exposure": expo, "contrast": contrast, "sat": sat, "knee": 0.6, "span": 1.4})


def commit():
    for p in STATE["figs"]:
        p.commit()


def render(path):
    commit()
    sc = bpy.context.scene
    os.makedirs(os.path.dirname(path), exist_ok=True)
    sc.render.filepath = path; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_depth = '8'
    bpy.ops.render.render(write_still=True)
    return path


def luma(path):
    im = bpy.data.images.load(path, check_existing=False)
    a = np.array(im.pixels[:], dtype=np.float32).reshape(-1, 4)[:, :3]
    bpy.data.images.remove(im)
    y = (0.2126 * a[:, 0] + 0.7152 * a[:, 1] + 0.0722 * a[:, 2]) * 255
    return float(y.mean())


def render_to_luma(path, target=20.0, lo=16.0, hi=26.0, tries=4, max_ev=5.0):
    """Probe at quarter res / 4 spp, trim the view exposure until the mean luma sits in range, then render once.
    House range for Midnight: 16-26 (readable; the P1 Romand board at 12-14 read as black)."""
    sc = bpy.context.scene
    pct, spp = sc.render.resolution_percentage, sc.cycles.samples
    sc.render.resolution_percentage = 25; sc.cycles.samples = 4
    probe = path.replace(".png", "_probe.png")
    for _ in range(tries):
        render(probe); L = luma(probe)
        if lo <= L <= hi:
            break
        sc.view_settings.exposure += max(-3.0, min(3.0, math.log2(target / max(L, 0.15)) * 1.1))
        sc.view_settings.exposure = min(sc.view_settings.exposure, max_ev)
    try:
        os.remove(probe)
    except OSError:
        pass
    sc.render.resolution_percentage = pct; sc.cycles.samples = spp
    render(path); L = luma(path)
    print(f"LUMA {os.path.basename(path)} {L:.1f} (view exposure {sc.view_settings.exposure:+.2f})")
    return L


# ================================================================================================================ the cast
FIGC = "figures"


def _figc():
    c = bpy.data.collections.get(FIGC)
    if c is None:
        c = bpy.data.collections.new(FIGC); bpy.context.scene.collection.children.link(c)
    return c


def clay_skin(name="clay_skin"):
    return mat(name, (0.7, 0.66, 0.6), 0.62, sss=0.15, spec=0.35)


def fabric(name, top, bottom=None, split_attr="zone", rough=0.88, sheen=0.5, weave=900.0, bump=0.15):
    """Plain period fabric: colour `top` (or a two-colour split by a per-vertex 'zone' attribute: 1 = top, 0 = bottom),
    fine weave bump, cloth sheen."""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; p = N["Principled BSDF"]
    if bottom is None:
        p.inputs['Base Color'].default_value = (*top, 1)
    else:
        at = N.new("ShaderNodeAttribute"); at.attribute_name = split_attr
        mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'
        mx.inputs[6].default_value = (*bottom, 1); mx.inputs[7].default_value = (*top, 1)
        L.new(at.outputs['Fac'], mx.inputs['Factor']); L.new(mx.outputs[2], p.inputs['Base Color'])
    tc = N.new("ShaderNodeTexCoord"); wv = N.new("ShaderNodeTexWave"); wv.inputs['Scale'].default_value = weave
    wv.inputs['Distortion'].default_value = 2.0; L.new(tc.outputs['UV'], wv.inputs['Vector'])
    bm = N.new("ShaderNodeBump"); bm.inputs['Strength'].default_value = bump; bm.inputs['Distance'].default_value = 0.0005
    L.new(wv.outputs['Fac'], bm.inputs['Height']); L.new(bm.outputs['Normal'], p.inputs['Normal'])
    p.inputs['Roughness'].default_value = rough; p.inputs['Sheen Weight'].default_value = sheen
    p.inputs['Sheen Tint'].default_value = (1, 1, 1, 1); p.inputs['Specular IOR Level'].default_value = 0.25
    return m


def print_fabric(name, img, scale=9.0, rough=0.85, sheen=0.4):
    """Printed cotton from an image (tiled on the garment UVs)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; p = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs['Scale'].default_value = (scale, scale, scale)
    t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(img, check_existing=True)
    L.new(tc.outputs['UV'], mp.inputs['Vector']); L.new(mp.outputs[0], t.inputs['Vector']); L.new(t.outputs['Color'], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = rough; p.inputs['Sheen Weight'].default_value = sheen
    p.inputs['Specular IOR Level'].default_value = 0.25
    return m


def _zone(o, z_split):
    """Per-vertex attribute 'zone' = 1 above z_split (rest pose), 0 below; smooth over 3 cm."""
    me = o.data
    a = me.attributes.get("zone") or me.attributes.new("zone", 'FLOAT', 'POINT')
    for v in me.vertices:
        a.data[v.index].value = min(1.0, max(0.0, (v.co.z - z_split) / 0.03 + 0.5))


def _taubin(co, nbrs, idx, fixed, iters=60, lam=0.55, mu=-0.57):
    """Taubin smoothing of vertices idx (others fixed): removes features (nose, lips, eye sockets, ears) without
    shrinking the skull."""
    co = co.copy()
    sel = np.array([i for i in idx if i not in fixed])
    for it in range(iters * 2):
        f = lam if it % 2 == 0 else mu
        avg = np.array([co[nbrs[i]].mean(0) for i in sel])
        co[sel] += f * (avg - co[sel])
    return co


class Person:
    """A 1950s figure: MakeHuman CC0 body (rigged), CC0 period wardrobe fitted from the MakeHuman system assets,
    faceless clay head (features smoothed away, house rule), clay hands.

      p = Person("white", sex="m", outfit="suit", hat=True, years=48, weight=0.8)
      p.place((x, y, 0), heading_deg)          # heading 0 = facing +X
    Outfits (men): suit (male_elegantsuit01: jacket, waistcoat, tie), casual (male_casualsuit02 shirt+slacks),
                   work (male_worksuit01). Women: dress (female_elegantsuit01), casual (female_casualsuit01).
    """
    SMOOTH = 600
    MEN = {"suit": "male_elegantsuit01", "shirt": "male_casualsuit02", "work": "male_worksuit01", "casual": "male_casualsuit04"}
    WOMEN = {"dress": "female_elegantsuit01", "casual": "female_casualsuit01", "blouse": "female_casualsuit02"}

    def __init__(self, name, sex="m", outfit="suit", hat=False, years=40, weight=0.5, muscle=0.5, height=0.5,
                 cloth_tint=None, cloth_val=1.0, hair=None, hair_tint=(0.25, 0.2, 0.16), shoes=None, extra=None,
                 colors=None, hat_col=(0.12, 0.11, 0.1), blouse_tex=None):
        g = 1.0 if sex == "m" else 0.0
        self.sex = sex; self.name = name
        self.h = h = H.Human(name, gender=g, years=years, muscle=muscle, weight=weight, height=height, extra=extra,
                             eyebrows=None, eyelashes=None, eyes=False, skin=None)
        h.body.data.materials.clear(); h.body.data.materials.append(clay_skin())
        self._faceless()
        cl = (self.MEN if g else self.WOMEN)[outfit]
        kw = {}
        if cloth_tint:
            kw["tint"] = cloth_tint
        if cloth_val != 1.0:
            kw["val"] = cloth_val
        self.clothes = H.add_asset(h, "clothes", cl, rough=0.85, sheen=0.3, **kw)
        self.shoes = H.add_asset(h, "clothes", shoes or ("shoes01" if g else "shoes02"), rough=0.35, val=0.35 if g else 0.6)
        if sex == "f" and outfit in ("dress",):
            top, bot = colors if colors else ((0.55, 0.5, 0.42), (0.12, 0.12, 0.13))
            hip = h.arm.data.bones["upperleg01.L"].head_local.z
            _zone(self.clothes, hip + 0.08)
            self.clothes.data.materials.clear()
            self.clothes.data.materials.append(print_fabric(name + "_blouse", os.path.join(HERE, "data", "tex", blouse_tex)) if blouse_tex
                                               else fabric(name + "_dress", top, bot))
            sm_ = self.clothes.modifiers.new("soften", "SMOOTH"); sm_.factor = 1.2; sm_.iterations = 12
            self._cut_below(self.clothes, hip + 0.1)
            self.skirt = self._make_skirt(hip, bot)
        elif colors:
            self.clothes.data.materials.clear(); self.clothes.data.materials.append(fabric(name + "_cloth", colors[0]))
        self.hat = None
        if hat:
            self.hat = H.add_asset(h, "clothes", "fedora01", rough=0.8, sheen=0.2, val=0.8)
            self.hat.data.materials.clear(); self.hat.data.materials.append(fabric(name + "_felt", hat_col, rough=0.9, weave=300, bump=0.05))
            hz = max(v.co.z for v in self.hat.data.vertices)
            for v in self.hat.data.vertices:       # sit the crown a touch higher/wider so the egg never pokes through
                v.co.z += 0.014; v.co.x *= 1.03; v.co.y = (v.co.y - self.egg.matrix_world.translation.y) * 1.03 + self.egg.matrix_world.translation.y
        self.hair = None
        if hair:
            self.hair = H.add_asset(h, "hair", hair, tint=hair_tint, rough=0.5)
            self._scalp(hair_tint)
        self._drop_helpers()
        figc = _figc()
        for o in h.parts:
            for c in list(o.users_collection):
                c.objects.unlink(o)
            figc.objects.link(o)
        for c in list(h.arm.users_collection):
            c.objects.unlink(h.arm)
        figc.objects.link(h.arm)
        STATE["figs"].append(self)
        self.M = Matrix.Identity(4)

    def _drop_helpers(self, n_body=13380):
        import bmesh
        me = self.h.body.data; bm = bmesh.new(); bm.from_mesh(me)
        kill = [f for f in bm.faces if any(v.index >= n_body for v in f.verts)]
        bmesh.ops.delete(bm, geom=kill, context='FACES_ONLY'); bm.to_mesh(me); bm.free(); me.update()

    def _cut_below(self, o, z):
        import bmesh
        bm = bmesh.new(); bm.from_mesh(o.data)
        kill = [f for f in bm.faces if max(v.co.z for v in f.verts) < z]
        bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(o.data); bm.free()

    def _make_skirt(self, hip_z, col, hem_below_knee=0.1, flare=1.45):
        """1950s full skirt: a flared, softly pleated tube from the waist to below the knee, fitted to the body's
        cross-sections, skinned from the nearest body vertices with the two legs averaged (so it drapes over the
        lap when she sits and swings as one piece when she walks)."""
        import bmesh
        from mathutils import kdtree
        h = self.h; me = h.body.data
        co = np.array([v.co[:] for v in me.vertices])
        bones_ = h.rig.bones
        armcols = [i for i, b in enumerate(bones_) if any(k in b for k in ("arm", "hand", "wrist", "finger", "metacarpal", "clavicle", "shoulder"))]
        armw = h.W[:len(co)][:, armcols].sum(1)
        torso = co[(armw < 0.2)]
        knee_z = h.arm.data.bones["lowerleg01.L"].head_local.z
        z_top = hip_z + 0.2; z_hem = knee_z - hem_below_knee
        nz, nseg = 22, 72
        bm = bmesh.new(); rings = []
        for j in range(nz + 1):
            t = j / nz; z = z_top + (z_hem - z_top) * t
            zz = max(z, knee_z + 0.12)
            band = torso[(torso[:, 2] > zz - 0.02) & (torso[:, 2] < zz + 0.02)]
            if len(band) < 10:
                band = torso[(torso[:, 2] > hip_z - 0.05) & (torso[:, 2] < hip_z)]
            cx, cy = 0.0, float(band[:, 1].mean())
            rx = float(np.abs(band[:, 0]).max()) + 0.012; ry = float(np.abs(band[:, 1] - cy).max()) + 0.012
            k = 1.0 + (flare - 1.0) * (t ** 1.2) if z < hip_z else 1.0
            ring = []
            for i in range(nseg):
                a = 2 * math.pi * i / nseg
                pleat = 1.0 + 0.025 * t * math.sin(a * 14)
                ring.append(bm.verts.new((cx + math.cos(a) * rx * k * pleat, cy + math.sin(a) * ry * k * pleat, z)))
            rings.append(ring)
        for a_, b_ in zip(rings[:-1], rings[1:]):
            for i in range(nseg):
                bm.faces.new((a_[i], a_[(i + 1) % nseg], b_[(i + 1) % nseg], b_[i]))
        sm = bpy.data.meshes.new(self.name + "_skirt"); bm.to_mesh(sm); bm.free()
        o = bpy.data.objects.new(self.name + "_skirt", sm); bpy.context.collection.objects.link(o)
        for p in sm.polygons:
            p.use_smooth = True
        sm.materials.append(fabric(self.name + "_skirtm", col, rough=0.9, weave=700))
        mk_s = o.modifiers.new("solid", "SOLIDIFY"); mk_s.thickness = 0.006; mk_s.offset = 1.0
        sub = o.modifiers.new("sub", "SUBSURF"); sub.levels = 1; sub.render_levels = 1
        # weights: nearest body vertex (legs averaged L/R), blended with the pelvis toward the waist
        kd = kdtree.KDTree(len(co))
        used = np.zeros(len(co), bool)
        for pl in me.polygons:
            used[list(pl.vertices)] = True
        for i in np.nonzero(used)[0]:
            kd.insert(co[i], int(i))
        kd.balance()
        bones = h.rig.bones
        Wv = np.zeros((len(sm.vertices), len(bones)))
        for v in sm.vertices:
            near = kd.find_n(v.co, 6)
            w = sum(h.W[idx] / (d + 1e-3) for (_, idx, d) in near); w = w / max(w.sum(), 1e-6)
            Wv[v.index] = w
        for j, bn in enumerate(bones):
            if bn.endswith(".L") and bn.replace(".L", ".R") in bones:
                jr = bones.index(bn.replace(".L", ".R"))
                m_ = (Wv[:, j] + Wv[:, jr]) / 2; Wv[:, j] = m_; Wv[:, jr] = m_
        # waist band follows the pelvis more
        pel = [bones.index(b) for b in ("spine05", "root", "pelvis.L", "pelvis.R") if b in bones]
        for v in sm.vertices:
            t = min(1.0, max(0.0, (v.co.z - hip_z) / 0.15))
            if pel and t > 0:
                Wv[v.index] *= (1 - t); Wv[v.index, pel[0]] += t
        h.rig.skin(o, Wv)
        h.parts.append(o)
        return o

    def _skirt_weights(self):
        """Skirt below the hips follows the average of both legs (a seated pencil skirt drapes across the lap instead
        of splitting into trouser legs)."""
        o = self.clothes; me = o.data; za = me.attributes["zone"]
        vg = {g.name: g for g in o.vertex_groups}
        def w(g, i):
            try:
                return g.weight(i)
            except RuntimeError:
                return 0.0
        pairs = [(n, n.replace(".L", ".R")) for n in vg if n.endswith(".L") and any(k in n for k in ("upperleg", "lowerleg", "foot", "toe"))]
        for v in me.vertices:
            if za.data[v.index].value > 0.5:
                continue
            for a, b in pairs:
                if b not in vg:
                    continue
                wa, wb = w(vg[a], v.index), w(vg[b], v.index)
                if wa + wb < 1e-4:
                    continue
                m_ = (wa + wb) / 2
                vg[a].add([v.index], m_, "REPLACE"); vg[b].add([v.index], m_, "REPLACE")

    def _scalp(self, col):
        """Paint the egg's crown in the hair colour so gaps between hair cards never show white clay."""
        e = self.egg; me = e.data
        zs = [v.co.z for v in me.vertices]; ys = [v.co.y for v in me.vertices]
        z0, z1 = min(zs), max(zs); y0, y1 = min(ys), max(ys)
        a = me.attributes.get("scalp") or me.attributes.new("scalp", 'FLOAT', 'POINT')
        for v in me.vertices:
            hz = (v.co.z - z0) / (z1 - z0); fy = (v.co.y - y0) / (y1 - y0)      # fy 0 = face (front, -Y)
            k = min(1.0, max(0.0, (hz - 0.45) / 0.08)) * min(1.0, max(0.0, (fy - 0.15) / 0.1))
            k = max(k, min(1.0, max(0.0, (fy - 0.62) / 0.08)) * min(1.0, max(0.0, (hz - 0.3) / 0.1)))
            a.data[v.index].value = k
        m = bpy.data.materials.new(self.name + "_egg"); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
        p = N["Principled BSDF"]; at = N.new("ShaderNodeAttribute"); at.attribute_name = "scalp"
        mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'
        mx.inputs[6].default_value = (0.7, 0.66, 0.6, 1); mx.inputs[7].default_value = (*[c * 0.55 for c in col], 1)
        L.new(at.outputs['Fac'], mx.inputs['Factor']); L.new(mx.outputs[2], p.inputs['Base Color'])
        p.inputs['Roughness'].default_value = 0.62; p.inputs['Subsurface Weight'].default_value = 0.15
        p.inputs['Subsurface Scale'].default_value = 0.02; p.inputs['Specular IOR Level'].default_value = 0.35
        me.materials.clear(); me.materials.append(m)

    def _faceless(self):
        """House rule: blank egg heads. Remove the head's faces and fit a smooth egg (parented to the head bone)
        to the cranium: no eyes, nose, mouth or ears."""
        import bmesh
        h = self.h; me = h.body.data
        co = np.array([v.co[:] for v in me.vertices])
        bones = h.rig.bones; hb = h.arm.data.bones["head"]
        kids = {hb.name} | {b.name for b in hb.children_recursive}
        cols = [bones.index(b) for b in kids if b in bones]
        wsum = h.W[:len(co)][:, cols].sum(1)
        neck_z = h.arm.data.bones["neck01"].head_local.z + 0.05
        used = np.zeros(len(co), bool)
        for pl in me.polygons:
            used[list(pl.vertices)] = True
        hv = np.nonzero((wsum > 0.5) & used & (co[:, 2] > neck_z))[0]
        hs_wide = set(np.nonzero((wsum > 0.12) & used & (co[:, 2] > neck_z - 0.03))[0].tolist())
        P_ = co[hv]
        cx = 0.0
        lo = P_.min(0); hi = P_.max(0)
        # width without the ears
        core = P_[np.abs(P_[:, 0]) < 0.075]
        zc = (lo[2] + hi[2]) / 2 - 0.004; rz = (hi[2] - lo[2]) / 2 + 0.014
        ys = core[:, 1]; yc = (ys.min() + ys.max()) / 2 + 0.006; ry = (ys.max() - ys.min()) / 2 * 0.97
        rx = min(0.082, (np.percentile(np.abs(core[:, 0]), 99))) * 1.04
        bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
        hs = set(hv.tolist())
        nb_z = h.arm.data.bones['neck01'].head_local.z - 0.015
        kill = [f for f in bm.faces if min(v.co.z for v in f.verts) > nb_z]
        bmesh.ops.delete(bm, geom=kill, context='FACES_ONLY'); bm.to_mesh(me); bm.free(); me.update()
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=1.0, location=(cx, yc, zc))
        e = bpy.context.active_object; e.name = self.name + "_egg"
        for v in e.data.vertices:          # taper the lower half toward the chin: an egg, not a ball
            t = max(0.0, -v.co.z)
            v.co.x *= 1.0 - 0.22 * t ** 1.5; v.co.y *= 1.0 - 0.12 * t ** 1.5
            if v.co.y < 0 and v.co.z < 0:
                v.co.y *= 1.0 + 0.05 * t                                # chin forward a touch
        e.scale = (rx, ry, rz)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        bpy.ops.object.shade_smooth()
        sub = e.modifiers.new("sub", "SUBSURF"); sub.levels = 1; sub.render_levels = 1
        e.data.materials.append(clay_skin())
        mw = e.matrix_world.copy()
        e.parent = h.arm; e.parent_type = 'BONE'; e.parent_bone = "head"
        bpy.context.view_layer.update(); e.matrix_world = mw
        self.egg = e; h.parts.append(e)
        # mannequin neck: a smooth tapered column from inside the collar up into the egg
        nb = h.arm.data.bones['neck01']; n0 = V(nb.head_local); n0.z -= 0.02
        ring = co[(co[:, 2] > nb_z - 0.012) & (co[:, 2] < nb_z + 0.002) & used]
        r0 = float(np.median(np.hypot(ring[:, 0] - ring[:, 0].mean(), ring[:, 1] - ring[:, 1].mean()))) if len(ring) else 0.055
        r0 = max(r0, 0.05)
        n0 = V((float(ring[:, 0].mean()) if len(ring) else 0.0, float(ring[:, 1].mean()) if len(ring) else n0.y, n0.z))
        n1 = V((0.0, yc + 0.02, zc - rz * 0.35))
        nk = lathe(self.name + "_neck", [(r0 * 1.02, 0.0), (r0 * 0.93, 0.35), (r0 * 0.86, 0.7), (r0 * 0.84, 1.0)], clay_skin(), seg=32)
        nk.scale = (1, 1, (n1 - n0).length); nk.location = n0
        nk.rotation_euler = (n1 - n0).to_track_quat('Z', 'Y').to_euler()
        bpy.context.view_layer.update(); mw = nk.matrix_world.copy()
        nk.parent = h.arm; nk.parent_type = 'BONE'; nk.parent_bone = "neck02"
        bpy.context.view_layer.update(); nk.matrix_world = mw
        h.parts.append(nk)

    # ---- placement / pose
    def place(self, loc, heading=0.0):
        """Rig faces -Y at rest; heading in degrees about Z, 0 = facing +X. The rig stays at the origin while it is
        posed (pose targets are converted with local()); commit() moves it into the set before rendering."""
        self.M = Matrix.Translation(V(loc)) @ Matrix.Rotation(math.radians(heading + 90.0), 4, 'Z')
        return self

    def commit(self):
        self.h.arm.matrix_world = self.M; bpy.context.view_layer.update()

    def local(self, w):
        return self.M.inverted() @ V(w)

    def stand(self, weight="L", lean=0.0, twist=0.0, arms=True):
        P.stand(self.h, lean=lean, weight=weight, twist=twist)
        if arms:
            P.arm_down(self.h, "L"); P.arm_down(self.h, "R")
            P.rest_hand(self.h, "L"); P.rest_hand(self.h, "R")
        return self

    def look(self, pitch=0.0, yaw=0.0, tilt=0.0):
        P.head(self.h, pitch, yaw, tilt)
        return self

    def reach(self, side, world_pt, elbow=None, hand_dir=None, out=0.7, back=0.35):
        """Put the wrist at a WORLD point (call after place()/sit()). The elbow pole is in the rig frame: by default
        down, out to the side and a little back (natural; never crossing the body)."""
        if elbow is None:
            elbow = ((out if side == "L" else -out), back, -1.0)
        else:
            elbow = (abs(elbow[0]) * (1 if side == "L" else -1), elbow[1], elbow[2])
        P.hand_reach(self.h, side, self.local(world_pt), elbow, hand_dir)
        return self

    def grip(self, side, amount=1.0):
        P.grip(self.h, side, amount)
        return self

    def walk(self, phase=0.25, stride=None, swing=18):
        if stride is None:
            stride = 11 if self.sex == "f" else 24
        dz = H.pose_walk(self.h, phase, stride, swing)
        self.h.arm.location.z += dz
        return self

    def objects(self):
        return [o for o in self.h.parts if o.type == 'MESH']

    def bounds(self):
        return H.evaluated_bounds(self.objects())


def sit(person, seat_world, facing_deg, feet_fwd=0.42, feet_apart=0.14, lean=6.0, hands="lap", knees_out=0.08):
    """Seat a Person on a real seat surface (world point under the pelvis), facing `facing_deg` (0 = +X)."""
    import sitpose as SP
    s = SP.Seat(person, seat_world, facing_deg)
    h = person.h
    person.M = s.M.copy()
    f = math.radians(facing_deg); fw = V((math.cos(f), math.sin(f), 0)); rt = V((math.sin(f), -math.cos(f), 0))
    sw = V(seat_world)
    ank = 0.085
    feet = {"L": sw + fw * feet_fwd - rt * feet_apart, "R": sw + fw * feet_fwd + rt * feet_apart}
    for k in feet:
        feet[k].z = ank
    s.legs(feet, knees_out=knees_out)
    s.lean(lean)
    if hands == "lap":
        for sd, sg in (("L", -1), ("R", 1)):
            knee = h.bone_tail(f"upperleg02.{sd}")
            hip = h.bone_head(f"upperleg01.{sd}")
            tgt = hip.lerp(knee, 0.62) + V((0.0, 0.0, 0.07))
            P.hand_reach(h, sd, tgt, (0.4 * (-sg), 0.6, -1), None)
            P.rest_hand(h, sd, 30)
    return s


def surface_z(x, y, z_from=3.0, ignore=()):
    """Height of the first surface below (x, y, z_from) (ray cast on the evaluated scene)."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    o = V((x, y, z_from))
    for _ in range(8):
        hit, loc, nrm, idx, ob, mw = bpy.context.scene.ray_cast(dg, o, V((0, 0, -1)))
        if not hit:
            return 0.0
        if ob is not None and any(ob.name.startswith(n) for n in ignore):
            o = loc + V((0, 0, -0.001)); continue
        return loc.z
    return 0.0


def hide(prefixes, render=True):
    for o in bpy.data.objects:
        if o.name.startswith(tuple(prefixes)):
            o.hide_render = render; o.hide_viewport = render
