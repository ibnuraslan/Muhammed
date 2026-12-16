"""Exterior world: sky, paddies, elevated highway with the island pit, tunnel, lamps, construction stages."""
import bpy, math, random, os
from hh_common import *

# ---------------------------------------------------------------- layout (metres, Z up; house at origin, front = +X)
HW0, LTIP = 10.5, 48.0          # island half-width at x=0, island tip x
DW, DZ, SR = 13.5, 7.0, 10.5    # deck width, deck height, outer slope run
TX, TW, TH = 14.0, 3.0, 1.85    # tunnel centre x, inner width, inner height
XR = 330.0                      # road half length

def hw(x):
    if abs(x) >= LTIP:
        return 0.0
    return HW0 * 0.5 * (1 + math.cos(math.pi * x / LTIP))

def xs_samples():
    xs = []
    x = -XR
    while x <= XR + 1e-6:
        xs.append(round(x, 3))
        x += 1.0 if abs(x) < 70 else 6.0
    for e in (TX - TW / 2 - 0.5, TX - TW / 2, TX + TW / 2, TX + TW / 2 + 0.5):
        xs.append(e)
    return sorted(set(xs))

def edge_y(x, side, v):
    """y of a point v metres across the deck from the inner edge (side +1 north, -1 south)."""
    return side * (hw(x) + v)

def lane_center_v(lane):  # lane 0 = inner (fast) lane
    return 1.5 + 1.75 + 3.5 * lane

