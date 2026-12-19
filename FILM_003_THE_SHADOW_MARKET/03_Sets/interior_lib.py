"""Shared helpers for VEYR interior sets (shadow_market.py, apartment.py).
Stylised figures, 2D black shadow cut-outs, collection instancing, per-shot camera rigs."""
import math, random
import bpy
from mathutils import Vector
from setlib import box, cyl, sphere, torus, mat, aim, render

R = math.radians


def new_coll(name, hide=True):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    if hide: _exclude(c)
    return c


def _exclude(c):
    """Keep a source collection out of the scene but renderable through collection instances."""
    lc = bpy.context.view_layer.layer_collection.children.get(c.name)
    if lc: lc.exclude = True


def move_to(objs, coll):
    for o in objs:
        for c in list(o.users_collection): c.objects.unlink(o)
        coll.objects.link(o)


def instance(coll, loc, rot_z=0.0, scale=1.0, name=None):
    e = bpy.data.objects.new(name or ("I_" + coll.name), None)
    e.instance_type = "COLLECTION"; e.instance_collection = coll
    e.location = loc; e.rotation_euler = (0, 0, rot_z); e.scale = (scale,) * 3
    bpy.context.scene.collection.objects.link(e)
    return e


def figure(name, loc, h=1.7, cloth=None, skin=None, hunch=0.0, rot_z=0.0, shawl=None, child=False):
    """Stylised Arcane-ish figure built from tapered primitives, grouped under an empty.
    hunch: forward lean in radians (desperate queue). Returns root empty."""
    cloth = cloth or mat(name + "_cl", (0.08, 0.07, 0.09), rough=0.9)
    skin = skin or mat(name + "_sk", (0.55, 0.38, 0.3), rough=0.6)
    s = h / 1.7
    parts = []
    # long coat / skirt: tapered cone
    import bmesh
    def cone(nm, z, r1, r2, d, m):
        o = cyl(nm, (0, 0, z), 1, d, m, verts=14)
        me = o.data
        for v in me.vertices:
            k = (v.co.z / d) + 0.5
            f = r1 + (r2 - r1) * k
            v.co.x *= f; v.co.y *= f * 0.75
        return o
    parts.append(cone(name + "_coat", 0.55 * s, 0.30 * s, 0.17 * s, 1.1 * s, cloth))
    parts.append(cone(name + "_torso", 1.2 * s, 0.19 * s, 0.22 * s, 0.35 * s, shawl or cloth))
    parts.append(sphere(name + "_head", (0, 0.02 * s, 1.52 * s), 0.11 * s, skin, (0.9, 1.0, 1.15)))
    parts.append(sphere(name + "_hair", (0, 0.05 * s, 1.56 * s), 0.115 * s, mat(name + "_hr", (0.03, 0.025, 0.03), rough=0.8), (0.95, 1.0, 1.0)))
    for sd in (-1, 1):
        a = cyl(name + f"_arm{sd}", (0.2 * s * sd, -0.04 * s, 1.05 * s), 0.05 * s, 0.6 * s, cloth, rot=(R(-12), R(8 * sd), 0), verts=8)
        parts.append(a)
        parts.append(sphere(name + f"_hand{sd}", (0.23 * s * sd, -0.1 * s, 0.74 * s), 0.045 * s, skin))
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root)
    for p in parts: p.parent = root
    root.location = loc; root.rotation_euler = (hunch, 0, rot_z)
    return root


