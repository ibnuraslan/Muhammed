"""Tri-State film: core 3D kit (Seldom style v2).

Builds on the working pipelines of earlier films (no assets are re-created by hand where a real one exists):
  * antwerp_heist/3d/lib (branch claude/antwerp-heist): MakeHuman CC0 people with real 2000s clothes, natural standing /
    seated / walking poses (acts.Stand / acts.Seated), BVH clip check, Poly Haven loader (ph), grade.
  * romand/3d/rk.py (branch claude/romand-film): the style-v2 amber look (overhead fill + low moon, cool key + warm rim
    light-linked to the figures), luma probe.
Style v2: the people are FACELESS pale-clay mannequins (blank egg heads, no eyes, no hair) wearing natural clothes in
pale-clay tones; the world is lit amber-gold and falls off to black; one accent.

    export ANTWERP3D=<checkout of claude/antwerp-heist>/antwerp_heist/3d   (or SCRATCH=<dir holding wt_antwerp/>)
"""
import os, sys, math, random
E = os.environ.get
HERE = os.path.dirname(os.path.abspath(__file__))
SCR = E("SCRATCH", "")
ANT = E("ANTWERP3D", os.path.join(SCR, "wt_antwerp", "antwerp_heist", "3d"))
for p in (os.path.join(ANT, "lib"), os.path.join(ANT, "scenes"), HERE):
    if p not in sys.path:
        sys.path.insert(0, p)
# MPFB skin masks are only used by the realistic skin we replace with clay: give the loader blank masks.
_MASKS = os.path.expanduser("~/.config/blender/5.2/extensions/user_default/mpfb/data/textures")
if not os.path.exists(os.path.join(_MASKS, "mpfb_lips.jpg")):
    os.makedirs(_MASKS, exist_ok=True)
    from PIL import Image
    for n in ("mpfb_lips", "mpfb_ears", "mpfb_fingernails", "mpfb_eyebrows", "mpfb_scalp"):
        Image.new("RGB", (64, 64)).save(os.path.join(_MASKS, n + ".jpg"))
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix, Euler
import common as C          # antwerp scenes/common.py: render_setup, camera
import ph                   # Poly Haven CC0 loader (models / textures / hdris), cached under antwerp 3d/assets/polyhaven
import deveau as D
import modern as MD
import acts as AC
import poses as PO
import human as HU


def H_to_bl(hc):
    return HU.to_bl(hc)

V = Vector
AMBER = (1.0, 0.5, 0.1)
GOLD = (1.0, 0.75, 0.3)
YEL = (0.78, 1.0, 0.0)
COOL = (0.92, 0.96, 1.0)
WARM_RIM = (1.0, 0.55, 0.12)
RED = (0.75, 0.02, 0.02)
ST = dict(figs=[], mats={}, tex={})


