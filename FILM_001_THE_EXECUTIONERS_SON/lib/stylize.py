"""Turn an MPFB human into a stylised, painted character: graphic materials, sculpted hair/beard shapes."""
import math
import bpy
from mathutils import Vector
from look import toon, flat


def group_bbox(body, group):
    """World-space bounding box of the vertices strongly weighted to a vertex group, measured on the
    final shaped body (shape keys + armature), not the unshaped base mesh."""
    gi = body.vertex_groups[group].index
    masks = [m for m in body.modifiers if m.type == "MASK"]
    for m in masks:                      # keep vertex indices stable while measuring
        m.show_viewport = False
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    be = body.evaluated_get(dg)
    me = be.to_mesh()
    pts = []
    for v in body.data.vertices:
        for g in v.groups:
            if g.group == gi and g.weight > 0.5:
                pts.append(be.matrix_world @ me.vertices[v.index].co)
                break
    be.to_mesh_clear()
    for m in masks:
        m.show_viewport = True
    bpy.context.view_layer.update()
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


def attach(obj, rig, bone):
    """Bind obj to one bone of the rig the same way the body is bound (armature deform, full weight),
    so it follows the head through every pose. Curves are converted to meshes first."""
    bpy.context.view_layer.update()
    if obj.type == "CURVE":
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.convert(target="MESH")
        obj = bpy.context.view_layer.objects.active
    # bake the object transform into the mesh so it sits in world space like the body
    mw = obj.matrix_world.copy()
    obj.data.transform(mw)
    obj.matrix_world.identity()
    vg = obj.vertex_groups.new(name=bone)
    vg.add(list(range(len(obj.data.vertices))), 1.0, "REPLACE")
    m = obj.modifiers.new("Armature", "ARMATURE")
    m.object = rig
    # armature must evaluate before the other modifiers (solidify, subsurf)
    while obj.modifiers.find("Armature") > 0:
        bpy.ops.object.modifier_move_up({"object": obj}, modifier="Armature") if False else obj.modifiers.move(obj.modifiers.find("Armature"), 0)
    return obj


def restyle_materials(body, parts, pal):
    """Replace realistic textures with painted materials."""
    skin = toon(body.name + "_skin", pal["skin"], pal["skin_shadow"], rim=pal.get("rim", (1.0, 0.6, 0.35)),
                rim_amt=0.3, paint=0.08, brush=0.05)
    body.data.materials.clear()
    body.data.materials.append(skin)
    dark = flat(body.name + "_lashes", pal.get("lash", (0.05, 0.03, 0.03)))
    for key in ("eyebrows", "eyelashes"):
        o = parts.get(key)
        if o:
            o.data.materials.clear()
            o.data.materials.append(flat(body.name + "_" + key, pal.get("brow", (0.06, 0.04, 0.04))) if key == "eyebrows" else dark)
    if parts.get("teeth"):
        parts["teeth"].data.materials.clear()
        parts["teeth"].data.materials.append(toon(body.name + "_teeth", (0.78, 0.72, 0.62), (0.3, 0.25, 0.22), rim_amt=0, paint=0))
    if parts.get("tongue"):
        parts["tongue"].data.materials.clear()
        parts["tongue"].data.materials.append(toon(body.name + "_tongue", (0.55, 0.22, 0.22), (0.2, 0.05, 0.06), rim_amt=0, paint=0))
    return skin


def extract_region(body, name, keep, mat, thickness=0.01, offset=0.004, smooth=1):
    """Make a new object from the part of the shaped body surface where keep(co, groups) is true
    (co: world position, groups: {group_name: weight}). Pushed out along normals, given thickness.
    Used for hair, beards and painted caps that must fit the head exactly."""
    import bmesh
    names = {g.index: g.name for g in body.vertex_groups}
    masks = [m for m in body.modifiers if m.type == "MASK"]
    for m in masks:
        m.show_viewport = False
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    be = body.evaluated_get(dg)
    me = be.to_mesh()
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    mw = be.matrix_world
    kill = []
    for v in bm.verts:
        src = body.data.vertices[v.index] if v.index < len(body.data.vertices) else None
        groups = {names[g.group]: g.weight for g in src.groups} if src else {}
        if any(k.startswith("helper") or k.startswith("joint") for k, w in groups.items() if w > 0.5):
            kill.append(v)
            continue
        if not keep(mw @ v.co, groups):
            kill.append(v)
    bmesh.ops.delete(bm, geom=kill, context="VERTS")
    for v in bm.verts:
        v.co = mw @ v.co + v.normal * offset
    nm = bpy.data.meshes.new(name)
    bm.to_mesh(nm)
    bm.free()
    be.to_mesh_clear()
    for m in masks:
        m.show_viewport = True
    o = bpy.data.objects.new(name, nm)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(mat)
    for p in nm.polygons:
        p.use_smooth = True
    sol = o.modifiers.new("thick", "SOLIDIFY")
    sol.thickness = thickness
    sol.offset = 1.0
    if smooth:
        sd = o.modifiers.new("subd", "SUBSURF")
        sd.levels = sd.render_levels = smooth
    return o