def shadow_cutout(name, loc, h, m, rot=(R(90), 0, 0), pose="stand", stretch=1.0):
    """Flat black 2D shadow silhouette (the film's hand-drawn shadows), on a wall."""
    import bmesh
    bm = bmesh.new()
    def ell(cx, cy, rx, ry, segs=24):
        vs = [bm.verts.new((cx + rx * math.cos(2 * math.pi * i / segs), cy + ry * math.sin(2 * math.pi * i / segs), 0)) for i in range(segs)]
        bm.faces.new(vs)
    s = h
    if pose == "embrace":   # two figures merged, heads together
        for dx, hh in ((-0.16, 1.0), (0.16, 0.72)):
            ell(dx * s, 0.33 * s * hh, 0.17 * s * hh, 0.34 * s * hh)
            ell(dx * s * 0.8, 0.74 * s * hh, 0.075 * s * hh, 0.09 * s * hh)
        ell(0, 0.42 * s, 0.32 * s, 0.12 * s)   # arms wrapped
    elif pose == "tear":     # stretching, tearing upward
        ell(0, 0.3 * s, 0.16 * s, 0.33 * s)
        ell(0.05 * s, 0.75 * s, 0.07 * s, 0.09 * s)
        ell(-0.18 * s, 0.75 * s, 0.04 * s, 0.25 * s)
        ell(0.24 * s, 0.8 * s, 0.04 * s, 0.25 * s)
        for k in range(5):
            ell(0.03 * s * k, (0.95 + 0.12 * k) * s, (0.06 - 0.01 * k) * s, 0.06 * s)
    else:
        ell(0, 0.33 * s, 0.16 * s, 0.34 * s)
        ell(0, 0.76 * s, 0.075 * s, 0.09 * s)
        ell(-0.17 * s, 0.4 * s, 0.035 * s, 0.22 * s); ell(0.17 * s, 0.4 * s, 0.035 * s, 0.22 * s)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot; o.scale = (1, stretch, 1)
    me.materials.append(m)
    return o


def shadow_mat(amber=(1.0, 0.45, 0.1), edge=0.0):
    """Pure black shadow; optional amber Fresnel-ish edge glow."""
    return mat("ShadowInk", (0.0, 0.0, 0.0), rough=1.0)


def add_cam(name, loc, target, lens, fstop=0.0, focus=None, shift=(0, 0)):
    d = bpy.data.cameras.new(name); d.lens = lens; d.clip_end = 500; d.clip_start = 0.02
    d.shift_x, d.shift_y = shift
    o = bpy.data.objects.new(name, d); o.location = loc
    bpy.context.scene.collection.objects.link(o); aim(o, target)
    if fstop:
        d.dof.use_dof = True; d.dof.aperture_fstop = fstop
        d.dof.focus_distance = focus or (Vector(target) - Vector(loc)).length
    return o


def render_shots(cams, outdir, prefix, only=None, show=None):
    """cams: dict shot_id -> camera obj. show: dict shot_id -> list of objects only visible in that shot."""
    import os, time
    sc = bpy.context.scene
    try: bpy.context.preferences.system.gl_texture_limit = "CLAMP_1024"   # memory on the shared render box
    except Exception: pass
    allshow = {o for v in (show or {}).values() for o in v}
    for sid, cam in cams.items():
        if only and sid not in only: continue
        for o in allshow: o.hide_render = True
        for o in (show or {}).get(sid, []): o.hide_render = False
        sc.camera = cam
        t = time.time()
        render(os.path.join(outdir, f"{prefix}_{sid}.png"))
        print(f"RENDERED {prefix}_{sid} {time.time() - t:.1f}s", flush=True)

GOLD = (1.0, 0.62, 0.22)

