"""WaterTubes v007: shared geometry + timing (exec'd by 01_build.py and 02_animate.py).
The ONE tube ring, its fill timing, the flood model (the same maths as the GN_Flood geometry nodes, for the floaters)."""
import math
from mathutils import Vector

FPS = 60
END = 1769
def fr(t): return 1 + round(t * FPS)

# ---------------------------------------------------------------- the tube ring (rounded rectangle around the house)
RC = Vector((0.0, 0.8))        # ring centre (x, y)
RH = Vector((9.8, 9.6))        # half sizes to the tube centreline
RR = 3.0                       # corner radius of the centreline
TUBE_HW = 0.62                 # half width of a full tube
TUBE_H = 0.86                  # height of a full tube
FLAT_HW = 0.84                 # half width of an empty (flat) tube
VALVE_X = 6.3                  # valve on the front run (y = RC.y - RH.y), s = 0 here; s grows toward -X (west)

def ring_points(ds=0.1):
    """centreline samples (x, y), tangent, s; starts at the valve, runs west along the front, clockwise seen from +Z"""
    hx, hy, r = RH.x, RH.y, RR
    segs = []
    yf = RC.y - hy; yb = RC.y + hy; xw = RC.x - hx; xe = RC.x + hx
    # piecewise: front (east->west), SW corner, west (south->north), NW, back (west->east), NE, east (north->south), SE, front to valve
    def line(a, b): return ("L", Vector(a), Vector(b))
    def arc(c, a0, a1): return ("A", Vector(c), a0, a1)
    segs = [line((VALVE_X, yf), (xw + r, yf)), arc((xw + r, yf + r), -90, -180), line((xw, yf + r), (xw, yb - r)),
            arc((xw + r, yb - r), 180, 90), line((xw + r, yb), (xe - r, yb)), arc((xe - r, yb - r), 90, 0),
            line((xe, yb - r), (xe, yf + r)), arc((xe - r, yf + r), 0, -90), line((xe - r, yf), (VALVE_X, yf))]
    pts = []
    for sg in segs:
        if sg[0] == "L":
            a, b = sg[1], sg[2]; L = (b - a).length; n = max(1, int(round(L / ds)))
            for i in range(n):
                u = i / n; pts.append((a.lerp(b, u), (b - a).normalized()))
        else:
            c, a0, a1 = sg[1], math.radians(sg[2]), math.radians(sg[3]); L = abs(a1 - a0) * r; n = max(1, int(round(L / ds)))
            sgn = 1 if a1 > a0 else -1
            for i in range(n):
                a = a0 + (a1 - a0) * i / n
                p = c + Vector((math.cos(a), math.sin(a))) * r
                t = Vector((-math.sin(a), math.cos(a))) * sgn
                pts.append((p, t))
    out = []; s = 0.0
    for i, (p, t) in enumerate(pts):
        if i: s += (p - pts[i - 1][0]).length
        out.append((p, t, s))
    P = s + (pts[0][0] - pts[-1][0]).length
    return out, P

def ring_sdf(x, y, grow=0.0):
    """signed distance to the ring centreline rectangle (negative inside); grow offsets it outward"""
    qx = abs(x - RC.x) - (RH.x - RR); qy = abs(y - RC.y) - (RH.y - RR)
    out = math.hypot(max(qx, 0), max(qy, 0)) + min(max(qx, qy), 0)
    return out - RR - grow

def profile(theta, fill):
    """cross-section point (lateral, z) at angle theta (0 = bottom centre, pi/2 = outer side) for fill 0..1"""
    sx = math.sin(theta); cz = math.cos(theta)
    full = (TUBE_HW * sx, max(0.0, TUBE_H * 0.5 - TUBE_H * 0.5 * cz * 1.04))
    flat = (FLAT_HW * sx, 0.004 + 0.009 * (1 - cz))
    k = fill * fill * (3 - 2 * fill)
    return (flat[0] + (full[0] - flat[0]) * k, flat[1] + (full[1] - flat[1]) * k)

# fill timing (keyed on TubeCtl: location.x = A, west-going front; location.y = B, east-going front, metres of s)
FILL_RAMP = 1.4
def fill_keys(P):
    front_len = VALVE_X - (RC.x - RH.x + RR)          # the straight front run west of the valve
    return [(1, 0.0, 0.0), (22, 0.0, 0.0), (172, front_len + 0.4, 0.0), (190, front_len + 1.2, 0.0),
            (395, P * 0.52 + 0.8, P * 0.48 + 0.8), (420, P * 0.52 + 1.6, P * 0.48 + 1.6)]

# ---------------------------------------------------------------- the flood (FloodCtl: location.x = front F, .y = flow phase, .z = level L)
# GN_Flood: water exists where x > F_eff(y); F_eff = F - 3.0*street(y) + wobble(y)
def street_w(y):
    return max(0.0, 1.0 - abs(y + 16.0) / 5.0)
def front_eff(F, y):
    return F - 3.0 * street_w(y) + 1.2 * math.sin(y * 0.21 + 0.7) + 0.8 * math.sin(y * 0.53)
def flood_a(x, y, F):
    d = x - front_eff(F, y)
    u = max(0.0, min(1.0, d / 3.0)); return u * u * (3 - 2 * u)
