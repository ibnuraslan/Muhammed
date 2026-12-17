"""C33 LoadedGloves v101: all animation (cast, props, camera, compositor) on top of build_set.py's file.
blender -b set.blend --python animate.py -- out.blend
Timeline (60 fps) follows TIMING.md / the director plan beat table. Frames are film frames (1..3780).
"""
import bpy, sys, os, math, random
from mathutils import Vector as V, Matrix as M, Euler as E
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import posekit as pk
OUT = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene
O = bpy.data.objects
CZ = 0.8
NOW = V((0, 40, 0))
STEP = 2  # key every 2 frames

CAST = ['leo', 'adam', 'harold', 'benny', 'mia']
for n in CAST:
    O[n + '_body'].modifiers['Armature'].show_viewport = False
# meshes are not evaluated while baking (100x faster pose updates); restored after the bake
_HIDDEN = [(o, o.hide_viewport) for o in bpy.data.objects if o.type in ('MESH', 'FONT', 'CURVE')]
for o, _h in _HIDDEN:
    o.hide_viewport = True


def rotc(v, rz):
    c, s = math.cos(math.radians(rz)), math.sin(math.radians(rz))
    return V((v[0] * c - v[1] * s, v[0] * s + v[1] * c, v[2]))


def w2c(p, loc, rz):
    return tuple(rotc(V(p) - V(loc), -rz))


def c2w(p, loc, rz):
    return tuple(rotc(V(p), rz) + V(loc))


def ss(t):
    return pk.smooth(t)


def seg(f, f0, f1):
    return ss((f - f0) / max(1, f1 - f0))


def lerp(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(len(a)))


# ---------------------------------------------------------------- locomotion
class Walker:
    """Footstep-locked locomotion. Root path keys: (frame, (x,y,z_floor), rotz). Steps: list of (side, f_lift, f_land, (x,y))."""
    def __init__(self, ao, ankle_h, hipdrop=-0.035):
        self.ao = ao; self.ankle = ankle_h; self.hipdrop = hipdrop
        self.path = []; self.steps = []; self.feet0 = {}

    def root(self, f):
        P = self.path
        if f <= P[0][0]: return P[0][1], P[0][2]
        for (f0, p0, r0), (f1, p1, r1) in zip(P, P[1:]):
            if f0 <= f <= f1:
                t = ss((f - f0) / max(1, f1 - f0)) if getattr(self, 'ease', True) else (f - f0) / max(1, f1 - f0)
                return lerp(p0, p1, t), r0 + (r1 - r0) * t
        return P[-1][1], P[-1][2]

    def foot(self, side, f):
        pos = self.feet0[side]; z0 = pos[2]
        for (sd, fl, fa, xy) in self.steps:
            if sd != side: continue
            if f >= fa:
                pos = (xy[0], xy[1], z0 if len(xy) < 3 else xy[2]); z0 = pos[2]
            elif fl <= f < fa:
                t = (f - fl) / (fa - fl)
                tgt = (xy[0], xy[1], z0 if len(xy) < 3 else xy[2])
                p = lerp(pos, tgt, ss(t))
                return (p[0], p[1], p[2] + 0.07 * math.sin(math.pi * t))
        return pos

    def lifting(self, f):
        for (sd, fl, fa, xy) in self.steps:
            if fl <= f < fa: return sd, (f - fl) / (fa - fl)
        return None, 0


def stance(p, rz, w=0.11, stag=0.0):
    """world foot positions (x,y,z) for a stance at p facing rz; stag>0 puts the left foot forward"""
    l = c2w((w, -stag, 0), (p[0], p[1], 0), rz); r = c2w((-w, stag, 0), (p[0], p[1], 0), rz)
    return {'L': (l[0], l[1], p[2]), 'R': (r[0], r[1], p[2])}


def steps_line(p0, p1, rz, n, f0, dur, first='R', w=0.11, stag_end=0.0):
    """n alternating steps from p0 to p1 (character heading rz while walking); the last two steps form a stance at p1"""
    out = []; side = first; f = f0
    for i in range(1, n + 1):
        t = min(1.0, i / max(1, n - 1)) if n > 1 else 1.0
        c = V(p0).lerp(V(p1), t)
        st = stance(c, rz, w, stag_end if i >= n - 1 else 0.0)
        out.append((side, int(f), int(f + dur), st[side][:2] + (p1[2],)))
        side = 'L' if side == 'R' else 'R'; f += dur * 0.8
    return out


def feet_spec(wk, f, loc, rz, extra=None):
    spec = {}
    for side, sgn in (('L', 1), ('R', -1)):
        fw = wk.foot(side, f)
        tgt = (fw[0], fw[1], fw[2] + wk.ankle)
        spec['ik_foot.' + side] = (w2c(tgt, loc, rz), (sgn * 0.05, -1, 0.1))
        spec['foot.' + side] = (sgn * 0.04, -1, -0.42)
    sd, t = wk.lifting(f)
    bob = 0.012 * math.sin(math.pi * t) if sd else 0.0
    spec['hips_loc'] = (0, 0, wk.hipdrop + bob)
    return spec


def walk_arms(wk, f, amp=0.18):
    sd, t = wk.lifting(f)
    sw = 0.0
    if sd:
        sw = (1 if sd == 'L' else -1) * math.sin(math.pi * t) * amp
    return {'upperarm.L': (0.17, -sw, -1), 'forearm.L': (0.10, -0.15 - sw, -1), 'hand.L': (0.06, -0.12 - sw, -1),
            'upperarm.R': (-0.17, sw, -1), 'forearm.R': (-0.10, -0.15 + sw, -1), 'hand.R': (-0.06, -0.12 + sw, -1)}


def merge(*ds):
    out = {}
    for d in ds:
        if d: out.update(d)
    return out


def bake(ao, frames, fn):
    """fn(f) -> (loc, rotz, spec). Keys every frame in `frames`."""
    for f in frames:
        loc, rz, spec = fn(f)
        pk.key(ao, f, spec, loc=loc, rotz=rz)


def span(a, b, step=STEP):
    return list(range(a, b + 1, step)) + ([b] if (b - a) % step else [])


# glove centre offset from the wrist along the hand bone (build_set: origin at bone head + 0.075)
GLOVE_OFF = 0.075
GLOVE_FRONT = 0.20

# ================================================================ LEO (injured, gold)
leo = O['leo']
LA = 0.10  # ankle height
wL = Walker(leo, LA)
L0 = (0.45, 0.0, CZ)
# stance: left foot forward (toward -X since he faces -X)
LP1 = (1.20, 0.10, CZ); LP2 = (1.50, 1.00, CZ); LP3 = (1.50, 1.50, CZ)
wL.feet0 = stance(L0, -90, 0.12, 0.14)
wL.path = [(1, L0, -90), (106, L0, -90), (176, LP1, -95), (636, LP1, -95), (712, LP2, -70), (1582, LP2, -70), (1665, LP3, -45)]
wL.steps = (steps_line(L0, LP1, -92, 4, 108, 20, 'R', 0.12, 0.14) + steps_line(LP1, LP2, -80, 4, 640, 22, 'R', 0.12, 0.10)
            + steps_line(LP2, LP3, -55, 2, 1586, 44, 'R', 0.11, 0.0))


