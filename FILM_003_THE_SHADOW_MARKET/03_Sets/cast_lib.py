"""VEYR interiors - shared cast / ghost / jar / look helpers for shadow_market.py and apartment.py.

* Real cast from 02_Characters/final/<name>.blend (collection <NAME>: <name>_rig + <name>, facing +X, feet z=0).
  load_cast() appends each character once; pose(...) makes a posed variant (own rig object, shared mesh) on demand;
  place() instances it.  Faces: the shape keys are driven by pose bone `face` props of the ORIGINAL rig, so a face is
  set per character (set_face) - grim market default: sad + brows_down, no smile.
* ghost variants: same posed mesh with GhostShadow material (translucent dark human, wispy smoky edges, amber glow).
* storm jars (ref_lantern_bottle_style): thick teal glass bottle, amber swirling storm with light veins inside, a small
  ghost silhouetted against the storm.
Coordinates/units: metres, Z up."""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE)
LIB = os.path.join(os.path.dirname(FILM), "FILM_001_THE_EXECUTIONERS_SON", "lib")
if LIB not in sys.path: sys.path.insert(0, LIB)
if HERE not in sys.path: sys.path.insert(0, HERE)
import bpy, bmesh
from mathutils import Vector, Matrix
from env_tools import collection, masonry, planks, cobbles, srgb
from look import toon, flat
from lower_market import Batch, Bank, fog_volume, _desaturate

R = math.radians
CHARS = os.path.join(FILM, "02_Characters", "final")
OUT = os.path.join(FILM, "review", "sets_final")
rnd = random.Random(3)

# ------------------------------------------------------------------ poses
# (bone, world axis, degrees) applied in order about the bone head. Character faces +X, left = +Y.
# +Y rotation leans forward (toward +X); upper_arm.L X-80 / upper_arm.R X+80 = arms down at the sides.
def _arms(lu, ll, ru=None, rl=None):
    """aim targets for both arms (character space: +X forward, +Y left, +Z up); right side mirrors y unless given."""
    ru = ru or (lu[0], -lu[1], lu[2]); rl = rl or (ll[0], -ll[1], ll[2])
    return [("aim", "upper_arm.L", lu), ("aim", "forearm.L", ll), ("aim", "upper_arm.R", ru), ("aim", "forearm.R", rl)]
def _legs(lt, ls, rt=None, rs=None):
    rt = rt or (lt[0], -lt[1], lt[2]); rs = rs or (ls[0], -ls[1], ls[2])
    return [("aim", "thigh.L", lt), ("aim", "shin.L", ls), ("aim", "thigh.R", rt), ("aim", "shin.R", rs)]
