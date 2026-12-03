"""Trepal film: 3D kit on top of the Romand rk.py look (STYLE_V2: amber world, black void, cool key + warm rim on
figures, one RED accent, heavy vignette).

People: MakeHuman CC0 bodies (real proportions, real rig) in MakeHuman CC0 clothes (real garment meshes) recoloured to
muted late-1980s Florida tones, with the house blank egg head (no face is ever modelled). Props and furniture: Poly
Haven CC0 scans (ph.model). Run inside bpy (Blender 5.2 module):  source ~/render_env/env.sh; python3 script.py"""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
for p in (os.path.join(HERE, "lib"), HERE):
    if p not in sys.path:
        sys.path.insert(0, p)
os.environ.setdefault("PH_CACHE", os.path.join(HERE, "assets", "polyhaven"))
import bpy
import numpy as np
from mathutils import Vector, Matrix, Euler
import rk
from rk import M, box, cyl, sphere, empty, mat, area, spot, point
import human as H
import poses as PO

# ------------------------------------------------------------------------------------------------ wardrobe
# (asset, hue, sat, val) per garment; colours are muted so the amber light keeps the world one colour, but each
# garment still reads as real cloth (texture folds, seams, collars).
WARDROBE = {
    "polo":      [("male_casualsuit06", 0.5, 0.25, 0.85), ("shoes01", 0.5, 0.6, 0.7)],       # polo shirt + jeans
    "shirt":     [("male_casualsuit01", 0.5, 0.15, 1.25), ("shoes03", 0.5, 1.0, 1.2)],      # button shirt + jeans
    "stripe":    [("male_casualsuit03", 0.5, 0.2, 1.3), ("shoes04", 0.5, 0.7, 0.9)],
    "suit":      [("male_elegantsuit01", 0.5, 0.25, 1.6), ("shoes03", 0.5, 1.0, 1.4)],     # detective / lawyer
    "work":      [("male_worksuit01", 0.5, 0.2, 1.1), ("shoes02", 0.5, 0.5, 0.8)],
    "w_blouse":  [("female_elegantsuit01", 0.5, 0.25, 1.5), ("shoes03", 0.5, 1.0, 1.4)],   # blouse + skirt
    "w_casual":  [("female_casualsuit02", 0.5, 0.0, 1.0), ("shoes05", 0.5, 0.5, 0.8)],     # tee + shorts (print hidden by post grade? check)
    "teen":      [("male_casualsuit04", 0.5, 0.15, 1.0), ("shoes06", 0.5, 0.4, 0.9)],
}
# plain-colour variants (same garment mesh, solid fabric) so crowds don't all wear the same print
PLAIN = {"suit_white": (0.46, 0.46, 0.44), "w_blouse_navy": (0.08, 0.1, 0.16), "w_blouse_cream": (0.7, 0.65, 0.55), "w_blouse_rose": (0.45, 0.3, 0.3),
         "suit_grey": (0.25, 0.25, 0.25), "shirt_blue": (0.25, 0.32, 0.45), "polo_green": (0.2, 0.3, 0.22)}
WARDROBE["work"] = WARDROBE["shirt"]          # Pye: plain khaki work shirt + jeans (overalls read as bare clay)
PLAIN["work"] = (0.42, 0.36, 0.26)
# printed tees (female_casualsuit01/02, male_casualsuit02/04) are never used: their print reads as a logo
WARDROBE["teen"] = [("male_casualsuit01", 0.5, 0.1, 0.85), ("shoes06", 0.5, 0.4, 0.9)]
WARDROBE["w_casual"] = WARDROBE["w_blouse"]
PLAIN["w_casual"] = (0.3, 0.36, 0.42)          # Peggy at home: a plain cotton dress
# the casualsuit06 polo has a print on the back that reads as a logo: "polo" is the plain button shirt, tinted
WARDROBE["polo"] = [("male_casualsuit01", 0.5, 0.15, 1.25), ("shoes01", 0.5, 0.6, 0.7)]
PLAIN["polo"] = (0.36, 0.38, 0.33)
for _k in [k for k in PLAIN if k not in ("work", "w_casual", "polo")]:
    WARDROBE[_k] = WARDROBE[_k.rsplit("_", 1)[0]]
