"""VEYR - THE SHADOW MARKET : Mara & Elias's apartment (shots 250-290, 500-550).  Procedural, painted look
(FILM_001 lib look.toon + masonry/planks, Kuwahara + bloom post - same pipeline as lower_market.py / shadow_market.py).

    blender -b -P 03_Sets/apartment.py -- [render 250,260,270] [--pct 100] [--nosave]
Output: 03_Sets/apartment.blend (gitignored), review/sets_final/apartment_<shot>.png, cameras CAM_250..CAM_550.

Brief: a cramped, poor top-floor room. Candle on a small table with bread, two thin blankets on a floor mattress,
peeling plaster walls (brick showing through, damp stains, curling flakes), a leak dripping into a tin, a cold stove,
a rain-streaked window: wet slate roofs below, the dark Lower City hill, and the gold Upper City glowing FAR above.
Warm candle vs cold window. The candle casts REAL shadows: Elias's shadow on the left wall; Mara's instance casts none
(her shadow was sold) until the reunion (500/550), where her shadow returns.

Room (metres): x -2.3..2.3, y -1.8..1.8, z 0..2.45. +Y back wall with the window (x=0.55). Left wall x=-2.3 = the
"shadow wall". Front wall y=-1.8 with the door (x=-1.15) onto a dark stairwell. Table (0.2, 0.15), candle on it."""
import os, sys, math, random, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy, bmesh
from mathutils import Vector, Matrix
from cast_lib import *

R = math.radians
rnd = random.Random(5)
X0, X1, Y0, Y1, H = -2.3, 2.3, -1.8, 1.8, 2.45
WX, WZ, WW, WH = 0.55, 1.55, 0.95, 1.1      # window centre x, centre z, width, height
TX, TY, TZ = 0.15, 0.2, 0.74                # table
CANDLE = (1.0, 0.5, 0.17)
MOON = (0.42, 0.6, 1.0)
GOLD = (1.0, 0.6, 0.22)
DOOR_X = -1.15