DOWN = _arms((0.04, 0.13, -1), (0.08, 0.06, -1))
STAND = _legs((0.0, 0.06, -1), (0.0, 0.06, -1))
SIT = _legs((1, 0.1, -0.08), (0.12, 0.04, -1))
POSES = {
    # hunched waiting, arms hanging, head bowed (queue). variants differ in weight shift / slump
    "queue":  STAND + DOWN + [("spine", "Y", 4), ("chest", "Y", 8), ("neck", "Y", 12), ("head", "Y", 16)],
    "queue2": STAND + _arms((0.1, 0.12, -1), (0.25, 0.0, -1), (-0.02, -0.14, -1), (0.08, -0.05, -1)) +
              [("chest", "Y", 10), ("chest", "X", 3), ("neck", "Y", 14), ("head", "Y", 10), ("head", "X", -6)],
    "queue3": _legs((0.0, 0.05, -1), (0.0, 0.05, -1), (0.06, -0.14, -1), (-0.08, -0.1, -1)) + DOWN +
              [("spine", "Y", 6), ("chest", "Y", 5), ("neck", "Y", 10), ("head", "Y", 20), ("head", "Z", 8)],
    "queue_hold": STAND + _arms((0.32, 0.16, -1), (0.7, -0.5, -0.6)) + [("spine", "Y", 4), ("chest", "Y", 8), ("neck", "Y", 12), ("head", "Y", 18)],
    "stand":  STAND + DOWN + [("chest", "Y", 3), ("neck", "Y", 5), ("head", "Y", 4)],
    "walk":   _legs((0.32, 0.05, -1), (0.12, 0.05, -1), (-0.25, -0.05, -1), (-0.45, -0.05, -1)) +
              _arms((-0.22, 0.12, -1), (-0.05, 0.05, -1), (0.25, -0.12, -1), (0.45, -0.05, -1)) + [("chest", "Y", 6), ("neck", "Y", 8), ("head", "Y", 8)],
    "walk2":  _legs((-0.25, 0.05, -1), (-0.45, 0.05, -1), (0.32, -0.05, -1), (0.12, -0.05, -1)) +
              _arms((0.25, 0.12, -1), (0.45, 0.05, -1), (-0.22, -0.12, -1), (-0.05, -0.05, -1)) + [("chest", "Y", 6), ("neck", "Y", 8), ("head", "Y", 8)],
    "stagger": _legs((0.35, 0.08, -1), (0.1, 0.06, -1), (-0.18, -0.06, -1), (-0.38, -0.04, -1)) +
               _arms((-0.12, 0.16, -1), (0.0, 0.1, -1), (0.2, -0.28, -1), (0.3, -0.2, -1)) +
               [("spine", "X", 6), ("chest", "Y", 16), ("chest", "Z", 12), ("neck", "Y", 14), ("head", "X", 14), ("head", "Y", 10)],
    "carry":  STAND + _arms((0.5, 0.25, -1), (1, -0.35, 0.3)) + [("chest", "Y", 10), ("neck", "Y", 10), ("head", "Y", 10)],
    "sit":    SIT + _arms((0.3, 0.18, -1), (1, 0.05, -0.25)) + [("chest", "Y", 4), ("neck", "Y", 4)],
    "sit_rigid": SIT + _arms((0.2, 0.25, -1), (1, 0.08, 0.0)) + [("chest", "Y", -5), ("neck", "Y", -5), ("head", "Y", -8)],
    "slump":  SIT + _arms((0.4, 0.15, -1), (0.75, -0.25, -0.6)) + [("spine", "Y", 10), ("chest", "Y", 18), ("neck", "Y", 18), ("head", "Y", 16)],
    "merchant": STAND + _arms((0.55, 0.3, -1), (1, -0.12, -0.3)) + [("spine", "Y", 8), ("chest", "Y", 8), ("neck", "Y", 4), ("head", "Y", 10)],
    "lean_in": STAND + _arms((0.6, 0.35, -1), (1, -0.1, -0.45)) + [("spine", "Y", 16), ("chest", "Y", 22), ("neck", "Y", 8), ("head", "Y", -4)],
    "hug":    STAND + _arms((0.75, 0.45, -0.45), (0.25, -1, 0.1)) + [("chest", "Y", 8), ("neck", "Y", 12), ("head", "Y", 8)],
    "kneel":  _legs((0.9, 0.12, -0.35), (-0.2, 0.05, -1), (0.0, -0.1, -1), (-1, -0.05, -0.1)) + _arms((0.5, 0.2, -1), (1, -0.2, 0.0)) +
              [("chest", "Y", 8), ("neck", "Y", 8)],
    "lie":    _legs((1, 0.1, 0.3), (-0.45, 0.04, -1)) + _arms((0.8, 0.25, -0.55), (0.45, -0.55, 0.35)) +
              [("chest", "Y", 14), ("neck", "Y", 14), ("head", "Y", 8)],
    "eat":    SIT + _arms((0.45, 0.22, -1), (1, -0.18, 0.08)) + [("chest", "Y", 10), ("neck", "Y", 12), ("head", "Y", 16)],
    "stare":  SIT + _arms((0.3, 0.2, -1), (1, -0.05, -0.3)) + [("chest", "Y", 4), ("neck", "Z", 20), ("head", "Z", 25), ("head", "Y", 4)],
    "lie_back": _legs((0.08, 0.08, -1), (-0.12, 0.06, -1)) + _arms((0.35, 0.3, -1), (1, -0.55, 0.35)) + [("neck", "Y", 12), ("head", "Y", 10)],
    "give":   STAND + _arms((0.04, 0.13, -1), (0.08, 0.06, -1), (0.85, 0.1, -0.5), (1, 0.12, -0.15)) + [("chest", "Y", 6), ("neck", "Y", 10), ("head", "Y", 10)],
    "kneel_take": _legs((0.9, 0.12, -0.35), (-0.2, 0.05, -1), (0.0, -0.1, -1), (-1, -0.05, -0.1)) +
              _arms((0.6, 0.15, -1), (1, -0.25, -0.05)) + [("chest", "Y", 10), ("neck", "Y", 12), ("head", "Y", 12)],
    "slice":  STAND + _arms((0.6, 0.25, -1), (1, -0.35, -0.25), (0.55, -0.3, -1), (1, 0.2, -0.3)) + [("spine", "Y", 8), ("chest", "Y", 10), ("neck", "Y", 14), ("head", "Y", 16)],
    "brush":  STAND + _arms((0.04, 0.13, -1), (0.08, 0.06, -1), (0.82, 0.1, -0.56), (0.9, 0.12, -0.4)) + [("chest", "Y", 12), ("neck", "Y", 14), ("head", "Y", 18)],
    # ---- ghost poses (trapped shadows): hands on the glass, curled up, reaching up, torn upward
    "pound":  _legs((0.12, 0.08, -1), (0.0, 0.06, -1), (-0.1, -0.08, -1), (-0.25, -0.06, -1)) +
              _arms((1, 0.42, 0.3), (0.45, -0.05, 1), (1, -0.38, 0.45), (0.3, 0.05, 1)) + [("chest", "Y", 6), ("neck", "Y", -4), ("head", "Y", -8)],
    "press":  STAND + _arms((1, 0.55, -0.15), (0.55, -0.12, 0.85)) + [("chest", "Y", 12), ("neck", "Y", 14), ("head", "Y", 18)],
    "crouch": _legs((0.7, 0.14, 0.45), (-0.35, 0.02, -1)) + _arms((0.6, 0.28, -0.6), (0.3, -0.6, 0.45)) +
              [("spine", "Y", 20), ("chest", "Y", 18), ("neck", "Y", 18), ("head", "Y", 18)],
    "reach":  _legs((0.18, 0.06, -1), (-0.25, 0.04, -1), (-0.05, -0.08, -1), (-0.1, -0.06, -1)) +
              _arms((0.18, 0.22, 1), (0.1, 0.06, 1), (0.25, -0.3, 1), (0.15, -0.1, 1)) + [("chest", "Y", -8), ("neck", "Y", -14), ("head", "Y", -18)],
    "torn":   _legs((0.45, 0.12, -1), (-0.45, 0.05, -1), (-0.25, -0.12, -1), (-0.2, -0.08, -1)) +
              _arms((0.1, 0.42, 1), (0.05, 0.15, 1), (0.55, -0.65, 0.4), (0.8, -0.25, 0.6)) +
              [("spine", "Y", -8), ("chest", "Y", -12), ("chest", "Z", 16), ("neck", "Y", -16), ("head", "Y", -20), ("head", "X", 10)],
}
FACES = {   # face-bone props per character (grim market). Merchant keeps a thin practised half-smile.
    "default": {"smile": 0.0, "sad": 0.95, "brows_down": 0.6, "brows_up": 0.0, "jaw_open": 0.0, "blink_L": 0.35, "blink_R": 0.35},
    "fear":    {"smile": 0.0, "sad": 0.8, "brows_up": 0.55, "brows_down": 0.0, "jaw_open": 0.08, "blink_L": 0.1, "blink_R": 0.1},
    "merchant": {"smile": 0.35, "sad": 0.0, "brows_down": 0.45, "jaw_open": 0.0, "blink_L": 0.25, "blink_R": 0.25},
    "shut":    {"smile": 0.0, "sad": 0.7, "brows_down": 0.8, "blink_L": 1.0, "blink_R": 1.0},
}