DROPPED = {'upperarm.L': (0.20, -0.05, -1), 'forearm.L': (0.02, -0.75, 0.10), 'hand.L': (0.0, -0.7, 0.25)}   # lead hand low by his own waist
LEO_DOWN = {'upperarm.L': (0.24, 0.02, -1), 'forearm.L': (0.14, -0.12, -1), 'hand.L': (0.08, -0.12, -1),
            'upperarm.R': (-0.24, 0.02, -1), 'forearm.R': (-0.14, -0.12, -1), 'hand.R': (-0.08, -0.12, -1)}   # gloved arms clear of the thighs


def leo_pose(f):
    if f >= 3700:   # loop: replay the opening (Leo in guard, about to be hit)
        return leo_pose(min(25, max(1, int(1 + (f - 3700) * 24 / 79))))
    loc, rz = wL.root(f)
    sp = feet_spec(wL, f, loc, rz)
    if f <= 24:          # slow-motion: Adam's cross travels in; Leo's lead hand has dropped (why it lands)
        up = merge(pk.TIGHT, DROPPED)
    elif f <= 103:       # impact at 25: head snaps away (slow), body twists
        t = seg(f, 25, 70)
        up = merge(pk.TIGHT, DROPPED, {'head': ((0.18 * t, -0.05, 1), 28 * t), 'neck': ((0.08 * t, -0.1, 1), 10 * t),
                              'chest': ((0.06 * t, 0.03 * t, 1), 8 * t)})
    elif f <= 180:       # stagger back, guard loose
        t = seg(f, 104, 150)
        tr = seg(f, 140, 176)   # the lead hand comes back up only after Cole's arm has retracted (no arm-through-arm)
        up = merge(pk.blend(merge(pk.TIGHT, DROPPED), pk.GUARD, tr), {'head': ((0.18 * (1 - t), 0.04 * t, 1), 28 * (1 - t)), 'chest': ((0.06 * (1 - t), 0.06, 1), 0)})
    elif f <= 600:       # covering up against the ropes, taking shots
        hit = [205, 235, 291, 328, 620]
        k = max([0] + [max(0, 1 - abs(f - (h + 7)) / 18) for h in hit])
        up = merge(pk.TIGHT, {'head': ((0.10 * k, 0.05 * k - 0.04, 1), 18 * k), 'spine': (0, -0.12, 1)})
    elif f <= 720:
        up = merge(pk.TIGHT, {'spine': (0, -0.12, 1), 'head': (0, -0.15, 1)})
    elif f <= 905:       # still covering up in his corner, rocked by the jab-cross
        k = max([0] + [max(0, 1 - abs(f - (h + 7)) / 18) for h in (762, 822, 868)])
        up = merge(pk.TIGHT, {'spine': (0, -0.12, 1), 'head': ((0.10 * k, 0.05 * k - 0.15, 1), 18 * k)})
    elif f <= 1580:      # fight over: arms drop, head low, standing in his corner (gold gloves hanging)
        t = seg(f, 905, 960)
        up = pk.blend(merge(pk.TIGHT, {'head': (0, -0.15, 1)}),
                      merge(LEO_DOWN, {'head': (0, -0.30, 1), 'neck': (0, -0.2, 1), 'chest': (0, -0.06, 1)}), t)
    else:                # walks to the stool and sits (1655-1720), stays seated head bowed until 2480
        up = merge(LEO_DOWN, {'head': (0, -0.30, 1), 'neck': (0, -0.2, 1), 'chest': (0, -0.06, 1)})
    sp.update(up)
    if f >= 1665:
        # sit: hips back over the stool seat, feet planted in front
        t = seg(f, 1668, 1735)
        tu = seg(f, 2480, 2540)  # stand up again
        t = t * (1 - tu)
        loc = (1.50 + (1.70 - 1.50) * t, 1.50 + (1.70 - 1.50) * t, CZ); rz = -45
        sp['hips_loc'] = (0, 0.06 * t, -0.035 - 0.235 * t)   # pelvis ~10 cm above the seat: sits ON the stool
        for side, sgn in (('L', 1), ('R', -1)):
            fw = c2w((sgn * 0.11, -0.28 * t, 0), loc, rz)
            sp['ik_foot.' + side] = (w2c((fw[0], fw[1], CZ + LA), loc, rz), (sgn * 0.08, -1, 0.15))
        bow = seg(f, 1720, 1800) * (1 - tu)
        sp.update({'spine': (0, -0.25 * t - 0.1 * bow, 1), 'chest': (0, -0.15 * t - 0.15 * bow, 1),
                   'neck': (0, -0.35 * t - 0.2 * bow, 1), 'head': (0, -0.45 * t - 0.25 * bow, 1)})
        if f >= 1900:   # gloves are off (set down beside the stool), hands rest on the thighs
            kn = (0.11, -0.30, 0.50 + 0.0)
            for side, sgn in (('L', 1), ('R', -1)):
                tgt = (sgn * 0.14, -0.24 - 0.02 * bow, 0.69 - 0.235 * t + 0.26 * tu)   # hands rest ON the thighs
                sp['ik_hand.' + side] = (tgt, (sgn * 0.6, 0.4, -0.2))
                sp['hand.' + side] = (sgn * 0.05, -0.8, -0.6)
        if f >= 2540:   # walks off with Harold toward the -X side
            pass
    if f >= 2545:
        loc, rz = wL2.root(f)
        sp = merge(feet_spec(wL2, f, loc, rz), walk_arms(wL2, f, 0.12), {'head': (0, -0.30, 1), 'neck': (0, -0.2, 1), 'chest': (0, -0.04, 1)})
    return loc, rz, sp


# Leo walking away (S8) from standing by the stool
wL2 = Walker(leo, LA)
wL2.feet0 = stance(LP3, -45, 0.11)
wL2.path = [(2545, LP3, -45), (2585, (1.40, 1.42, CZ), -77), (2720, (-0.6, 0.95, CZ), -77)]
wL2.steps = steps_line((1.40, 1.42, CZ), (-0.6, 0.95, CZ), -77, 5, 2560, 38, 'R', 0.11)