# ============================================================================ setup / render
def setup(res=(960, 540), spp=12, fps=24):
    C.reset()
    sc = C.render_setup(samples=spp, noise=0.05, bounces=4, res=res)
    sc.render.resolution_percentage = 100; sc.cycles.samples = spp
    sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3
    sc.cycles.transparent_max_bounces = 8; sc.cycles.sample_clamp_indirect = 4.0
    sc.render.fps = fps
    w = bpy.data.worlds.new("void"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs['Color'].default_value = (0, 0, 0, 1)
    ST.update(figs=[], mats={}, tex={})
    return sc


def world(rgb=(0, 0, 0), strength=1.0):
    bg = bpy.context.scene.world.node_tree.nodes["Background"]
    bg.inputs['Color'].default_value = (*rgb, 1); bg.inputs['Strength'].default_value = strength


def camera(loc, target, lens=35, fstop=None, focus=None, roll=0.0):
    cam = C.camera(V(loc), V(target), lens=lens, roll=roll)
    if fstop:
        cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = fstop
        cam.data.dof.focus_distance = focus if focus else (V(target) - V(loc)).length
    return cam


def grade(expo=0.0, vig=0.8, bloom=0.25, contrast=1.12, sat=1.05, fog=None):
    """House grade (antwerp lib/grade.py, cinematic) + optional depth fog from the mist pass (no volumes):
    fog=dict(start=m, depth=m, amount=0..1, color=(r,g,b)) - layers forests and yards into the dark."""
    import grade as G
    sc = bpy.context.scene
    nt = G.add_grade(sc, bloom=bloom, vignette=vig, look="cinematic",
                     cine={"exposure": expo, "contrast": contrast, "sat": sat, "knee": 0.6, "span": 1.4})
    if fog:
        vl = sc.view_layers[0]; vl.use_pass_mist = True
        ms = sc.world.mist_settings; ms.start = fog.get("start", 6.0); ms.depth = fog.get("depth", 40.0); ms.falloff = 'QUADRATIC'
        rl = [n for n in nt.nodes if n.bl_idname == "CompositorNodeRLayers"][0]
        lk = [l for l in nt.links if l.from_node == rl and l.from_socket.name == "Image"][0]
        dst = lk.to_socket; nt.links.remove(lk)
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MIX'
        mul = nt.nodes.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = fog.get("amount", 0.6)
        nt.links.new(rl.outputs["Mist"], mul.inputs[0]); nt.links.new(mul.outputs[0], mx.inputs['Factor'])
        nt.links.new(rl.outputs["Image"], mx.inputs[6]); mx.inputs[7].default_value = (*fog.get("color", (0.09, 0.05, 0.015)), 1)
        nt.links.new(mx.outputs[2], dst)
    return nt


def render(path):
    sc = bpy.context.scene
    os.makedirs(os.path.dirname(path), exist_ok=True)
    sc.render.filepath = path; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_depth = '8'
    bpy.ops.render.render(write_still=True)
    return path


def luma(path):
    from PIL import Image
    a = np.asarray(Image.open(path).convert("RGB"), dtype=np.float32)
    return float((0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]).mean())


def render_to_luma(path, target=16.0, lo=13.0, hi=20.0, tries=4):
    """Probe at quarter res / 4 spp, trim the view exposure so the mean luma lands in range, then render once."""
    sc = bpy.context.scene
    pct, spp = sc.render.resolution_percentage, sc.cycles.samples
    sc.render.resolution_percentage = 25; sc.cycles.samples = 4
    probe = path.replace(".png", "_probe.png")
    for _ in range(tries):
        render(probe); L = luma(probe)
        if lo <= L <= hi:
            break
        sc.view_settings.exposure += max(-3.0, min(3.0, math.log2(target / max(L, 0.2)) * 1.1))
    try:
        os.remove(probe)
    except OSError:
        pass
    sc.render.resolution_percentage = pct; sc.cycles.samples = spp
    render(path); L = luma(path)
    if not (lo - 2 <= L <= hi + 2):            # the quarter-res probe misjudged: one corrective full render
        sc.view_settings.exposure += max(-2.0, min(2.0, math.log2(target / max(L, 0.2)) * 0.9))
        render(path); L = luma(path)
    print(f"LUMA {os.path.basename(path)} {L:.1f} (view exposure {sc.view_settings.exposure:+.2f})")
    return L


# ============================================================================ materials
def mat(name, c, rough=0.6, metal=0.0, coat=0.0, emit=None, estr=0.0, alpha=1.0, trans=0.0):
    key = (name, tuple(c), rough, metal, coat, emit, estr, alpha, trans)
    if key in ST["mats"]:
        return ST["mats"][key]
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]
    p.inputs['Base Color'].default_value = (*c, 1); p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal; p.inputs['Coat Weight'].default_value = coat
    if emit:
        p.inputs['Emission Color'].default_value = (*emit, 1); p.inputs['Emission Strength'].default_value = estr
    if alpha < 1.0:
        p.inputs['Alpha'].default_value = alpha
    if trans:
        p.inputs['Transmission Weight'].default_value = trans
    ST["mats"][key] = m
    return m


def emission(name, c, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; N.remove(N["Principled BSDF"])
    e = N.new("ShaderNodeEmission"); e.inputs['Color'].default_value = (*c, 1); e.inputs['Strength'].default_value = strength
    m.node_tree.links.new(e.outputs[0], N["Material Output"].inputs['Surface'])
    return m


def tex(aid, scale=1.0, tint=None, name=None, res="2k"):
    """A Poly Haven PBR material (cached per id/scale/tint)."""
    key = (aid, scale, tint, name)
    if key not in ST["tex"]:
        ST["tex"][key] = ph.texture(aid, scale=scale, res=res, name=name or aid, tint=tint)
    return ST["tex"][key]


def glass(tint=(0.55, 0.55, 0.5), rough=0.04):
    return mat("glass", tint, rough, trans=1.0)


# ============================================================================ geometry helpers
def link(o):
    bpy.context.scene.collection.objects.link(o)
    return o


def box(name, c, size, m, rot=(0, 0, 0), bevel=0.0, uv=True):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c, rotation=rot)
    o = bpy.context.active_object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        b = o.modifiers.new("bev", "BEVEL"); b.width = bevel; b.segments = 2; b.limit_method = 'ANGLE'
    if m:
        o.data.materials.append(m)
    return o