class Cast:
    def __init__(self):
        self.src = collection("CastSrc")
        self.base = {}      # name -> (rig, mesh)
        self.var = {}       # (name, pose, kind) -> collection

    def load(self, name, face="default", desat=0.45, val=0.85, lod=0.25):
        if name in self.base: return True
        path = os.path.join(CHARS, f"{name}.blend")
        if not os.path.exists(path): print("missing cast", name); return False
        with bpy.data.libraries.load(path, link=False) as (a, b):
            b.collections = [c for c in a.collections if c.upper() == name.upper()]
        base = b.collections[0]; self.src.children.link(base)
        rig = next(o for o in base.objects if o.type == "ARMATURE")
        mesh = next(o for o in base.objects if o.type == "MESH")
        for sl in mesh.material_slots:
            if desat < 1.0: _desaturate(sl.material, desat, val)
        self.set_face(name, FACES.get(face, face) if isinstance(face, str) else face, rig)
        mesh["lod"] = lod
        self.base[name] = (rig, mesh, base)
        bpy.context.view_layer.update()
        return True

    def set_face(self, name, vals, rig=None):
        rig = rig or self.base[name][0]
        fb = rig.pose.bones.get("face")
        if not fb: return
        for k in ("smile", "sad", "brows_up", "brows_down", "jaw_open", "mouth_wide", "mouth_O", "blink_L", "blink_R"):
            if k in fb.keys(): fb[k] = vals.get(k, 0.0)
        rig.update_tag()

    def pose(self, name, pose, kind="body", jitter=4.0, seed=0):
        key = (name, pose, kind, seed)
        if key in self.var: return self.var[key]
        if not self.load(name): return None
        rig, mesh, base = self.base[name]
        c = bpy.data.collections.new(f"{name.upper()}_{pose}_{kind}{seed}"); self.src.children.link(c)
        r2 = rig.copy(); c.objects.link(r2); r2.location = (0, 0, 0)
        m2 = mesh.copy(); m2.parent = r2      # linked after posing: bone updates then don't re-deform the mesh
        for md in m2.modifiers:
            if md.type == "ARMATURE": md.object = r2
        lod = mesh.get("lod", 0.25)
        if kind == "ghost":
            m2.data = mesh.data.copy(); m2.data.materials.clear()
            gm = ghost_mat("GhostJar", core_alpha=0.97, glow=1.6) if "jar" in str(seed) else (
                ghost_mat("GhostHero", core_alpha=0.95, glow=0.7) if "hero" in str(seed) else ghost_mat())
            m2.data.materials.append(gm)
            lod = 0.08 if kind == "ghost" else lod
            if pose in ("pound", "crouch", "press") and "jar" in str(seed): lod = 0.03
            m2.visible_shadow = False
        if lod < 1.0:
            dm = m2.modifiers.new("lod", "DECIMATE"); dm.ratio = lod
        rr = random.Random(hash(key) & 0xffff)
        # pure matrix posing (one depsgraph update at the end): W = armature-space pose matrix per bone
        bones = r2.data.bones
        W = {bn.name: bn.matrix_local.copy() for bn in bones}
        kids = {bn.name: [c_.name for c_ in bn.children_recursive] for bn in bones}
        def rot(bn, Mx):
            for nm_ in [bn] + kids[bn]: W[nm_] = Mx @ W[nm_]
        for ent in POSES[pose]:
            if ent[0] == "aim":
                _, bn, vec = ent
                if bn not in W: continue
                head = W[bn].translation.copy(); tail = W[bn] @ Vector((0, bones[bn].length, 0))
                cur = (tail - head).normalized()
                tgt = (Vector(vec).normalized() + Vector([rr.uniform(-1, 1) * jitter * 0.012 for _ in range(3)])).normalized()
                rot(bn, Matrix.Translation(head) @ cur.rotation_difference(tgt).to_matrix().to_4x4() @ Matrix.Translation(-head))
                continue
            bn, ax, deg = ent
            if bn not in W: continue
            head = W[bn].translation.copy()
            rot(bn, Matrix.Translation(head) @ Matrix.Rotation(R(deg + rr.uniform(-jitter, jitter)), 4, ax) @ Matrix.Translation(-head))
        for bn in bones:
            pb = r2.pose.bones[bn.name]
            if bn.parent:
                basis = (bn.parent.matrix_local.inverted() @ bn.matrix_local).inverted() @ W[bn.parent.name].inverted() @ W[bn.name]
            else:
                basis = bn.matrix_local.inverted() @ W[bn.name]
            pb.matrix_basis = basis
        bpy.context.view_layer.update()
        c.objects.link(m2)
        self.var[key] = c
        return c

    def place(self, coll, name, pose, loc, face_deg, s=1.0, kind="body", seed=0, label=None, shadow=True):
        c = self.pose(name, pose, kind, seed=seed)
        if c is None: return None
        e = bpy.data.objects.new(label or f"X_{name}_{pose}_{len(coll.objects):03d}", None); coll.objects.link(e)
        e.instance_type = "COLLECTION"; e.instance_collection = c
        e.location = loc; e.rotation_euler = (0, 0, R(face_deg)); e.scale = (s, s, s)
        if not shadow: e.visible_shadow = False
        return e

    def finish(self):
        for nm, (rig, mesh, base) in self.base.items():
            for o in list(base.objects):
                if o.type == "MESH": base.objects.unlink(o)     # originals stay only as driver targets (rig kept)
        lc = bpy.context.view_layer.layer_collection.children.get(self.src.name)
        if lc: lc.exclude = True