# copied from build_sets.py (not importable without side effects)
def lantern_simple(name, loc, s, glow=GOLD, emit=12, shadow=False):
    brass = mat(name + "_brass", (0.55, 0.36, 0.12), rough=0.35, metal=1.0)
    glass = mat(name + "_glass", glow, emit=emit, alpha=0.9)
    cyl(name + "_cap", (loc[0], loc[1], loc[2] + 0.55 * s), 0.3 * s, 0.1 * s, brass, verts=12)
    cyl(name + "_base", (loc[0], loc[1], loc[2] - 0.5 * s), 0.32 * s, 0.08 * s, brass, verts=12)
    g = cyl(name + "_glass", loc, 0.25 * s, 1.0 * s, glass, verts=12)
    torus(name + "_ring", (loc[0], loc[1], loc[2] + 0.7 * s), 0.1 * s, 0.02 * s, brass, rot=(R(90), 0, 0))
    for k in range(4):
        a = k * math.pi / 2 + 0.4
        cyl(name + f"_bar{k}", (loc[0] + math.cos(a) * 0.26 * s, loc[1] + math.sin(a) * 0.26 * s, loc[2]), 0.015 * s, 1.05 * s, brass, verts=6)
    if shadow:   # trapped shadow: black writhing shape inside
        sh = sphere(name + "_shadow", (loc[0], loc[1], loc[2] - 0.05 * s), 0.14 * s, mat("trapped_shadow", (0, 0, 0), rough=1), (0.8, 0.8, 1.7))
        d = sh.modifiers.new("disp", "DISPLACE"); tx = bpy.data.textures.new("shnoise", "CLOUDS"); tx.noise_scale = 0.3; d.texture = tx; d.strength = 0.08 * s
    return g



# ---------------------------------------------------------------- real rigged cast (02_Characters/final)
import os as _os
CHAR_DIR = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), "02_Characters", "final")
_CAST = {}


def _bone_try(rig, bone, probe, score, deg):
    """Rotate pose bone about whichever local axis/sign gives the best score(probe world pos)."""
    pb = rig.pose.bones[bone]; pb.rotation_mode = "XYZ"
    best = None
    for i in range(3):
        for s in (1, -1):
            pb.rotation_euler = (0, 0, 0); pb.rotation_euler[i] = s * math.radians(deg)
            bpy.context.view_layer.update()
            v = score(rig.matrix_world @ rig.pose.bones[probe].head)
            if best is None or v > best[0]: best = (v, i, s)
    pb.rotation_euler = (0, 0, 0); pb.rotation_euler[best[1]] = best[2] * math.radians(deg)
    bpy.context.view_layer.update()


def load_cast(name, pose="stand", hunch=12):
    """Append 02_Characters/final/<name>.blend once per (name, pose), pose it (arms down, hunched),
    hide the source collection and return it for collection instancing. Characters face +X."""
    key = (name, pose)
    if key in _CAST: return _CAST[key]
    path = _os.path.join(CHAR_DIR, name + ".blend")
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.collections = [c for c in src.collections]
    top = dst.collections[0]
    c = bpy.data.collections.new(f"CAST_{name}_{pose}")
    bpy.context.scene.collection.children.link(c)
    for coll in dst.collections:
        for o in coll.objects:
            if o.name not in c.objects: c.objects.link(o)
    rig = next(o for o in c.objects if o.type == "ARMATURE")
    if name not in ("mara", "elias", "merchant"):   # memory/speed: crowd extras are small on screen
        for o in c.objects:
            if o.type == "MESH":
                dm = o.modifiers.new("crowd_lod", "DECIMATE"); dm.ratio = 0.2
    for o in c.objects:   # memory: shrink textures of appended cast (crowd renders small)
        if o.type != "MESH": continue
        for sl in o.material_slots:
            if not sl.material or not sl.material.node_tree: continue
            for n in sl.material.node_tree.nodes:
                im = getattr(n, "image", None)
                if im and im.size[0] > 1024 and not im.get("_shrunk"):
                    im.scale(1024, 1024); im["_shrunk"] = 1
    bpy.context.view_layer.update()
    for sd in ("L", "R"):    # arms down at the sides
        _bone_try(rig, f"upper_arm.{sd}", f"hand.{sd}", lambda p: -p.z, 84)
        _bone_try(rig, f"forearm.{sd}", f"hand.{sd}", lambda p: p.x, 15)
    if hunch:
        _bone_try(rig, "spine", "head", lambda p: p.x, hunch * 0.6)
        _bone_try(rig, "neck", "head", lambda p: p.x - 0.0, hunch)
    if "face" in rig.pose.bones and name != "merchant":   # grim market: sullen / fearful faces
        fb = rig.pose.bones["face"]
        for k, v in (("smile", 0.0), ("sad", 0.9), ("brows_down", 0.6), ("jaw_open", 0.0)):
            if k in fb.keys(): fb[k] = v
        rig.update_tag()
    _exclude(c)
    _CAST[key] = c
    return c