HAIR = {"man": "short02", "beard": "short04", "woman": "bob02", "teen": "short01", "long": "long01", "pony": "ponytail01"}
KIND = {   # MakeHuman body
    "man": dict(gender=1.0, years=40, muscle=0.5, weight=0.5, height=0.5),
    "heavy": dict(gender=1.0, years=42, muscle=0.45, weight=0.75, height=0.5),
    "woman": dict(gender=0.0, years=40, muscle=0.45, weight=0.45, height=0.45),
    "teen": dict(gender=1.0, years=16, muscle=0.5, weight=0.4, height=0.55),
}


def clay_skin(name):
    """Pale-cream clay for the figure's skin: matte, faint SSS, no pores (mannequin, not a person)."""
    return rk.mat(name, (0.86, 0.84, 0.79), 0.62)


class Fig:
    """A faceless figure. .h is the MakeHuman Human; .root the empty to place/turn it; .parts its meshes."""

    def __init__(self, name, kind="man", outfit="polo", hair=None, seed=0):
        K = KIND[kind]
        h = H.Human(name, eyebrows=None, eyelashes=None, eyes=False, skin=None, **K)
        sk = clay_skin(name + "_clay")
        h.body.data.materials.clear(); h.body.data.materials.append(sk)
        plain = PLAIN.get(outfit) if outfit else None
        for (asset, hu, sa, va) in (WARDROBE[outfit if outfit in WARDROBE else outfit.rsplit("_", 1)[0]] if outfit else []):
            o = H.add_asset(h, "clothes", asset, hue=hu, sat=sa, val=va, rough=0.85, sheen=0.3)
            if plain and "shoes" not in asset:
                if outfit == "w_casual":       # a dress: one fabric is right
                    o.data.materials.clear(); o.data.materials.append(rk.mat("cloth_" + outfit, plain, 0.85))
                else:                          # tint the real garment texture (keeps shirt vs jeans contrast)
                    m = o.data.materials[0]; N = m.node_tree.nodes; L = m.node_tree.links
                    pb = N["Principled BSDF"]
                    src = pb.inputs['Base Color'].links[0].from_socket if pb.inputs['Base Color'].links else None
                    if src is not None:
                        mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
                        mx.inputs['Factor'].default_value = 0.85
                        L.new(src, mx.inputs[6]); mx.inputs[7].default_value = (*[min(1.0, c * 2.2) for c in plain], 1)
                        L.new(mx.outputs[2], pb.inputs['Base Color'])
        if hair:
            H.add_asset(h, "hair", HAIR[hair], hue=0.5, sat=0.0, val=0.55, rough=0.5)
        self.h = h; self.name = name; self.kind = kind
        self._blank_head(sk)
        self.root = empty(name + "_root")
        h.arm.parent = self.root
        rk.STATE["figs"].append(self.root)
        for o in h.parts:
            if o.parent is None:
                o.parent = self.root

    def _blank_head(self, sk):
        """Delete the face (head-weighted skin) and seat a smooth egg head on the head bone. No face, ever."""
        h = self.h
        import bmesh
        # geometric cut in the rest pose: every skin vertex above the head joint goes (face, ears, scalp)
        hz = h.bone_head("head").z + 0.03
        mw = h.body.matrix_world
        bm = bmesh.new(); bm.from_mesh(h.body.data); bm.verts.ensure_lookup_table()
        ny = h.bone_head("head").y
        def gone(v):
            w = mw @ v.co
            return w.z > hz or (w.z > hz - 0.085 and w.y < ny - 0.035)
        kill = [f for f in bm.faces if all(gone(v) for v in f.verts)]
        bmesh.ops.delete(bm, geom=kill, context='FACES_ONLY'); bm.to_mesh(h.body.data); bm.free()
        base = h.bone_head("head"); top = h.bone_tail("head")
        L = (top - base).length
        c = base + Vector((0, -0.014, 0.048))
        e = sphere(self.name + "_egg", c, 0.095, sk, (0.84, 1.04, 1.33), seg=48)
        e.rotation_euler = Euler((math.radians(-8), 0, 0))
        mw = e.matrix_world.copy(); e.parent = h.arm; e.parent_type = 'BONE'; e.parent_bone = "head"
        bpy.context.view_layer.update(); e.matrix_world = mw
        h.parts.append(e)
        # neck plug: fills the cut between collar and egg whatever the head pitch
        nk = sphere(self.name + "_neckplug", base + Vector((0, 0.0, 0.0)), 0.055, sk, (1.0, 1.0, 1.35), seg=24)
        mw = nk.matrix_world.copy(); nk.parent = h.arm; nk.parent_type = 'BONE'; nk.parent_bone = "neck02" if "neck02" in h.arm.pose.bones else "head"
        bpy.context.view_layer.update(); nk.matrix_world = mw
        h.parts.append(nk)

    def place(self, loc, heading=0.0):
        """heading: degrees about Z; 0 faces -Y (rest pose)."""
        self.root.location = loc; self.root.rotation_euler = (0, 0, math.radians(heading))
        bpy.context.view_layer.update()
        return self

    # ---- poses (all natural: weight on one leg, arms at the sides or doing something; never behind the body)
    def _neutral(self):
        """The pose library rotates bones about WORLD axes (rest pose faces -Y). Pose with the root un-rotated, then
        restore the heading, so lean / look / arm 'forward' are relative to the body whatever way it faces."""
        rz = self.root.rotation_euler.z
        self.root.rotation_euler.z = 0.0; bpy.context.view_layer.update()
        return rz

    def _restore(self, rz):
        self.root.rotation_euler.z = rz; bpy.context.view_layer.update()

    def stand(self, lean=0.0, weight="L", twist=0.0, look=(0, 0)):
        rz = self._neutral()
        self._stand(lean, weight, twist, look)
        self._restore(rz)
        return self

    def _stand(self, lean=0.0, weight="L", twist=0.0, look=(0, 0)):
        H.reset_pose(self.h); PO.stand(self.h, lean=lean, weight=weight, twist=twist)
        PO.arm_down(self.h, "L", out=0.08, fwd=0.16, bend=22); PO.arm_down(self.h, "R", out=0.08, fwd=0.14, bend=20); PO.rest_hand(self.h, "L"); PO.rest_hand(self.h, "R")
        PO.head(self.h, pitch=max(-20, min(18, look[0])), yaw=look[1])
        return self

    def walk(self, phase=0.25, stride=24, swing=18):
        """Mid-stride walk frame (legs from the lib cycle, arms hanging and swinging, never raised)."""
        rz = self._neutral()
        h = self.h
        H.reset_pose(h)
        ph = 2 * math.pi * phase
        for sd in ("L", "R"):
            p = ph + (0 if sd == "L" else math.pi)
            hip = stride * math.sin(p)
            knee = 6 + 28 * max(0.0, math.sin(p + 1.3)) ** 1.5
            h.rot(f"upperleg01.{sd}", (1, 0, 0), -hip)
            h.rot(f"lowerleg01.{sd}", (1, 0, 0), knee)
            h.rot(f"foot.{sd}", (1, 0, 0), -8 * math.sin(p + 0.6))
        for sd in ("L", "R"):
            p = ph + (math.pi if sd == "L" else 0)
            PO.arm_down(h, sd, out=0.08, fwd=0.35 * math.sin(p), bend=18 + 10 * max(0, math.sin(p)))
            PO.rest_hand(h, sd)
        h.rot("spine03", (0, 0, 1), 4 * math.sin(ph))
        # lowest foot on the ground
        bpy.context.view_layer.update()
        lo = min(h.bone_tail(f"foot.{sd}").z for sd in ("L", "R"))
        self.h.arm.location.z -= lo - 0.02
        self._restore(rz)
        return self

    def reach(self, side, world_target, elbow=(0, 0.4, -1)):
        """Hand to a world point (temporarily works in rig space)."""
        bpy.context.view_layer.update()
        R = self.root.matrix_world.to_3x3()
        el = Vector((abs(elbow[0]) * H.SIDE[side], elbow[1], elbow[2]))   # x = outward, whatever the side
        PO.hand_reach(self.h, side, Vector(world_target), elbow=tuple(R @ el))
        PO.rest_hand(self.h, side, 30)
        return self

    def all_meshes(self):
        return [o for o in self.root.children_recursive if o.type == 'MESH']