# ------------------------------------------------------------------ materials
def _nt(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    return m, nt, nt.nodes, nt.links, nt.nodes.new("ShaderNodeOutputMaterial")


def _dither(m):
    for attr, v in (("surface_render_method", "DITHERED"), ("blend_method", "HASHED")):
        try: setattr(m, attr, v)
        except Exception: pass
    try: m.use_backface_culling = False
    except Exception: pass


def _blend(m):
    for attr, v in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND")):
        try: setattr(m, attr, v)
        except Exception: pass
    try: m.use_backface_culling = False
    except Exception: pass


def ghost_mat(name="GhostShadow", amber=(1.0, 0.38, 0.06), core_alpha=0.78, glow=2.2):
    """Trapped shadow: semi-transparent dark human body; edges dissolve into smoky wisps (noise-eroded by facing
    ratio); amber glow at the rim and seeping through; feet fade into smoke (generated Z)."""
    m = bpy.data.materials.get(name)
    if m: return m
    m, nt, n, l, out = _nt(name)
    tc = n.new("ShaderNodeTexCoord")
    mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.0, 1.0, 0.45)
    l.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 9.0; nz.inputs["Detail"].default_value = 5.0
    nz.inputs["Distortion"].default_value = 3.0; l.new(mp.outputs[0], nz.inputs["Vector"])
    lw = n.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
    face = n.new("ShaderNodeMath"); face.operation = "SUBTRACT"; face.inputs[0].default_value = 1.0
    l.new(lw.outputs["Facing"], face.inputs[1])                       # 1 = facing camera (core), 0 = silhouette edge
    ed = n.new("ShaderNodeMath"); ed.operation = "ADD"; l.new(face.outputs[0], ed.inputs[0])
    nzc = n.new("ShaderNodeMapRange"); nzc.inputs["From Min"].default_value = 0.35; nzc.inputs["From Max"].default_value = 0.65
    nzc.inputs["To Min"].default_value = -0.55; nzc.inputs["To Max"].default_value = 0.35
    l.new(nz.outputs["Fac"], nzc.inputs["Value"]); l.new(nzc.outputs["Result"], ed.inputs[1])
    a = n.new("ShaderNodeMapRange"); a.inputs["From Min"].default_value = 0.15; a.inputs["From Max"].default_value = 0.75
    a.inputs["To Min"].default_value = 0.0; a.inputs["To Max"].default_value = core_alpha
    l.new(ed.outputs[0], a.inputs["Value"])
    sep = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Generated"], sep.inputs[0])
    ft = n.new("ShaderNodeMapRange"); ft.inputs["From Min"].default_value = 0.0; ft.inputs["From Max"].default_value = 0.3
    l.new(sep.outputs[2], ft.inputs["Value"])
    ft2 = n.new("ShaderNodeMath"); ft2.operation = "ADD"; l.new(ft.outputs[0], ft2.inputs[0]); l.new(nzc.outputs["Result"], ft2.inputs[1])
    ft3 = n.new("ShaderNodeMath"); ft3.operation = "MINIMUM"; ft3.use_clamp = True; ft3.inputs[1].default_value = 1.0
    l.new(ft2.outputs[0], ft3.inputs[0])
    am = n.new("ShaderNodeMath"); am.operation = "MULTIPLY"; am.use_clamp = True
    l.new(a.outputs["Result"], am.inputs[0]); l.new(ft3.outputs[0], am.inputs[1])
    # colour: near-black violet body, amber at rim + noise veins
    rim = n.new("ShaderNodeMath"); rim.operation = "POWER"; rim.inputs[1].default_value = 3.0
    l.new(lw.outputs["Facing"], rim.inputs[0])
    vein = n.new("ShaderNodeMapRange"); vein.inputs["From Min"].default_value = 0.58; vein.inputs["From Max"].default_value = 0.7
    vein.inputs["To Max"].default_value = 0.12; l.new(nz.outputs["Fac"], vein.inputs["Value"])
    gs = n.new("ShaderNodeMath"); gs.operation = "ADD"; l.new(rim.outputs[0], gs.inputs[0]); l.new(vein.outputs["Result"], gs.inputs[1])
    gs2 = n.new("ShaderNodeMath"); gs2.operation = "MULTIPLY"; gs2.inputs[1].default_value = glow; l.new(gs.outputs[0], gs2.inputs[0])
    em = n.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*amber, 1); l.new(gs2.outputs[0], em.inputs["Strength"])
    body = n.new("ShaderNodeEmission"); body.inputs["Color"].default_value = (0.012, 0.006, 0.02, 1); body.inputs["Strength"].default_value = 1.0
    add = n.new("ShaderNodeAddShader"); l.new(body.outputs[0], add.inputs[0]); l.new(em.outputs[0], add.inputs[1])
    tr = n.new("ShaderNodeBsdfTransparent")
    mix = n.new("ShaderNodeMixShader"); l.new(am.outputs[0], mix.inputs[0])
    l.new(tr.outputs[0], mix.inputs[1]); l.new(add.outputs[0], mix.inputs[2])
    l.new(mix.outputs[0], out.inputs["Surface"])
    _dither(m)
    return m