# ================================================================ ADAM (cheater, red)
adam = O['adam']
AA = 0.09
wA = Walker(adam, AA)
A0 = (-0.33, 0.0, CZ)
AP1 = (0.36, 0.05, CZ); AP2 = (0.75, 0.80, CZ); AP3 = (0.15, -0.35, CZ)
wA.feet0 = stance(A0, 90, 0.12, 0.14)
wA.path = [(1, A0, 90), (180, A0, 90), (204, AP1, 90), (636, AP1, 90), (712, AP2, 105), (1005, AP2, 105), (1114, AP3, 0)]
wA.steps = (steps_line(A0, AP1, 90, 3, 182, 14, 'L', 0.12, 0.14) + steps_line(AP1, AP2, 95, 4, 640, 22, 'L', 0.12, 0.12)
            + steps_line(AP2, AP3, -150, 3, 1010, 40, 'R', 0.11, 0.0))
# impact point on Leo's left cheek (world) and Harold's grip point
CHEEK = c2w((0.055, -0.10, 1.70 - 0.03), L0, -90)


def adam_pose(f):
    loc, rz = wA.root(f)
    sp = feet_spec(wA, f, loc, rz)
    sh = V(c2w((-0.20, 0.0, 1.49 - 0.03), loc, rz))
    if f <= 140:
        # slow-motion cross: wrist travels to the cheek by 25, follows through slightly, retracts from 104
        tgt_full = V(CHEEK) - (V(CHEEK) - sh).normalized() * (GLOVE_FRONT + 0.01)
        guard_w = V(c2w((-0.10, -0.30, 1.45), loc, rz))
        if f <= 25: t = ss(0.25 + 0.75 * (f - 1) / 24)
        elif f <= 103: t = 1.0
        else: t = 1 - seg(f, 104, 140)
        tw = guard_w.lerp(tgt_full, t)
        up = merge(pk.GUARD, {'ik_hand.R': (w2c(tw, loc, rz), (-0.8, 0.2, -0.6)), 'hand.R': tuple(rotc(V(CHEEK) - sh, -rz)),
                              'chest': ((0.10 * t, -0.10, 1), 20 * t), 'spine': ((0.04 * t, -0.08, 1), 8 * t)})
    elif f <= 600:
        jab = max(max(0, 1 - abs(f - 212) / 9), max(0, 1 - abs(f - 298) / 9))
        cross = max(0, 1 - abs(f - 242) / 10); cross2 = max(max(0, 1 - abs(f - 628) / 10), max(0, 1 - abs(f - 335) / 10))
        up = pk.GUARD
        if jab: up = pk.punch('L', jab, (0, -1, 0.15))
        if cross or cross2: up = pk.punch('R', max(cross, cross2), (0.05, -1, 0.15))
        up = dict(up)
        bob = 0.015 * math.sin(f / 9.0)
        sp['hips_loc'] = (0, 0, sp['hips_loc'][2] + bob)
    elif f <= 905:
        j2 = max(0, 1 - abs(f - 762) / 9); c2 = max(0, 1 - abs(f - 822) / 10); j3 = max(0, 1 - abs(f - 868) / 9)
        up = merge(pk.GUARD, {'head': (0, -0.06, 1)})
        if j2 or j3: up = merge(pk.punch('L', max(j2, j3), (0, -1, 0.15)), {'head': (0, -0.06, 1)})
        if c2: up = merge(pk.punch('R', c2, (0.05, -1, 0.15)), {'head': (0, -0.06, 1)})
        sp['hips_loc'] = (0, 0, sp['hips_loc'][2] + 0.015 * math.sin(f / 9.0))
    elif f <= 1005:   # bell: victory, both gloves up
        t = seg(f, 905, 945); d = seg(f, 985, 1005)
        vic = merge(pk.GUARD, {'upperarm.L': (0.45, -0.1, 0.9), 'forearm.L': (0.15, 0.0, 1), 'hand.L': (0.1, 0, 1),
                               'upperarm.R': (-0.45, -0.1, 0.9), 'forearm.R': (-0.15, 0.0, 1), 'hand.R': (-0.1, 0, 1),
                               'head': (0, 0.08, 1), 'chest': (0, 0.05, 1)})
        up = pk.blend(pk.blend(pk.GUARD, vic, t), pk.ARMS_DOWN, d)
    elif f <= 1600:
        up = merge(walk_arms(wA, f, 0.12), {'head': (0, -0.02, 1)})
        # offers his right glove (like a handshake) toward Harold: 1150-1200, held until pulled free 1570-1600
        t = seg(f, 1140, 1190) * (1 - seg(f, 1568, 1598))
        if t > 0:
            gw = V(c2w((-0.13, -0.40, 1.20), loc, rz))
            up['ik_hand.R'] = (tuple(V((-0.17, -0.06, 0.93)).lerp(V((-0.13, -0.40, 1.20)), t)), (-0.6, 0.4, -0.6))
            up['hand.R'] = (0.0, -1.0, 0.05)
        if f >= 1560:  # pulls back and turns away a little
            up['chest'] = ((0, 0.04, 1), 10 * seg(f, 1568, 1600))
    else:
        up = merge(pk.ARMS_DOWN, {'head': (0, -0.02, 1)})
    sp.update(up)
    if 1700 <= f < 2700:
        loc = (-20.0, -20.0, 0.0)
    # S9 nowhere set: cuffed, head bowed (2700-3700); back to the opening punch for the loop from 3700
    if 2700 <= f < 3700:
        loc, rz = (NOW.x - 0.38, NOW.y + 0.4, 0.0), 0
        sp = cuffed_pose(f, 'adam')
    elif f >= 3700:
        loc, rz = A0, 90
        g = f - 3700 + 1  # replay the opening punch
        sp = adam_pose(min(25, max(1, int(1 + (g - 1) * 24 / 79))))[2]
    return loc, rz, sp


def cuffed_pose(f, who):
    sw = 0.01 * math.sin(f / 25.0)
    sp = {'hips_loc': (0, 0, -0.02),
          'ik_foot.L': ((0.12, -0.01, 0.09), (0.05, -1, 0.1)), 'ik_foot.R': ((-0.12, -0.01, 0.09), (-0.05, -1, 0.1)),
          'foot.L': (0.04, -1, -0.42), 'foot.R': (-0.04, -1, -0.42),
          'spine': (0, -0.12, 1), 'chest': (0, -0.14 - sw, 1), 'neck': (0, -0.65, 1), 'head': ((0, -0.95, 1), 0),
          'ik_hand.L': ((0.075, -0.28, 0.98), (0.8, 0.3, -0.4)), 'ik_hand.R': ((-0.075, -0.28, 0.98), (-0.8, 0.3, -0.4)),
          'hand.L': (-0.15, -0.9, -0.1), 'hand.R': (0.15, -0.9, -0.1)}
    if who == 'benny':
        sp['ik_hand.L'] = ((0.08, -0.34, 0.98), (0.8, 0.3, -0.4)); sp['ik_hand.R'] = ((-0.08, -0.34, 0.98), (-0.8, 0.3, -0.4))
        sp['ik_foot.L'] = ((0.14, -0.01, 0.09), (0.05, -1, 0.1)); sp['ik_foot.R'] = ((-0.14, -0.01, 0.09), (-0.05, -1, 0.1))
    return sp


