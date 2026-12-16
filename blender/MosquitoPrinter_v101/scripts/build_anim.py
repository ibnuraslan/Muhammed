"""Print-process animation (lab macro), specimen extraction, flashes (compositor), and the ONE camera."""
import bpy, math, os, bmesh, random
from mathutils import Vector, Matrix
from common import *
from build_props import PROPS, MIC_LOC, PRN_LOC
from build_void import V1, V2, V3, S3, PINCH

MM = 0.001
HEAD_START = -3.0 * MM      # head x offset at the start of the line
LINE_END = 1.0 * MM
HC_X = 3.4 * MM            # honeycomb centre (x offset from cx)
GRAIN = Vector((-1.0 * MM, 0.95 * MM, 0))


def print_setup():
    c = coll("PRINT")
    head = PROPS["head"]; disp = PROPS["disp"]
    mw = disp.matrix_world.copy(); disp.parent = head; disp.matrix_parent_inverse = head.matrix_world.inverted(); disp.matrix_world = mw
    h0 = head.location.copy(); PROPS["head0"] = h0
    tip = PROPS["nozzle_tip"]; st = PROPS["sub_top"]
    cx, cy = tip.x, tip.y
    PROPS["cx"], PROPS["cy"] = cx, cy
    # head X motion: idle at HEAD_START, draws the line f1700-1990, moves to honeycomb f1995-2060, zig-zags while building
    def hk(f, dx):
        head.location = h0 + Vector((dx, 0, 0)); head.keyframe_insert("location", frame=f)
    hk(1, HEAD_START); hk(1700, HEAD_START); hk(1990, LINE_END); hk(2060, HC_X - 0.9 * MM)
    f = 2060; s = 1
    while f < 2400:
        f2 = min(f + 30, 2400); hk(f2, HC_X + s * 0.9 * MM); s = -s; f = f2
    hk(2440, HC_X)
    for fc in iter_fcurves(head):
        for k in fc.keyframe_points:
            k.interpolation = 'LINEAR'
    # dispenser Z rises with the honeycomb layers
    d0 = disp.location.copy()
    for f, dz in ((1, 0), (2075, 0), (2400, 0.6 * MM), (2436, 0.6 * MM)):
        disp.location = d0 + Vector((0, 0, dz)); disp.keyframe_insert("location", frame=f)
    # plunger steps down (ink pushed) f1590-1700, then slowly during printing
    pl = PROPS["plunger"]; p0 = pl.location.copy()
    zz = 0
    for i, f in enumerate(range(1590, 1700, 22)):
        pl.location = p0 + Vector((0, 0, -zz)); pl.keyframe_insert("location", frame=f)
        zz += 1.5 * MM
        pl.location = p0 + Vector((0, 0, -zz)); pl.keyframe_insert("location", frame=f + 6)
    pl.location = p0 + Vector((0, 0, -zz - 3 * MM)); pl.keyframe_insert("location", frame=2400)
    # ink line: a bevelled curve on the substrate, grown with bevel_factor_end synced to the head
    r = 0.05 * MM
    cu = bpy.data.curves.new("InkLine", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 6
    sp = cu.splines.new('POLY'); sp.points.add(1)
    sp.points[0].co = (cx + HEAD_START, cy, st + r * 0.85, 1); sp.points[1].co = (cx + LINE_END, cy, st + r * 0.85, 1)
    cu.use_fill_caps = True
    line = bpy.data.objects.new("InkLine", cu); c.objects.link(line)
    ink = bpy.data.materials.get("Ink"); line.data.materials.append(ink)
    for f, v in ((1, 0.0), (1700, 0.0), (1990, 1.0)):
        cu.bevel_factor_end = v; cu.keyframe_insert("bevel_factor_end", frame=f)
    for fc in (cu.animation_data.action and iter_fcurves_data(cu)) or []:
        for k in fc.keyframe_points:
            k.interpolation = 'LINEAR'
    # ink droplet/bead at the tip while extruding (small sphere at nozzle mouth)
    # sand grain: displaced icosphere, glossy golden quartz
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=0.6 * MM, location=(cx + GRAIN.x, cy + GRAIN.y, st + 0.46 * MM))
    g = bpy.context.object; g.name = "SandGrain"; g.scale = (1.0, 0.85, 0.8)
    tex = bpy.data.textures.new("GrainNoise", 'VORONOI'); tex.noise_scale = 0.00035
    dm = g.modifiers.new("disp", 'DISPLACE'); dm.texture = tex; dm.strength = 0.12 * MM; dm.texture_coords = 'GLOBAL'
    tex2 = bpy.data.textures.new("GrainNoise2", 'CLOUDS'); tex2.noise_scale = 0.0002
    dm2 = g.modifiers.new("disp2", 'DISPLACE'); dm2.texture = tex2; dm2.strength = 0.04 * MM; dm2.texture_coords = 'GLOBAL'
    gm = mat("SandQuartz", srgb("#E8B65A"), rough=0.18, spec=0.8, transmission=0.25, sss=0.2, coat=0.6, ior=1.55)
    assign(g, gm); link(g, c)
    bpy.ops.object.shade_smooth()
    PROPS["grain"] = g
    # honeycomb: hex walls, revealed bottom-up by an object-Z mask keyed to the build height
    hc = honeycomb(c, Vector((cx + HC_X, cy, st)), cell=0.28 * MM, wall=0.045 * MM, height=0.6 * MM)
    PROPS["honeycomb"] = hc
    # a light for the macro region (key from front-left, warm) + cool rim
    k = bpy.data.lights.new("MacroKey", 'AREA'); k.energy = 2.5; k.size = 0.03; k.color = (1, 0.93, 0.85)
    ko = bpy.data.objects.new("MacroKey", k); c.objects.link(ko); ko.location = (cx - 0.04, cy - 0.06, st + 0.05)
    ko.rotation_euler = (Vector((cx, cy, st)) - ko.location).to_track_quat('-Z', 'Y').to_euler()
    rr = bpy.data.lights.new("MacroRim", 'AREA'); rr.energy = 1.5; rr.size = 0.03; rr.color = (0.5, 0.9, 1.0)
    ro = bpy.data.objects.new("MacroRim", rr); c.objects.link(ro); ro.location = (cx + 0.05, cy + 0.05, st + 0.03)
    ro.rotation_euler = (Vector((cx, cy, st)) - ro.location).to_track_quat('-Z', 'Y').to_euler()