def storm_mat(name="JarStorm", strength=2.0, c0=(0.07, 0.01, 0.002), c1=(1.0, 0.34, 0.045)):
    """Amber swirling storm with bright light veins, drawn on the INSIDE (back faces) of the inner shell;
    front faces are almost clear, so whatever is inside (the ghost) reads as a silhouette against the storm."""
    m = bpy.data.materials.get(name)
    if m: return m
    m, nt, n, l, out = _nt(name)
    tc = n.new("ShaderNodeTexCoord")
    sw = n.new("ShaderNodeVectorRotate"); sw.rotation_type = "Z_AXIS"
    l.new(tc.outputs["Object"], sw.inputs["Vector"])
    sep = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Object"], sep.inputs[0])
    ang = n.new("ShaderNodeMath"); ang.operation = "MULTIPLY"; ang.inputs[1].default_value = 9.0
    l.new(sep.outputs[2], ang.inputs[0]); l.new(ang.outputs[0], sw.inputs["Angle"])          # swirl: twist with height
    nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.5; nz.inputs["Distortion"].default_value = 4.0
    nz.inputs["Detail"].default_value = 4.0; l.new(sw.outputs[0], nz.inputs["Vector"])
    ramp = n.new("ShaderNodeValToRGB"); cr = ramp.color_ramp
    cr.elements[0].position = 0.38; cr.elements[0].color = (*c0, 1)
    cr.elements[1].position = 0.72; cr.elements[1].color = (*c1, 1)
    l.new(nz.outputs["Fac"], ramp.inputs[0])
    vo = n.new("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"; vo.inputs["Scale"].default_value = 5.0
    l.new(nz.outputs["Color"], vo.inputs["Vector"])
    vr = n.new("ShaderNodeMapRange"); vr.inputs["From Min"].default_value = 0.0; vr.inputs["From Max"].default_value = 0.02
    vr.inputs["To Min"].default_value = 3.0; vr.inputs["To Max"].default_value = 0.0
    l.new(vo.outputs["Distance"], vr.inputs["Value"])
    mix = n.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "ADD"; mix.clamp_result = False
    l.new(vr.outputs["Result"], mix.inputs["Factor"]); l.new(ramp.outputs["Color"], mix.inputs["A"])
    mix.inputs["B"].default_value = (1.0, 0.7, 0.3, 1)
    em = n.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = strength
    l.new(mix.outputs["Result"], em.inputs["Color"])
    geo = n.new("ShaderNodeNewGeometry")
    tr = n.new("ShaderNodeBsdfTransparent")
    fr = n.new("ShaderNodeEmission"); fr.inputs["Color"].default_value = (1.0, 0.5, 0.12, 1); fr.inputs["Strength"].default_value = 0.6
    front = n.new("ShaderNodeMixShader"); front.inputs[0].default_value = 0.12
    l.new(tr.outputs[0], front.inputs[1]); l.new(fr.outputs[0], front.inputs[2])
    sel = n.new("ShaderNodeMixShader"); l.new(geo.outputs["Backfacing"], sel.inputs[0])
    l.new(front.outputs[0], sel.inputs[1]); l.new(em.outputs[0], sel.inputs[2])
    l.new(sel.outputs[0], out.inputs["Surface"])
    _dither(m)
    return m


def glass_mat(name="JarGlass", tint=(0.25, 0.75, 0.7), rim=1.2):
    """Thick cold-teal glass: clear in the middle, teal/white at grazing angles (fresnel), sharp highlight."""
    m = bpy.data.materials.get(name)
    if m: return m
    m, nt, n, l, out = _nt(name)
    lw = n.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.25
    a = n.new("ShaderNodeMapRange"); a.inputs["From Min"].default_value = 0.05; a.inputs["From Max"].default_value = 0.9
    a.inputs["To Min"].default_value = 0.1; a.inputs["To Max"].default_value = 0.95
    l.new(lw.outputs["Facing"], a.inputs["Value"])
    em = n.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*tint, 1)
    es = n.new("ShaderNodeMath"); es.operation = "MULTIPLY"; es.inputs[1].default_value = rim
    l.new(lw.outputs["Facing"], es.inputs[0]); l.new(es.outputs[0], em.inputs["Strength"])
    gl = n.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.08
    gl.inputs["Color"].default_value = (0.7, 1.0, 0.95, 1)
    add = n.new("ShaderNodeAddShader"); l.new(em.outputs[0], add.inputs[0]); l.new(gl.outputs[0], add.inputs[1])
    tr = n.new("ShaderNodeBsdfTransparent"); tr.inputs["Color"].default_value = (0.85, 1.0, 0.96, 1)
    mix = n.new("ShaderNodeMixShader"); l.new(a.outputs["Result"], mix.inputs[0])
    l.new(tr.outputs[0], mix.inputs[1]); l.new(add.outputs[0], mix.inputs[2])
    l.new(mix.outputs[0], out.inputs["Surface"])
    _dither(m)
    return m


def smoke_mat(name, color=(1.0, 0.45, 0.1), alpha=0.5, strength=2.0, dark=False):
    """Wispy smoke ribbon (UV v along length): noise-eroded alpha, fades at both ends and sides."""
    m = bpy.data.materials.get(name)
    if m: return m
    m, nt, n, l, out = _nt(name)
    tc = n.new("ShaderNodeTexCoord"); sep = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["UV"], sep.inputs[0])
    mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (2.0, 6.0, 1.0); l.new(tc.outputs["UV"], mp.inputs["Vector"])
    nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.5; nz.inputs["Detail"].default_value = 6
    nz.inputs["Distortion"].default_value = 2.0; l.new(mp.outputs[0], nz.inputs["Vector"])
    dx = n.new("ShaderNodeMath"); dx.operation = "SUBTRACT"; dx.inputs[1].default_value = 0.5; l.new(sep.outputs[0], dx.inputs[0])
    ax = n.new("ShaderNodeMath"); ax.operation = "ABSOLUTE"; l.new(dx.outputs[0], ax.inputs[0])
    side = n.new("ShaderNodeMapRange"); side.inputs["From Min"].default_value = 0.5; side.inputs["From Max"].default_value = 0.1
    l.new(ax.outputs[0], side.inputs["Value"])
    dy = n.new("ShaderNodeMath"); dy.operation = "SUBTRACT"; dy.inputs[1].default_value = 0.5; l.new(sep.outputs[1], dy.inputs[0])
    ay = n.new("ShaderNodeMath"); ay.operation = "ABSOLUTE"; l.new(dy.outputs[0], ay.inputs[0])
    end = n.new("ShaderNodeMapRange"); end.inputs["From Min"].default_value = 0.5; end.inputs["From Max"].default_value = 0.2
    l.new(ay.outputs[0], end.inputs["Value"])
    nm = n.new("ShaderNodeMapRange"); nm.inputs["From Min"].default_value = 0.42; nm.inputs["From Max"].default_value = 0.62
    l.new(nz.outputs["Fac"], nm.inputs["Value"])
    m1 = n.new("ShaderNodeMath"); m1.operation = "MULTIPLY"; l.new(side.outputs[0], m1.inputs[0]); l.new(end.outputs[0], m1.inputs[1])
    m2 = n.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; l.new(m1.outputs[0], m2.inputs[0]); l.new(nm.outputs[0], m2.inputs[1])
    m3 = n.new("ShaderNodeMath"); m3.operation = "MULTIPLY"; m3.inputs[1].default_value = alpha; l.new(m2.outputs[0], m3.inputs[0])
    em = n.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*color, 1); em.inputs["Strength"].default_value = strength
    if dark:
        dk = n.new("ShaderNodeEmission"); dk.inputs["Color"].default_value = (0.01, 0.005, 0.015, 1)
        mx0 = n.new("ShaderNodeMixShader"); l.new(side.outputs[0], mx0.inputs[0])
        l.new(em.outputs[0], mx0.inputs[1]); l.new(dk.outputs[0], mx0.inputs[2]); src = mx0.outputs[0]
    else:
        src = em.outputs[0]
    tr = n.new("ShaderNodeBsdfTransparent")
    mix = n.new("ShaderNodeMixShader"); l.new(m3.outputs[0], mix.inputs[0]); l.new(tr.outputs[0], mix.inputs[1]); l.new(src, mix.inputs[2])
    l.new(mix.outputs[0], out.inputs["Surface"])
    _blend(m)
    try: m.use_transparency_overlap = True
    except Exception: pass
    return m


