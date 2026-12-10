# WorldWalker v001: planet geometry helpers (exec'd by 02_world.py, 03_animate.py and 04_camera.py).
# The film happens on ONE small Earth of radius R centred at the planet origin. Everything that belongs to the planet
# (globe, sites, route line, camera, sun) is parented to the empty "WORLD". During a site's segment WORLD holds the
# inverse of that site's frame, so the site sits at the Blender origin with +Z up and the rigs animate there at identity
# (as the approved rig helpers assume). Between sites WORLD turns about the planet centre while the rig is hidden.
import math
from mathutils import Vector, Matrix, Quaternion
R = 60.0

def nvec(lat, lon):
    la, lo = math.radians(lat), math.radians(lon)
    return Vector((math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)))

def latlon(v):
    v = Vector(v).normalized()
    return math.degrees(math.asin(max(-1, min(1, v.z)))), math.degrees(math.atan2(v.y, v.x))

def slerp_v(a, b, u):
    a = Vector(a).normalized(); b = Vector(b).normalized()
    om = a.angle(b)
    if om < 1e-6: return a.copy()
    return (a * math.sin((1 - u) * om) + b * math.sin(u * om)) / math.sin(om)

def site_frame(lat, lon, hlat, hlon):
    """planet-space matrix of a site: origin on the surface, +Z = up (radial), +Y = toward the heading point, +X = Y x Z"""
    z = nvec(lat, lon); h = nvec(hlat, hlon)
    y = (h - z * z.dot(h)).normalized(); x = y.cross(z)
    M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = z * R
    return M

SITES = {   # name: (lat, lon, heading lat, heading lon)
    "CHILE":   (-52.5, -70.5, -30.0, -69.0),
    "JUNGLE":  (8.0, -77.3, 15.0, -88.0),
    "BERING":  (65.8, -170.0, 65.5, 178.0),
    "CASPIAN": (42.0, 51.5, 41.0, 44.0),
    "EUROPE":  (45.6, 16.0, 53.7, -0.4),
}
FR = {k: site_frame(*v) for k, v in SITES.items()}

def drop(x, y):
    """height of the sphere below the site's tangent plane at local (x, y)"""
    d2 = x * x + y * y
    return math.sqrt(max(0.0, R * R - d2)) - R

def L(site, x, y, h=0.0):
    """site-local (x, y, height above the sphere) -> planet coordinates"""
    return FR[site] @ Vector((x, y, drop(x, y) + h))

def up_at(p):
    return Vector(p).normalized()

def frame_at(site, x, y, h=0.0, yaw=0.0):
    """planet-space matrix standing on the sphere at site-local (x, y), +Z radial, +Y the site's forward turned by yaw (deg)"""
    p = L(site, x, y, h); z = up_at(p)
    yl = FR[site].to_3x3() @ Vector((-math.sin(math.radians(yaw)), math.cos(math.radians(yaw)), 0))
    y = (yl - z * z.dot(yl)).normalized(); x = y.cross(z)
    M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = p
    return M

# the route: inside each site the line runs straight along the site's local +Y (x = 0) between these local y values;
# between sites it follows great circles through the listed waypoints
SITE_LINE = {"CHILE": (0.0, 9.0), "JUNGLE": (-9.0, 9.0), "BERING": (-15.0, 9.0), "CASPIAN": (-10.0, 10.0), "EUROPE": (-10.0, 0.0)}
ORDER = ["CHILE", "JUNGLE", "BERING", "CASPIAN", "EUROPE"]
LEGS = {("CHILE", "JUNGLE"): [(-45, -71), (-33, -70), (-18, -69.5), (-8, -77)],
        ("JUNGLE", "BERING"): [(17, -93), (20, -100), (28, -108), (36, -115), (44, -120), (52, -126), (58, -136), (61, -148)],
        ("BERING", "CASPIAN"): [(65, 175), (63, 160), (61, 140), (58, 120), (55, 100), (52.5, 80), (48, 65)],
        ("CASPIAN", "EUROPE"): [(40.5, 38), (40, 32.5), (41, 29), (42.6, 25)]}
HOME_PT = (53.7, -0.4)
HOME_LEG = [(50.5, 6.5), (52.0, 2.5)]

def route_points(lift=0.03, step=0.35):
    """planet-space polyline of the whole travelled route (Chile -> Europe tip), with the arc length of every point and
    a dict of where each site's local line starts in arc length"""
    pts = []
    def add_site(s):
        y0, y1 = SITE_LINE[s]; n = max(2, int((y1 - y0) / step))
        for i in range(n + 1):
            y = y0 + (y1 - y0) * i / n; pts.append(L(s, 0.0, y, -0.14 if s == "CASPIAN" else lift))
    def add_gc(a, b):
        a_ = Vector(a).normalized(); b_ = Vector(b).normalized(); ang = a_.angle(b_); n = max(1, int(ang * R / step))
        for i in range(1, n):
            pts.append(slerp_v(a_, b_, i / n) * (R + lift))
    site_start = {}
    for k, s in enumerate(ORDER):
        if k > 0:
            prev = ORDER[k - 1]; ctrl = [pts[-1]] + [nvec(*w) * R for w in LEGS[(prev, s)]] + [L(s, 0.0, SITE_LINE[s][0] - 9.0, lift), L(s, 0.0, SITE_LINE[s][0], lift)]
            for a, b in zip(ctrl, ctrl[1:]):
                add_gc(a, b); pts.append(Vector(b).normalized() * (R + lift) if b is not ctrl[-1] else b)
            pts.pop()
        site_start[s] = len(pts)
        add_site(s)
    arc = [0.0]
    for a, b in zip(pts, pts[1:]): arc.append(arc[-1] + (b - a).length)
    return pts, arc, site_start

HOME_XY = (0.5, 11.0)      # the house, Europe-site local: on the horizon ahead of him
def home_points(lift=0.03, step=0.35):
    """the last stretch: from his feet at the Europe tip to the house door, gently curving"""
    pts = []
    n = int(11.5 / step)
    for i in range(n + 1):
        u = i / n; y = u * (HOME_XY[1] - 1.2); x = HOME_XY[0] * u * u + 0.35 * math.sin(math.pi * u)
        pts.append(L("EUROPE", x, y, lift))
    return pts