def iter_fcurves_data(idb):
    ad = idb.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    out = []
    if hasattr(act, "fcurves"):
        try:
            out = list(act.fcurves)
        except Exception:
            out = []
    if not out:
        try:
            for layer in act.layers:
                for strip in layer.strips:
                    for cb in strip.channelbags:
                        out += list(cb.fcurves)
        except Exception:
            pass
    return out


def honeycomb(c, centre, cell, wall, height):
    bm = bmesh.new()
    pts = []
    R = 2  # rings of cells
    w3 = math.sqrt(3)
    for q in range(-R, R + 1):
        for r in range(-R, R + 1):
            if abs(q + r) > R:
                continue
            x = cell * w3 * (q + r / 2); y = cell * 1.5 * r
            pts.append((x, y))
    for (x, y) in pts:
        for i in range(6):
            a0 = math.radians(60 * i + 30); a1 = math.radians(60 * (i + 1) + 30)
            p0 = Vector((x + cell * math.cos(a0), y + cell * math.sin(a0), 0))
            p1 = Vector((x + cell * math.cos(a1), y + cell * math.sin(a1), 0))
            d = (p1 - p0); n = Vector((-d.y, d.x, 0)).normalized() * wall / 2
            ext = d.normalized() * wall / 2
            a, b = p0 - ext, p1 + ext
            vs = [bm.verts.new(v) for v in (a - n, b - n, b + n, a + n)]
            top = [bm.verts.new(v.co + Vector((0, 0, height))) for v in vs]
            bm.faces.new(vs[::-1]); bm.faces.new(top)
            for k in range(4):
                bm.faces.new((vs[k], vs[(k + 1) % 4], top[(k + 1) % 4], top[k]))
    me = bpy.data.meshes.new("Honeycomb"); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new("Honeycomb", me); c.objects.link(ob); ob.location = centre
    m = bpy.data.materials.new("HoneycombInk"); m.use_nodes = True
    N = m.node_tree.nodes; Lk = m.node_tree.links; bs = N["Principled BSDF"]
    bs.inputs["Base Color"].default_value = srgb("#FF6A10"); bs.inputs["Roughness"].default_value = 0.2
    bs.inputs["Coat Weight"].default_value = 0.5; bs.inputs["Emission Color"].default_value = srgb("#FF6A10"); bs.inputs["Emission Strength"].default_value = 0.2
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); Lk.new(tc.outputs["Object"], sep.inputs[0])
    # printed layer lines
    wv = N.new("ShaderNodeTexWave"); wv.wave_type = 'BANDS'; wv.bands_direction = 'Z'; wv.inputs["Scale"].default_value = 1.0
    sc = N.new("ShaderNodeVectorMath"); sc.operation = 'SCALE'; sc.inputs["Scale"].default_value = 1.0 / (0.05 * MM) / 6.28
    Lk.new(tc.outputs["Object"], sc.inputs[0]); Lk.new(sc.outputs[0], wv.inputs["Vector"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.3; bp.inputs["Distance"].default_value = 0.00001
    Lk.new(wv.outputs["Fac"], bp.inputs["Height"]); Lk.new(bp.outputs["Normal"], bs.inputs["Normal"])
    top = N.new("ShaderNodeValue"); top.name = "BuildTop"; top.outputs[0].default_value = 0.0
    cmp = N.new("ShaderNodeMath"); cmp.operation = 'LESS_THAN'
    Lk.new(sep.outputs[2], cmp.inputs[0]); Lk.new(top.outputs[0], cmp.inputs[1])
    tr = N.new("ShaderNodeBsdfTransparent"); mix = N.new("ShaderNodeMixShader")
    Lk.new(cmp.outputs[0], mix.inputs[0]); Lk.new(tr.outputs[0], mix.inputs[1]); Lk.new(bs.outputs[0], mix.inputs[2])
    Lk.new(mix.outputs[0], N["Material Output"].inputs["Surface"])
    ob.data.materials.append(m)
    top.outputs[0].default_value = 1.0
    for f, v in ((1, 0.001), (2075, 0.001), (2400, 1.0)):
        ob.scale = (1, 1, v); ob.keyframe_insert("scale", frame=f)
    key_vis(ob, [(2076, 4000)])
    return ob


def specimen_anim():
    """Micro-tweezers pinch the specimen's tube and draw it straight out (f240-300), then lift (f300-340)."""
    tw = PROPS["tweezers"]; t = PROPS["spec_tube"]
    a, b = PROPS["spec_tube_a"], PROPS["spec_tube_b"]
    d = (b - a).normalized()
    mid = a + (b - a) * 0.6
    # orient tweezers: their long axis (local Z, tips at z=0) points away from the tube, rising at 30 deg toward +X
    axis = Vector((1, 0, 0.55)).normalized()
    q = Vector((0, 0, -1)).rotation_difference(-axis)
    tw.rotation_mode = 'QUATERNION'; tw.rotation_quaternion = q
    approach = mid + axis * 0.004
    for f, p in ((1, mid + axis * 0.02), (200, mid + axis * 0.02), (240, approach), (252, mid)):
        tw.location = p; tw.keyframe_insert("location", frame=f)
    # pull out along the tube axis then lift
    pull = d * 0.0035; lift = Vector((0.001, 0, 0.004))
    tw.location = mid + pull; tw.keyframe_insert("location", frame=300)
    tw.location = mid + pull + lift; tw.keyframe_insert("location", frame=342)
    # the tube follows the tweezers once pinched (f252+)
    t0 = t.matrix_world.copy()
    for f, off in ((1, Vector()), (252, Vector()), (300, pull), (342, pull + lift)):
        t.matrix_world = Matrix.Translation(off) @ t0; t.keyframe_insert("location", frame=f)


def flash_setup():
    """Compositor flash (light-wipe) used at the island swaps: f343 (slide lamp, white-blue), f1140 (UV cure, cyan),
    f1320 (UV joint cure, cyan). Peak frame = swap frame."""
    sc = bpy.context.scene; ng = sc.compositing_node_group
    N = ng.nodes; L = ng.links
    out = [n for n in N if n.bl_idname == "NodeGroupOutput"][0]
    src = out.inputs[0].links[0].from_socket
    mix = N.new("ShaderNodeMix"); mix.data_type = 'RGBA'; mix.blend_type = 'ADD'; mix.name = "Flash"
    mix.inputs["Factor"].default_value = 0.0
    L.new(src, mix.inputs[6])
    mix.inputs[7].default_value = (1.6, 2.1, 2.6, 1)
    L.new(mix.outputs[2], out.inputs[0])
    fac = mix.inputs["Factor"]
    def pulse(peak, up=8, down=10, col=None):
        fac.default_value = 0.0; fac.keyframe_insert("default_value", frame=peak - up)
        fac.default_value = 1.0; fac.keyframe_insert("default_value", frame=peak - 1)
        fac.default_value = 1.0; fac.keyframe_insert("default_value", frame=peak + 1)
        fac.default_value = 0.0; fac.keyframe_insert("default_value", frame=peak + 1 + down)
    pulse(228, 10, 12); pulse(1140, 6, 10); pulse(1320, 6, 12)
    lamp = PROPS["stage_lamp"].data
    for f, e in ((1, 0.0), (205, 0.0), (228, 3.0)):
        lamp.energy = e; lamp.keyframe_insert("energy", frame=f)


# ---------------------------------------------------------------- camera
def camera():
    sc = bpy.context.scene
    cd = bpy.data.cameras.new("FilmCam"); cd.lens = 35; cd.sensor_width = 36; cd.sensor_fit = 'HORIZONTAL'
    cd.dof.use_dof = False
    cam = bpy.data.objects.new("FilmCam", cd); sc.collection.objects.link(cam); sc.camera = cam
    tgt = bpy.data.objects.new("CamTarget", None); sc.collection.objects.link(tgt)
    con = cam.constraints.new('TRACK_TO'); con.target = tgt; con.track_axis = 'TRACK_NEGATIVE_Z'; con.up_axis = 'UP_Y'
    cx, cy = PROPS["cx"], PROPS["cy"]; st = PROPS["sub_top"]
    tip = Vector((cx + HEAD_START, cy, PROPS["nozzle_tip"].z))
    ndl = PROPS["needle_tip"] + Vector((HEAD_START, 0, 0)); hub = PROPS["hub"] + Vector((HEAD_START, 0, 0))
    S = PROPS["stage"]; spec = PROPS["spec_tube_b"]
    mos = V1 + Vector((0, 0.35, 0))
    E3 = PROPS["field_final"] + Vector((0.004, 0, 0.002)) - Vector((PINCH * 2.0 * S3, 0, 0))
    hcc = Vector((cx + HC_X, cy, st))
    head0 = PROPS["head0"]
    def tipx(dx):
        return Vector((cx + dx, cy, st))
    # (frame, cam, target, lens, clip_start). A segment ends where the next starts with a jump.
    segs = [
        # SH1 bite (void V1)
        [(1, V1 + Vector((0.80, -0.62, 0.48)), V1 + Vector((0, -0.02, 0.17)), 35, 0.005),
         (45, V1 + Vector((0.55, -0.62, 0.27)), V1 + Vector((0, -0.12, 0.11)), 35, 0.005),
         (88, V1 + Vector((0.22, -0.44, 0.08)), V1 + Vector((0, -0.25, 0.015)), 35, 0.005),
         (112, V1 + Vector((0.40, -0.40, 0.42)), V1 + Vector((0.03, 0.05, 0.45)), 35, 0.005),
         (126, V1 + Vector((0.55, -0.62, 0.72)), V1 + Vector((0.17, -0.10, 0.66)), 35, 0.005),
         (134, V1 + Vector((0.62, -0.70, 0.84)), V1 + Vector((0.44, -0.42, 0.79)), 35, 0.005)],
        # SH1 lab: mid-whip arrival, Mia at the microscope, glide to the stage, extraction macro
        [(135, Vector((0.12, 0.88, 1.76)), Vector((-0.45, 1.95, 1.75)), 35, 0.01),
         (166, Vector((0.32, 0.95, 1.72)), Vector((-0.28, 1.68, 1.40)), 35, 0.01),
         (200, Vector((0.16, 1.42, 1.55)), Vector((-0.30, 1.80, 1.25)), 40, 0.005),
         (214, Vector((-0.14, 1.60, 1.31)), Vector((-0.30, 1.79, 1.24)), 45, 0.003),
         (227, S + Vector((0.0, -0.085, 0.055)), S, 45, 0.002)],
        # SH1/SH2 microscope field V3: tweezers draw the tube out, lift it, camera pushes into the cut end
        [(229, V3 + Vector((0.75, -0.95, 0.55)), PROPS["field_pinch0"], 35, 0.003),
         (300, V3 + Vector((0.55, -0.80, 0.42)), PROPS["field_pinch0"] + PROPS["field_ax0"] * 0.18, 35, 0.003),
         (345, E3 + Vector((-0.10, -0.42, 0.10)), E3 + Vector((0.12, 0, 0)), 35, 0.003),
         (371, E3 + S3 * Vector((-0.32, -0.02, 0.01)), E3 + S3 * Vector((1.0, 0, 0)), 35, 0.0002)],
        # SH2 void V2 (match-move at f372): into the bore, fly through, exit, lateral slide to wide (thin)
        [(372, V2 + Vector((-0.32, -0.02, 0.01)), V2 + Vector((1.0, 0, 0)), 35, 0.001),
         (432, V2 + Vector((0.06, 0, 0)), V2 + Vector((2.5, 0, 0)), 24, 0.001),
         (494, V2 + Vector((1.98, 0, 0)), V2 + Vector((3.0, -0.3, 0)), 24, 0.001),
         (508, V2 + Vector((2.45, -0.50, 0.10)), V2 + Vector((1.5, 0, 0)), 30, 0.003),
         (588, V2 + Vector((1.9, -2.7, 0.55)), V2 + Vector((0.95, 0, 0.05)), 35, 0.003),
         # SH3 orbit around the probe point
         (700, V2 + Vector((0.9, -2.0, 0.55)), V2 + Vector((1.2, 0, 0.12)), 40, 0.003),
         (954, V2 + Vector((2.6, -1.25, 1.15)), V2 + Vector((1.25, 0, 0.0)), 40, 0.003),
         # SH4 resin wave tracking
         (980, V2 + Vector((-0.25, -0.60, 0.20)), V2 + Vector((0.05, 0, 0)), 35, 0.003),
         (1060, V2 + Vector((0.80, -0.60, 0.16)), V2 + Vector((1.05, 0, 0)), 35, 0.003),
         (1140, V2 + Vector((1.75, -0.60, 0.20)), V2 + Vector((2.0, 0, 0)), 35, 0.003),
         (1180, V2 + Vector((2.30, -0.62, 0.20)), V2 + Vector((2.25, 0, 0)), 35, 0.003),
         (1285, V2 + Vector((2.15, -0.62, 0.22)), V2 + Vector((1.95, 0, 0)), 35, 0.003),
         (1319, V2 + Vector((2.02, -0.42, 0.12)), V2 + Vector((1.92, 0, 0)), 35, 0.003)],
        # SH4 lab: nozzle macro -> pull up the needle -> over Adam's shoulder
        [(1320, tip + Vector((0.0, -0.012, 0.004)), tip + Vector((0, 0, 0.0028)), 50, 0.0002),
         (1365, tip + Vector((0.003, -0.016, 0.012)), ndl + Vector((0, 0, 0.012)), 50, 0.0003),
         (1410, tip + Vector((0.012, -0.07, 0.05)), hub + Vector((0, 0, 0.02)), 45, 0.001),
         (1455, Vector((cx + 0.10, cy - 0.34, 1.42)), Vector((cx, cy, 1.30)), 40, 0.005),
         (1478, Vector((0.24, 1.36, 1.76)), Vector((0.50, 1.95, 1.32)), 35, 0.01),
         (1500, Vector((0.30, 0.72, 1.82)), Vector((0.52, 1.95, 1.30)), 35, 0.01),
         (1584, Vector((0.30, 0.94, 1.76)), Vector((0.50, 1.95, 1.32)), 35, 0.01),
         (1612, Vector((0.24, 1.40, 1.66)), Vector((0.50, 1.98, 1.32)), 40, 0.005),
         # SH5 drop down the cartridge to the tip, track along the line past the grain
         (1640, Vector((cx + 0.05, cy - 0.13, 1.36)), Vector((cx, cy, 1.31)), 50, 0.002),
         (1700, tipx(HEAD_START) + Vector((0.0, -0.010, 0.0025)), tipx(HEAD_START) + Vector((0, 0, 0.0008)), 50, 0.0002),
         (1800, tipx(-2.0 * MM) + Vector((0.0, -0.007, 0.0012)), tipx(-2.0 * MM) + Vector((0, 0.0005, 0.0004)), 50, 0.0002),
         (1930, tipx(-0.6 * MM) + Vector((-0.0015, -0.0042, 0.0008)), tipx(-0.9 * MM) + Vector((0, 0.0007, 0.0005)), 50, 0.0002),
         (2040, tipx(1.2 * MM) + Vector((0.0, -0.0065, 0.0025)), tipx(1.0 * MM) + Vector((0, 0.0005, 0.0004)), 50, 0.0002),
         # SH6 crane up into a top 3/4 orbit of the honeycomb (grain still in frame)
         (2120, hcc + Vector((-0.002, -0.0065, 0.0035)), hcc + Vector((-0.0012, 0.0002, 0.0004)), 50, 0.0002),
         (2280, hcc + Vector((0.0045, -0.0045, 0.0055)), hcc + Vector((-0.0008, 0.0003, 0.0003)), 50, 0.0002),
         (2436, hcc + Vector((0.006, 0.0015, 0.0055)), hcc + Vector((-0.0012, 0.0002, 0.0005)), 50, 0.0002),
         # SH7 rise up the nozzle -> machine -> lab wide with both scientists + logo -> slow push to the logo
         (2500, Vector((cx + 0.012, cy - 0.022, st + 0.012)), Vector((cx + HC_X, cy, st + 0.008)), 50, 0.0005),
         (2580, Vector((cx + 0.06, cy - 0.20, 1.34)), Vector((cx, cy, 1.30)), 40, 0.003),
         (2640, Vector((0.30, 1.42, 1.62)), Vector((0.45, 1.95, 1.36)), 30, 0.005),
         (2720, Vector((0.15, 0.95, 1.70)), Vector((0.30, 1.92, 1.38)), 26, 0.01),
         (2800, Vector((0.33, 1.38, 1.80)), Vector((0.48, 1.93, 1.40)), 28, 0.01),
         (2928, Vector((0.55, 1.64, 1.50)), Vector((0.50, 1.94, 1.41)), 30, 0.005)],
    ]
    for si, seg in enumerate(segs):
        for (f, p, t, lens, clip) in seg:
            cam.location = p; cam.keyframe_insert("location", frame=f)
            tgt.location = t; tgt.keyframe_insert("location", frame=f)
            cd.lens = lens; cd.keyframe_insert("lens", frame=f)
            cd.clip_start = clip; cd.keyframe_insert("clip_start", frame=f)
    cd.clip_end = 300
    # interpolation: smooth within a segment, CONSTANT on the last key of each segment (hard swap)
    seg_last = [seg[-1][0] for seg in segs[:-1]]
    for idb in (cam, tgt, cd):
        for fc in iter_fcurves_data(idb):
            for k in fc.keyframe_points:
                k.interpolation = 'BEZIER'; k.handle_left_type = 'AUTO_CLAMPED'; k.handle_right_type = 'AUTO_CLAMPED'
                if int(round(k.co.x)) in seg_last:
                    k.interpolation = 'CONSTANT'
                if fc.data_path == "clip_start":
                    k.interpolation = 'CONSTANT'
    return cam