def shaft_mat(name, color, alpha=0.18, strength=1.5):
    """God-ray frustum: brightest at the top (UV v=1), fading to nothing at the floor; soft volumetric edges from the
    facing ratio (dense through the middle of the cone, nothing at its silhouette), slow dusty noise."""
    m = bpy.data.materials.get(name)
    if m: return m
    m, nt, n, l, out = _nt(name)
    tc = n.new("ShaderNodeTexCoord"); sep = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["UV"], sep.inputs[0])
    lw = n.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
    side = n.new("ShaderNodeMapRange"); side.inputs["From Min"].default_value = 0.95; side.inputs["From Max"].default_value = 0.25
    l.new(lw.outputs["Facing"], side.inputs["Value"])
    v = n.new("ShaderNodeMath"); v.operation = "POWER"; v.inputs[1].default_value = 1.3; l.new(sep.outputs[1], v.inputs[0])
    nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.35; nz.inputs["Detail"].default_value = 2
    l.new(tc.outputs["Object"], nz.inputs["Vector"])
    nm = n.new("ShaderNodeMapRange"); nm.inputs["From Min"].default_value = 0.3; nm.inputs["From Max"].default_value = 0.7
    nm.inputs["To Min"].default_value = 0.45; nm.inputs["To Max"].default_value = 1.2; l.new(nz.outputs["Fac"], nm.inputs["Value"])
    a1 = n.new("ShaderNodeMath"); a1.operation = "MULTIPLY"; l.new(side.outputs[0], a1.inputs[0]); l.new(v.outputs[0], a1.inputs[1])
    a2 = n.new("ShaderNodeMath"); a2.operation = "MULTIPLY"; l.new(a1.outputs[0], a2.inputs[0]); l.new(nm.outputs[0], a2.inputs[1])
    a3 = n.new("ShaderNodeMath"); a3.operation = "MULTIPLY"; a3.inputs[1].default_value = alpha; l.new(a2.outputs[0], a3.inputs[0])
    em = n.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*color, 1); em.inputs["Strength"].default_value = strength
    tr = n.new("ShaderNodeBsdfTransparent")
    mix = n.new("ShaderNodeMixShader"); l.new(a3.outputs[0], mix.inputs[0]); l.new(tr.outputs[0], mix.inputs[1]); l.new(em.outputs[0], mix.inputs[2])
    l.new(mix.outputs[0], out.inputs["Surface"])
    _blend(m)
    try: m.use_transparency_overlap = True
    except Exception: pass
    return m


def ribbon(coll, name, pts, widths, m, normal=None):
    """Camera-agnostic smoke/shaft card along a polyline (two crossed ribbons), UV u across, v along (0->1)."""
    bm = bmesh.new(); uv = bm.loops.layers.uv.new()
    pts = [Vector(p) for p in pts]; N = len(pts)
    for cross in (Vector((1, 0, 0)), Vector((0, 1, 0))):
        prev = None
        for i, p in enumerate(pts):
            d = (pts[min(i + 1, N - 1)] - pts[max(i - 1, 0)]).normalized()
            side = d.cross(cross)
            if side.length < 1e-4: side = d.cross(Vector((0, 0, 1)))
            side.normalize(); w = widths[i] if isinstance(widths, (list, tuple)) else widths
            a = bm.verts.new(p - side * w); b = bm.verts.new(p + side * w)
            if prev:
                f = bm.faces.new((prev[0], prev[1], b, a))
                v0, v1 = (i - 1) / (N - 1), i / (N - 1)
                for lp, (uu, vv) in zip(f.loops, ((0, v0), (1, v0), (1, v1), (0, v1))): lp[uv].uv = (uu, vv)
            prev = (a, b)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    o = bpy.data.objects.new(name, me); coll.objects.link(o); o.visible_shadow = False
    return o


def cone_shaft(coll, name, top, bottom, r_top, r_bot, m, seg=16):
    """Light-shaft frustum: UV v = 1 at the top (skylight), 0 at the floor; u around."""
    bm = bmesh.new(); uv = bm.loops.layers.uv.new()
    top, bottom = Vector(top), Vector(bottom); ax = (top - bottom).normalized()
    s1 = ax.orthogonal().normalized(); s2 = ax.cross(s1)
    ring = []
    for k in range(seg):
        a = 2 * math.pi * k / seg; d = s1 * math.cos(a) + s2 * math.sin(a)
        ring.append((bm.verts.new(bottom + d * r_bot), bm.verts.new(top + d * r_top)))
    for k in range(seg):
        a0, b0 = ring[k]; a1, b1 = ring[(k + 1) % seg]
        f = bm.faces.new((a0, a1, b1, b0))
        # u: 0.5 = facing centre of each side panel -> the side fade in shaft_mat softens the silhouette of every panel
        for lp, (uu, vv) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uv].uv = (uu, vv)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    o = bpy.data.objects.new(name, me); coll.objects.link(o); o.visible_shadow = False
    return o