def cyl(name, c, r, h, m, verts=32, rot=(0, 0, 0), caps=True):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=c, rotation=rot,
                                        end_fill_type='NGON' if caps else 'NOTHING')
    o = bpy.context.active_object; o.name = name
    bpy.ops.object.shade_smooth()
    if m:
        o.data.materials.append(m)
    return o


def sphere(name, c, r, m, scale=(1, 1, 1), seg=32):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r, location=c)
    o = bpy.context.active_object; o.name = name; o.scale = scale
    bpy.ops.object.shade_smooth()
    if m:
        o.data.materials.append(m)
    return o


def plane(name, c, size, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=c, rotation=rot)
    o = bpy.context.active_object; o.name = name; o.scale = (size[0], size[1], 1)
    bpy.ops.object.transform_apply(scale=True)
    if m:
        o.data.materials.append(m)
    return o


def empty(name, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None); link(e); e.location = loc
    return e


def model(aid, loc=(0, 0, 0), rz=0.0, scale=1.0, height=None, ground=True, darken=None):
    """Import a Poly Haven model; rz in degrees. height: uniform scale so the model is this tall. ground: base on loc.z."""
    root, ms = ph.model(aid, (0, 0, 0), 0.0, 1.0)
    if height:
        lo, hi = ph.bounds(ms); scale = height / max(1e-4, hi.z - lo.z)
    root.scale = (scale,) * 3; bpy.context.view_layer.update()
    lo, hi = ph.bounds(ms)
    root.location = V(loc) - V(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z if ground else 0)) * 1.0
    root.location.z = loc[2] - lo.z if ground else loc[2]
    piv = empty(aid + "_piv", loc); root.parent = piv; root.location = root.location - V(loc)
    piv.rotation_euler.z = math.radians(rz)
    bpy.context.view_layer.update()
    if darken is not None:
        for o in ms:
            for m in o.data.materials:
                if m and m.use_nodes and "Principled BSDF" in m.node_tree.nodes:
                    _mul_base(m, darken)
    return piv, ms


def _mul_base(m, k):
    N = m.node_tree.nodes; L = m.node_tree.links; p = N["Principled BSDF"]; inp = p.inputs['Base Color']
    mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
    mx.inputs[7].default_value = (k, k, k, 1) if isinstance(k, (int, float)) else (*k, 1)
    if inp.links:
        src = inp.links[0].from_socket; L.remove(inp.links[0]); L.new(src, mx.inputs[6])
    else:
        mx.inputs[6].default_value = inp.default_value[:]
    L.new(mx.outputs[2], inp)


def instance(src_piv, loc, rz=0.0, scale=1.0, name=None):
    """Linked duplicate of an imported model hierarchy (cheap scattering of trees etc.)."""
    new = bpy.data.objects.new(name or (src_piv.name + "_i"), None); link(new)
    for ch in src_piv.children_recursive:
        if ch.parent == src_piv:
            pass
    coll = _model_collection(src_piv)
    new.instance_type = 'COLLECTION'; new.instance_collection = coll
    new.location = loc; new.rotation_euler.z = math.radians(rz); new.scale = (scale,) * 3
    return new


def _model_collection(piv):
    key = "col_" + piv.name
    if key in bpy.data.collections:
        return bpy.data.collections[key]
    col = bpy.data.collections.new(key)
    objs = [piv] + list(piv.children_recursive)
    for o in objs:
        col.objects.link(o)
    # the source stays where it is in the scene (it is also visible); instances add copies
    col.instance_offset = piv.location.copy()
    return col