def person(name, loc, face_deg, scale=1.0, pose="stand", hunch=12, label=None):
    """Instance a posed cast member. face_deg: world heading (0 = +X, 90 = +Y)."""
    hunch = 0 if name in ("mara", "elias", "merchant") else 30   # one grim posed copy per character (memory)
    c = load_cast(name, pose, hunch)
    return instance(c, loc, rot_z=math.radians(face_deg), scale=scale, name=label or f"P_{name}")


CROWD = ["crowd_a", "crowd_b", "crowd_c", "crowd_d", "pedestrian", "baker", "butcher", "waiter"]


def ghost_mat():
    """Trapped shadow: faded translucent dark human, wispy smoky edges, faint amber glow through it."""
    m = bpy.data.materials.get("GhostShadow")
    if m: return m
    m = bpy.data.materials.new("GhostShadow"); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links
    n.remove(n["Principled BSDF"]); out = n["Material Output"]
    tc = n.new("ShaderNodeTexCoord")
    nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 14; nz.inputs["Distortion"].default_value = 2.5
    l.new(tc.outputs["Object"], nz.inputs["Vector"])
    lw = n.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.45
    # alpha: dense core, edges dissolve into smoke
    core = n.new("ShaderNodeMath"); core.operation = "SUBTRACT"; core.inputs[0].default_value = 1.0
    l.new(lw.outputs["Facing"], core.inputs[1])
    wisp = n.new("ShaderNodeMath"); wisp.operation = "MULTIPLY"; l.new(core.outputs[0], wisp.inputs[0]); l.new(nz.outputs["Fac"], wisp.inputs[1])
    a = n.new("ShaderNodeMapRange"); a.inputs["From Min"].default_value = 0.05; a.inputs["From Max"].default_value = 0.45
    a.inputs["To Min"].default_value = 0.0; a.inputs["To Max"].default_value = 0.82
    l.new(wisp.outputs[0], a.inputs["Value"])
    em = n.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (1.0, 0.45, 0.1, 1)
    es = n.new("ShaderNodeMath"); es.operation = "MULTIPLY"; es.inputs[1].default_value = 2.5
    l.new(lw.outputs["Facing"], es.inputs[0]); l.new(es.outputs[0], em.inputs["Strength"])
    dark = n.new("ShaderNodeBsdfDiffuse"); dark.inputs["Color"].default_value = (0.0, 0.0, 0.0, 1)
    add = n.new("ShaderNodeAddShader"); l.new(dark.outputs[0], add.inputs[0]); l.new(em.outputs[0], add.inputs[1])
    tr = n.new("ShaderNodeBsdfTransparent")
    mix = n.new("ShaderNodeMixShader"); l.new(a.outputs["Result"], mix.inputs[0])
    l.new(tr.outputs[0], mix.inputs[1]); l.new(add.outputs[0], mix.inputs[2])
    l.new(mix.outputs[0], out.inputs["Surface"])
    try: m.surface_render_method = "BLENDED"
    except Exception: pass
    return m


def ghost(name, loc, face_deg, scale=1.0, pose="ghost", label=None, flat=None):
    """Instance a real posed cast mesh rendered as a translucent ghost shadow.
    flat: squash depth (for a shadow thrown on a wall), e.g. 0.08."""
    key = (name, pose)
    fresh = key not in _CAST
    c = load_cast(name, pose, 25)
    if fresh:
        gm = ghost_mat()
        for o in c.objects:
            if o.type == "MESH":
                o.data = o.data.copy()
                o.data.materials.clear(); o.data.materials.append(gm)
                for md in o.modifiers:
                    if md.type == "DECIMATE": md.ratio = 0.1
    e = instance(c, loc, rot_z=math.radians(face_deg), scale=scale, name=label or f"G_{name}")
    if flat: e.scale.x = scale * flat
    return e