def plaster_mat(name, c0, c1, stain=(0.18, 0.13, 0.08)):
    """soft painted plaster: large mottling + damp tide marks, plain diffuse so the candle falloff and the cast shadows
    read cleanly on the wall (the Kuwahara post supplies the brushwork)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; n = nt.nodes; l = nt.links
    b = n["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.95
    tc = n.new("ShaderNodeTexCoord")
    nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.6; nz.inputs["Detail"].default_value = 6; nz.inputs["Roughness"].default_value = 0.6
    l.new(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = n.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].color = (*c0, 1); ramp.color_ramp.elements[1].color = (*c1, 1)
    ramp.color_ramp.elements[0].position = 0.35; ramp.color_ramp.elements[1].position = 0.65
    l.new(nz.outputs["Fac"], ramp.inputs[0])
    sep = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Object"], sep.inputs[0])
    nz2 = n.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 3.0; l.new(tc.outputs["Object"], nz2.inputs["Vector"])
    hz = n.new("ShaderNodeMath"); hz.operation = "MULTIPLY_ADD"; hz.inputs[1].default_value = 0.35
    l.new(nz2.outputs["Fac"], hz.inputs[0]); l.new(sep.outputs[2], hz.inputs[2])
    damp = n.new("ShaderNodeMapRange"); damp.inputs["From Min"].default_value = 0.75; damp.inputs["From Max"].default_value = 0.6
    damp.inputs["To Max"].default_value = 0.55; l.new(hz.outputs[0], damp.inputs["Value"])
    mix = n.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
    l.new(damp.outputs["Result"], mix.inputs["Factor"]); l.new(ramp.outputs[0], mix.inputs["A"]); mix.inputs["B"].default_value = (*stain, 1)
    l.new(mix.outputs["Result"], b.inputs["Base Color"])
    return m


def materials():
    M = {}
    def T(n, b, s, rim=None, ra=None, paint=None):
        lo = n.lower()
        met = 1.0 if any(k in lo for k in ("iron", "brass", "gilt", "coin", "tin", "bronze")) else (0.6 if "rust" in lo else 0.0)
        rough = 0.32 if "floor" in lo and "sm_" in lo else 0.38 if any(k in lo for k in ("polwood", "gilt", "coin", "brass")) else \
            0.5 if met else 0.85
        return pbr(n, srgb(b), rough=rough, metal=met)
    M["plaster"] = plaster_mat("AP_Plaster", srgb("#7a6a54"), srgb("#9a8a6e"))
    M["plaster2"] = plaster_mat("AP_PlasterPale", srgb("#80705a"), srgb("#a49478"))
    M["brick"] = T("AP_Brick", "#7a4a3c", "#2a1a1e"); masonry(M["brick"], brick_w=0.23, row_h=0.075, mortar_col=(0.4, 0.36, 0.32), var=0.35, damp_h=0.0)
    M["floor"] = T("AP_Floor", "#5c4636", "#20161a", rim=(1.0, 0.7, 0.45), ra=0.4); planks(M["floor"], width=0.16, var=0.3)
    M["wood"] = T("AP_Wood", "#6a4c34", "#241a1c", rim=(1.0, 0.7, 0.45), ra=0.4); planks(M["wood"], width=0.12, var=0.2)
    M["woodold"] = T("AP_WoodOld", "#4e4038", "#1c1618", rim=(1.0, 0.7, 0.45), ra=0.4); planks(M["woodold"], width=0.18, var=0.3)
    M["iron"] = T("AP_Iron", "#2e2e36", "#0e0e14", rim=(0.6, 0.8, 1.0), ra=0.5)
    M["rust"] = T("AP_Rust", "#6a4232", "#22161a")
    M["tin"] = T("AP_Tin", "#7a7a80", "#26262e", rim=(0.7, 0.85, 1.0), ra=0.8, paint=0.1)
    M["blanket1"] = T("AP_BlanketRust", "#7a3a2a", "#2a1218", rim=(1.0, 0.7, 0.5), ra=0.4, paint=0.4)
    M["blanket2"] = T("AP_BlanketGrey", "#5a6070", "#1e2028", rim=(1.0, 0.7, 0.5), ra=0.4, paint=0.4)
    M["linen"] = T("AP_Linen", "#b0a490", "#3e3638", rim=(1.0, 0.8, 0.6), ra=0.4)
    M["bread"] = T("AP_Bread", "#b07838", "#4a2410", rim=(1.0, 0.75, 0.45), ra=0.6, paint=0.3)
    M["crumb"] = T("AP_Crumb", "#e0c890", "#6a5030", rim=(1.0, 0.8, 0.5), ra=0.4)
    M["wax"] = T("AP_Wax", "#e8dcc0", "#7a6a50", rim=(1.0, 0.8, 0.5), ra=0.6)
    M["cloth"] = T("AP_Cloth", "#5a5048", "#201c1e")
    M["scarf"] = T("AP_Scarf", "#a0381a", "#3a1008")
    M["slate"] = T("AP_Slate", "#30364a", "#10121c", rim=(0.6, 0.8, 1.0), ra=0.7)
    M["far"] = T("AP_FarCity", "#262a3a", "#0e1018", ra=0.3)
    M["cliff"] = T("AP_Cliff", "#2a2a38", "#0e0e16", ra=0.3)
    M["stain"] = flat("AP_Stain", (0.02, 0.015, 0.01), 1.0)
    M["flame"] = flat("AP_Flame", (1.0, 0.62, 0.22), 60.0)
    M["flamecore"] = flat("AP_FlameCore", (1.0, 0.9, 0.7), 120.0)
    M["ember"] = flat("AP_Ember", (1.0, 0.28, 0.04), 10.0)
    M["upper"] = flat("AP_UpperGold", (1.0, 0.58, 0.2), 14.0)
    M["upper2"] = flat("AP_UpperGoldDim", (1.0, 0.5, 0.18), 5.0)
    M["winwarm"] = flat("AP_WinWarm", (1.0, 0.5, 0.2), 2.0)
    M["sky"] = None
    finalize_all()
    return M


def peel_patch(B, M, wall, c, size, seed):
    """irregular exposed-brick patch + curling plaster flakes on a wall. wall: 'L','R','B','F'; c = (u, z) on that wall."""
    r = random.Random(seed); u0, z0 = c; w, h = size
    n = 11
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n; rr = r.uniform(0.6, 1.0)
        pts.append((u0 + math.cos(a) * w / 2 * rr, z0 + math.sin(a) * h / 2 * rr))
    def P(u, z, off):
        if wall == "L": return (X0 + off, u, z)
        if wall == "R": return (X1 - off, u, z)
        if wall == "B": return (u, Y1 - off, z)
        return (u, Y0 + off, z)
    vs = [P(u0, z0, 0.004)] + [P(u, z, 0.004) for (u, z) in pts]
    B["brick"].add(vs, [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)])
    for k in range(n):                       # flakes curling off the rim
        if r.random() < 0.55:
            u, z = pts[k]; du = r.uniform(0.04, 0.1); dz = r.uniform(0.03, 0.08)
            lift = r.uniform(0.01, 0.03)
            B["plaster2"].quad([P(u, z, 0.006), P(u + du, z, 0.006), P(u + du, z + dz, 0.006 + lift), P(u, z + dz, 0.006 + lift)])


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    setup_render(sc, samples=24, vol_end=40.0, look="AgX - Medium High Contrast")
    M = materials()
    Cs = collection("Room"); Cp = collection("Props"); Co = collection("Outside"); Cx = collection("Cast")
    Cl = collection("Lights"); Cc = collection("Cams"); Ca = collection("Atmos")
    B = Bank()

    # ---------------------------------------------------------------- shell
    B["floor"].box((0, 0, -0.05), (X1 - X0, Y1 - Y0, 0.1))
    B["woodold"].box((0, 0, H + 0.05), (X1 - X0 + 0.2, Y1 - Y0 + 0.2, 0.1))
    for k in range(6): B["wood"].box((X0 + 0.3 + k * 0.8, 0, H - 0.07), (0.12, Y1 - Y0, 0.14))
    B["plaster"].box((X0 - 0.07, 0, H / 2), (0.14, Y1 - Y0 + 0.28, H))           # left: the shadow wall
    B["plaster2"].box((X1 + 0.07, 0, H / 2), (0.14, Y1 - Y0 + 0.28, H))
    # back wall with the window hole
    wl, wr, wb, wt = WX - WW / 2, WX + WW / 2, WZ - WH / 2, WZ + WH / 2
    B["plaster"].box(((X0 + wl) / 2, Y1 + 0.07, H / 2), (wl - X0, 0.14, H))
    B["plaster"].box(((wr + X1) / 2, Y1 + 0.07, H / 2), (X1 - wr, 0.14, H))
    B["plaster"].box((WX, Y1 + 0.07, wb / 2), (WW, 0.14, wb)); B["plaster"].box((WX, Y1 + 0.07, (wt + H) / 2), (WW, 0.14, H - wt))
    # front wall with door opening
    dl, dr, dt = DOOR_X - 0.45, DOOR_X + 0.45, 2.02
    B["plaster2"].box(((X0 + dl) / 2, Y0 - 0.07, H / 2), (dl - X0, 0.14, H))
    B["plaster2"].box(((dr + X1) / 2, Y0 - 0.07, H / 2), (X1 - dr, 0.14, H))
    B["plaster2"].box((DOOR_X, Y0 - 0.07, (dt + H) / 2), (0.9, 0.14, H - dt))
    for (x, sx) in ((dl - 0.04, 0.08), (dr + 0.04, 0.08)): B["wood"].box((x, Y0 + 0.01, dt / 2), (sx, 0.18, dt))
    B["wood"].box((DOOR_X, Y0 + 0.01, dt + 0.04), (1.0, 0.18, 0.08))
    for loc, sz in (((0, Y1 - 0.01, 0.06), (X1 - X0, 0.03, 0.12)), ((X0 + 0.01, 0, 0.06), (0.03, Y1 - Y0, 0.12)), ((X1 - 0.01, 0, 0.06), (0.03, Y1 - Y0, 0.12))):
        B["wood"].box(loc, sz)
    # peeling: brick patches, flakes, damp stains
    for k, (wall, c, s) in enumerate([("L", (1.2, 1.9), (0.8, 0.5)), ("L", (-0.6, 0.45), (0.55, 0.35)), ("B", (-1.4, 1.75), (0.9, 0.6)),
                                      ("B", (1.7, 0.5), (0.5, 0.6)), ("R", (0.3, 1.9), (1.0, 0.5)), ("R", (-1.0, 0.4), (0.4, 0.3)),
                                      ("F", (0.8, 1.6), (0.7, 0.45)), ("B", (WX + 0.75, 2.1), (0.35, 0.3))]):
        peel_patch(B, M, wall, c, s, k)
    st = Batch()
    for (x, z, w, h) in ((WX + 0.1, 0.4, 0.5, 0.7), (-1.8, 1.6, 0.4, 1.4), (1.5, 1.9, 0.6, 1.0)):
        st.quad([(x - w / 2, Y1 - 0.006, z - h / 2), (x + w / 2, Y1 - 0.006, z - h / 2), (x + w / 3, Y1 - 0.006, z + h / 2), (x - w / 3, Y1 - 0.006, z + h / 2)])
    st.quad([(0.3, 0.9, H - 0.003), (1.2, 0.9, H - 0.003), (1.2, 1.7, H - 0.003), (0.3, 1.7, H - 0.003)])
    stm = flat("AP_StainA", (0.0, 0.0, 0.0), 1.0, alpha=0.35)
    try: stm.surface_render_method = "BLENDED"
    except Exception: pass
    st.finish("DampStains", stm, Cs).visible_shadow = False

    # ---------------------------------------------------------------- window, rain, the view up to the Upper City
    for (x, z, sx, sz) in ((wl - 0.04, WZ, 0.08, WH + 0.16), (wr + 0.04, WZ, 0.08, WH + 0.16), (WX, wt + 0.04, WW + 0.16, 0.08), (WX, wb - 0.03, WW + 0.3, 0.06)):
        B["wood"].box((x, Y1 + 0.02, z), (sx, 0.16, sz))
    B["wood"].box((WX, Y1 - 0.1, wb - 0.06), (WW + 0.36, 0.26, 0.04))            # sill
    for dx in (-WW / 4, WW / 4): B["wood"].box((WX + dx, Y1 + 0.06, WZ), (0.03, 0.04, WH))
    B["wood"].box((WX, Y1 + 0.06, WZ + 0.12), (WW, 0.04, 0.03))
    glass = glass_mat("AP_WindowGlass", tint=(0.3, 0.45, 0.7), rim=0.4)
    g = Batch(); g.box((WX, Y1 + 0.08, WZ), (WW, 0.005, WH)); g.finish("WindowGlass", glass, Cs).visible_shadow = False
    dm = flat("AP_Drops", (0.6, 0.75, 1.0), 1.2)
    dp = Batch()
    for k in range(160):
        x = WX + rnd.uniform(-WW / 2, WW / 2); z = WZ + rnd.uniform(-WH / 2, WH / 2); r = rnd.uniform(0.003, 0.008)
        dp.sphere((x, Y1 + 0.075, z), r, (1, 0.4, 1.7), seg=6, rings=4)
        if rnd.random() < 0.25: dp.box((x, Y1 + 0.075, z - 0.05), (0.002, 0.002, rnd.uniform(0.05, 0.15)))
    dp.finish("RainDrops", dm, Cs).visible_shadow = False
    # outside: slate roofs below, chimneys, the dark Lower City hill, cliff, Upper City glowing far above
    O = Bank()
    for k in range(9):
        x = -16 + k * 4 + rnd.uniform(-1, 1); y = 7 + rnd.uniform(0, 8); z = rnd.uniform(-4.5, -1.0)
        O["slate"].box((x, y, z), (rnd.uniform(3, 5), 5, 0.3), (rnd.uniform(-25, -15), 0, rnd.uniform(-10, 10)))
        O["far"].box((x, y + 1.5, z - 4), (rnd.uniform(3, 5), 4, 8))
        if rnd.random() < 0.7:
            O["far"].box((x + rnd.uniform(-1, 1), y, z + 1.2), (0.5, 0.5, 2.0))
        for j in range(rnd.randint(0, 2)):
            O["winwarm"].box((x + rnd.uniform(-1.5, 1.5), y - 0.6, z - rnd.uniform(1.5, 4)), (0.5, 0.05, 0.7))
    for k in range(40):                                   # the Lower City hill climbing toward the cliff
        x = rnd.uniform(-90, 90); y = rnd.uniform(40, 110); z = (y - 40) * 0.25 + rnd.uniform(-3, 3)
        O["far"].box((x, y, z), (rnd.uniform(5, 12), 6, rnd.uniform(8, 18)))
        for j in range(rnd.randint(0, 3)):
            O["winwarm"].box((x + rnd.uniform(-4, 4), y - 3.1, z + rnd.uniform(-3, 6)), (0.9, 0.1, 1.2))
    O["cliff"].box((0, 135, 22), (420, 20, 60))
    for k in range(70):                                   # Upper City skyline on the cliff top, gold
        x = rnd.uniform(-150, 150); w = rnd.uniform(5, 14); h = rnd.uniform(6, 22)
        O["far"].box((x, 128, 52 + h / 2), (w, 8, h))
        for j in range(rnd.randint(3, 9)):
            O["upper" if rnd.random() < 0.6 else "upper2"].box((x + rnd.uniform(-w / 2.5, w / 2.5), 123.9, 52 + rnd.uniform(1, h - 1)), (0.9, 0.1, 1.3))
        if rnd.random() < 0.25:
            O["upper2"].sphere((x, 128, 52 + h + 3), 3.5, (1, 1, 1.4), seg=10, rings=6)
    for nm, b in O.items():
        o = b.finish(f"Out_{nm}", M[nm], Co); o.visible_shadow = False
    sky = bpy.data.materials.new("AP_Sky"); sky.use_nodes = True; nt = sky.node_tree; nt.nodes.clear()
    o_ = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission"); tc = nt.nodes.new("ShaderNodeTexCoord")
    sp = nt.nodes.new("ShaderNodeSeparateXYZ"); rp = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sp.inputs[0]); nt.links.new(sp.outputs[2], rp.inputs[0])
    rp.color_ramp.elements[0].position = 0.25; rp.color_ramp.elements[0].color = (0.03, 0.045, 0.09, 1)
    rp.color_ramp.elements[1].position = 0.55; rp.color_ramp.elements[1].color = (0.6, 0.32, 0.1, 1)
    e3 = rp.color_ramp.elements.new(0.85); e3.color = (0.05, 0.06, 0.12, 1)
    nt.links.new(rp.outputs[0], em.inputs[0]); em.inputs["Strength"].default_value = 1.0; nt.links.new(em.outputs[0], o_.inputs[0])
    sb = Batch(); sb.box((0, 160, 50), (600, 2, 160)); sb.finish("Sky", sky, Co).visible_shadow = False
    rm = smoke_mat("AP_RainStreak", (0.6, 0.72, 1.0), 0.35, 1.4)
    rb = Batch(); uv = []
    for k in range(900):
        p = Vector((WX + rnd.uniform(-5, 5), rnd.uniform(Y1 + 0.4, 9), rnd.uniform(-2, 6)))
        L = rnd.uniform(0.3, 0.6); t = 0.004; d = Vector((0.06, 0.0, -1)) * L
        rb.quad([p - Vector((t, 0, 0)), p + Vector((t, 0, 0)), p + Vector((t, 0, 0)) + d, p - Vector((t, 0, 0)) + d])
    rr = rb.finish("Rain", flat("AP_RainM", (0.55, 0.65, 0.95), 0.8), Co); rr.visible_shadow = False
    fog_volume(Ca, "OutsideMist", (0, 60, 20), (260, 110, 60), 0.006, (0.5, 0.55, 0.75), 0.4, nscale=2.0)
    fog_volume(Ca, "UpperGlowMist", (0, 122, 58), (360, 14, 30), 0.02, (1.0, 0.6, 0.3), 0.5, nscale=2.0)

    # ---------------------------------------------------------------- table, candle, bread
    B["wood"].box((TX, TY, TZ), (1.0, 0.66, 0.04))
    for px, py in ((-0.44, -0.28), (0.44, -0.28), (-0.44, 0.28), (0.44, 0.28)):
        B["wood"].box((TX + px, TY + py, TZ / 2), (0.05, 0.05, TZ - 0.02))
    cx, cy = TX + 0.36, TY + 0.06                           # candle at the far (east) end: Elias's shadow lands ~1.8 m tall on the left wall
    B["tin"].cyl((cx, cy, TZ + 0.03), 0.06, 0.012, seg=16)
    B["wax"].cyl((cx, cy, TZ + 0.1), 0.02, 0.13, seg=12)
    for d in range(4): B["wax"].sphere((cx + 0.02 * math.cos(d * 1.7), cy + 0.02 * math.sin(d * 1.7), TZ + 0.08 + d * 0.012), 0.007, (1, 1, 2.2), seg=6, rings=4)
    fl = Batch(); fl.sphere((cx, cy, TZ + 0.19), 0.011, (1, 1, 2.6), seg=10, rings=8); fl.finish("CandleFlame", M["flame"], Cp).visible_shadow = False
    fc = Batch(); fc.sphere((cx, cy, TZ + 0.183), 0.005, (1, 1, 2.0), seg=8, rings=6); fc.finish("CandleCore", M["flamecore"], Cp).visible_shadow = False
    B["woodold"].box((TX + 0.2, TY - 0.02, TZ + 0.03), (0.34, 0.22, 0.02))       # bread board, loaf, slices, knife
    B["bread"].sphere((TX + 0.24, TY - 0.0, TZ + 0.08), 0.09, (1.4, 0.8, 0.55), seg=14, rings=8)
    for k in range(3): B["crumb"].cyl((TX + 0.06 - k * 0.035, TY - 0.06, TZ + 0.065), 0.045, 0.012, (78, 0, 10), seg=12)
    B["tin"].box((TX + 0.1, TY - 0.15, TZ + 0.045), (0.18, 0.016, 0.004), (0, 0, 20))
    for k in range(2):
        B["tin"].cyl((TX - 0.32 + k * 0.62, TY - 0.18, TZ + 0.03), 0.1, 0.01, seg=20)
        B["rust"].cyl((TX - 0.36 + k * 0.7, TY + 0.2, TZ + 0.06), 0.035, 0.08, seg=12)
    SX, SY = TX - 0.72, TY - 0.05                                                  # Elias's stool (west end)
    B["woodold"].box((SX, SY, 0.44), (0.34, 0.34, 0.04))
    for px, py in ((-0.13, -0.13), (0.13, -0.13), (-0.13, 0.13), (0.13, 0.13)):
        B["woodold"].box((SX + px, SY + py, 0.21), (0.035, 0.035, 0.42))
    B["woodold"].box((TX + 0.55, TY - 0.5, 0.22), (0.44, 0.38, 0.44))             # crate seat

    # ---------------------------------------------------------------- floor mattress, two thin blankets
    bx, by = -1.6, 1.0
    B["woodold"].box((bx, by, 0.05), (0.95, 1.85, 0.1))
    B["linen"].box((bx, by, 0.15), (0.9, 1.8, 0.1))
    B["linen"].sphere((bx, by + 0.72, 0.24), 0.2, (1.7, 0.75, 0.42), seg=12, rings=7)
    def blanket(name, m, loc, size, rz, lift, seed):
        bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=48, y_segments=60, size=0.5)
        r = random.Random(seed)
        for v in bm.verts:
            u, w = v.co.x * size[0], v.co.y * size[1]
            hump = lift * math.exp(-((u / (size[0] * 0.3)) ** 2) - ((w + 0.05) / (size[1] * 0.42)) ** 6)
            edge = max(abs(v.co.x) * 2, 0) ** 6
            v.co = Vector((u, w, hump - edge * 0.12 + 0.03 * math.sin(u * 19 + seed + 3 * math.sin(w * 7)) * math.cos(w * 11 + u * 3) + 0.012 * math.sin(w * 41 + u * 13)))
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        for p_ in me.polygons: p_.use_smooth = True
        o = bpy.data.objects.new(name, me); Cp.objects.link(o); me.materials.append(m)
        o.location = loc; o.rotation_euler = (0, 0, R(rz))
        so = o.modifiers.new("solid", "SOLIDIFY"); so.thickness = 0.012
        return o
    bl1 = blanket("BlanketRust", M["blanket1"], (bx + 0.05, by - 0.12, 0.22), (1.1, 1.45), 2, 0.52, 1)
    bl2 = blanket("BlanketGrey", M["blanket2"], (bx + 0.02, by + 0.02, 0.27), (0.95, 1.1), -5, 0.5, 2)

    # ---------------------------------------------------------------- leak, stove, dressing
    for d in range(3): B["tin"].sphere((0.95, 1.2, H - 0.12 - d * 0.6), 0.009, (1, 1, 1.9), seg=6, rings=4)
    B["tin"].cyl((0.95, 1.2, 0.08), 0.13, 0.16, seg=20)
    B["iron"].cyl((0.95, 1.2, 0.14), 0.12, 0.01, seg=20)
    sx, sy = 1.85, -1.1
    B["iron"].box((sx, sy, 0.36), (0.6, 0.5, 0.72)); B["iron"].cyl((sx + 0.1, sy, 1.6), 0.07, 1.8, seg=10)
    B["ember"].box((sx - 0.31, sy, 0.3), (0.02, 0.3, 0.16))
    for e in range(10): B["ember"].sphere((sx - 0.35 + rnd.uniform(-0.04, 0.04), sy + rnd.uniform(-0.12, 0.12), 0.2 + rnd.uniform(0, 0.04)), 0.01, seg=5, rings=3)
    B["iron"].cyl((sx, sy, 0.79), 0.12, 0.14, seg=16)
    B["wood"].box((-0.9, Y1 - 0.12, 1.75), (1.1, 0.22, 0.03))                      # shelf + jars/crockery
    for i in range(5): B["rust" if i % 2 else "tin"].cyl((-1.35 + i * 0.22, Y1 - 0.12, 1.83), 0.045 + 0.01 * (i % 2), 0.13 + 0.04 * (i % 3), seg=10)
    for k in range(3): B["iron"].cyl((X1 - 0.03, 0.3 + k * 0.3, 1.7), 0.01, 0.1, (0, 90, 0), seg=6)
    for k, (yy, m_) in enumerate(((0.3, "cloth"), (0.62, "blanket2"))):                # coat + shawl on hooks (draped cloth)
        bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=6, y_segments=10, size=0.5)
        for v in bm.verts:
            u, w = v.co.x, v.co.y + 0.5
            v.co = Vector((0.04 * math.sin(u * 9 + k) + 0.06 * w, u * (0.22 + 0.12 * w), -w * (0.85 - 0.25 * k)))
        me = bpy.data.meshes.new(f"Hung{k}"); bm.to_mesh(me); bm.free(); me.materials.append(M[m_])
        o = bpy.data.objects.new(f"Hung{k}", me); Cp.objects.link(o); o.location = (X1 - 0.08, yy, 1.72)
        o.modifiers.new("s", "SOLIDIFY").thickness = 0.02; o.modifiers.new("ss", "SUBSURF").levels = 1
    B["rust"].box((X0 + 0.15, Y0 + 0.35, 0.15), (0.25, 0.25, 0.3))                  # bucket
    B["iron"].seg((X0 + 0.02, -0.2, 2.15), (X1 - 0.02, 0.3, 2.2), 0.004)               # laundry line
    for k in range(3):
        B[("linen", "cloth", "linen")[k]].quad([(0.3 + k * 0.42, 0.02 + k * 0.05, 2.17), (0.55 + k * 0.42, 0.04 + k * 0.05, 2.18),
                                                (0.56 + k * 0.42, 0.06 + k * 0.05, 1.78 + 0.05 * k), (0.31 + k * 0.42, 0.04 + k * 0.05, 1.8 + 0.05 * k)])
    for k in range(3):                                                                  # tin birds (Elias's toys) on the sill
        B["tin"].sphere((WX - 0.3 + k * 0.22, Y1 - 0.1, wb - 0.01), 0.025, (1.6, 0.8, 0.8), seg=8, rings=5)
    # door: closed (250-290, 500) and open (510-550); dark stairwell beyond
    door_closed = Batch(); door_closed.box((DOOR_X, Y0 - 0.02, dt / 2), (0.88, 0.05, dt - 0.02))
    door_closed.box((DOOR_X + 0.34, Y0 + 0.02, 1.0), (0.04, 0.04, 0.04))
    dc = door_closed.finish("DoorClosed", M["woodold"], Cp)
    door_open = Batch(); door_open.box((DOOR_X - 0.44 + 0.025, Y0 - 0.46, dt / 2), (0.05, 0.88, dt - 0.02), (0, 0, 12))
    do = door_open.finish("DoorOpen", M["woodold"], Cp)
    B["woodold"].box((DOOR_X, Y0 - 1.2, -0.02), (1.6, 2.2, 0.04))
    B["plaster2"].box((DOOR_X - 0.85, Y0 - 1.2, 1.3), (0.1, 2.2, 2.6)); B["plaster2"].box((DOOR_X + 0.85, Y0 - 1.2, 1.3), (0.1, 2.2, 2.6))
    B["plaster2"].box((DOOR_X, Y0 - 2.3, 1.3), (1.8, 0.1, 2.6))
    for s in range(6): B["woodold"].box((DOOR_X - 0.4, Y0 - 1.0 - s * 0.25, -0.1 - s * 0.18), (0.8, 0.28, 0.18))

    for nm, b in list(B.items()):
        o = b.finish(f"Room_{nm}", M[nm], Cs)
        if o and nm in ("ember", "flame", "flamecore", "winwarm", "upper", "upper2"): o.visible_shadow = False

    # ---------------------------------------------------------------- cast (Mara's shadow was sold: no shadow until 500)
    cast = Cast()
    cast.load("mara", face="default", desat=0.85, val=0.95, lod=1.0)
    cast.load("elias", face="default", desat=0.9, val=0.98, lod=1.0)
    elias_tab = cast.place(Cx, "elias", "eat", (SX - 0.05, SY, 0.24), 0, label="Elias_table")
    mara_tab = cast.place(Cx, "mara", "slice", (TX + 0.05, TY + 0.62, 0), -90, label="Mara_table", shadow=False)
    mara_sit = cast.place(Cx, "mara", "sit", (TX - 0.55, TY + 0.62, 0.0), -35, label="Mara_sit", shadow=False)
    mara_bed = cast.place(Cx, "mara", "lie_back", (bx + 0.0, by - 0.78, 0.36), 0, label="Mara_bed", shadow=False)
    mara_bed.rotation_euler = Matrix(((0, 1, 0), (0, 0, 1), (1, 0, 0))).to_euler()      # on her back, head on the pillow (+Y)
    elias_290 = cast.place(Cx, "elias", "stare", (SX - 0.05, SY, 0.24), 0, label="Elias_290")
    elias_280 = cast.place(Cx, "elias", "sit", (SX - 0.05, SY, 0.24), 0, label="Elias_280")
    mara_kneel = cast.place(Cx, "mara", "kneel_take", (DOOR_X + 0.05, Y0 + 0.95, 0), -90, label="Mara_kneel")
    elias_give = cast.place(Cx, "elias", "give", (DOOR_X + 0.02, Y0 + 0.2, 0), 90, label="Elias_give")
    toy = Batch(); toy.sphere((DOOR_X + 0.03, Y0 + 0.52, 0.66), 0.028, (0.8, 1.6, 0.8), seg=8, rings=5)
    toy.box((DOOR_X + 0.03, Y0 + 0.5, 0.68), (0.1, 0.03, 0.004), (0, 18, 0)); toy_o = toy.finish("BrokenToy", M["tin"], Cp)
    mara_brush = cast.place(Cx, "mara", "brush", (SX - 0.44, SY + 0.2, 0), -14, label="Mara_brush", shadow=False)
    mara_door = cast.place(Cx, "mara", "stand", (DOOR_X + 0.2, Y0 + 1.05, 0), -95, label="Mara_door")
    elias_door = cast.place(Cx, "elias", "stand", (DOOR_X, Y0 - 0.35, 0), 90, label="Elias_door")
    mara_hug = cast.place(Cx, "mara", "hug", (-1.25, -0.55, 0), 180, label="Mara_hug")
    elias_hug = cast.place(Cx, "elias", "hug", (-1.62, -0.5, 0), 0, label="Elias_hug")
    # 500: Mara's shadow slides back under the door to her feet (flattened ghost on the floor)
    g500 = cast.place(Cx, "mara", "reach", (DOOR_X + 0.2, Y0 + 1.0, 0.006), 0, 1.0, kind="ghost", label="Ghost500")
    g500.rotation_euler = Matrix(((0, -1, 0), (0, 0, -1), (1, 0, 0))).to_euler()     # lying flat from her feet out under the door
    g500.scale = (0.03, 1.0, 1.3)
    cast.finish()

    # ---------------------------------------------------------------- light: warm candle vs cold window
    world = bpy.data.worlds.new("AptNight"); sc.world = world; world.use_nodes = True
    bg = world.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (0.02, 0.025, 0.045, 1); bg.inputs["Strength"].default_value = 1.0
    light(Cl, "CandleKey", "POINT", (cx, cy, TZ + 0.2), 42, CANDLE, 0.012, shadow=True)
    light(Cl, "CandleBounce", "AREA", (TX, TY, H - 0.1), 1.6, (1.0, 0.6, 0.35), 1.5, rot=(0, 0, 0))
    light(Cl, "WindowCold", "AREA", (WX, Y1 + 0.3, WZ), 55, MOON, 1.0, target=(WX - 0.6, -0.4, 0.4), shadow=True)
    light(Cl, "MoonSpill", "SPOT", (WX + 0.5, Y1 + 3.0, WZ + 2.2), 600, MOON, 0.3, target=(bx + 0.2, by - 0.4, 0.2), spot=26, blend=0.5, shadow=True)
    light(Cl, "ColdFill", "AREA", (0.5, -1.0, H - 0.2), 1.5, (0.5, 0.6, 0.9), 2.0, rot=(0, 0, 0))
    light(Cl, "Embers", "POINT", (sx - 0.42, sy, 0.3), 4, (1, 0.3, 0.05), 0.1)
    light(Cl, "StairCold", "POINT", (DOOR_X + 0.3, Y0 - 1.7, 2.1), 4, MOON, 0.2)
    light(Cl, "UpperGlow", "AREA", (0, 110, 70), 4.0e5, (1.0, 0.55, 0.22), 200, target=(0, 0, 0))
    fog_volume(Ca, "RoomHaze", (0, 0, H / 2), (X1 - X0, Y1 - Y0, H), 0.03, (0.9, 0.8, 0.7), 0.4, nscale=3.0)

    # ---------------------------------------------------------------- cameras
    cams = {
        "250": camera(Cc, "CAM_250", 50, (1.05, -0.75, 1.0), (X0, 0.55, 1.15), 2.8, focus=3.0),
        "260": camera(Cc, "CAM_260", 24, (DOOR_X + 0.15, Y0 + 0.18, 2.1), (0.3, 0.9, 0.5)),
        "270": camera(Cc, "CAM_270", 85, (bx + 0.35, by - 0.55, 1.35), (bx, by + 0.62, 0.45), 4.0),
        "280": camera(Cc, "CAM_280", 50, (SX + 0.45, SY - 0.7, 1.32), (SX - 0.15, SY + 0.02, 1.1), 2.8),
        "290": camera(Cc, "CAM_290", 85, (TX + 1.1, TY - 0.55, 1.1), (SX - 0.05, SY + 0.02, 1.06), 2.0),
        "500": camera(Cc, "CAM_500", 35, (1.7, 0.6, 1.0), (DOOR_X + 0.1, Y0 + 0.55, 0.55), 2.8),
        "510": camera(Cc, "CAM_510", 35, (DOOR_X + 0.45, Y0 + 1.6, 1.85), (DOOR_X, Y0 - 0.3, 0.9), 2.8),
        "520": camera(Cc, "CAM_520", 85, (DOOR_X + 0.6, Y0 + 1.6, 1.0), (DOOR_X, Y0 - 0.35, 0.95), 2.0),
        "530": camera(Cc, "CAM_530", 85, (DOOR_X + 0.35, Y0 - 0.1, 1.5), (DOOR_X + 0.2, Y0 + 1.05, 1.5), 2.0),
        "540": camera(Cc, "CAM_540", 50, (DOOR_X + 0.75, Y0 + 0.5, 0.95), (DOOR_X + 0.03, Y0 + 0.52, 0.68), 2.8),
        "550": camera(Cc, "CAM_550", 35, (-0.35, 1.25, 1.35), (X0, -0.85, 1.05), 4.0),
    }
    show = {"250": [elias_tab, mara_sit, dc], "260": [elias_tab, mara_tab, dc], "270": [mara_bed, dc], "280": [elias_280, mara_brush, dc],
            "290": [elias_290, mara_sit, dc], "500": [g500, mara_door, dc], "510": [mara_door, elias_door, do], "520": [elias_door, do],
            "530": [mara_door, do], "540": [mara_kneel, elias_give, toy_o, do], "550": [mara_hug, elias_hug, do]}
    sc.camera = cams["260"]
    return sc, cams, show


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    pct = int(a[a.index("--pct") + 1]) if "--pct" in a else 100
    t = time.time()
    sc, cams, show = build()
    print(f"BUILD {time.time() - t:.1f}s", flush=True)
    if "--nosave" not in a:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "apartment.blend"), compress=True)
    if a and a[0] == "render":
        shots = a[1].split(",") if len(a) > 1 and not a[1].startswith("--") else ["250", "260", "270"]
        render_shots(sc, cams, "apartment", shots, show, pct)