# ============================================================================ people (faceless clay mannequins)
CLAY = (0.86, 0.84, 0.79)
CLOTH = dict(light=(0.62, 0.6, 0.55), mid=(0.42, 0.42, 0.42), dark=(0.2, 0.2, 0.21), white=(0.36, 0.45, 0.6))
FACE_BONES = ("head", "jaw", "eye", "oculi", "oris", "levator", "risorius", "temporalis", "special", "orbicularis", "tongue")


class Tri(MD.ModernMan):
    """A generic 2002 man, rebuilt per role from the wardrobe parameters of modern.ModernMan."""
    def __init__(self, name, years=40, shirt=(0.6, 0.6, 0.6), jacket=None, jacket_col=(0.3, 0.3, 0.3), tie=None,
                 trousers=(0.2, 0.2, 0.2), shoes=(0.05, 0.05, 0.05), build=(0.5, 0.5, 0.5), seated=False):
        self.MUSCLE, self.WEIGHT, self.HEIGHT = build
        self.SHIRT = shirt; self.JACKET = jacket; self.JACKET_COL = jacket_col; self.TIE = tie
        self.TROUSERS = trousers; self.SHOES = shoes; self.HAIR = (0.5, 0.2); self.HAIR_LEN = (0.005, 0.01)
        super().__init__(name, years=years, seated=seated)


ROLES = {  # wardrobe per role; colours are later remapped to clay tones (tone = which clay value each garment takes)
    "worker":    dict(years=45, jacket="bomber", build=(0.6, 0.65, 0.55)),       # propane deliveryman: work jacket
    "deputy":    dict(years=38, jacket="bomber", build=(0.65, 0.55, 0.6)),
    "detective": dict(years=48, jacket="coat", tie=(0.2, 0.2, 0.2), build=(0.5, 0.6, 0.55)),
    "official":  dict(years=55, jacket="blazer", tie=(0.2, 0.2, 0.2), build=(0.45, 0.6, 0.55)),
    "civil":     dict(years=50, jacket="leather", build=(0.5, 0.55, 0.5)),
    "tech":      dict(years=35, jacket="bomber", build=(0.5, 0.5, 0.55)),            # coverall worker: zipped work jacket
    "lawyer":    dict(years=50, jacket="blazer", tie=(0.2, 0.2, 0.2), build=(0.45, 0.5, 0.6)),
}
TONES = {  # role -> (shirt, jacket, trousers, shoes) clay tone names
    "worker": ("mid", "light", "dark", "dark"), "deputy": ("light", "dark", "dark", "dark"),
    "detective": ("white", "mid", "dark", "dark"), "official": ("white", "dark", "dark", "dark"),
    "civil": ("light", "mid", "dark", "dark"), "tech": ("white", "white", "white", "dark"),
    "lawyer": ("white", "dark", "dark", "dark"),
}


def _clay_mat(name, c, rough=0.75):
    m = mat("clay_" + name, c, rough)
    return m