# ================================================================ HAROLD (father)
harold = O['harold']
HA = 0.09
wH = Walker(harold, HA, hipdrop=-0.03)
H0 = (0.95, -3.24, 0.0)
HP1 = (2.40, -3.60, 0.0); HQ0 = (1.05, -2.0, CZ); HQ1 = (0.15, -1.22, CZ); HQ2 = (1.05, 0.70, CZ)
wH.feet0 = stance(H0, 180, 0.10)
wH.path = [(1, H0, 180), (908, H0, 180), (930, H0, 120), (1027, HP1, 80),
           (1079, HP1, 80), (1080, HQ0, 225), (1166, (0.20, -1.27, CZ), 218), (1190, HQ1, 180),
           (2320, HQ1, 180), (2340, HQ1, 160), (2457, HQ2, 152)]
wH.steps = (steps_line(H0, HP1, 80, 4, 912, 34, 'R', 0.10)
            + [('L', 1079, 1080, stance(HQ0, 225, 0.10)['L'][:2] + (CZ,)), ('R', 1079, 1080, stance(HQ0, 225, 0.10)['R'][:2] + (CZ,))]
            + steps_line(HQ0, HQ1, 220, 3, 1086, 40, 'R', 0.10)
            + steps_line(HQ1, HQ2, 155, 4, 2335, 36, 'R', 0.10))


def harold_glove_targets(f):
    """palms either side of Adam's offered right glove (world). Squeeze moves them inward."""
    return None


def harold_pose(f):
    loc, rz = wH.root(f)
    sp = feet_spec(wH, f, loc, rz)
    base_head = {'neck': (0, -0.18, 1), 'head': (0, -0.10, 1), 'spine': (0, -0.05, 1)}
    if f <= 905:
        # S2: palms flat on the apron edge, leaning in; head tilts suspiciously toward the ring
        lean = 0.10 + 0.08 * seg(f, 420, 470)
        tilt = 14 * seg(f, 520, 600) - 10 * seg(f, 700, 760)
        sp.update({'spine': (0, -lean, 1), 'chest': (0, -lean * 0.6, 1), 'neck': ((0.12 * math.sin(math.radians(tilt)), -0.15, 1), 0),
                   'head': ((0.0, -0.05, 1), tilt)})
        for side, sgn in (('L', 1), ('R', -1)):
            pw = c2w((sgn * 0.20, -0.30, 0.80 + 0.03), loc, rz)
            pw = (pw[0], pw[1], CZ + 0.035)
            t = seg(f, 400, 440)
            rest = c2w((sgn * 0.26, -0.04, 0.80), loc, rz)
            tgt = V(rest).lerp(V(pw), t)
            sp['ik_hand.' + side] = (w2c(tgt, loc, rz), (sgn * 0.7, 0.5, -0.3))
            sp['hand.' + side] = ((sgn * 0.02, -1, -0.15 - 0.85 * (1 - t)), sgn * 80 * t)
    elif f <= 1180:
        sp.update(merge(walk_arms(wH, f, 0.2), base_head))
    elif f <= 2300:
        sp.update(base_head)
        # both palms on the sides of the red glove (1190-1565), squeezing 1300-1320 and harder 1340-1355
        gl = O['glove_adam_R']
        gc = harold_grip_center
        sq = 0.025 * seg(f, 1298, 1318) + 0.015 * seg(f, 1338, 1352)
        t = seg(f, 1192, 1226) * (1 - seg(f, 1556, 1570))
        for side, sgn in (('L', 1), ('R', -1)):
            # palms face the glove from either side (world X), fingers along +Y over the glove
            # side offset in Harold's own frame (his left hand on the glove's side nearest his left), wrist just behind
            off = V(rotc((sgn * (0.098 - sq), 0.06, -0.005), rz))
            tgt_w = V(gc) + off
            if f >= 1556:
                tgt_w = tgt_w + V(rotc((sgn * 0.08 * seg(f, 1556, 1570), 0.03, -0.05 * seg(f, 1570, 1610)), rz))
            rest = V(c2w((sgn * 0.26, -0.04, 0.80), loc, rz))
            tgt = rest.lerp(tgt_w, t)
            sp['ik_hand.' + side] = (w2c(tgt, loc, rz), (sgn * 0.9, 0.2, -0.5))
            sp['hand.' + side] = ((0, -1, 0.10), 0)
        look = seg(f, 1295, 1312)
        sp['head'] = ((0, -0.45 * look - 0.05, 1), 0); sp['neck'] = (0, -0.35 * look - 0.1, 1)
        if f >= 1330:
            sp['head'] = ((0.25 * seg(f, 1330, 1345), -0.2, 1), 25 * seg(f, 1330, 1345))
    else:
        sp.update(merge(walk_arms(wH, f, 0.15), base_head))
        if f >= 2450:
            sp['head'] = ((0.15, -0.25, 1), 20)
    if f >= 2540:
        loc, rz = wH2.root(f)
        sp = merge(feet_spec(wH2, f, loc, rz), walk_arms(wH2, f, 0.12), base_head, {'head': ((0.2, -0.2, 1), 25)})
    if f >= 3700:
        loc, rz = (-21.0, -21.0, 0.0), 180
    return loc, rz, sp


wH2 = Walker(harold, HA, hipdrop=-0.03)
wH2.feet0 = stance(HQ2, 152, 0.10)
wH2.path = [(2540, HQ2, 152), (2575, (1.0, 0.60, CZ), -75), (2715, (-0.8, 0.10, CZ), -75)]
wH2.steps = steps_line((1.0, 0.60, CZ), (-0.8, 0.10, CZ), -75, 5, 2555, 38, 'L', 0.10)

# ================================================================ BENNY (trainer)
benny = O['benny']
BA = 0.09
wB = Walker(benny, BA)
B_OFF = (-9.0, -9.0, 0.0)
BP0 = (-1.0, 1.1, CZ); BP1 = (-0.35, 0.30, CZ)
wB.feet0 = stance(BP0, 45, 0.12)
wB.path = [(1, BP0, 45), (1472, BP0, 45), (1589, BP1, 30)]
wB.steps = steps_line(BP0, BP1, 42, 3, 1475, 44, 'R', 0.12)