def seat(fig, seat_world, facing_deg, feet_fwd=0.48, hands=("thigh", "thigh"), lean=6.0, look=None, knees_out=0.12):
    """Seat a figure naturally on a chair: pelvis on the seat, feet planted forward, spine leaning a little, hands on
    thighs or on a world point (table edge, glass). facing_deg: 0 = +X, 90 = +Y."""
    import sitpose as SP
    class _P:
        pass
    p = _P(); p.h = fig.h
    fig.h.arm.parent = None
    fig.h.arm.matrix_world = Matrix.Identity(4)
    bpy.context.view_layer.update()
    s = SP.Seat(p, seat_world, facing_deg)
    a = math.radians(facing_deg); fw = Vector((math.cos(a), math.sin(a), 0)); sd = Vector((-fw.y, fw.x, 0))
    base = Vector((seat_world[0], seat_world[1], 0.09))
    # character's left is +sd (sd = fw rotated +90 deg): left foot on the left, no crossed legs
    s.legs({"L": base + fw * feet_fwd + sd * 0.13, "R": base + fw * (feet_fwd - 0.04) - sd * 0.13}, knees_out=knees_out)
    s.lean(lean)
    for side, hnd in zip(("L", "R"), hands):
        if hnd == "thigh":
            s.hand_on_thigh(side)
        elif hnd is not None:
            s.hand(side, hnd, grip=0.4)
    if look is not None:
        s.head(look)
    fig.h.arm.matrix_world = s.M
    bpy.context.view_layer.update()
    return s