# ---------------------------------------------------------------- materials
def add_joints(m, pu, pv):
    """Dark precast-panel joints from UV (u along, v up, metres)."""
    nt = m.node_tree; N = nt.nodes; L = nt.links
    bsdf = [n for n in N if n.type == "BSDF_PRINCIPLED"][0]
    src = bsdf.inputs["Base Color"].links[0].from_socket
    uv = N.new("ShaderNodeUVMap"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(uv.outputs[0], sep.inputs[0])
    def line(sock, per, w):
        a = N.new("ShaderNodeMath"); a.operation = "PINGPONG"; L.new(sock, a.inputs[0]); a.inputs[1].default_value = per / 2
        b = N.new("ShaderNodeMath"); b.operation = "LESS_THAN"; L.new(a.outputs[0], b.inputs[0]); b.inputs[1].default_value = w
        return b.outputs[0]
    mx = N.new("ShaderNodeMath"); mx.operation = "MAXIMUM"
    L.new(line(sep.outputs[0], pu, 0.012), mx.inputs[0]); L.new(line(sep.outputs[1], pv, 0.01), mx.inputs[1])
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"; L.new(mx.outputs[0], mix.inputs["Factor"])
    L.new(src, mix.inputs["A"]); mix.inputs["B"].default_value = (0.08, 0.08, 0.08, 1)
    L.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    tint = N.new("ShaderNodeMix"); tint.data_type = "RGBA"; tint.blend_type = "MULTIPLY"; tint.inputs["Factor"].default_value = 1.0
    L.new(mix.outputs["Result"], tint.inputs["A"]); tint.inputs["B"].default_value = (0.92, 0.9, 0.86, 1)
    L.new(tint.outputs["Result"], bsdf.inputs["Base Color"])

def deck_material():
    """Asphalt with procedural lane markings (UV: u along road in m, v across in m) + construction reveal."""
    m = ph_material("asphalt_02", 1.0, "DeckAsphalt")
    nt = m.node_tree; N = nt.nodes; L = nt.links
    bsdf = [n for n in N if n.type == "BSDF_PRINCIPLED"][0]
    col_src0 = bsdf.inputs["Base Color"].links[0].from_socket
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 10
    nz2 = N.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 0.05
    cr = N.new("ShaderNodeValToRGB"); L.new(nz.outputs["Fac"], cr.inputs[0])
    cr.color_ramp.elements[0].color = (0.025, 0.025, 0.028, 1); cr.color_ramp.elements[1].color = (0.07, 0.07, 0.075, 1)   # dark asphalt
    soft = N.new("ShaderNodeMix"); soft.data_type = "RGBA"; soft.inputs["Factor"].default_value = 0.65
    L.new(col_src0, soft.inputs["A"]); L.new(cr.outputs[0], soft.inputs["B"])
    col_src = soft.outputs["Result"]
    mapping = [n for n in N if n.type == "MAPPING"][0]
    mapping.inputs["Scale"].default_value = (0.6, 0.6, 0.6)
    uv = N.new("ShaderNodeUVMap"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(uv.outputs[0], sep.inputs[0])
    u, v = sep.outputs[0], sep.outputs[1]
    def band(c, w):  # 1 inside |v-c|<w
        a = N.new("ShaderNodeMath"); a.operation = "SUBTRACT"; L.new(v, a.inputs[0]); a.inputs[1].default_value = c
        b = N.new("ShaderNodeMath"); b.operation = "ABSOLUTE"; L.new(a.outputs[0], b.inputs[0])
        d = N.new("ShaderNodeMath"); d.operation = "LESS_THAN"; L.new(b.outputs[0], d.inputs[0]); d.inputs[1].default_value = w
        return d.outputs[0]
    def add(x, y):
        a = N.new("ShaderNodeMath"); a.operation = "MAXIMUM"; L.new(x, a.inputs[0]); L.new(y, a.inputs[1]); return a.outputs[0]
    def mul(x, y):
        a = N.new("ShaderNodeMath"); a.operation = "MULTIPLY"; L.new(x, a.inputs[0]); L.new(y, a.inputs[1]); return a.outputs[0]
    md = N.new("ShaderNodeMath"); md.operation = "FLOORED_MODULO"; L.new(u, md.inputs[0]); md.inputs[1].default_value = 12.0
    dash = N.new("ShaderNodeMath"); dash.operation = "LESS_THAN"; L.new(md.outputs[0], dash.inputs[0]); dash.inputs[1].default_value = 4.0
    solid = add(band(1.45, 0.08), band(12.05, 0.08))
    dashed = mul(add(band(5.0, 0.07), band(8.5, 0.07)), dash.outputs[0])
    marks = add(solid, dashed)
    # construction reveal: 0 = raw earth/gravel, 1 = finished asphalt + paint
    rv = N.new("ShaderNodeValue"); rv.name = "reveal"; rv.outputs[0].default_value = 1.0
    # dirt
    dirt_img = [n for n in bpy.data.materials["DirtGround"].node_tree.nodes if n.type == "TEX_IMAGE"] if "DirtGround" in bpy.data.materials else []
    dirt = N.new("ShaderNodeRGB"); dirt.outputs[0].default_value = (0.23, 0.17, 0.11, 1)
    paint = N.new("ShaderNodeRGB"); paint.outputs[0].default_value = (0.95, 0.95, 0.93, 1)
    yel = N.new("ShaderNodeRGB"); yel.outputs[0].default_value = (0.95, 0.62, 0.02, 1)
    yfac = band(1.45, 0.08)   # inner edge line is yellow
    mk = mul(marks, rv.outputs[0])
    mix1 = N.new("ShaderNodeMix"); mix1.data_type = "RGBA"
    pmix = N.new("ShaderNodeMix"); pmix.data_type = "RGBA"; L.new(yfac, pmix.inputs["Factor"]); L.new(paint.outputs[0], pmix.inputs["A"]); L.new(yel.outputs[0], pmix.inputs["B"])
    L.new(mk, mix1.inputs["Factor"]); L.new(col_src, mix1.inputs["A"]); L.new(pmix.outputs["Result"], mix1.inputs["B"])
    mix2 = N.new("ShaderNodeMix"); mix2.data_type = "RGBA"
    L.new(rv.outputs[0], mix2.inputs["Factor"]); L.new(dirt.outputs[0], mix2.inputs["A"]); L.new(mix1.outputs["Result"], mix2.inputs["B"])
    L.new(mix2.outputs["Result"], bsdf.inputs["Base Color"])
    return m

def paddy_material():
    """Ground: rice paddies (water + green rice) separated by earth dikes; object-space coords in metres."""
    m = bpy.data.materials.new("Paddies"); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
    def dike(axis, period, w):
        md = N.new("ShaderNodeMath"); md.operation = "PINGPONG"; L.new(sep.outputs[axis], md.inputs[0]); md.inputs[1].default_value = period / 2
        lt = N.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; L.new(md.outputs[0], lt.inputs[0]); lt.inputs[1].default_value = w
        return lt.outputs[0]
    mx = N.new("ShaderNodeMath"); mx.operation = "MAXIMUM"
    L.new(dike(0, 34.0, 0.45), mx.inputs[0]); L.new(dike(1, 22.0, 0.45), mx.inputs[1])
    noise = N.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 0.08; noise.inputs["Detail"].default_value = 6
    L.new(tc.outputs["Object"], noise.inputs["Vector"])
    ramp = N.new("ShaderNodeValToRGB"); L.new(noise.outputs["Fac"], ramp.inputs[0])
    ramp.color_ramp.elements[0].position = 0.42; ramp.color_ramp.elements[1].position = 0.6
    fine = N.new("ShaderNodeTexNoise"); fine.inputs["Scale"].default_value = 3.0; fine.inputs["Detail"].default_value = 8
    L.new(tc.outputs["Object"], fine.inputs["Vector"])
    rice = N.new("ShaderNodeMix"); rice.data_type = "RGBA"; L.new(fine.outputs["Fac"], rice.inputs["Factor"])
    rice.inputs["A"].default_value = (0.10, 0.36, 0.03, 1); rice.inputs["B"].default_value = (0.32, 0.62, 0.07, 1)
    water = N.new("ShaderNodeRGB"); water.outputs[0].default_value = (0.05, 0.07, 0.06, 1)
    c1 = N.new("ShaderNodeMix"); c1.data_type = "RGBA"; L.new(ramp.outputs[0], c1.inputs["Factor"])
    L.new(rice.outputs["Result"], c1.inputs["A"]); L.new(water.outputs[0], c1.inputs["B"])
    earth = N.new("ShaderNodeRGB"); earth.outputs[0].default_value = (0.20, 0.15, 0.09, 1)
    c2 = N.new("ShaderNodeMix"); c2.data_type = "RGBA"; L.new(mx.outputs[0], c2.inputs["Factor"])
    L.new(c1.outputs["Result"], c2.inputs["A"]); L.new(earth.outputs[0], c2.inputs["B"])
    L.new(c2.outputs["Result"], b.inputs["Base Color"])
    # water is glossy, rice and earth rough
    r1 = N.new("ShaderNodeMath"); r1.operation = "MULTIPLY_ADD"
    L.new(ramp.outputs[0], r1.inputs[0]); r1.inputs[1].default_value = -0.75; r1.inputs[2].default_value = 0.85
    r2 = N.new("ShaderNodeMath"); r2.operation = "MAXIMUM"; L.new(r1.outputs[0], r2.inputs[0]); L.new(mx.outputs[0], r2.inputs[1])
    L.new(r2.outputs[0], b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.35
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.3
    L.new(fine.outputs["Fac"], bump.inputs["Height"]); L.new(bump.outputs[0], b.inputs["Normal"])
    return m

# ---------------------------------------------------------------- world / lighting
def build_world(sc):
    w = bpy.data.worlds.new("HH_World"); sc.world = w; w.use_nodes = True
    nt = w.node_tree; N = nt.nodes; L = nt.links; N.clear()
    out = N.new("ShaderNodeOutputWorld")
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.name = "hdri_rot"
    L.new(tc.outputs["Generated"], mp.inputs["Vector"])
    names = ["kloofendal_misty_morning_puresky", "kloofendal_48d_partly_cloudy_puresky", "qwantani_dusk_2_puresky", "qwantani_night_puresky"]
    envs = []
    for nm in names:
        e = N.new("ShaderNodeTexEnvironment"); e.name = nm
        e.image = bpy.data.images.load(os.path.join(PH, "hdri", nm + "_4k.hdr"), check_existing=True)
        L.new(mp.outputs[0], e.inputs["Vector"]); envs.append(e)
    # chain of mixes: morning -> day -> dusk -> night (factors keyed on nodes 'mix_day','mix_dusk','mix_night')
    prev = envs[0].outputs[0]
    for nm, e in zip(["mix_day", "mix_dusk", "mix_night"], envs[1:]):
        mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.name = nm; mx.inputs["Factor"].default_value = 0.0
        L.new(prev, mx.inputs["A"]); L.new(e.outputs[0], mx.inputs["B"]); prev = mx.outputs["Result"]
    bg = N.new("ShaderNodeBackground"); bg.name = "bg"; bg.inputs["Strength"].default_value = 1.0
    L.new(prev, bg.inputs["Color"]); L.new(bg.outputs[0], out.inputs["Surface"])
    return w

def sky_state(w, f, morning=0, day=0, dusk=0, night=0, strength=1.0, rotz=0.0):
    """Key a time-of-day state. Factors are cumulative in the chain (day overrides morning etc.)."""
    N = w.node_tree.nodes
    vals = {"mix_day": day, "mix_dusk": dusk, "mix_night": night}
    for k, v in vals.items():
        s = N[k].inputs["Factor"]; s.default_value = v; s.keyframe_insert("default_value", frame=f)
    N["bg"].inputs["Strength"].default_value = strength; N["bg"].inputs["Strength"].keyframe_insert("default_value", frame=f)
    N["hdri_rot"].inputs["Rotation"].default_value[2] = rotz
    N["hdri_rot"].inputs["Rotation"].keyframe_insert("default_value", frame=f, index=2)

# ---------------------------------------------------------------- highway geometry
def loft(name, xs, prof, side, c, mat, uv_mode="across", skip=None, closed=False):
    """prof: list of (v_across, z). Builds a ribbon mesh along xs. uv: u = x-ish arc, v = across distance."""
    verts, faces, uvs = [], [], []
    n = len(prof)
    acc = [0.0]
    for i in range(1, n):
        dv = prof[i][0] - prof[i - 1][0]; dz = prof[i][1] - prof[i - 1][1]
        acc.append(acc[-1] + math.hypot(dv, dz))
    arcu = 0.0; prev = None
    for xi, x in enumerate(xs):
        if prev is not None:
            arcu += math.hypot(x - prev[0], edge_y(x, side, 0) - prev[1])
        prev = (x, edge_y(x, side, 0))
        for j, (v, z) in enumerate(prof):
            verts.append((x, edge_y(x, side, v), z))
            uvs.append((arcu, acc[j] if uv_mode == "arc" else v))
    for xi in range(len(xs) - 1):
        for j in range(n - 1):
            a = xi * n + j; b = a + 1; cc = a + n + 1; d = a + n
            if skip and skip(0.5 * (xs[xi] + xs[xi + 1]), 0.5 * (prof[j][1] + prof[j + 1][1]), j):
                continue
            faces.append((a, d, cc, b) if side > 0 else (a, b, cc, d))
    return mesh_obj(name, verts, faces, c, mat, uvs)

def build_highway(c):
    xs = xs_samples()
    deck_m = deck_material()
    wall_m = ph_material("brushed_concrete", 1.0, "RetainingWall")
    for n in wall_m.node_tree.nodes:
        if n.type == "MAPPING":
            n.inputs["Scale"].default_value = (0.35, 0.35, 0.35)
    add_joints(wall_m, 4.0, 1.75)
    slope_m = ph_material("aerial_grass_rock", 1.0, "SlopeGrass")
    for n in slope_m.node_tree.nodes:
        if n.type == "MAPPING":
            n.inputs["Scale"].default_value = (0.12, 0.12, 0.12)
    barrier_m = ph_material("brushed_concrete", 1.0, "BarrierConcrete")
    steel_m = simple_mat("GalvSteel", (0.55, 0.56, 0.57), 0.35, 1.0)
    objs = {}
    for side, tag in ((1, "N"), (-1, "S")):
        deck = loft(f"Deck_{tag}", xs, [(0.0, DZ), (DW, DZ)], side, c, deck_m)
        # retaining wall on the island side, with the tunnel opening on the south side
        wz = [i * DZ / 14 for i in range(15)]
        def wskip(x, z, j, side=side):
            return side < 0 and abs(x - TX) < TW / 2 and z < TH + 0.01
        wall = loft(f"Wall_{tag}", xs, [(0.0, z) for z in wz], side, c, wall_m, uv_mode="arc",
                    skip=lambda x, z, j, side=side: (side < 0 and abs(x - TX) < TW / 2 and z < TH) or hw(x) < 0.05)
        # flip wall uv so u=along, v=height
        # outer grass slope; hole at the tunnel's outer portal (low part)
        sp = [(DW + SR * k / 7, DZ * (1 - k / 7)) for k in range(8)]
        slope = loft(f"Slope_{tag}", xs, sp, side, c, slope_m, uv_mode="arc",
                     skip=lambda x, z, j, side=side: side < 0 and abs(x - TX) < TW / 2 + 1.0 and z < 3.0)
        # barriers: concrete jersey on the outer edge, galvanised rail on the island edge
        jp = [(DW, DZ), (DW - 0.3, DZ), (DW - 0.2, DZ + 0.25), (DW - 0.12, DZ + 0.9), (DW + 0.05, DZ + 0.9), (DW + 0.05, DZ)]
        jer = loft(f"Jersey_{tag}", xs, jp, side, c, barrier_m, uv_mode="arc")
        kerb = loft(f"Kerb_{tag}", xs, [(0.0, DZ), (0.0, DZ + 0.35), (0.35, DZ + 0.35), (0.35, DZ)], side, c, barrier_m, uv_mode="arc")
        rail = loft(f"Rail_{tag}", xs, [(0.2, DZ + 0.72), (0.2, DZ + 1.02)], side, c, steel_m)
        rail2 = loft(f"Rail2_{tag}", xs, [(0.2, DZ + 0.45), (0.2, DZ + 0.55)], side, c, steel_m)
        for o in (rail, rail2):
            m = o.modifiers.new("sol", "SOLIDIFY"); m.thickness = 0.05
        objs[tag] = dict(deck=deck, wall=wall, slope=slope, jersey=jer, kerb=kerb, rails=[rail, rail2])
    # median jersey barrier where carriageways meet (|x| > LTIP)
    for sgn, tag in ((1, "E"), (-1, "W")):
        mx = [x for x in xs if sgn * x >= LTIP - 0.5]
        verts, faces = [], []
        prof = [(-0.3, DZ), (-0.12, DZ + 0.9), (0.12, DZ + 0.9), (0.3, DZ)]
        for i, x in enumerate(mx):
            for (y, z) in prof:
                verts.append((x, y, z))
        for i in range(len(mx) - 1):
            for j in range(3):
                a = i * 4 + j
                faces.append((a, a + 1, a + 5, a + 4))
        mesh_obj(f"Median_{tag}", verts, faces, c, barrier_m)
    # rail posts every 2 m on the island edge
    post_src = box("RailPost", (0.08, 0.08, 1.05), (0, 0, -100), c, steel_m)
    for side in (1, -1):
        x = -LTIP + 1
        while x < LTIP - 1:
            p = post_src.copy(); c.objects.link(p)
            p.location = (x, edge_y(x, side, 0.24), DZ + 0.52)
            x += 2.0
    bpy.data.objects.remove(post_src)
    return objs

def build_tunnel(c):
    """Box culvert under the south carriageway: island portal at y=-hw(TX), outer portal on the slope."""
    conc = ph_material("concrete_wall_008", 1.0, "TunnelConcrete")
    for n in conc.node_tree.nodes:
        if n.type == "MAPPING":
            n.inputs["Scale"].default_value = (0.5, 0.5, 0.5)
    y_in = -hw(TX) + 0.05
    # outer portal plane where the slope is 3.0 m high
    v3 = DW + SR * (1 - 3.0 / DZ)
    y_out = -(hw(TX) + v3) - 0.4
    L_ = y_in - y_out; yc = 0.5 * (y_in + y_out)
    t = 0.3
    floor_m = ph_material("concrete_floor_worn_001", 1.0, "TunnelFloor")
    parts = [
        box("Tunnel_Floor", (TW, L_, 0.1), (TX, yc, -0.02), c, floor_m),
        box("Tunnel_Roof", (TW + 2 * t, L_, t), (TX, yc, TH + t / 2), c, conc),
        box("Tunnel_WallL", (t, L_, TH), (TX - TW / 2 - t / 2, yc, TH / 2), c, conc),
        box("Tunnel_WallR", (t, L_, TH), (TX + TW / 2 + t / 2, yc, TH / 2), c, conc),
    ]
    # outer headwall with opening + wing walls
    hw_h = 3.4
    parts += [
        box("Portal_Head", (TW + 2 * t + 2.0, t, hw_h - TH), (TX, y_out - t / 2, TH + (hw_h - TH) / 2), c, conc),
        box("Portal_PierL", (1.0 + t, t, TH), (TX - TW / 2 - (1.0 + t) / 2, y_out - t / 2, TH / 2), c, conc),
        box("Portal_PierR", (1.0 + t, t, TH), (TX + TW / 2 + (1.0 + t) / 2, y_out - t / 2, TH / 2), c, conc),
    ]
    # wing walls along -y from the portal to the toe (top follows the slope)
    toe_y = -(hw(TX) + DW + SR)
    for sx in (-1, 1):
        xw = TX + sx * (TW / 2 + 1.0 + t)
        verts = [(xw, y_out, 0), (xw, y_out, hw_h), (xw, toe_y - 0.5, 0.25), (xw, toe_y - 0.5, 0)]
        o = mesh_obj(f"Wing_{sx}", verts, [(0, 1, 2, 3)], c, conc,
                     uvs=[(0, 0), (0, hw_h), (abs(toe_y - y_out), 0.25), (abs(toe_y - y_out), 0)])
        m = o.modifiers.new("sol", "SOLIDIFY"); m.thickness = t
    # island-side portal frame (a thicker lintel band on the retaining wall)
    parts.append(box("Portal_InLintel", (TW + 0.8, 0.25, 0.35), (TX, y_in + 0.12, TH + 0.17), c, conc))
    # strip light inside
    lamp_m = emit_mat("TunnelLampEmit", (1.0, 0.92, 0.8), 6.0)
    for k in range(3):
        yy = y_in - 2.5 - k * (L_ - 5) / 2
        box(f"Tunnel_Lamp{k}", (0.12, 1.2, 0.05), (TX, yy, TH - 0.03), c, lamp_m)
        tl = bpy.data.lights.new(f"TunnelLight{k}", "AREA"); tl.energy = 60; tl.size = 1.0; tl.color = (1.0, 0.9, 0.75)
        to = bpy.data.objects.new(f"Tunnel_Light{k}", tl); c.objects.link(to); to.location = (TX, yy, TH - 0.08)
    return dict(y_in=y_in, y_out=y_out, toe_y=toe_y)

def build_ground(c):
    pm = paddy_material()
    S = 700
    g = mesh_obj("Ground", [(-S, -S, 0), (S, -S, 0), (S, S, 0), (-S, S, 0)], [(0, 1, 2, 3)], c, pm)
    # island floor (packed earth/gravel) slightly above
    yard_m = ph_material("leafy_grass", 0.4, "YardLawn")      # client: vivid green lawn, not tan dirt
    ph_tint(yard_m, (0.9, 1.35, 0.6))
    xs = [x for x in xs_samples() if abs(x) < LTIP]
    verts, faces, uvs = [], [], []
    for x in xs:
        for y in (-hw(x), hw(x)):
            verts.append((x, y, 0.02)); uvs.append((x, y))
    for i in range(len(xs) - 1):
        a = 2 * i; faces.append((a, a + 1, a + 3, a + 2))
    island = mesh_obj("IslandFloor", verts, faces, c, yard_m, uvs)
    # service lane on the south side (old concrete lane)
    lane_m = ph_material("rocky_trail", 0.3, "ServiceLane")
    xs2 = [x for x in xs_samples() if abs(x) < 300]
    verts, faces, uvs = [], [], []
    for x in xs2:
        y0 = -(hw(x) + DW + SR + 2.0)
        for k, dy in enumerate((0.0, -6.0)):
            verts.append((x, y0 + dy, 0.03)); uvs.append((x, dy))
    for i in range(len(xs2) - 1):
        a = 2 * i; faces.append((a, a + 2, a + 3, a + 1))
    lane = mesh_obj("ServiceLane", verts, faces, c, lane_m, uvs)
    return dict(ground=g, island=island, lane=lane)

def lane_path(name, side, lane, c, x0=-XR, x1=XR):
    """Curve following a traffic lane. South (side -1) drives +X, north drives -X."""
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"
    sp = cu.splines.new("POLY")
    xs = [x for x in xs_samples() if x0 <= x <= x1]
    if side > 0:
        xs = xs[::-1]
    sp.points.add(len(xs) - 1)
    for p, x in zip(sp.points, xs):
        p.co = (x, edge_y(x, side, lane_center_v(lane)), DZ, 1)
    cu.use_path = True; cu.path_duration = 1000
    o = bpy.data.objects.new(name, cu); c.objects.link(o)
    o.hide_render = True
    return o

def build_lamps(c):
    root = append_ph_model("street_lamp_02", c, "LampSrc", loc=(0, 0, -200))
    from hh_common import lighten_shared
    lighten_shared(root)
    lamps = []
    head_m = emit_mat("SodiumLamp", (1.0, 0.62, 0.25), 0.0)
    x = -150.0
    i = 0
    while x <= 150:
        for side in (1, -1):
            xx = x + (0 if side > 0 else 17.5)
            y = edge_y(xx, side, DW + 0.6)
            yaw = math.pi / 2 if side > 0 else -math.pi / 2
            inst = instance_of(root, f"Lamp_{i}", c, (xx, y, DZ), (0, 0, yaw + math.pi))
            # glowing head + light
            ly = edge_y(xx, side, DW - 1.8)
            head = box(f"LampHead_{i}", (0.5, 0.25, 0.06), (xx, ly, DZ + 8.7), c, head_m)
            pl = bpy.data.lights.new(f"LampLight_{i}", "SPOT"); pl.energy = 0.0; pl.color = (1.0, 0.65, 0.3)
            pl.spot_size = math.radians(120); pl.shadow_soft_size = 0.3
            lo = bpy.data.objects.new(f"LampLight_{i}", pl); c.objects.link(lo); lo.location = (xx, ly, DZ + 8.6)
            lamps.append((xx, head, lo))
            i += 1
        x += 35.0
    return lamps, root