def benny_pose(f):
    loc, rz = wB.root(f)
    sp = feet_spec(wB, f, loc, rz)
    sp.update(walk_arms(wB, f, 0.15))
    t = seg(f, 1580, 1605)
    if t > 0:
        # palms out, protesting (arms apart, no contact)
        for side, sgn in (('L', 1), ('R', -1)):
            sp['ik_hand.' + side] = ((sgn * 0.42, -0.30, 1.25 + 0.03 * math.sin(f / 7.0)), (sgn * 0.8, 0.5, -0.5))
            sp['hand.' + side] = ((sgn * 0.3, -0.2, 1), sgn * 60)
        sp['head'] = ((0.0, -0.05, 1), -15 * math.sin(f / 15.0))
    if 1700 <= f < 2700 or f >= 3700:
        loc = (-21.0, -20.0, 0.0)
    if 2700 <= f < 3700:
        loc, rz = (NOW.x + 0.42, NOW.y + 0.45, 0.0), 0
        sp = cuffed_pose(f, 'benny')
    return loc, rz, sp


# ================================================================ MIA (official at the table)
mia = O['mia']
_tb = O['officials_table']
_pts = [_tb.matrix_world @ V(c) for c in _tb.bound_box]
TMNx, TMXx = min(p.x for p in _pts), max(p.x for p in _pts)
TBL = V(((TMNx + TMXx) / 2, sum(p.y for p in _pts) / 8, max(p.z for p in _pts)))
GLOVE_T = V((TBL.x - 0.10, TBL.y - 0.08, TBL.z))


def mia_pose(f):
    loc, rz = (TMXx + 0.34, TBL.y + 0.05, 0.0), -90
    lean = 0.35 + 0.03 * math.sin(f / 40.0)
    sp = {'hips_loc': (0, 0.06, -0.03),
          'ik_foot.L': ((0.10, 0.0, 0.08), (0.05, -1, 0.1)), 'ik_foot.R': ((-0.10, 0.0, 0.08), (-0.05, -1, 0.1)),
          'foot.L': (0.04, -1, -0.42), 'foot.R': (-0.04, -1, -0.42),
          'spine': (0, -lean, 1), 'chest': (0, -lean, 1), 'neck': (0, -0.5, 1), 'head': ((0.05, -0.6, 1), 8 * math.sin(f / 50.0))}
    for side, sgn in (('L', 1), ('R', -1)):
        pw = c2w((sgn * 0.21, -0.40, 0), loc, rz); pw = (max(pw[0], TMXx - 0.30), pw[1], TBL.z + 0.03)
        sp['ik_hand.' + side] = (w2c(pw, loc, rz), (sgn * 0.8, 0.4, -0.3))
        sp['hand.' + side] = ((sgn * 0.02, -1, -0.2), sgn * 80)
    return loc, rz, sp


# ================================================================ bake characters
print('baking leo'); bake(leo, span(1, 3780, 3), leo_pose)
print('baking adam'); bake(adam, span(1, 1186, 2), adam_pose)
# Harold's grip centre = Adam's offered glove centre at the hold
sc.frame_set(1200)
_pb = adam.pose.bones['hand.R']
harold_grip_center = tuple(adam.matrix_world @ (_pb.head + (_pb.tail - _pb.head).normalized() * GLOVE_OFF))
print('GRIP centre', harold_grip_center)
bake(adam, span(1188, 3780, 3), adam_pose)
print('baking harold'); bake(harold, span(1, 3780, 3), harold_pose)
print('baking benny'); bake(benny, span(1, 3780, 3), benny_pose)
print('baking mia'); bake(mia, span(1, 3780, 6), mia_pose)
for o, _h in _HIDDEN:
    o.hide_viewport = _h

# constant interpolation on the teleports (object location/rotation)
TELE = {'adam': [1700, 2700, 3700], 'benny': [1700, 2700, 3700], 'harold': [1080, 3700], 'leo': [3700]}
for n, frames in TELE.items():
    ao = O[n]
    for fc in ao.animation_data.action.fcurves if hasattr(ao.animation_data.action, 'fcurves') else []:
        pass


def set_const_around(obj, frames):
    """make object-level location/rotation keys step at teleport frames"""
    ad = obj.animation_data
    if not ad or not ad.action: return
    for fc in iter_fcurves(ad.action):
        if fc.data_path not in ('location', 'rotation_euler'): continue
        for kp in fc.keyframe_points:
            for tf in frames:
                if tf - 4 <= kp.co.x < tf:
                    kp.interpolation = 'CONSTANT'


def iter_fcurves(action):
    if hasattr(action, 'fcurves'):
        return list(action.fcurves)
    out = []
    for layer in action.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                out.extend(cb.fcurves)
    return out


for n, frames in TELE.items():
    set_const_around(O[n], frames)


# visibility helper (hide_render + hide_viewport together; constant)
def vis(obj, frame_states):
    for f, show in frame_states:
        obj.hide_render = not show; obj.hide_viewport = not show
        obj.keyframe_insert('hide_render', frame=f); obj.keyframe_insert('hide_viewport', frame=f)


# Benny is not in the fight (off-frame) until he walks in during S5; Harold is inside the ring after the teleport
# characters not on camera are hidden from the render (also saves render time)
for nm_, states in (('leo', [(1, True), (2780, False), (3695, True)]), ('harold', [(1, True), (2780, False)]),
                    ('mia', [(1, False), (1640, True), (2345, False)]), ('adam', [(1, True), (1700, False), (2700, True), (3058, False), (3699, True)])):
    vis(O[nm_ + '_body'], states)
vis(O['benny'], [(1, False), (1440, True), (1700, False), (2700, True), (3058, False)])
vis(O['benny_body'], [(1, False), (1440, True), (1700, False), (2700, True), (3058, False)])
# Leo's gloves come off at 1900 (gold pair set down by the stool); back on for the loop at 3700
for k in ('leo.L', 'leo.R'):
    g = O['glove_' + k.replace('.', '_')]
    vis(g, [(1, True), (1900, False), (3700, True)])
for side in ('L', 'R'):
    vis(O['glove_adam_' + side], [(1, True), (2700, False), (3700, True)])
for body, frames in (('leo_body', [(1, True), (1900, False), (3700, True)]), ('adam_body', [(1, True), (2700, False), (3700, True)])):
    mk = O[body].modifiers['HideHands']
    for f, on in frames:
        mk.show_render = on; mk.show_viewport = on
        mk.keyframe_insert('show_render', frame=f); mk.keyframe_insert('show_viewport', frame=f)
# the gold gloves resting on the canvas beside the stool (from 1900)
gs = []
for i, side in enumerate(('L', 'R')):
    src = O['glove_leo_' + side]
    g = src.copy(); g.data = src.data; g.parent = None; g.name = f'gold_rest_{side}'
    for c in src.users_collection: c.objects.link(g)
    g.animation_data_clear()
    g.matrix_world = M.Translation(V((1.96 - 0.05 * i, 1.38 + 0.16 * i, CZ + 0.055))) @ E((math.radians(90), 0, math.radians(20 + 35 * i))).to_matrix().to_4x4() @ M.Diagonal(((-1 if side == 'L' else 1), 1, 1, 1))
    vis(g, [(1, False), (1900, True)])
    gs.append(g)