# ------------------------------------------------------------------ true-3D materials (director update: no paint filter)
METALS = ("iron", "brass", "gilt", "coin", "tin", "rust", "bronze")


def pbr(name, base, shadow=None, rim=None, rim_amt=None, paint=None, rough=0.75, metal=0.0, var=0.18, nscale=3.0, **kw):
    """Drop-in for look.toon(): a Principled material with procedural tone variation. It keeps the toon node interface
    (an Emission 'carrier' whose Color input the env_tools overlays - masonry/planks/cobbles - write into, and a Diffuse
    node whose Normal they bump), so the overlays work unchanged; finalize_pbr() then routes both into the Principled."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; n = nt.nodes; l = nt.links
    n.clear(); out = n.new("ShaderNodeOutputMaterial")
    pb = n.new("ShaderNodeBsdfPrincipled"); l.new(pb.outputs[0], out.inputs["Surface"])
    pb.inputs["Roughness"].default_value = rough; pb.inputs["Metallic"].default_value = metal
    tc = n.new("ShaderNodeTexCoord"); nz = n.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = nscale; nz.inputs["Detail"].default_value = 6; nz.inputs["Roughness"].default_value = 0.6
    l.new(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = n.new("ShaderNodeValToRGB")
    lo = tuple(c * (1 - var) for c in base); hi = tuple(min(1, c * (1 + var * 0.6)) for c in base)
    ramp.color_ramp.elements[0].color = (*lo, 1); ramp.color_ramp.elements[1].color = (*hi, 1)
    ramp.color_ramp.elements[0].position = 0.3; ramp.color_ramp.elements[1].position = 0.7
    l.new(nz.outputs["Fac"], ramp.inputs[0])
    em = n.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 0.0
    l.new(ramp.outputs[0], em.inputs["Color"])
    n.new("ShaderNodeBsdfDiffuse")
    # fine roughness / micro bump breakup
    rn = n.new("ShaderNodeTexNoise"); rn.inputs["Scale"].default_value = 25; l.new(tc.outputs["Object"], rn.inputs["Vector"])
    rm = n.new("ShaderNodeMapRange"); rm.inputs["To Min"].default_value = max(0.02, rough - 0.15); rm.inputs["To Max"].default_value = min(1, rough + 0.15)
    l.new(rn.outputs["Fac"], rm.inputs["Value"]); l.new(rm.outputs["Result"], pb.inputs["Roughness"])
    m["pbr"] = 1
    return m


def finalize_pbr(m):
    if not m or not m.get("pbr") or m.get("pbr_done"): return
    nt = m.node_tree; n = nt.nodes; l = nt.links
    pb = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    em = next((x for x in n if x.type == "EMISSION"), None)
    if em and em.inputs["Color"].links:
        l.new(em.inputs["Color"].links[0].from_socket, pb.inputs["Base Color"])
    df = next((x for x in n if x.type == "BSDF_DIFFUSE"), None)
    if df and df.inputs["Normal"].links:
        l.new(df.inputs["Normal"].links[0].from_socket, pb.inputs["Normal"])
    m["pbr_done"] = 1


def finalize_all():
    for m in bpy.data.materials: finalize_pbr(m)


def no_paint_filter(sc, bloom=0.25):
    """bypass the Kuwahara paint filter from style.setup_look (keep a soft bloom)."""
    tree = getattr(sc, "compositing_node_group", None) or getattr(sc, "node_tree", None)
    if not tree: return
    rl = next((x for x in tree.nodes if x.bl_idname == "CompositorNodeRLayers"), None)
    gl = next((x for x in tree.nodes if x.bl_idname == "CompositorNodeGlare"), None)
    if rl and gl:
        tree.links.new(rl.outputs["Image"], gl.inputs[0])
        if "Strength" in gl.inputs:
            try: gl.inputs["Strength"].default_value = bloom
            except Exception: pass


# ------------------------------------------------------------------ storm jars
def bottle_mesh(name, h=0.36, w=0.24, neck=0.05, square=0.75, inner=1.0, seg=24):
    """Square-shouldered thick bottle (ref_lantern_bottle_style) as a lathe with a squircle cross-section."""
    prof = [(0.0, 0.0), (0.46, 0.0), (0.5, 0.03), (0.5, 0.62), (0.44, 0.72), (0.26, 0.8), (neck / w * 1.1, 0.84),
            (neck / w, 0.95), (neck / w * 1.35, 0.97), (neck / w * 1.35, 1.0), (0.0, 1.0)]
    if inner < 1.0:   # inner storm shell: body only
        prof = [(0.0, 0.05), (0.42, 0.05), (0.44, 0.08), (0.44, 0.6), (0.38, 0.69), (0.2, 0.76), (0.0, 0.77)]
    bm = bmesh.new(); rows = []
    for (r, z) in prof:
        row = []
        for k in range(seg):
            a = 2 * math.pi * k / seg; c, s = math.cos(a), math.sin(a)
            q = max(abs(c), abs(s)) ** square           # squircle: push toward a square
            row.append(bm.verts.new((r * w * c / q, r * w * s / q * 0.8, z * h)))
        rows.append(row)
    for i in range(len(rows) - 1):
        for k in range(seg):
            try: bm.faces.new((rows[i][k], rows[i][(k + 1) % seg], rows[i + 1][(k + 1) % seg], rows[i + 1][k]))
            except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    return me


def make_jars(cast, M, variants, h=0.36):
    """variants: list of (cast name, ghost pose, face deg). Returns list of jar collections (excluded source colls)."""
    src = collection("JarSrc")
    glass = glass_mat(); storm = storm_mat(); cork = M.get("cork") or toon("Cork", srgb("#6a4a30"), srgb("#2a1a14"))
    brass = M["brass"]
    gme = bottle_mesh("JarGlassMesh", h=h); sme = bottle_mesh("JarStormMesh", h=h, inner=0.8)
    out = []
    for i, (nm, pose, deg) in enumerate(variants):
        c = bpy.data.collections.new(f"JAR_{i}"); src.children.link(c)
        g = bpy.data.objects.new(f"Jar{i}_glass", gme); c.objects.link(g); g.data.materials.clear() if not gme.materials else None
        if not gme.materials: gme.materials.append(glass)
        s = bpy.data.objects.new(f"Jar{i}_storm", sme); c.objects.link(s)
        if not sme.materials: sme.materials.append(storm)
        g.visible_shadow = False; s.visible_shadow = False
        B = Batch(); B.cyl((0, 0, h * 1.03), 0.026, 0.05, seg=10); cb = B.finish(f"Jar{i}_cork", cork, c)
        B = Batch(); B.cyl((0, 0, h * 0.955), 0.034, 0.016, seg=12); B.cyl((0, 0, 0.004), 0.12, 0.008, seg=16); B.finish(f"Jar{i}_brass", brass, c)
        if nm:
            gc = cast.pose(nm, pose, "ghost", seed=f"jar{i}")
            if gc:
                hgt = cast.base[nm][1].get("height_m", 1.65) if nm in cast.base else 1.65
                sc = (h * 0.6) / max(hgt, 1.0)
                e = bpy.data.objects.new(f"Jar{i}_ghost", None); c.objects.link(e)
                e.instance_type = "COLLECTION"; e.instance_collection = gc
                e.location = (0, 0, h * 0.06); e.rotation_euler = (0, 0, R(deg)); e.scale = (sc,) * 3
                e.visible_shadow = False
        out.append(c)
    lc = bpy.context.view_layer.layer_collection.children.get(src.name)
    if lc: lc.exclude = True
    return out


def inst(coll, src, loc, rz=0.0, s=1.0, name=None):
    e = bpy.data.objects.new(name or f"I_{src.name}", None); coll.objects.link(e)
    e.instance_type = "COLLECTION"; e.instance_collection = src
    e.location = loc; e.rotation_euler = (0, 0, rz); e.scale = (s, s, s)
    return e


# ------------------------------------------------------------------ misc
def text(coll, name, body, size, loc, rot, m, extrude=0.004, align="CENTER"):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = body; cu.size = size; cu.extrude = extrude
    cu.align_x = align; cu.align_y = "CENTER"
    o = bpy.data.objects.new(name, cu); coll.objects.link(o); o.location = loc; o.rotation_euler = rot
    cu.materials.append(m)
    return o


def light(coll, name, kind, loc, energy, color, size=0.2, rot=None, target=None, spot=None, blend=0.3, shadow=False, volume=1.0, cutoff=None):
    d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = color
    if kind == "AREA": d.size = size
    elif kind != "SUN": d.shadow_soft_size = size
    if kind == "SPOT": d.spot_size = R(spot or 45); d.spot_blend = blend
    d.use_shadow = shadow
    try: d.use_custom_distance = True; d.cutoff_distance = cutoff or 400.0
    except Exception: pass
    try: d.volume_factor = volume
    except Exception: pass
    o = bpy.data.objects.new(name, d); coll.objects.link(o); o.location = loc
    if target is not None:
        o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    elif rot is not None:
        o.rotation_euler = rot
    return o


def camera(coll, name, lens, loc, look, fstop=None, focus=None, shift=(0, 0)):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_start = 0.02; cd.clip_end = 600
    cd.shift_x, cd.shift_y = shift
    o = bpy.data.objects.new(name, cd); coll.objects.link(o)
    o.location = loc; o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    if fstop:
        cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
        cd.dof.focus_distance = focus or (Vector(look) - Vector(loc)).length
    return o


def setup_render(sc, samples=16, vol_end=120.0, look="AgX - Medium High Contrast", kuwahara=None):
    from style import setup_look
    setup_look(sc, ink=False)
    sc.render.resolution_x, sc.render.resolution_y = 960, 540
    e = sc.eevee
    for k, v in (("taa_render_samples", int(os.environ.get("SAMPLES", samples))), ("use_gtao", True), ("volumetric_tile_size", "8"),
                 ("volumetric_samples", 48), ("volumetric_end", vol_end), ("volumetric_start", 0.1), ("use_volumetric_shadows", False),
                 ("use_shadows", True), ("use_raytracing", True), ("ray_tracing_method", "SCREEN"), ("light_threshold", 0.004),
                 ("shadow_ray_count", 1), ("shadow_step_count", 4)):
        try: setattr(e, k, v)
        except Exception as ex: print("eevee", k, ex)
    try:
        o_ = e.ray_tracing_options; o_.resolution_scale = "2"; o_.screen_trace_quality = 0.5; o_.trace_max_roughness = 0.25
    except Exception as ex: print("rt", ex)
    try: sc.view_settings.look = look
    except Exception: pass
    if os.environ.get("PAINT", "0") != "1":
        no_paint_filter(sc)
    if kuwahara is not None:
        tree = getattr(sc, "compositing_node_group", None) or getattr(sc, "node_tree", None)
        if tree:
            for nd in tree.nodes:
                if nd.bl_idname == "CompositorNodeKuwahara":
                    if "Size" in nd.inputs: nd.inputs["Size"].default_value = kuwahara
                    if hasattr(nd, "size"): nd.size = kuwahara


def render_shots(sc, cams, prefix, shots, show=None, pct=100):
    import time
    os.makedirs(OUT, exist_ok=True)
    sc.render.resolution_percentage = pct; sc.render.image_settings.file_format = "PNG"
    allshow = {o for k, v in (show or {}).items() if not k.startswith("!") for o in v}
    for s in shots:
        if s not in cams: continue
        for o in allshow: o.hide_render = True
        for o in (show or {}).get(s, []): o.hide_render = False
        hide = (show or {}).get("!" + s, [])
        for o in hide: o.hide_render = True
        sc.camera = cams[s]
        sc.render.filepath = os.path.join(OUT, f"{prefix}_{s}.png")
        t = time.time(); bpy.ops.render.render(write_still=True)
        for o in hide: o.hide_render = False
        print(f"RENDERED {prefix}_{s} {time.time() - t:.1f}s", flush=True)