def _restyle(m, role, seated=False):
    """Turn a finished man into a faceless clay mannequin: clay body, egg head, garments in clay tones, no eyes/hair.
    Seated figures are in shirt-sleeves, so their shirt takes the blue-grey 'white' tone (never skin-like cream)."""
    tones = TONES[role]
    if seated:
        tones = ("dark",) + tuple(tones[1:])
    objs = [o for o in bpy.data.objects if o.get("person") == m.name]
    body = m.h.body
    # 1) remove eyes, corneas, hair, brows
    for o in list(objs):
        n = o.name.lower()
        if any(k in n for k in ("eye", "cornea", "hair", "brow", "lash", "stubble", "beard", "moust", "_zip")) or o.type == 'CURVES':
            objs.remove(o); bpy.data.objects.remove(o, do_unlink=True)
    for o in list(bpy.data.objects):
        if o.type in ('CURVES',) and o.name.startswith(m.name):
            bpy.data.objects.remove(o, do_unlink=True)
    # 2) head region of the body -> deleted, replaced by an egg fitted in REST pose and moved rigidly (Kabsch)
    wh = D._w(m.h, FACE_BONES)
    co = np.array([tuple(body.matrix_world @ v.co) for v in body.data.vertices])
    rest = np.array(H_to_bl(m.h.hc))[: len(co)]
    sel = wh > 0.5
    if sel.sum() > 50:
        A = rest[sel]; B = co[sel]
        ca, cb = A.mean(0), B.mean(0)
        U, _, Vt = np.linalg.svd((A - ca).T @ (B - cb))
        d = np.sign(np.linalg.det(Vt.T @ U.T))
        R = Vt.T @ np.diag([1, 1, d]) @ U.T
        lo, hi = A.min(0), A.max(0); mid = (lo + hi) / 2; ext = hi - lo
        c_rest = np.array([mid[0], mid[1] + ext[1] * 0.04, mid[2] + ext[2] * 0.02])
        rad = (ext[0] * 0.46, ext[1] * 0.47, ext[2] * 0.5)
        bm = bmesh.new(); bm.from_mesh(body.data); bm.verts.ensure_lookup_table()
        kill = [f for f in bm.faces if all(wh[v.index] > 0.5 for v in f.verts)]
        bmesh.ops.delete(bm, geom=kill, context='FACES_ONLY'); bm.to_mesh(body.data); bm.free()
        egg = sphere(m.name + "_egghead", (0, 0, 0), 1.0, None, seg=48)
        c_w = R @ (c_rest - ca) + cb
        M4 = Matrix.Identity(4)
        for i in range(3):
            for j in range(3):
                M4[i][j] = R[i, j]
        egg.matrix_world = Matrix.Translation(V(tuple(c_w))) @ M4 @ Matrix.Diagonal((*rad, 1.0))
        egg["person"] = m.name; objs.append(egg)
    # 3) materials
    claym = _clay_mat("skin", CLAY, 0.7)
    for o in objs:
        if o.type != 'MESH':
            continue
        n = o.name.lower()
        if o == body or "egghead" in n:
            o.data.materials.clear(); o.data.materials.append(claym); continue
        if "shirt" in n or "collar" in n or "cuff" in n or "tie" in n:
            t = tones[0]
        elif "jacket" in n or "coat" in n or "zip" in n or "button" in n or "sweater" in n:
            t = tones[1]
        elif "trouser" in n or "waist" in n or "belt" in n:
            t = tones[2]
        elif "boot" in n or "shoe" in n or "sole" in n or "heel" in n:
            t = tones[3]
        else:
            t = "mid"
        for i, ms in enumerate(o.data.materials):
            if ms is None:
                continue
            m2 = ms.copy(); o.data.materials[i] = m2
            if m2.use_nodes and "Principled BSDF" in m2.node_tree.nodes:
                p = m2.node_tree.nodes["Principled BSDF"]
                for l in list(p.inputs['Base Color'].links):
                    m2.node_tree.links.remove(l)
                p.inputs['Base Color'].default_value = (*CLOTH[t], 1)
                p.inputs['Metallic'].default_value = 0.0
                for k in ('Subsurface Weight', 'Coat Weight'):
                    if k in p.inputs:
                        p.inputs[k].default_value = 0.0
    for o in objs:
        o["person"] = m.name
    return objs


def person(role, feet, heading, name=None, act=None, seated=None, look=None, seed=0):
    """A faceless clay mannequin in natural clothes.
    feet=(x,y[,z]); heading: degrees, direction he faces (0 = +x, 90 = +y).
    act: callable(st) that poses him with the acts.Stand helpers (hand/head_to/walk...); default relaxed stand.
    seated: dict(seat=(x,y,z), feet=...) -> acts.Seated."""
    global _N
    _N = globals().get("_N", 0) + 1
    name = name or f"{role}{_N}"
    kw = dict(ROLES[role])
    if seated:
        kw["jacket"] = None          # shirt-sleeves when seated: no coat hem through the seat
    m = Tri(name, seated=bool(seated), **kw)
    if seated:
        f = V((math.cos(math.radians(heading)), math.sin(math.radians(heading)), 0))
        sx, sy, sz = seated["seat"]
        seat = (sx + f.x * seated.get("fwd", 0.06), sy + f.y * seated.get("fwd", 0.06), sz)   # hips forward of the backrest
        extra = {k: v for k, v in seated.items() if k not in ("seat", "fwd", "feet_fwd")}
        if "feet_fwd" in seated:
            sd = V((-f.y, f.x, 0)); s0 = V(seat); ff = seated["feet_fwd"]; fl = extra.get("floor", 0.0)
            extra["feet"] = {"L": s0 + f * ff + sd * 0.14 + V((0, 0, -s0.z + fl + 0.08)), "R": s0 + f * ff - sd * 0.14 + V((0, 0, -s0.z + fl + 0.08))}
        st = AC.Seated(m, seat, heading, **extra)
    else:
        st = AC.Stand(m, feet, heading)
    if act:
        act(st)
    if look is not None:
        try:
            st.head_to(look, share=0.5)
        except Exception:
            pass
    st.finish(density=0.0)
    objs = _restyle(m, role, seated=bool(seated))
    ST["figs"].append(dict(m=m, st=st, objs=objs, name=name))
    return dict(m=m, st=st, objs=objs, name=name)