# glove squeeze shape key (S4) on Adam's right glove
kb = O['glove_adam_R'].data.shape_keys.key_blocks['squeeze']
for f, v in ((1296, 0.0), (1318, 0.75), (1334, 0.6), (1352, 1.0), (1560, 1.0), (1590, 0.0)):
    kb.value = v; kb.keyframe_insert('value', frame=f)

# hook cutaway (S1): the red glove on Adam's right hand is shown cut open 61-103 (clean capped diagram)
cut = O['ev_red_A'].copy(); cut.data = O['ev_red_A'].data; cut.name = 'hook_cut_glove'
for c in O['glove_adam_R'].users_collection: c.objects.link(cut)
cut.animation_data_clear()
cut.parent = O['glove_adam_R'].parent; cut.parent_type = 'BONE'; cut.parent_bone = 'hand.R'
cut.matrix_parent_inverse = O['glove_adam_R'].matrix_parent_inverse.copy()
cut.matrix_basis = O['glove_adam_R'].matrix_basis.copy()
core2 = O['plaster_core'].copy(); core2.data = O['plaster_core'].data; core2.name = 'hook_cut_core'
for c in cut.users_collection: c.objects.link(core2)
core2.parent = cut; core2.matrix_parent_inverse = M.Identity(4); core2.location = (0.0, 0.0, 0.045); core2.scale = (0.055 / 0.84 / 0.84, 0.085, 0.09)
vis(cut, [(1, False), (61, True), (104, False)]); vis(core2, [(1, False), (61, True), (104, False)])
vis(O['glove_adam_R'], [(1, True), (61, False), (104, True), (2700, False), (3700, True)])

# Leo's stylised bruise grows with the punches (no blood, no cuts)
bn = [n for n in O['leo_body'].data.materials[0].node_tree.nodes if n.label == 'BRUISE'][0]
for f, v in ((1, 0.0), (25, 0.25), (110, 0.45), (250, 0.65), (640, 0.9)):
    bn.outputs[0].default_value = v; bn.outputs[0].keyframe_insert('default_value', frame=f)

# sweat spray at the impact (25-62): 50 glossy droplets on ballistic paths, then gone
M_SW = bpy.data.materials.new('sweat'); M_SW.use_nodes = True
b = M_SW.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0.85, 0.95, 1.0, 1)
b.inputs['Roughness'].default_value = 0.02; b.inputs['Transmission Weight'].default_value = 0.6; b.inputs['IOR'].default_value = 1.33
b.inputs['Specular IOR Level'].default_value = 1.0
random.seed(7)
bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=1.0)
drop0 = bpy.context.object; drop0.data.materials.append(M_SW)
for c in drop0.users_collection: c.objects.unlink(drop0)
for i in range(50):
    d = drop0.copy(); d.name = f'sweat_{i:02d}'; bpy.data.collections['PROPS'].objects.link(d)
    v0 = V((random.uniform(0.2, 1.4), random.uniform(-1.6, -0.2), random.uniform(0.2, 1.4)))
    r = random.uniform(0.003, 0.007)
    d.scale = (r, r, r * 1.5)
    p0 = V(CHEEK) + V((random.uniform(-0.03, 0.03), random.uniform(-0.03, 0.02), random.uniform(-0.03, 0.03)))
    slow = 0.25  # slow-motion time scale until 104
    for f in range(25, 64, 3):
        tt = (f - 25) / 60.0 * slow
        d.location = p0 + v0 * tt + V((0, 0, -4.9 * tt * tt))
        d.keyframe_insert('location', frame=f)
    vis(d, [(1, False), (25, True), (64, False)])
bpy.data.objects.remove(drop0)

# bar door slides shut (S9)
door = O['bar_door']
for f, x in ((1, NOW.x - 3.2), (2810, NOW.x - 3.2), (2960, NOW.x - 0.62)):
    door.location.x = x; door.keyframe_insert('location', index=0, frame=f)

# handcuffs on the wrists in the nowhere set (positions from the baked wrists)
def wrist_mid(ao, f):
    sc.frame_set(f)
    pl = ao.matrix_world @ ao.pose.bones['hand.L'].head; pr = ao.matrix_world @ ao.pose.bones['hand.R'].head
    return pl, pr

for k, who in enumerate(('adam', 'benny')):
    cf = O[f'cuffs_{k}']
    cf.animation_data_clear()
    for f in span(2700, 3696, 6):
        pl, pr = wrist_mid(O[who], f)
        mid = (pl + pr) / 2 + V((0, -0.035, -0.01))
        dvec = (pl - pr)
        ang = math.atan2(dvec.y, dvec.x)
        cf.location = mid; cf.rotation_euler = (math.radians(90), 0, ang + math.radians(90))
        cf.keyframe_insert('location', frame=f); cf.keyframe_insert('rotation_euler', frame=f)
    vis(cf, [(1, False), (2700, True), (3058, False)])

# evidence halves slide apart then close (S10)
for nm in ('red', 'gold'):
    for side, suf in ((1, 'A'), (-1, 'B')):
        h = O[f'ev_{nm}_{suf}']
        y0 = h.location.y
        for f, dy in ((1, 0.0), (3100, 0.0), (3160, 0.045), (3520, 0.045), (3560, 0.0)):
            h.location.y = y0 + side * dy; h.keyframe_insert('location', index=1, frame=f)

# ================================================================ camera
cam = O['CAM_Main']
tgt = bpy.data.objects.new('CAM_target', None); bpy.data.collections['LIGHTS'].objects.link(tgt)
foc = bpy.data.objects.new('CAM_focus', None); bpy.data.collections['LIGHTS'].objects.link(foc)
ct = cam.constraints.new('TRACK_TO'); ct.target = tgt; ct.track_axis = 'TRACK_NEGATIVE_Z'; ct.up_axis = 'UP_Y'
cam.data.dof.focus_object = foc
HEAD_L = lambda f: None

