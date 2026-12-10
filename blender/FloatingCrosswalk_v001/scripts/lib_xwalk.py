# FloatingCrosswalk v001: the anamorphic crosswalk.
# Every painted shape is the ground projection (rays from the design eye E) of one face of a virtual block that stands on
# the road. The white top of each virtual block projects exactly onto an ordinary white stripe; the dark shapes are the
# projected front face, the visible side face and the cast shadow. Seen from E the paint is pixel-identical to real blocks.
import bpy, bmesh, math
from mathutils import Vector

def proj(E, P):
    """project world point P onto z=0 along the ray from E"""
    if P.z < 1e-6: return Vector((P.x, P.y, 0.0))
    t = E.z / (E.z - P.z)
    return Vector((E.x + (P.x - E.x) * t, E.y + (P.y - E.y) * t, 0.0))

def virtual_blocks(E, yc):
    """for every stripe: the virtual block whose top projects onto the stripe rectangle"""
    out = []
    y0, y1 = yc - STRIPE_L / 2, yc + STRIPE_L / 2
    k = (E.z - BLOCK_H) / E.z
    for x0 in STRIPE_X:
        x1 = x0 + STRIPE_W
        top = []
        for (x, y) in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):     # near-left, near-right, far-right, far-left
            g = Vector((x, y, 0))
            v = Vector((E.x + (g.x - E.x) * k, E.y + (g.y - E.y) * k, BLOCK_H))
            top.append(v)
        bot = [Vector((v.x, v.y, 0.0)) for v in top]
        out.append((top, bot, (x0, x1, y0, y1)))
    return out

def hull2d(pts):
    pts = sorted(set((round(p.x, 6), round(p.y, 6)) for p in pts))
    if len(pts) < 3: return [Vector((x, y, 0)) for x, y in pts]
    def cr(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return [Vector((x, y, 0)) for x, y in lo[:-1] + up[:-1]]

def shapes(E, yc):
    """list of (kind, stripe_index, [ground points]) in paint order (bottom layer first)"""
    S = []
    blocks = virtual_blocks(E, yc)
    for i, (top, bot, rect) in enumerate(blocks):                    # cast shadows (bottom layer)
        sh = [bot[j] for j in range(4)] + [v + SUN_DIR * (v.z / -SUN_DIR.z) for v in top]
        S.append(("shadow", i, hull2d([Vector((p.x, p.y, 0)) for p in sh])))
    order = sorted(range(len(blocks)), key=lambda i: -abs((blocks[i][2][0] + blocks[i][2][1]) / 2 - E.x))
    for i in order:                                                  # side faces visible from E (farther blocks first)
        top, bot, (x0, x1, y0, y1) = blocks[i]
        if E.x > top[1].x:   # right (+x) face visible: near-right, far-right
            S.append(("side", i, [bot[1], bot[2], proj(E, top[2]), proj(E, top[1])]))
        elif E.x < top[0].x:
            S.append(("side", i, [bot[3], bot[0], proj(E, top[0]), proj(E, top[3])]))
    for i in order:                                                  # front faces (facing the driver)
        top, bot, rect = blocks[i]
        S.append(("front", i, [bot[0], bot[1], proj(E, top[1]), proj(E, top[0])]))
    for i, (top, bot, (x0, x1, y0, y1)) in enumerate(blocks):        # the ordinary white stripes (tops)
        S.append(("top", i, [Vector((x0, y0, 0)), Vector((x1, y0, 0)), Vector((x1, y1, 0)), Vector((x0, y1, 0))]))
    return S

PAINT = {"top": (0.88, 0.88, 0.86), "front": (0.006, 0.006, 0.007), "side": (0.018, 0.018, 0.02), "shadow": (0.002, 0.002, 0.0025)}

def paint_mat(kind, reveal=False):
    nm = "Paint_" + kind + ("_rev" if reveal else "")
    m = bpy.data.materials.get(nm)
    if m: return m
    m = bpy.data.materials.new(nm); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*PAINT[kind], 1); p.inputs["Roughness"].default_value = 0.9
    p.inputs["Specular IOR Level"].default_value = 0.0 if kind != "top" else 0.15
    if reveal:
        # painted where the vertex coordinate 'u' (0 at the start of the stroke, 1 at the end) is below the object's 'prog'
        at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_type = 'GEOMETRY'; at.attribute_name = "u"
        pr = nt.nodes.new("ShaderNodeAttribute"); pr.attribute_type = 'OBJECT'; pr.attribute_name = "prog"
        lt = nt.nodes.new("ShaderNodeMath"); lt.operation = 'LESS_THAN'
        nt.links.new(at.outputs["Fac"], lt.inputs[0]); nt.links.new(pr.outputs["Fac"], lt.inputs[1])
        tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
        out = nt.nodes["Material Output"]
        nt.links.new(lt.outputs[0], mx.inputs["Fac"]); nt.links.new(tr.outputs["BSDF"], mx.inputs[1]); nt.links.new(p.outputs["BSDF"], mx.inputs[2])
        nt.links.new(mx.outputs["Shader"], out.inputs["Surface"])
    return m

LAYER_Z = {"shadow": 0.0030, "side": 0.0036, "front": 0.0042, "top": 0.0048}

def build_crosswalk(name, E, yc, reveal_dir=None):
    """one object per painted shape. reveal_dir: None (fully painted) or a ground Vector: the paint stroke direction
    (u = 0 at the start of the stroke along that direction, 1 at the end)."""
    objs = []
    c = coll(name)
    for k, (kind, i, pts) in enumerate(shapes(E, yc)):
        if len(pts) < 3: continue
        z = LAYER_Z[kind] + 0.00004 * k
        me = bpy.data.meshes.new("%s_%s_%d" % (name, kind, i))
        bm = bmesh.new(); vs = [bm.verts.new((p.x, p.y, z)) for p in pts]
        try: f = bm.faces.new(vs)
        except ValueError: bm.free(); continue
        bmesh.ops.recalc_face_normals(bm, faces=[f])
        if f.normal.z < 0: f.normal_flip()
        # subdivide so the reveal attribute interpolates nicely
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=6, use_grid_fill=True)
        bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(me.name, me); c.objects.link(o)
        me.materials.append(paint_mat(kind, reveal=reveal_dir is not None))
        if reveal_dir is not None:
            d = Vector(reveal_dir[kind] if isinstance(reveal_dir, dict) else reveal_dir).normalized()
            ds = [v.co.to_2d().dot(d.to_2d()) for v in me.vertices]; lo, hi = min(ds), max(ds)
            at = me.attributes.new("u", 'FLOAT', 'POINT')
            for j, dv in enumerate(ds): at.data[j].value = (dv - lo) / max(1e-6, hi - lo)
            o["prog"] = 1.0
            o["kind"] = kind; o["stripe"] = i
        objs.append(o)
    return objs
