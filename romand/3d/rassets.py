"""Romand film: detailed real assets (Poly Haven CC0 models, Sketchfab CC-BY buildings) for the v2 storyboard.

Every asset is imported ONCE into a hidden source collection; each placement is a set of linked-duplicate MESH
objects (shared mesh data, so it's cheap and the per-frame clip check sees real meshes) under a group empty.
Materials are "clayified": the texture detail is kept but turned to warm-neutral value only, so the amber light
tints the whole world one colour (STYLE_V2: the world is built in greys, the yellow comes from the light).

    a = ph("dining_table", loc, rz)                  # rz in DEGREES. Poly Haven model, real-world scale
    a = sf("efcc220c...", loc, rz, size=12.0)        # Sketchfab model, scaled so its largest footprint side = size
    a = sf(..., height=7.0)                          # or its height
    box_of(a) -> (lo, hi) world bounds
"""
import os, math
import bpy
from mathutils import Vector, Matrix
import rk

SRC = {}          # key -> (list of source objects (meshes, matrices relative to the asset base), lo, hi)

SF_IDS = dict(
    romand_house="efcc220c62f641d29a1480e8b221c7b3",     # Suburban House (strielecki), CC-BY
    parents_house="ba987b3d4a1e4b96822048f5cc32c4ec",    # Tramain House 1 [France] (Lost_Gecko), CC-BY
    manor="e70c4aebc911429ba9a894b38146892c",            # House (jeandiz), CC-BY
    paris="4b99125447d64031bcd4b18cff451e8d",            # Parisian building diorama (maheylah), CC-BY
    faculty="05d1a493f875482893e6df756420746d",          # Neoclassical Building | Modular (rumesic), CC-BY
    office="b9771e5fed0e4b08abd96fd9aae7d379",           # office building (iagoDev), CC-BY
    institution="52e0cf82ead3489689163dd05b0d8dc4",      # Office Building Environment (amirchyk), CC-BY
)


def _src_coll():
    c = bpy.data.collections.get("_asset_src")
    if c is None:
        c = bpy.data.collections.new("_asset_src")
        bpy.context.scene.collection.children.link(c)
        c.hide_render = True; c.hide_viewport = True
    return c


def clayify(m, k=1.0, lift=0.12, span=0.62):
    """Base colour -> value only (keeps the texture detail), remapped into a warm-neutral grey range."""
    if m is None or not m.use_nodes or m.get("clay"):
        return
    nt = m.node_tree; p = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if p is None:
        return
    bc = p.inputs['Base Color']
    src = bc.links[0].from_socket if bc.links else None
    bw = nt.nodes.new("ShaderNodeRGBToBW")
    if src is not None:
        nt.links.new(src, bw.inputs[0])
    else:
        c = bc.default_value; bw.inputs[0].default_value = (c[0], c[1], c[2], 1)
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs['To Min'].default_value = lift * k; mr.inputs['To Max'].default_value = (lift + span) * k
    nt.links.new(bw.outputs[0], mr.inputs['Value'])
    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
    tint.inputs['Factor'].default_value = 1.0
    nt.links.new(mr.outputs[0], tint.inputs[6]); tint.inputs[7].default_value = (1.0, 0.96, 0.9, 1)
    nt.links.new(tint.outputs[2], bc)
    # no baked emission / colourful sheen from source assets
    if 'Emission Strength' in p.inputs:
        p.inputs['Emission Strength'].default_value = 0.0
    m["clay"] = 1


def _load(key, path, keep=lambda o: True, k=1.0):
    if key in SRC:
        return SRC[key]
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    ms = [o for o in new if o.type == 'MESH' and keep(o)]
    mws = {o: o.matrix_world.copy() for o in ms}
    pts = [mws[o] @ Vector(c) for o in ms for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    base = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    col = _src_coll(); out = []
    for o in ms:
        o.parent = None; o.matrix_world = Matrix.Translation(-base) @ mws[o]
        for u in list(o.users_collection):
            u.objects.unlink(o)
        col.objects.link(o)
        o.hide_render = True; o.visible_camera = False; o.visible_shadow = False   # sources never render or collide
        o.location.z -= 500.0
        for m in o.data.materials:
            clayify(m, k)
        out.append(o)
    for o in new:
        if o not in ms and o.name in bpy.data.objects:
            bpy.data.objects.remove(o)
    SRC[key] = (out, lo - base, hi - base)
    return SRC[key]


def _place(key, name, loc, rz, s):
    objs, lo, hi = SRC[key]
    g = rk.empty(name, loc, rz)
    for o in objs:
        d = bpy.data.objects.new(f"{name}_{o.name[:20]}", o.data)
        bpy.context.scene.collection.objects.link(d)
        d.matrix_world = Matrix.Translation((0, 0, 500.0)) @ o.matrix_basis     # basis: the source has no parent and is current
        d.parent = g
    g.scale = (s, s, s)
    bpy.context.view_layer.update()
    return g


def ph(aid, loc=(0, 0, 0), rz=0.0, scale=1.0, name=None, res="1k", k=1.0, height=None):
    import ph as PH
    _load("ph_" + aid, PH.fetch_model(aid, res), k=k)
    s = scale
    if height:
        _, lo, hi = SRC["ph_" + aid]; s = height / max(hi.z - lo.z, 1e-6)
    return _place("ph_" + aid, name or aid, loc, math.radians(rz), s)


def _not_ground(o):
    """Drop huge flat ground planes that some building models ship with."""
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    dx = max(p.x for p in pts) - min(p.x for p in pts); dy = max(p.y for p in pts) - min(p.y for p in pts)
    dz = max(p.z for p in pts) - min(p.z for p in pts)
    return not (dz < 0.02 * max(dx, dy) and max(dx, dy) > 0)


KEEP = dict(manor=_not_ground, institution=_not_ground, faculty=lambda o: o.name.endswith(".013"))


def sf(key_or_uid, loc=(0, 0, 0), rz=0.0, size=None, height=None, name=None, k=1.0, keep=None):
    import sf as SF
    uid = SF_IDS.get(key_or_uid, key_or_uid)
    keep = keep or KEEP.get(key_or_uid, lambda o: True)
    ck = "sf_" + uid + ("_" + key_or_uid if key_or_uid in KEEP else "")
    _load(ck, SF.fetch(uid), keep=keep, k=k)
    _, lo, hi = SRC[ck]
    s = 1.0
    if size:
        s = size / max(hi.x - lo.x, hi.y - lo.y)
    elif height:
        s = height / max(hi.z - lo.z, 1e-6)
    return _place(ck, name or key_or_uid, loc, math.radians(rz), s)


def box_of(g):
    bpy.context.view_layer.update()
    pts = [c.matrix_world @ Vector(v) for c in g.children_recursive if c.type == 'MESH' for v in c.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


def src_size(key_or_uid):
    k = "sf_" + SF_IDS.get(key_or_uid, key_or_uid) + ("_" + key_or_uid if key_or_uid in KEEP else "")
    if k not in SRC:
        k = "ph_" + key_or_uid
    _, lo, hi = SRC[k]
    return hi - lo