# (frame, cam location, look-at target, lens, focus point, fstop)
CK = [
    # S1 hook: beside Leo's left shoulder, slow-mo cross lands on his cheek, cutaway flash, stagger, camera rises
    (1,    (0.80, -1.05, 2.52), (0.10, 0.02, 2.40), 32, CHEEK, 8),
    (24,   (0.79, -1.02, 2.52), (0.14, 0.00, 2.42), 32, CHEEK, 8),
    (60,   (0.74, -0.98, 2.53), (0.10, -0.02, 2.40), 34, CHEEK, 8),
    (103,  (0.62, -1.08, 2.55), (0.00, -0.05, 2.32), 32, CHEEK, 8),
    (180,  (0.35, -2.00, 2.70), (0.95, 0.05, 2.10), 26, (1.10, 0.10, 2.2), 8),
    (361,  (0.75, -2.10, 3.00), (0.95, 0.15, 2.05), 26, (1.10, 0.10, 2.1), 8),
    # S2: hold the fighters to the rope line, whip to Harold's face (3/4), orbit round him, over his shoulder to the fight
    (395,  (1.30, -2.45, 2.70), (1.00, 0.10, 2.10), 26, (1.10, 0.10, 2.1), 8),
    (412,  (1.55, -2.60, 2.25), (0.95, -3.22, 1.55), 30, (0.95, -3.25, 1.58), 8),
    (440,  (1.70, -2.65, 2.00), (0.95, -3.22, 1.55), 32, (0.95, -3.25, 1.58), 5.6),
    (520,  (1.75, -2.70, 1.78), (0.95, -3.22, 1.55), 34, (0.95, -3.25, 1.58), 5.6),
    (600,  (1.90, -3.30, 1.90), (0.95, -3.05, 1.62), 32, (0.95, -3.25, 1.58), 5.6),
    (690,  (1.25, -4.15, 2.35), (1.15, 0.00, 2.20), 30, (1.20, 0.10, 2.2), 6.3),
    (760,  (1.30, -2.95, 2.45), (1.35, 0.60, 2.35), 55, (1.40, 0.60, 2.40), 6.3),
    (871,  (1.30, -2.90, 2.45), (1.50, 1.00, 2.30), 60, (1.50, 1.00, 2.35), 6.3),
    # S3: fight over: rise over the ropes to Adam celebrating; Harold walks in and takes the glove
    (905,  (1.28, -2.88, 2.50), (1.30, 0.90, 2.30), 45, (1.30, 0.90, 2.3), 8),
    (990,  (0.30, -2.10, 2.75), (0.75, 0.80, 2.30), 30, (0.75, 0.80, 2.3), 8),
    (1100, (-0.85, -2.05, 2.60), (0.30, -0.60, 2.00), 28, (0.15, -0.60, 2.0), 8),
    (1261, (-0.95, -1.45, 2.25), (0.05, -0.82, 1.98), 34, (0.02, -0.82, 2.0), 8),
    # S4: push in on the grip (glove about a third of the frame)
    (1300, (-0.80, -1.10, 2.12), (0.02, -0.82, 1.98), 38, (0.02, -0.82, 2.0), 9),
    (1363, (-0.72, -1.05, 2.10), (0.02, -0.82, 1.98), 40, (0.02, -0.82, 2.0), 9),
    # S5: arc behind Harold, look past the thin red glove to Leo's fat gold gloves, back to the grip as Adam pulls free
    (1393, (-0.72, -1.05, 2.10), (0.02, -0.82, 1.98), 40, (0.02, -0.82, 2.0), 9),
    (1430, (-0.80, -2.15, 2.35), (0.02, -0.82, 1.98), 34, (0.02, -0.82, 2.0), 9),
    (1470, (0.55, -2.30, 2.40), (0.10, -0.70, 1.95), 32, (0.02, -0.82, 2.0), 9),
    (1500, (0.80, -2.05, 2.60), (1.25, 0.60, 1.85), 32, (0.02, -0.82, 2.0), 8),
    (1530, (0.85, -2.00, 2.60), (1.30, 0.70, 1.80), 32, (1.40, 0.95, 1.70), 8),
    (1560, (1.15, -1.75, 2.45), (0.00, -0.50, 1.95), 30, (0.00, -0.60, 2.0), 8),
    (1633, (1.25, -1.62, 2.50), (-0.05, -0.40, 1.95), 30, (0.00, -0.50, 2.0), 8),
    # S6: crane over the ropes and down to the officials' table
    (1700, (2.40, -0.90, 2.60), (GLOVE_T.x, GLOVE_T.y, 0.85), 30, tuple(GLOVE_T), 9),
    (1800, (3.00, -0.55, 1.75), (4.05, 0.28, 1.05), 30, tuple(GLOVE_T), 9),
    (1975, (3.82, -0.30, 1.28), (GLOVE_T.x, GLOVE_T.y + 0.02, 0.78), 38, tuple(GLOVE_T), 11),
    # S7: round the end of the table and rise toward Leo on his stool (glove foreground)
    (2005, (3.83, -0.31, 1.28), (GLOVE_T.x, GLOVE_T.y + 0.02, 0.78), 38, tuple(GLOVE_T), 11),
    (2070, (4.05, -0.75, 1.70), (2.60, 1.10, 1.50), 32, tuple(GLOVE_T), 9),
    (2150, (4.30, -0.45, 1.95), (1.75, 1.75, 1.90), 32, (1.72, 1.72, 1.85), 8),
    (2270, (3.40, 0.35, 2.20), (1.75, 1.75, 1.90), 38, (1.72, 1.72, 1.85), 8),
    (2310, (2.05, 1.00, 2.65), (1.40, 1.40, 1.90), 32, (1.70, 1.70, 2.0), 8),
    # S8: over Leo's right shoulder, POV blur on Harold, pull back as they walk away, settle on the gold gloves
    (2330, (1.50, 2.12, 2.32), (1.05, 0.70, 2.15), 30, (1.05, 0.70, 2.15), 8),
    (2400, (1.49, 2.11, 2.30), (0.95, 0.65, 2.20), 30, (1.00, 0.70, 2.20), 8),
    (2472, (1.49, 2.11, 2.30), (1.00, 0.70, 2.20), 30, (1.00, 0.70, 2.20), 8),
    (2482, (1.85, 2.00, 2.85), (1.00, 0.75, 2.00), 28, (1.05, 0.70, 2.1), 8),   # lift clear BEFORE Leo stands
    (2505, (2.10, 1.05, 2.80), (1.20, 1.20, 1.90), 26, (1.40, 1.40, 2.2), 8),
    (2560, (2.60, -0.20, 3.10), (1.05, 1.15, 1.70), 24, (1.20, 1.10, 2.0), 8),
    (2640, (2.60, -0.15, 3.00), (0.40, 1.00, 1.50), 24, (0.70, 0.90, 1.9), 8),
    (2683, (1.20, 0.72, 1.55), (1.93, 1.45, 0.88), 32, (1.93, 1.45, 0.88), 9),
    # S9: tilt up into the light rig; jump inside the bloom to the sky-blue set; bars; tilt down to the desk
    (2713, (1.20, 0.72, 1.60), (1.93, 1.45, 0.92), 32, (1.93, 1.45, 0.9), 9),
    (2768, (1.15, 0.70, 1.75), (2.00, 2.00, 5.55), 26, (2.0, 2.0, 5.5), 9),
    (2775, (NOW.x, NOW.y - 4.6, 2.2), (NOW.x, NOW.y + 0.5, 4.6), 26, (NOW.x, NOW.y + 0.4, 1.4), 9),
    (2840, (NOW.x, NOW.y - 3.40, 1.95), (NOW.x, NOW.y + 0.42, 1.10), 40, (NOW.x, NOW.y + 0.42, 1.2), 9),
    (2990, (NOW.x + 0.20, NOW.y - 3.30, 1.90), (NOW.x, NOW.y + 0.42, 1.05), 40, (NOW.x, NOW.y + 0.42, 1.1), 9),
    (3049, (NOW.x - 0.54, NOW.y - 3.15, 1.45), (NOW.x - 0.54, NOW.y - 2.38, 0.76), 35, (NOW.x - 0.54, NOW.y - 2.38, 0.77), 10),
    # S10: track along the desk to the evidence tray; push in on the plaster core; whip back to frame 1
    (3090, (NOW.x - 0.40, NOW.y - 3.15, 1.42), (NOW.x - 0.40, NOW.y - 2.38, 0.76), 35, (NOW.x - 0.4, NOW.y - 2.38, 0.77), 10),
    (3180, (NOW.x + 0.10, NOW.y - 3.10, 1.32), (NOW.x + 0.35, NOW.y - 2.30, 0.79), 38, (NOW.x + 0.35, NOW.y - 2.30, 0.8), 11),
    (3330, (NOW.x + 0.20, NOW.y - 3.00, 1.38), (NOW.x + 0.30, NOW.y - 2.30, 0.80), 40, (NOW.x + 0.30, NOW.y - 2.30, 0.8), 11),
    (3430, (NOW.x + 0.90, NOW.y - 2.95, 1.30), (NOW.x + 0.60, NOW.y - 2.30, 0.80), 38, (NOW.x + 0.70, NOW.y - 2.30, 0.8), 11),
    (3510, (NOW.x + 0.95, NOW.y - 2.80, 1.24), (NOW.x + 0.66, NOW.y - 2.30, 0.80), 40, (NOW.x + 0.70, NOW.y - 2.30, 0.8), 11),
    (3600, (NOW.x + 0.05, NOW.y - 2.90, 1.26), (NOW.x + 0.30, NOW.y - 2.30, 0.80), 40, (NOW.x + 0.30, NOW.y - 2.30, 0.8), 11),
    (3660, (NOW.x + 0.50, NOW.y - 3.10, 1.30), (NOW.x + 0.50, NOW.y - 2.30, 0.80), 36, (NOW.x + 0.50, NOW.y - 2.30, 0.8), 11),
    (3698, (NOW.x + 0.30, NOW.y - 3.10, 1.40), (NOW.x - 0.70, NOW.y - 2.30, 0.85), 28, (NOW.x - 1.0, NOW.y - 1.0, 1.4), 11),
    (3700, (2.40, -2.20, 2.75), (0.10, -0.02, 2.42), 26, CHEEK, 8),
    (3712, (0.80, -1.05, 2.52), (0.10, 0.02, 2.40), 32, CHEEK, 8),
    (3780, (0.79, -1.02, 2.52), (0.14, 0.00, 2.42), 32, CHEEK, 8),
]
for (f, loc, t_, lens, fp, fs) in CK:
    cam.location = loc; cam.keyframe_insert('location', frame=f)
    tgt.location = t_; tgt.keyframe_insert('location', frame=f)
    foc.location = fp; foc.keyframe_insert('location', frame=f)
    cam.data.lens = lens; cam.data.keyframe_insert('lens', frame=f)
    cam.data.dof.aperture_fstop = fs; cam.data.dof.keyframe_insert('aperture_fstop', frame=f)