def chair(seat_xy, face_deg, aid="painted_wooden_chair_02", back=0.06, height=0.92):
    """Chair whose front faces face_deg (0 = +X), seat centre a little behind the pelvis point. Poly Haven chairs
    face -Y at rz=0, so rz = face + 90."""
    a = math.radians(face_deg)
    p = (seat_xy[0] - math.cos(a) * back, seat_xy[1] - math.sin(a) * back, 0)
    try:
        return ph(aid, p, rz=face_deg + 90, height=height)[0]
    except Exception as e:
        print("chair skip", e)


# ------------------------------------------------------------------------------------------------ Poly Haven props
def ph(aid, loc=(0, 0, 0), rz=0.0, scale=1.0, height=None, width=None, floor=True, only=None):
    """Import a Poly Haven model; optional height/width fit; drop it onto loc.z."""
    import ph as PH
    root, ms = PH.model(aid, loc=(0, 0, 0), rot_z=0.0, scale=1.0)
    if only:
        keep = [o for o in ms if o.name == only or o.name.startswith(only + ".")]
        for o in ms:
            if o not in keep:
                bpy.data.objects.remove(o)
        ms = keep
    lo, hi = PH.bounds(ms)
    s = scale
    if height:
        s = height / max(1e-6, hi.z - lo.z)
    elif width:
        s = width / max(1e-6, max(hi.x - lo.x, hi.y - lo.y))
    root.scale = (s, s, s); bpy.context.view_layer.update()
    lo, hi = PH.bounds(ms)
    c = (lo + hi) / 2
    root.location = Vector(loc) - Vector((c.x, c.y, lo.z if floor else c.z)) + Vector((0, 0, 0))
    bpy.context.view_layer.update()
    # rotate about the placed centre
    if rz:
        piv = empty(aid + "_piv", (0, 0, 0))
        bpy.context.view_layer.update()
        root.parent = piv; root.matrix_parent_inverse = Matrix.Identity(4)
        root.location = root.location - Vector((loc[0], loc[1], 0))     # model centred on the pivot origin
        piv.location = (loc[0], loc[1], 0); piv.rotation_euler.z = math.radians(rz)
        bpy.context.view_layer.update()
        return piv, ms
    return root, ms


def ph_tex(aid, scale=1.0, tint=None, name=None):
    import ph as PH
    return PH.texture(aid, scale=scale, tint=tint, name=name)