# ============================================================================ lights / look
def area(name, loc, target, size, energy, color=(1, 1, 1), size_y=None):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.color = color
    if size_y:
        l.shape = 'RECTANGLE'; l.size = size; l.size_y = size_y
    else:
        l.size = size
    o = link(bpy.data.objects.new(name, l))
    o.location = loc; o.rotation_euler = (V(target) - V(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


def spot(name, loc, target, energy, color, size_deg=30, blend=0.4, soft=0.1):
    l = bpy.data.lights.new(name, 'SPOT'); l.energy = energy; l.color = color; l.spot_size = math.radians(size_deg)
    l.spot_blend = blend; l.shadow_soft_size = soft
    o = link(bpy.data.objects.new(name, l))
    o.location = loc; o.rotation_euler = (V(target) - V(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


def point(name, loc, energy, color, soft=0.1):
    l = bpy.data.lights.new(name, 'POINT'); l.energy = energy; l.color = color; l.shadow_soft_size = soft
    o = link(bpy.data.objects.new(name, l)); o.location = loc
    return o


def sun(name, elev, azim, energy, color, angle=2.0):
    l = bpy.data.lights.new(name, 'SUN'); l.energy = energy; l.color = color; l.angle = math.radians(angle)
    o = link(bpy.data.objects.new(name, l))
    o.rotation_euler = Euler((math.radians(90 - elev), 0, math.radians(azim + 90)))
    return o


def look(center=(0, 0, 0), extent=8.0, fill=1.0, moon=1.0, key=1.0, rim=1.0, key_from=(-3, -5, 4.5), rim_from=(2.0, 2.5, 2.4),
         fig_target=None, sun_e=0.0, sun_dir=(35, 210)):
    """Style-v2 light: amber overhead fill + low amber 'moon' over the set; cool key + warm rim on the figures only."""
    c = V(center); k = max(1.0, (extent / 7.0) ** 2)
    area("fill", c + V((0, 0, extent * 0.9)), c, extent, 120 * k * fill, AMBER, size_y=extent * 1.2)
    area("moon", c + V((-extent * 0.5, -extent * 0.75, extent * 0.6)), c + V((0, 0, 0.5)), extent * 0.4, 150 * k * moon, AMBER)
    if sun_e:
        sun("sun", sun_dir[0], sun_dir[1], sun_e, GOLD)
    if ST["figs"]:
        figc = bpy.data.collections.get("figures") or bpy.data.collections.new("figures")
        if figc.name not in bpy.context.scene.collection.children:
            bpy.context.scene.collection.children.link(figc)
        for f in ST["figs"]:
            for o in f["objs"]:
                if o.type == 'MESH' and figc not in o.users_collection:
                    figc.objects.link(o)
        if fig_target is None:
            ps = [V(o.matrix_world.translation) for f in ST["figs"] for o in f["objs"] if "egghead" in o.name]
            fig_target = sum(ps, V()) / len(ps) - V((0, 0, 0.6)) if ps else c + V((0, 0, 0.9))
        ft = V(fig_target)
        fk = area("fig_key", ft + V(key_from), ft, 2.0, 300 * key, COOL); fk.light_linking.receiver_collection = figc
        fr = area("fig_rim", ft + V(rim_from), ft, 1.2, 260 * rim, WARM_RIM); fr.light_linking.receiver_collection = figc


def accent(at, energy=300.0, size_deg=16, offset=(-0.6, -1.2, 2.6), color=(1.0, 0.15, 0.1)):
    at = V(at)
    return spot("accent", at + V(offset), at, energy, color, size_deg)


# ============================================================================ clip check
def clipcheck(shot, limit=60):
    import clipcheck as CC
    held = ("flashlight", "Chair", "chair", "Table", "table", "desk", "Desk", "gurney", "carry", "container", "qbox",
            "urn", "brass_vase", "phone", "sieve", "magnifying", "floor", "seat", "swing", "bench", "counter")
    return CC.check(shot, limit=limit, hand_ok=held)


# ============================================================================ printed paper (generic, no legible text)
def paper_mat(kind="form", seed=0):
    """Paper with a printed layout drawn as grey bars (header, fields, lines, a signature line): reads as a real
    form/letter at storyboard distance without any legible words. kind: form | letter | xray."""
    key = ("paper", kind, seed)
    if key in ST["mats"]:
        return ST["mats"][key]
    from PIL import Image, ImageDraw
    import random as _r
    rng = _r.Random(seed)
    W_, H_ = 620, 880
    im = Image.new("RGB", (W_, H_), (226, 222, 210)); d = ImageDraw.Draw(im)
    ink = (70, 70, 72)
    if kind == "form":
        d.rectangle([40, 40, W_ - 40, 110], outline=ink, width=3)
        d.rectangle([60, 60, 360, 90], fill=(110, 110, 112))
        y = 140
        while y < H_ - 170:
            d.rectangle([50, y, 50 + rng.randint(80, 160), y + 10], fill=(120, 120, 122))
            d.line([(230, y + 12), (W_ - 50, y + 12)], fill=ink, width=2)
            if rng.random() < 0.3:
                d.rectangle([W_ - 90, y - 6, W_ - 70, y + 14], outline=ink, width=2)
            y += 42
        d.line([(60, H_ - 110), (330, H_ - 110)], fill=ink, width=2)
        d.line([(90, H_ - 120), (150, H_ - 140), (200, H_ - 118), (260, H_ - 136), (300, H_ - 122)], fill=(30, 40, 90), width=3)
    else:
        y = 120
        while y < H_ - 120:
            d.rectangle([60, y, W_ - 60 - rng.randint(0, 120), y + 8], fill=(125, 125, 128)); y += 24
    p = os.path.join(os.environ.get("SCRATCH", "/tmp"), "tri_cache", f"paper_{kind}_{seed}.png"); im.save(p)
    m = bpy.data.materials.new(f"paper_{kind}"); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; pb = N["Principled BSDF"]
    t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(p); L.new(t.outputs['Color'], pb.inputs['Base Color'])
    pb.inputs['Roughness'].default_value = 0.85
    ST["mats"][key] = m
    return m


def sheet_of_paper(name, loc, rz=0.0, kind="form", seed=0, size=(0.215, 0.28)):
    """A printed sheet lying flat (plane with the printed layout facing up)."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=(0, 0, math.radians(rz)))
    o = bpy.context.active_object; o.name = name; o.scale = (size[0], size[1], 1)
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(paper_mat(kind, seed))
    return o


def seat_at(x, y, names=("chair", "Chair", "bench", "Bench", "swing", "sofa", "Sofa", "stool", "Stool", "seat")):
    """The real seat surface under (x, y): ray-cast down over seating meshes only (top hit below 0.8 m above the
    floor it stands on). Returns (x, y, z) for acts.Seated."""
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get()
    best = None
    for o in bpy.data.objects:
        if o.type != 'MESH':
            continue
        anc = o; nm = o.name
        while anc.parent is not None:
            anc = anc.parent; nm += "|" + anc.name
        if not any(k in nm for k in names):
            continue
        bb = [o.matrix_world @ V(c) for c in o.bound_box]
        if not (min(b.x for b in bb) - 0.05 < x < max(b.x for b in bb) + 0.05 and min(b.y for b in bb) - 0.05 < y < max(b.y for b in bb) + 0.05):
            continue
        bvh = BVHTree.FromObject(o, dg)
        z0 = min(b.z for b in bb)
        hit = bvh.ray_cast(o.matrix_world.inverted() @ V((x, y, z0 + 0.8)), (o.matrix_world.inverted().to_3x3() @ V((0, 0, -1))).normalized())
        if hit[0] is not None:
            hz = (o.matrix_world @ hit[0]).z
            if best is None or hz > best:
                best = hz
    if best is None:
        print("SEAT_NOT_FOUND", x, y)
        return (x, y, 0.47)
    return (x, y, best)