# teleport keys (set jumps hidden inside the whips) are constant
for ob in (cam, tgt, foc):
    for fc in iter_fcurves(ob.animation_data.action):
        for kp in fc.keyframe_points:
            if int(kp.co.x) in (2768, 3698):
                kp.interpolation = 'CONSTANT'
            else:
                kp.interpolation = 'BEZIER'; kp.handle_left_type = 'AUTO_CLAMPED'; kp.handle_right_type = 'AUTO_CLAMPED'
# POV blur (S8, 2400-2472): focus far off + wide open aperture, then refocus
for f, fs in ((2398, 8), (2404, 1.4), (2462, 1.4), (2474, 8)):
    cam.data.dof.aperture_fstop = fs; cam.data.dof.keyframe_insert('aperture_fstop', frame=f)
_near = V((1.55, 2.04, 2.22)) + (V((0.97, 0.67, 2.2)) - V((1.55, 2.04, 2.22))).normalized() * 0.22
for f in (2405, 2460):
    foc.location = _near; foc.keyframe_insert('location', frame=f)

# ================================================================ compositor: bloom + double vision (S8)
try:
    ng = bpy.data.node_groups.new('C33_comp', 'CompositorNodeTree')
    sc.compositing_node_group = ng
    sc.render.compositor_device = 'CPU'
    ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    rl = ng.nodes.new('CompositorNodeRLayers')
    gl_ = ng.nodes.new('CompositorNodeGlare')
    try:
        gl_.inputs['Type'].default_value = 'Bloom'
    except Exception:
        try: gl_.glare_type = 'BLOOM'
        except Exception: pass
    for nm_, v in (('Threshold', 0.9), ('Strength', 0.35), ('Size', 0.5)):
        try: gl_.inputs[nm_].default_value = v
        except Exception: pass
    tr_ = ng.nodes.new('CompositorNodeTranslate')
    mx_ = ng.nodes.new('CompositorNodeMixRGB') if hasattr(bpy.types, 'CompositorNodeMixRGB') else ng.nodes.new('ShaderNodeMix')
    go = ng.nodes.new('NodeGroupOutput')
    ng.links.new(rl.outputs['Image'], gl_.inputs['Image'])
    ng.links.new(gl_.outputs['Image'], tr_.inputs['Image'])
    if mx_.bl_idname == 'ShaderNodeMix':
        mx_.data_type = 'RGBA'
        ia, ib, fac, outp = mx_.inputs[6], mx_.inputs[7], mx_.inputs[0], mx_.outputs[2]
    else:
        ia, ib, fac, outp = mx_.inputs[1], mx_.inputs[2], mx_.inputs[0], mx_.outputs[0]
    ng.links.new(gl_.outputs['Image'], ia); ng.links.new(tr_.outputs['Image'], ib); ng.links.new(outp, go.inputs[0])
    xin = tr_.inputs['X']
    for f, fv, xv in ((1, 0.0, 0.0), (2400, 0.0, 0.0), (2410, 0.42, 40.0), (2440, 0.42, 55.0), (2462, 0.40, 35.0), (2474, 0.0, 0.0)):
        fac.default_value = fv; fac.keyframe_insert('default_value', frame=f)
        xin.default_value = xv; xin.keyframe_insert('default_value', frame=f)
    print('COMPOSITOR ok')
except Exception as e:
    print('COMPOSITOR failed', e)

for n in CAST:
    O[n + '_body'].modifiers['Armature'].show_viewport = True
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('ANIM_DONE', OUT)
