"""VEYR — Upper City close sets: the jewellery street (LUMIERE JEWELLERS), the restaurant facade, the plaza.
Shots 010 / 310-460 (01_Preproduction/shotlist_v2.py). Dusk -> night, painterly (studio toon look).

Reuses the wide-city building grammar + painted materials from 03_Sets/city_gen.py (read-only import, so the
close set matches the gorge EWS), the FILM_001 env library (cobbles, masonry, banners) and the cast blends in
02_Characters/final for crowd / waiters / officers.

Layout: street runs along +Y.  West facades at x=-12 (LUMIERE at y 0..12), east facades at x=+12 (restaurant
MAISON DOREE at y -2..22, hero hanging lantern of shot 010 on its facade).  Plaza y 32..78 with fountain, hedges,
cypress, carriages; monumental colonnaded hall + dome closes the vista at y~95.

    blender -b -P 03_Sets/upper_street.py -- [all|010|310|330|460] [--pct 100]
"""
import os, sys, math, random, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy
from mathutils import Vector
import city_gen as CG                      # building grammar + materials (owned by the wide-city agent; read only)
from city_gen import Batch, _frame, prism, frustum, neoclassical, colonnade_front, dome
from env_tools import collection, masonry, cobbles, srgb, cloth_banner, trim, banner_mask
from look import toon, flat
from style import setup_look

R = math.radians
FILM = os.path.dirname(HERE)
OUT = os.path.join(FILM, "review", "sets_final")
FINAL = os.path.join(FILM, "02_Characters", "final")
sys.path.insert(0, os.path.join(FILM, "tools", "final")); sys.path.insert(0, os.path.join(FILM, "tools"))
rnd = random.Random(7)
CG.rnd.seed(31)

# city_gen's frame convention: work out which way the facade really points, so we stay correct if it changes
_P = _frame(0, 0, 0, (1, 0))[1]
_FLIP = (_P(0, -1, 0).x < 0)


def front(nx, ny):
    """face argument for city_gen grammar so that the facade's front points along (nx, ny)."""
    return (-nx, -ny) if _FLIP else (nx, ny)


# ------------------------------------------------------------------ materials
def quad_uvs(o):
    """Each quad face gets its own 0..1 UV square so the window shader can draw frames/mullions/curtains per pane."""
    me = o.data; uv = me.uv_layers.new(name="UVMap")
    c = ((0, 0), (1, 0), (1, 1), (0, 1))
    for p in me.polygons:
        for k, li in enumerate(p.loop_indices):
            uv.data[li].uv = c[k % 4]
    return o


def window_mat():
    """Lit window: recessed-looking pane with frame + mullion cross, curtains drawn to the sides with folds, warm room
    glow brighter at the top (ceiling light), per-window random intensity + colour temperature, no blown slabs."""
    m = bpy.data.materials.new("WindowInterior"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; Lk = nt.links.new
    out = N("ShaderNodeOutputMaterial"); tc = N("ShaderNodeTexCoord"); sx = N("ShaderNodeSeparateXYZ"); Lk(tc.outputs["UV"], sx.inputs[0])
    geo = N("ShaderNodeNewGeometry")
    def math(op, a, b=None, v=None):
        n = N("ShaderNodeMath"); n.operation = op
        (Lk(a, n.inputs[0]) if not isinstance(a, float) else n.inputs[0].__setattr__("default_value", a))
        if b is not None: (Lk(b, n.inputs[1]) if not isinstance(b, float) else n.inputs[1].__setattr__("default_value", b))
        return n.outputs[0]
    u, v = sx.outputs["X"], sx.outputs["Y"]
    du = math("ABSOLUTE", math("SUBTRACT", u, 0.5)); dv = math("ABSOLUTE", math("SUBTRACT", v, 0.5))
    frame = math("MAXIMUM", math("GREATER_THAN", du, 0.43), math("GREATER_THAN", dv, 0.45))
    mull = math("MAXIMUM", math("LESS_THAN", du, 0.025), math("LESS_THAN", math("ABSOLUTE", math("SUBTRACT", v, 0.66)), 0.02))
    bars = math("MAXIMUM", frame, mull)                                                     # 1 = frame/mullion (dark)
    # curtains: side bands with sine folds
    fold = math("MULTIPLY", math("ADD", math("SINE", math("MULTIPLY", u, 60.0)), 1.0), 0.5)
    curt = math("GREATER_THAN", du, math("ADD", 0.22, math("MULTIPLY", v, 0.08)))
    rnd = geo.outputs["Random Per Island"] if "Random Per Island" in geo.outputs else None
    if rnd is None:
        oi = N("ShaderNodeObjectInfo"); rnd = oi.outputs["Random"]
    # room light: brighter at top, per-window intensity 0.25..1
    room = math("ADD", 0.35, math("MULTIPLY", v, 0.8))
    inten = math("ADD", 0.25, math("MULTIPLY", rnd, 0.9))
    cr = N("ShaderNodeValToRGB"); c = cr.color_ramp
    c.elements[0].color = (1.0, 0.36, 0.1, 1); c.elements[1].color = (1.0, 0.72, 0.42, 1); Lk(rnd, cr.inputs[0])
    curt_col = N("ShaderNodeMix"); curt_col.data_type = "RGBA"; curt_col.blend_type = "MULTIPLY"
    Lk(curt, curt_col.inputs["Factor"]); Lk(cr.outputs[0], curt_col.inputs["A"]); curt_col.inputs["B"].default_value = (0.75, 0.22, 0.12, 1)
    lvl = math("MULTIPLY", math("MULTIPLY", room, inten), math("SUBTRACT", 1.0, math("MULTIPLY", curt, math("SUBTRACT", 1.0, math("MULTIPLY", fold, 0.6)))))
    lvl = math("MULTIPLY", lvl, math("SUBTRACT", 1.0, bars))
    em = N("ShaderNodeEmission"); Lk(curt_col.outputs["Result"], em.inputs[0])
    Lk(math("MULTIPLY", lvl, 2.6), em.inputs[1])
    Lk(em.outputs[0], out.inputs[0])
    return m


def ghost_mat():
    """Trapped shadow: dark smoky translucent body, amber light bleeding through, glowing rim, wispy dissolve at the feet."""
    m = bpy.data.materials.new("ShadowGhost"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; Lk = nt.links.new
    out = N("ShaderNodeOutputMaterial"); tc = N("ShaderNodeTexCoord"); sx = N("ShaderNodeSeparateXYZ"); Lk(tc.outputs["Object"], sx.inputs[0])
    nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 9.0; nz.inputs["Detail"].default_value = 5; nz.inputs["Distortion"].default_value = 1.5
    Lk(tc.outputs["Object"], nz.inputs[0])
    lw = N("ShaderNodeLayerWeight"); lw.inputs[0].default_value = 0.25
    rim = N("ShaderNodeValToRGB"); rim.color_ramp.elements[0].position = 0.55; rim.color_ramp.elements[0].color = (0.02, 0.008, 0.004, 1)
    rim.color_ramp.elements[1].position = 0.95; rim.color_ramp.elements[1].color = (1.0, 0.42, 0.08, 1)
    Lk(lw.outputs["Facing"], rim.inputs[0])
    em = N("ShaderNodeEmission"); em.inputs[1].default_value = 4.0; Lk(rim.outputs[0], em.inputs[0])
    # alpha: ~0.85 core, broken by smoke noise, fading out toward the feet (object z < 0.5 m) and at grazing edges
    feet = N("ShaderNodeMapRange"); feet.inputs["From Min"].default_value = 0.0; feet.inputs["From Max"].default_value = 0.7
    Lk(sx.outputs["Z"], feet.inputs[0])
    sm = N("ShaderNodeMapRange"); sm.inputs["From Min"].default_value = 0.35; sm.inputs["From Max"].default_value = 0.6
    sm.inputs["To Min"].default_value = 0.45; sm.inputs["To Max"].default_value = 0.92; Lk(nz.outputs["Fac"], sm.inputs[0])
    mul = N("ShaderNodeMath"); mul.operation = "MULTIPLY"; Lk(feet.outputs[0], mul.inputs[0]); Lk(sm.outputs[0], mul.inputs[1])
    tr = N("ShaderNodeBsdfTransparent"); mx = N("ShaderNodeMixShader")
    Lk(mul.outputs[0], mx.inputs[0]); Lk(tr.outputs[0], mx.inputs[1]); Lk(em.outputs[0], mx.inputs[2]); Lk(mx.outputs[0], out.inputs[0])
    for k, v in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND"), ("use_backface_culling", True)):
        try: setattr(m, k, v)
        except Exception: pass
    return m


def storm_mat():
    """Shadow-lantern interior (director ref ref_lantern_bottle_style): swirling amber vortex with crackling light veins.
    Only the far inner wall renders (Backfacing), so the black figure stands in front of the storm."""
    m = bpy.data.materials.new("LanternStorm"); nt = m.node_tree if m.node_tree else None
    m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; Lk = nt.links.new
    out = N("ShaderNodeOutputMaterial"); tc = N("ShaderNodeTexCoord")
    mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (2.5, 2.5, 1.2)
    Lk(tc.outputs["Object"], mp.inputs[0])
    nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.2; nz.inputs["Detail"].default_value = 6; nz.inputs["Distortion"].default_value = 3.5
    Lk(mp.outputs[0], nz.inputs[0])
    rp = N("ShaderNodeValToRGB"); c = rp.color_ramp
    c.elements[0].position = 0.3; c.elements[0].color = (0.12, 0.02, 0.0, 1)
    c.elements[1].position = 0.75; c.elements[1].color = (1.0, 0.8, 0.35, 1)
    c.elements.new(0.52).color = (1.0, 0.32, 0.04, 1)
    Lk(nz.outputs["Fac"], rp.inputs[0])
    vo = N("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"; vo.inputs["Scale"].default_value = 4.0
    Lk(nz.outputs["Color"], vo.inputs[0])
    vr = N("ShaderNodeMapRange"); vr.inputs["From Min"].default_value = 0.0; vr.inputs["From Max"].default_value = 0.03
    vr.inputs["To Min"].default_value = 3.0; vr.inputs["To Max"].default_value = 0.0
    Lk(vo.outputs["Distance"], vr.inputs[0])
    add = N("ShaderNodeMath"); add.operation = "ADD"; add.inputs[1].default_value = 5.0
    Lk(vr.outputs[0], add.inputs[0])
    em = N("ShaderNodeEmission"); Lk(rp.outputs[0], em.inputs[0]); Lk(add.outputs[0], em.inputs[1])
    geo = N("ShaderNodeNewGeometry"); tr = N("ShaderNodeBsdfTransparent"); mx = N("ShaderNodeMixShader")
    Lk(geo.outputs["Backfacing"], mx.inputs[0]); Lk(tr.outputs[0], mx.inputs[1]); Lk(em.outputs[0], mx.inputs[2]); Lk(mx.outputs[0], out.inputs[0])
    for k, v in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND"), ("use_backface_culling", False)):
        try: setattr(m, k, v)
        except Exception: pass
    return m


def materials():
    M = CG.materials()
    M["win_lit"] = window_mat()
    M["lacquer"] = toon("EmeraldLacquer", srgb("#1f5a48"), srgb("#06140f"), rim=(1, 0.75, 0.4), rim_amt=0.7, paint=0.15)
    M["velvet"] = toon("Velvet", srgb("#5a1420"), srgb("#14040a"), rim=(1, 0.6, 0.3), rim_amt=0.5)
    M["cobble"] = toon("Cobbles", srgb("#7a6a5a"), srgb("#1c1820"), rim=(1, 0.6, 0.3), rim_amt=0.3, paint=0.2)
    try: cobbles(M["cobble"], scale=2.2, gap_col=(0.18, 0.15, 0.16), puddle_col=(0.12, 0.09, 0.08), sky_col=(0.5, 0.3, 0.15))
    except Exception as e: print("cobbles fail", e)
    M["paving"] = toon("Paving", srgb("#b8986c"), srgb("#2e2630"), rim=(1, 0.7, 0.4), rim_amt=0.3, paint=0.2)
    masonry(M["paving"], brick_w=1.2, row_h=0.9, mortar_col=(0.35, 0.3, 0.28), var=0.15, damp_h=0.0, streaks=False)
    M["hedge"] = toon("Hedge", srgb("#2c4a2a"), srgb("#08120a"), rim=(1, 0.7, 0.35), rim_amt=0.5, paint=0.45)
    M["interior"] = flat("InteriorGlow", (1.0, 0.42, 0.14), 1.6)
    M["interior_hot"] = flat("InteriorHot", (1.0, 0.7, 0.4), 9.0)
    M["lantern_core"] = storm_mat()
    M["sign"] = flat("SignGold", (1.0, 0.72, 0.32), 14.0)
    M["bulb"] = flat("StringBulb", (1.0, 0.7, 0.35), 25.0)
    M["water"] = toon("FountainWater", srgb("#2a4a5a"), srgb("#0a1420"), rim=(1, 0.7, 0.4), rim_amt=0.9)
    M["cream"] = toon("CreamCloth", srgb("#e8d8b8"), srgb("#4a3a3c"), rim_amt=0.4)
    M["horse"] = toon("Horse", srgb("#3a2618"), srgb("#0c0806"), rim=(1, 0.7, 0.4), rim_amt=0.6)
    # glass: transparent with a hot amber fresnel edge (the "amber edge" of the shadow lanterns)
    g = bpy.data.materials.new("LanternGlass"); g.use_nodes = True; nt = g.node_tree; nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial"); mix = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value = (1.0, 0.95, 0.85, 1)
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (1.0, 0.5, 0.12, 1); em.inputs[1].default_value = 3.0
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = 0.35
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 3.0
    nt.links.new(lw.outputs["Facing"], pw.inputs[0]); nt.links.new(pw.outputs[0], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], o.inputs[0])
    for k, v in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND"), ("use_backface_culling", False)):
        try: setattr(g, k, v)
        except Exception: pass
    M["lglass"] = g
    pg = g.copy(); pg.name = "WindowGlass"
    pg.node_tree.nodes["Emission"].inputs[1].default_value = 0.6
    M["pane"] = pg
    M["banner"] = toon("BannerEmerald", srgb("#1d5a46"), srgb("#06140f"), rim=(1, 0.75, 0.4), rim_amt=0.6, paint=0.25)
    try: trim(M["banner"], lambda nt: banner_mask(nt, 0.09, True), (2.6, 2.0, 0.9, 1))
    except Exception as e: print("banner trim fail", e)
    M["banner_red"] = toon("BannerCrimson", srgb("#7a1a20"), srgb("#1a0408"), rim=(1, 0.7, 0.4), rim_amt=0.6, paint=0.25)
    try: trim(M["banner_red"], lambda nt: banner_mask(nt, 0.09, True), (2.2, 1.9, 0.9, 1))
    except Exception as e: print("banner trim fail", e)
    # trapped shadow: pure black with a thin hot amber rim (back-lit edge)
    sm = bpy.data.materials.new("TrappedShadowRim"); sm.use_nodes = True; nt = sm.node_tree; nt.nodes.clear()
    so = nt.nodes.new("ShaderNodeOutputMaterial"); se = nt.nodes.new("ShaderNodeEmission")
    se.inputs[1].default_value = 6.0
    slw = nt.nodes.new("ShaderNodeLayerWeight"); slw.inputs[0].default_value = 0.2
    sr = nt.nodes.new("ShaderNodeValToRGB"); sr.color_ramp.elements[0].position = 0.72; sr.color_ramp.elements[0].color = (0, 0, 0, 1)
    sr.color_ramp.elements[1].position = 0.97; sr.color_ramp.elements[1].color = (1.0, 0.45, 0.08, 1)
    nt.links.new(slw.outputs["Facing"], sr.inputs[0]); nt.links.new(sr.outputs[0], se.inputs[0]); nt.links.new(se.outputs[0], so.inputs[0])
    M["shadow"] = sm
    return M


# ------------------------------------------------------------------ shadow lanterns (trapped silhouettes)
def silhouette(b, loc, rz, s=1.0, pose="pound"):
    """Black human silhouette built from capsules. local +y = toward the glass the figure presses on."""
    m = Batch.mat(loc, (-13 if pose == "pound" else -5, 0, rz), (s, s, s))      # lean into the glass
    P = lambda x, y, z: tuple(m @ Vector((x, y, z)))
    def seg(a, c, r):
        a, c = Vector(a), Vector(c); d = c - a
        rot = d.to_track_quat("Z", "Y").to_euler()
        b.cyl(P(*((a + c) / 2)), r * s, d.length * s, (math.degrees(rot.x), math.degrees(rot.y), math.degrees(rot.z) + rz), seg=8)
        b.sphere(P(*c), r * s, seg=6, rings=4)
    b.sphere(P(0, 0.02, 1.62), 0.11 * s, (0.85, 0.95, 1.12), seg=10, rings=7)          # head
    b.cyl(P(0, 0, 1.52), 0.05 * s, 0.1 * s, seg=6)                                     # neck
    b.cyl(P(0, 0, 1.22), 0.17 * s, 0.52 * s, seg=10, r2=0.2 * s)                       # chest (wider at shoulders)
    b.cyl(P(0, 0, 0.9), 0.15 * s, 0.22 * s, seg=10, r2=0.16 * s)                       # waist
    b.cyl(P(0, 0, 0.55), 0.24 * s, 0.6 * s, seg=10, r2=0.15 * s)                       # skirt / coat flare
    for sx in (-1, 1):
        seg((sx * 0.09, 0, 0.3), (sx * 0.1, 0.02, 0.03), 0.055)                        # shins
        if pose == "pound" and sx > 0:                                                 # fist raised high, mid-blow
            seg((0.19, 0, 1.43), (0.36, 0.05, 1.7), 0.047)
            seg((0.36, 0.05, 1.7), (0.2, 0.3, 1.95), 0.042)
            b.sphere(P(0.19, 0.33, 1.98), 0.065 * s, (1, 1, 1), seg=8, rings=5)
        elif pose == "pound":                                                          # other palm splayed flat on the glass
            seg((-0.19, 0, 1.43), (-0.4, 0.12, 1.32), 0.047)
            seg((-0.4, 0.12, 1.32), (-0.27, 0.33, 1.5), 0.042)
            b.sphere(P(-0.27, 0.36, 1.53), 0.07 * s, (1.0, 0.3, 1.2), seg=8, rings=5)
            for k in range(4):                                                          # fingers
                seg((-0.27, 0.36, 1.55), (-0.33 + k * 0.04, 0.37, 1.66), 0.012)
        else:
            seg((sx * 0.19, 0, 1.43), (sx * 0.24, 0.05, 1.1), 0.045)
            seg((sx * 0.24, 0.05, 1.1), (sx * 0.16, 0.25, 1.2), 0.04)


GHOSTS = []   # (cast name, feet location, height, facing deg) -> real posed cast mesh as translucent shadow


def glass_lantern(L, loc, h, rz=0.0, pose="pound", fig_rz=None, hang=False, cage="bronze", ghost=None):
    """Bronze-caged glass lantern, h tall; amber core behind a trapped black silhouette."""
    x, y, z = loc
    r = h * 0.3
    L["glass"].cyl((x, y, z + h / 2), r, h, seg=16)
    fz = fig_rz if fig_rz is not None else rz
    d = Vector((math.sin(R(-fz)), math.cos(R(-fz)), 0))                              # figure faces local +y
    cb_ = d * (-r * 0.62)
    L["core"].cyl((x, y, z + h * 0.5), r * 0.93, h * 0.97, seg=20)                   # amber storm (far wall only, see storm_mat)
    off = d * (r * 0.22)
    if ghost:
        GHOSTS.append((ghost, (x + off.x * 0.3, y + off.y * 0.3, z + h * 0.04), h * 0.84, fz))
    else:
        silhouette(L["shadow"], (x + off.x, y + off.y, z + h * 0.06), fz, s=h * 0.86 / 1.9, pose=pose)
    cb = L[cage]
    cb.cyl((x, y, z - h * 0.04), r * 1.12, h * 0.08, seg=16)                         # base ring
    cb.cyl((x, y, z - h * 0.13), r * 0.7, h * 0.12, seg=16, r2=r * 1.0)
    cb.cyl((x, y, z + h * 1.03), r * 1.15, h * 0.06, seg=16)                         # top ring
    cb.cyl((x, y, z + h * 1.14), r * 1.05, h * 0.16, seg=16, r2=r * 0.25)            # cupola
    L["gold"].sphere((x, y, z + h * 1.27), r * 0.14, seg=8, rings=5)
    for k in range(6):                                                               # cage ribs
        a = 2 * math.pi * k / 6 + R(rz)
        cb.box((x + math.cos(a) * r * 1.02, y + math.sin(a) * r * 1.02, z + h / 2), (r * 0.06, r * 0.06, h * 1.02), (0, 0, math.degrees(a)))
    for fz_ in (0.33, 0.66):                                                         # filigree bands + scrolls
        cb.cyl((x, y, z + h * fz_), r * 1.03, h * 0.018, seg=20)
    for k in range(6):
        a = 2 * math.pi * (k + 0.5) / 6 + R(rz)
        for zz in (0.97, 0.06):
            cb.cyl((x + math.cos(a) * r * 1.04, y + math.sin(a) * r * 1.04, z + h * zz), r * 0.13, r * 0.025,
                   (90, 0, math.degrees(a) + 90), seg=10)
        L["gold"].sphere((x + math.cos(a) * r * 1.18, y + math.sin(a) * r * 1.18, z + h * 1.1), r * 0.05, seg=6, rings=4)
    if hang:
        cb.cyl((x, y, z + h * 1.45), r * 0.12, h * 0.25, seg=8)                      # hanging ring
        cb.cyl((x, y, z + h * 1.6), r * 0.25, r * 0.06, (90, 0, 0), seg=10)


def lantern_post(B, L, x, y, h=6.5):
    """Tall brass shadow-lantern post: fluted pole on a plinth, scrolled crossarm, two hanging lanterns + crown."""
    br = B["bronze"]
    B["trim"].box((x, y, 0.35), (0.9, 0.9, 0.7))
    br.cyl((x, y, 1.0), 0.28, 0.7, seg=12, r2=0.16)
    br.cyl((x, y, h / 2 + 0.6), 0.11, h - 0.4, seg=10, r2=0.08)
    for zz in (1.5, h * 0.55):
        br.cyl((x, y, zz), 0.17, 0.12, seg=12)
    br.box((x, y, h + 0.05), (2.4, 0.12, 0.12))
    for sx in (-1, 1):
        br.cyl((x + sx * 0.75, y, h - 0.25), 0.28, 0.06, (90, 0, 0), seg=12)          # scroll
        glass_lantern(L, (x + sx * 1.05, y, h - 1.05), 0.85, 0, hang=True)
    glass_lantern(L, (x, y, h + 0.4), 1.1, 0)
    return Vector((x, y, h))


# ------------------------------------------------------------------ helpers
def cypress(B, x, y, h):
    b = B["cypress"]; b.cyl((x, y, h * 0.45), h * 0.13, h * 0.9, seg=10, r2=0.05)
    b.sphere((x, y, h * 0.2), h * 0.14, (1, 1, 1.4), seg=10, rings=6)
    B["trim"].box((x, y, 0.35), (1.1, 1.1, 0.7))


def hedge(B, x0, y0, x1, y1, h=1.1, t=0.9):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    ln = math.hypot(x1 - x0, y1 - y0); rz = math.degrees(math.atan2(y1 - y0, x1 - x0))
    B["hedge"].box((cx, cy, h / 2 + 0.3), (ln, t, h), (0, 0, rz))
    B["trim"].box((cx, cy, 0.15), (ln + 0.2, t + 0.3, 0.3), (0, 0, rz))
    for k in range(int(ln / 1.4)):                                       # lumpy top
        u = (k + 0.5) / int(ln / 1.4)
        B["hedge"].sphere((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, h + 0.3), t * 0.55, (1.3, 1, 0.5), seg=7, rings=4)


def carriage(B, x, y, rz, col="lacquer"):
    m = Batch.mat((x, y, 0), (0, 0, rz))
    P = lambda a, b_, c: tuple(m @ Vector((a, b_, c)))
    B[col].box(P(0, 0, 1.55), (1.7, 2.6, 1.5), (0, 0, rz))
    B["gold"].box(P(0, 0, 2.35), (1.8, 2.7, 0.12), (0, 0, rz))
    B["gold"].box(P(0, 0, 0.82), (1.75, 2.65, 0.1), (0, 0, rz))
    B[col].box(P(0, 0, 2.5), (1.5, 2.3, 0.25), (0, 0, rz))
    B["win"].box(P(0.86, 0, 1.75), (0.03, 1.0, 0.7), (0, 0, rz))
    B["win"].box(P(-0.86, 0, 1.75), (0.03, 1.0, 0.7), (0, 0, rz))
    for sy, rr in ((1.1, 0.55), (-1.1, 0.7)):
        for sx in (-1, 1):
            B["iron"].cyl(P(sx * 0.98, sy, rr), rr, 0.1, (0, 90, rz), seg=16)
            B["gold"].cyl(P(sx * 1.0, sy, rr), 0.1, 0.14, (0, 90, rz), seg=8)
    B[col].box(P(0, 1.8, 1.1), (1.4, 0.8, 0.3), (0, 0, rz))                     # driver bench
    for sx in (-0.5, 0.5):                                                       # horses
        B["horse"].box(P(sx, 3.6, 1.55), (0.55, 1.9, 0.8), (0, 0, rz))
        B["horse"].box(P(sx, 4.7, 2.1), (0.3, 0.75, 0.38), (-35, 0, rz))
        for lx, ly in ((-0.18, 2.95), (0.18, 2.95), (-0.18, 4.2), (0.18, 4.2)):
            B["horse"].box(P(sx + lx, ly, 0.6), (0.13, 0.13, 1.2), (0, 0, rz))
    for sx in (-1, 1):
        B["gold"].box(P(sx * 0.93, 1.1, 2.6), (0.08, 0.08, 0.5), (0, 0, rz))
        B["lamp"].sphere(P(sx * 0.93, 1.1, 2.9), 0.12, seg=8, rings=5)


_CAST = {}


def _decimate(col, ratio):
    """Background-crowd LOD: bake a collapse-decimated copy of each 120k-poly cast mesh (vertex groups kept, shared by all
    copies) so a street of extras fits the render node's memory."""
    dg = bpy.context.evaluated_depsgraph_get()
    for o in col.all_objects:
        if o.type != "MESH" or len(o.data.polygons) < 5000: continue
        arms = [m for m in o.modifiers if m.type == "ARMATURE"]
        for m in arms: m.show_viewport = False
        if o.data.shape_keys: o.shape_key_clear()
        d = o.modifiers.new("LOD", "DECIMATE"); d.ratio = ratio
        dg.update(); ev = o.evaluated_get(dg)
        me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg)
        o.modifiers.remove(d); o.data = me
        for m in arms: m.show_viewport = True


def person(name, loc, rot_z, pose="walk"):
    """Load each cast blend once; later instances are object copies sharing mesh data (memory-light crowd)."""
    import check_character as CC
    if name not in _CAST:
        with bpy.data.libraries.load(os.path.join(FINAL, name + ".blend")) as (src, dst):
            dst.collections = [c for c in src.collections if c.upper() == name.upper()]
        col = dst.collections[0]; bpy.context.scene.collection.children.link(col)
        _CAST[name] = col
        rig = next(o for o in col.all_objects if o.type == "ARMATURE")
        _decimate(col, float(os.environ.get("CROWD_LOD", "0.12")))
    else:
        src_col = _CAST[name]
        col = bpy.data.collections.new(f"{name}_inst"); bpy.context.scene.collection.children.link(col)
        mp = {}
        for o in src_col.all_objects:
            c = o.copy()
            if o.type == "ARMATURE": c.data = o.data.copy()
            mp[o] = c; col.objects.link(c)
        for o, c in mp.items():
            if o.parent in mp: c.parent = mp[o.parent]
            for md in c.modifiers:
                if getattr(md, "object", None) in mp: md.object = mp[md.object]
        rig = next(c for c in mp.values() if c.type == "ARMATURE")
    if pose == "press":                                       # both palms forward-up against the glass, chest bowed in
        dirs, drop = dict(CC.pose_defs()["arms_down"][0]), 0.0
        for sd, sg in (("R", -1), ("L", 1)):
            dirs.update({f"upper_arm.{sd}": (0.75, sg * 0.35, 0.35), f"forearm.{sd}": (0.55, sg * 0.05, 0.85), f"hand.{sd}": (0.25, 0, 1)})
        dirs.update({"chest": ("lean", 10)})
    else:
        dirs, drop = CC.pose_defs()[pose]
    CC.apply_pose(rig, dirs, drop)
    rig.location = loc; rig.rotation_euler = (0, 0, rot_z)
    return rig


def crowd(name, loc, rz, pose):
    try: return person(name, loc, rz, pose)
    except Exception as e: print("PERSON FAIL", name, e)


# ------------------------------------------------------------------ hero facades
def lumiere(B, W, L, C, M):
    """LUMIERE JEWELLERS: emerald lacquer + gold shopfront, two deep display windows with glass shadow-lanterns
    on velvet pedestals, gold sign band, hanging lantern under the sign (shot 330)."""
    x0 = -12.0; yc = 6.0; w = 12.0
    lq = B["lacquer"]; g = B["gold"]
    lq.box((x0 + 0.35, yc, 2.7), (0.7, w, 5.4))                                   # shopfront frame block
    g.box((x0 + 0.75, yc, 5.55), (0.5, w + 0.6, 0.3))                             # top cornice
    g.box((x0 + 0.72, yc, 0.15), (0.45, w + 0.4, 0.3))
    lq.box((x0 + 0.85, yc, 4.75), (0.3, w - 0.4, 1.0))                            # sign band
    g.box((x0 + 1.01, yc, 4.27), (0.06, w - 0.4, 0.06)); g.box((x0 + 1.01, yc, 5.23), (0.06, w - 0.4, 0.06))
    for wy in (yc - 3.3, yc + 3.3):                                               # two display windows
        W["dark"].box((x0 - 1.2, wy, 2.4), (0.1, 4.2, 3.0))                       # back of the window bay
        W["interior"].box((x0 - 1.1, wy, 3.4), (0.05, 4.0, 1.4))                  # warm interior band
        B["velvet"].box((x0 - 0.4, wy, 0.9), (1.6, 4.2, 0.9))                     # velvet display deck
        for k, dy in enumerate((-1.4, 0.0, 1.4)):
            hh = 0.75 if k != 1 else 1.0
            B["velvet"].box((x0 + 0.05, wy + dy, 1.35 + (0.25 if k == 1 else 0) / 2), (0.5, 0.5, 0.25 + (0.25 if k == 1 else 0)))
            g.box((x0 + 0.05, wy + dy, 1.35 + (0.25 if k == 1 else 0) + 0.06), (0.55, 0.55, 0.05))
            glass_lantern(L, (x0 + 0.05, wy + dy, 1.5 + (0.25 if k == 1 else 0)), hh, rz=-90, fig_rz=-90,
                          pose="pound" if k == 1 else "press", cage="gold", ghost="baker" if k == 1 else None)
        for k in range(5):                                                       # necklaces / trays (gold glints)
            g.box((x0 - 0.75, wy - 1.8 + k * 0.9, 1.4), (0.3, 0.5, 0.04))
            L["warm"].sphere((x0 - 0.75, wy - 1.8 + k * 0.9, 1.45), 0.05, seg=6, rings=4)
        for d in (-2.15, 2.15):                                                   # gold mullion frame
            g.box((x0 + 0.72, wy + d, 2.35), (0.18, 0.18, 3.6))
        g.box((x0 + 0.72, wy, 4.1), (0.18, 4.4, 0.16)); g.box((x0 + 0.72, wy, 0.62), (0.18, 4.4, 0.16))
        g.box((x0 + 0.72, wy, 3.55), (0.06, 4.3, 0.05))                            # transom
        L["light"].append(((x0 - 0.2, wy, 3.6), 120, (1.0, 0.6, 0.3), 2.5))
    W["interior"].box((x0 - 0.5, yc, 1.7), (0.05, 1.6, 3.0))                      # glass door, lit shop beyond
    g.box((x0 + 0.72, yc - 0.9, 1.75), (0.15, 0.15, 3.3)); g.box((x0 + 0.72, yc + 0.9, 1.75), (0.15, 0.15, 3.3))
    for d in (-1, 1):                                                             # entrance pilasters
        lq.box((x0 + 0.9, yc + d * 1.2, 2.2), (0.45, 0.5, 4.2))
        g.box((x0 + 1.15, yc + d * 1.2, 4.2), (0.25, 0.65, 0.2))
    C.append(("LUMIERE", (x0 + 1.04, yc, 4.66), 0.62, R(90), R(90)))
    C.append(("J E W E L L E R S", (x0 + 1.04, yc, 4.33), 0.22, R(90), R(90)))
    for d in (-1, 1):                                                             # canopy lamps
        B["bronze"].box((x0 + 1.5, yc + d * 5.6, 4.6), (1.4, 0.08, 0.08))
        glass_lantern(L, (x0 + 2.1, yc + d * 5.6, 3.6), 0.7, rz=-90, fig_rz=-90, hang=True)
    # hero lantern under the sign (shot 330): Mara's shadow pressing
    B["bronze"].box((x0 + 1.8, yc - 1.6, 4.15), (2.0, 0.09, 0.09))
    B["bronze"].cyl((x0 + 1.2, yc - 1.6, 3.9), 0.25, 0.05, (90, 0, 0), seg=12)
    glass_lantern(L, (x0 + 2.6, yc - 1.6, 2.65), 1.1, rz=-90, fig_rz=-90, pose="press", hang=True, ghost="mara")
    L["light"].append(((x0 + 2.6, yc - 1.6, 3.2), 60, (1.0, 0.5, 0.15), 0.3))


def restaurant(B, W, L, C, M, diners):
    """MAISON DOREE: arcaded ground floor with three tall lit arched windows, striped awnings, terrace tables,
    first-floor balcony with balustrade (shot 460 fg), hanging shadow lantern on a bracket (shot 010 hero)."""
    x0 = 12.0; yc = 10.0; w = 24.0
    t = B["trim"]; g = B["gold"]
    t.box((x0 - 0.3, yc, 3.0), (0.6, w, 6.0))
    t.box((x0 - 0.7, yc, 6.2), (0.8, w + 0.8, 0.45))                             # ground cornice
    for i in range(5):                                                           # arched windows / door
        wy = yc - w / 2 + 2.4 + i * (w - 4.8) / 4
        ow, oh = 3.2, 5.0
        W["pane"].box((x0 - 0.62, wy, 0.45 + (oh - ow / 2) / 2), (0.05, ow, oh - ow / 2))
        W["pane"].cyl((x0 - 0.62, wy, 0.45 + oh - ow / 2), ow / 2, 0.05, (0, 90, 0), seg=16)
        for d in (-1, 1):
            g.box((x0 - 0.68, wy + d * ow / 2, 0.45 + (oh - ow / 2) / 2), (0.1, 0.14, oh - ow / 2))
        g.box((x0 - 0.68, wy, 0.5 + (oh - ow / 2) * 0.62), (0.08, ow, 0.08))       # transom bar
        g.box((x0 - 0.68, wy, 0.45 + (oh - ow / 2) / 2), (0.08, 0.08, oh - ow / 2))
        t.box((x0 - 0.75, wy, 0.45 + oh + 0.12), (0.4, 0.6, 0.6))                 # keystone
        if i in (0, 2, 4):                                                       # striped awning
            for s in range(8):
                B["lacquer" if s % 2 else "cream"].box((x0 - 1.4, wy - ow / 2 + (s + 0.5) * ow / 8, 4.75), (1.9, ow / 8, 0.08), (0, -28, 0))
            g.box((x0 - 2.25, wy, 4.3), (0.06, ow, 0.25))
        # interior depth: back wall, chandelier, tables + seated diners silhouettes
        W["interior_hot"].sphere((x0 + 3.0, wy, 4.0), 0.35, seg=10, rings=6)
        L["light"].append(((x0 + 2.0, wy, 3.6), 260, (1.0, 0.6, 0.28), 2.0))
        B["cream"].cyl((x0 + 1.8, wy, 0.85), 0.55, 0.06, seg=16)
        B["bronze"].cyl((x0 + 1.8, wy, 0.42), 0.05, 0.8, seg=6)
        if i in (1, 2, 3):
            diners.append(("crowd_b" if i % 2 else "crowd_c", (x0 + 1.8, wy - 0.8, 0.0), R(0), "sit"))
            diners.append(("crowd_a" if i % 2 else "crowd_d", (x0 + 1.8, wy + 0.8, 0.0), R(180), "sit"))
    W["interior"].box((x0 + 3.5, yc, 3.0), (0.1, w, 6.0))                         # interior back wall (warm lit panelling)
    W["dark"].box((x0 + 1.6, yc, 6.05), (3.8, w, 0.1))                            # interior ceiling
    for k in range(12):                                                           # mirrors / panel frames catching light
        B["gold"].box((x0 + 3.4, yc - w / 2 + 1 + k * (w - 2) / 11, 2.8), (0.08, 0.12, 3.6))
    for i in range(6):                                                           # pilasters between bays
        py = yc - w / 2 + i * w / 5
        t.box((x0 - 0.7, py, 3.0), (0.5, 0.7, 6.0)); g.box((x0 - 0.9, py, 5.75), (0.3, 0.9, 0.3))
    # sign
    B["lacquer"].box((x0 - 0.95, yc, 6.85), (0.2, 9.0, 0.8))
    C.append(("MAISON DOREE", (x0 - 1.07, yc, 6.62), 0.55, R(90), R(-90)))
    # terrace tables on the sidewalk
    for k in range(4):
        ty = yc - 8 + k * 5.2
        B["cream"].cyl((x0 - 3.0, ty, 0.78), 0.45, 0.05, seg=14); B["bronze"].cyl((x0 - 3.0, ty, 0.4), 0.04, 0.75, seg=6)
        L["warm"].cyl((x0 - 3.0, ty, 0.9), 0.05, 0.14, seg=6)
    # first-floor balcony (460 fg rail) — long stone balcony on consoles with balusters
    t.box((x0 - 1.4, yc, 7.1), (2.2, w - 2, 0.3))
    for k in range(int((w - 2) / 0.35)):
        t.cyl((x0 - 2.35, yc - (w - 2) / 2 + 0.17 + k * 0.35, 7.6), 0.08, 0.7, seg=8, r2=0.06)
    t.box((x0 - 2.35, yc, 8.0), (0.3, w - 2, 0.15))
    for k in range(8):
        t.box((x0 - 0.8, yc - w / 2 + 1.5 + k * (w - 3) / 7, 6.7), (1.0, 0.4, 0.6))
    # hero hanging lantern for shot 010: on a scrolled bracket between bays 1 and 2
    hy = yc - w / 2 + 2.4 + 1.0 * (w - 4.8) / 4
    B["bronze"].box((x0 - 1.4, hy, 4.35), (1.9, 0.1, 0.1))
    B["bronze"].cyl((x0 - 0.8, hy, 4.0), 0.3, 0.06, (90, 0, 0), seg=12)
    glass_lantern(L, (x0 - 2.2, hy, 2.75), 1.0, rz=90, fig_rz=90, pose="pound", hang=True, ghost="butcher")
    L["light"].append(((x0 - 2.2, hy, 3.25), 45, (1.0, 0.5, 0.15), 0.3))
    return Vector((x0 - 2.2, hy, 3.25))


# ------------------------------------------------------------------ build
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    setup_look(sc, ink=False)
    sc.render.resolution_x, sc.render.resolution_y = 960, 540
    for k, v in (("taa_render_samples", int(os.environ.get("SAMPLES", "24"))), ("use_gtao", True), ("use_shadows", True),
                 ("volumetric_tile_size", "8"), ("volumetric_samples", 24), ("volumetric_end", 300.0), ("use_bloom", True)):
        try: setattr(sc.eevee, k, v)
        except Exception: pass
    try: sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception: pass
    r = sc.render
    r.use_simplify = True; r.simplify_subdivision_render = 0
    try: r.simplify_texture_limit = "512"
    except Exception: pass
    sc.view_settings.exposure = float(os.environ.get("EXPO", "-0.8"))
    M = materials()
    Cs = collection("UpperStreet"); Cd = collection("Dressing"); Cl = collection("Lights")

    keys = ("lime", "trim", "copper", "gold", "bronze", "cypress", "iron", "lacquer", "velvet", "cream", "hedge", "horse", "water", "paving", "relief", "banner", "wall", "rust", "sub", "slate", "brick", "sill")
    B = {k: Batch() for k in keys}
    B["win"] = Batch(); B["lamp"] = Batch()
    W = {"lit": Batch(), "dark": Batch(), "warm": Batch(), "pane": Batch(), "interior": Batch(), "interior_hot": Batch()}
    L = {"glass": Batch(), "core": Batch(), "shadow": Batch(), "bronze": B["bronze"], "gold": B["gold"], "warm": Batch(), "light": []}
    CAP = []; diners = []

    # ---- ground: cobbled carriageway, limestone pavements with kerbs, plaza paving
    g = Batch(); g.box((0, 20, -0.1), (17.6, 260, 0.2)); g.finish("Carriageway", M["cobble"], Cs)
    for sx in (-1, 1):
        B["paving"].box((sx * 10.4, 20, 0.08), (3.2, 260, 0.16))
        B["trim"].box((sx * 8.85, 20, 0.1), (0.3, 260, 0.2))
    B["paving"].box((0, 55, 0.12), (60, 46, 0.12))                                 # plaza

    # ---- street walls: city_gen neoclassical grammar, tight frontage
    # west side faces +x, east faces -x
    def place_row(side, y0, y1, skip=()):
        xf = -12.0 if side < 0 else 12.0
        nx = 1 if side < 0 else -1                 # facade normal
        y = y0
        while y < y1:
            w = rnd.choice((11.0, 13.0, 15.0, 17.0))
            if not any(a < y + w and y < b for a, b in skip):
                neoclassical(B, W, xf - nx * 8.0, y + w / 2, 0.0, w, 16.0, rnd.choice((4, 5, 5, 6)), front(nx, 0), True)
                y += w + 0.3
            else:
                y = max(b for a, b in skip if a < y + w and y < b) + 0.3
    place_row(-1, -70, 32, skip=((0.0, 12.0),))
    place_row(1, -70, 32, skip=((-2.0, 22.0),))
    # hero buildings: upper storeys from the same grammar sit on top of the custom ground floors
    neoclassical(B, W, -20.0, 6.0, 5.7, 12.0, 16.0, 4, front(1, 0), True)
    neoclassical(B, W, 20.0, 10.0, 6.4, 24.0, 16.0, 4, front(-1, 0), True)
    B["lime"].box((-20.65, 6.0, 2.85), (14.7, 12.0, 5.7)); B["lime"].box((20.0, 10.0, -0.15), (16.0, 24.0, 0.4))
    for yy in (-2.2, 22.2): B["lime"].box((20.0, yy, 3.2), (16.0, 0.4, 6.4))
    B["lime"].box((24.0, 10.0, 3.2), (8.0, 24.0, 6.4))
    # the hero buildings sit within those rows; give them their own taller blocks behind the shopfronts
    # plaza sides (set back) and the far vista
    for side in (-1, 1):
        for k, (y, w) in enumerate(((36, 16), (54, 18), (74, 14))):
            neoclassical(B, W, side * 34, y + w / 2, 0.0, w, 18, 6, front(-side, 0), True)
        cypress(B, side * 22, 36, 9); cypress(B, side * 22, 74, 9)
        for y in range(38, 74, 6):
            cypress(B, side * 25.5, y, 7.5 + rnd.uniform(-1, 1))
        hedge(B, side * 14, 36, side * 14, 50); hedge(B, side * 14, 60, side * 14, 74)
        hedge(B, side * 14, 36, side * 24, 36); hedge(B, side * 14, 74, side * 24, 74)
    # vista: monumental colonnaded hall + dome + bell tower
    colonnade_front(B, 0, 100, 0.0, 34, 16, front(0, -1), 10)
    B["lime"].box((0, 110, 11), (36, 16, 22)); B["trim"].box((0, 110, 22.4), (38, 18, 0.8))
    dome(B, {"warm": W["lit"], "dark": W["dark"], "clock": W["lit"]}, 0, 112, 22.8, 8.5, colonnaded=True)
    for sx in (-1, 1):
        neoclassical(B, W, sx * 30, 108, 0.0, 20, 18, 7, front(0, -1), True)
    CG.tower(B, {"warm": W["lit"], "dark": W["dark"], "clock": W["lit"], "glass": L["glass"], "shadow": L["shadow"]}, 34, 130, 0, 11, 48)
    for k, x in enumerate((-60, -20, 25, 64)):                                   # distant domes for layered depth
        dome(B, {"warm": W["lit"], "dark": W["dark"], "clock": W["lit"]}, x, 190 + k * 20, 20 + k * 3, 7 + k % 2 * 3)

    # ---- plaza fountain with gold figure
    B["trim"].cyl((0, 55, 0.5), 6.5, 1.0, seg=40); B["water"].cyl((0, 55, 0.95), 6.0, 0.1, seg=40)
    B["trim"].cyl((0, 55, 2.0), 1.4, 3.0, seg=20, r2=0.9); B["trim"].cyl((0, 55, 3.6), 2.6, 0.3, seg=24)
    B["trim"].cyl((0, 55, 5.0), 0.7, 2.6, seg=16)
    silhouette(B["gold"], (0, 55, 6.3), 0, s=2.2, pose="press")
    for k in range(8):
        a = 2 * math.pi * k / 8
        lantern_post(B, L, 8.5 * math.cos(a), 55 + 8.5 * math.sin(a), 5.5)

    # ---- hero facades
    lumiere(B, W, L, CAP, M)
    hero010 = restaurant(B, W, L, CAP, M, diners)

    # ---- tall brass lantern posts along both kerbs
    posts = []
    for y in range(-60, 34, 12):
        for sx in (-1, 1):
            posts.append(lantern_post(B, L, sx * 9.4, y + (6 if sx > 0 else 0), 6.5))

    # ---- carriages
    for (x, y, rz, c) in ((-4.0, -18, 0, "lacquer"), (4.2, 26, 180, "velvet"), (-3.6, 44, 20, "lacquer"), (4.5, -40, 180, "lacquer")):
        carriage(B, x, y, rz, c)

    # ---- Imperial officer posts: sentry boxes at the plaza entrance
    for sx in (-1, 1):
        B["lacquer"].box((sx * 7.6, 31, 1.5), (1.3, 1.3, 3.0)); B["gold"].box((sx * 7.6, 31, 3.1), (1.5, 1.5, 0.2))
        frustum(B["copper"], lambda a, b_, c: Vector((sx * 7.6 + a, 31 + b_, c)), 1.5, 1.5, 3.2, 0.9, 0.7)

    for y in ():                                                                 # (garlands removed: lanterns carry the light)
        a = Vector((-11.8, y, 9.5)); b = Vector((11.8, y + 4, 9.5))
        for k in range(29):
            u = k / 28; p = a.lerp(b, u); p.z -= 1.6 * math.sin(math.pi * u)
            B["lamp"].sphere(tuple(p), 0.09, seg=6, rings=4)

    # finish batches
    for nm in keys:
        mm = {"trim": M["lime_trim"], "lime": M["lime"]}.get(nm, M.get(nm))
        B[nm].finish(f"Street_{nm}", mm, Cs if nm in ("lime", "trim", "copper", "paving") else Cd)
    B["win"].finish("CarriageGlass", M["win_lit"], Cd); B["lamp"].finish("Bulbs", M["bulb"], Cd)
    quad_uvs(W["lit"].finish("Windows_lit", M["win_lit"], Cs)); W["warm"].finish("Windows_warm", M["win_warm"], Cs); W["dark"].finish("Windows_dark", M["win_dark"], Cs)
    W["interior"].finish("Interior_glow", M["interior"], Cs); W["pane"].finish("Restaurant_glass", M["pane"], Cs); W["interior_hot"].finish("Chandeliers", M["interior_hot"], Cs)
    L["glass"].finish("ShadowLantern_glass", M["lglass"], Cd); L["core"].finish("ShadowLantern_core", M["lantern_core"], Cd)
    L["shadow"].finish("ShadowLantern_shadows", M["shadow"], Cd); L["warm"].finish("WarmGlints", M["interior_hot"], Cd)

    # signs (real text)
    for body, loc, size, rz, _ in CAP:
        bpy.ops.object.text_add(location=loc, rotation=(R(90), 0, rz))
        o = bpy.context.object; o.data.body = body; o.data.size = size; o.data.extrude = 0.02
        o.data.align_x = "CENTER"; o.data.align_y = "CENTER"; o.data.materials.append(M["sign"])
        o.name = "Sign_" + body.replace(" ", "")[:12]
        for c in o.users_collection: c.objects.unlink(o)
        Cd.objects.link(o)

    # banners hanging from the upper floors (emerald / crimson with gold border + emblem)
    for k, y in enumerate(range(-56, 30, 8)):
        for sx in (-1, 1):
            if -2 < y < 22: continue
            m = M["banner"] if (k + (sx > 0)) % 2 == 0 else M["banner_red"]
            o = cloth_banner(f"Banner{k}{sx}", Cd, m, (sx * 11.6, y, 16.5), 1.6, 6.0, facing="-y", seed=k * 2 + (sx > 0))
            o.rotation_euler.z = R(90 if sx < 0 else -90)
    for sx in (-1, 1):                                                          # big hall banners
        for k in range(3):
            o = cloth_banner(f"HallBanner{sx}{k}", Cd, M["banner"], (sx * (5 + k * 4.2), 97.4, 16), 2.0, 10.0, seed=40 + k)

    # ---- lights: lantern pools, interiors, dusk sky
    for i, p in enumerate(posts):
        d = bpy.data.lights.new(f"Post{i}", "POINT"); d.energy = 110; d.color = (1.0, 0.55, 0.2); d.shadow_soft_size = 0.6
        d.use_shadow = abs(p.y) < 30
        o = bpy.data.objects.new(d.name, d); Cl.objects.link(o); o.location = (p.x, p.y, p.z - 0.6)
    for i, (loc, en, col, sz) in enumerate(L["light"]):
        d = bpy.data.lights.new(f"Int{i}", "POINT"); d.energy = en * 0.5; d.color = col; d.shadow_soft_size = sz; d.use_shadow = False; d.volume_factor = 0.0
        o = bpy.data.objects.new(d.name, d); Cl.objects.link(o); o.location = loc
    for i, (x, y) in enumerate(((0, 55), (0, 85), (0, 104))):
        d = bpy.data.lights.new(f"PlazaGlow{i}", "AREA"); d.energy = 2500; d.color = (1.0, 0.58, 0.25); d.size = 24; d.use_shadow = False
        o = bpy.data.objects.new(d.name, d); Cl.objects.link(o); o.location = (x, y, 26)
    def sun(name, en, col, rot, sh=False):
        d = bpy.data.lights.new(name, "SUN"); d.energy = en; d.color = col; d.angle = R(3); d.use_shadow = sh
        o = bpy.data.objects.new(name, d); Cl.objects.link(o); o.rotation_euler = rot
    sun("MoonKey", 0.45, (0.3, 0.62, 0.75), (R(50), 0, R(150)), True)
    sun("DuskRim", 0.7, (1.0, 0.42, 0.22), (R(82), 0, R(190)))
    sun("SkyFill", 0.18, (0.25, 0.55, 0.6), (R(20), 0, R(20)))
    # world: dusk gradient (violet zenith -> ember horizon)
    w = bpy.data.worlds.new("Dusk"); sc.world = w; w.use_nodes = True; nt = w.node_tree
    bg = nt.nodes["Background"]; tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sp.inputs[0]); nt.links.new(sp.outputs["Z"], ramp.inputs[0])
    cr = ramp.color_ramp; cr.elements[0].position = 0.48; cr.elements[0].color = (0.1, 0.16, 0.26, 1)
    cr.elements[1].position = 0.68; cr.elements[1].color = (0.008, 0.01, 0.03, 1)
    e = cr.elements.new(0.56); e.color = (0.05, 0.05, 0.16, 1)
    nt.links.new(ramp.outputs[0], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 0.5
    # light street haze (gives the lanterns their glow halos and depth falloff toward the hall)
    hz = Batch(); hz.box((0, 40, 14), (22, 230, 30)); ho = hz.finish("StreetHaze", None, Cl)
    vm = bpy.data.materials.new("Haze"); vm.use_nodes = True; vn = vm.node_tree; vn.nodes.clear()
    vo = vn.nodes.new("ShaderNodeOutputMaterial"); vp = vn.nodes.new("ShaderNodeVolumePrincipled")
    vp.inputs["Density"].default_value = 0.004; vp.inputs["Color"].default_value = (0.35, 0.6, 0.65, 1); vp.inputs["Anisotropy"].default_value = 0.5
    vn.links.new(vp.outputs[0], vo.inputs["Volume"]); ho.data.materials.append(vm)

    # ---- rain + out-of-focus bokeh in front of the restaurant (shot 010 background)
    rn = Batch(); bk = Batch(); rr = random.Random(5)
    for k in range(2500):
        rn.box((rr.uniform(-9, 11.5), rr.uniform(-8, 26), rr.uniform(0, 9)), (0.008, 0.008, rr.uniform(0.25, 0.5)), (6, 0, 0))
    for k in range(70):
        bk.sphere((rr.uniform(12.5, 15), rr.uniform(-2, 22), rr.uniform(1.0, 5.8)), rr.uniform(0.04, 0.09), seg=6, rings=4)
    rm = flat("RainStreaks", (0.55, 0.8, 0.85), 0.8, alpha=0.35) if "alpha" in flat.__code__.co_varnames else flat("RainStreaks", (0.55, 0.8, 0.85), 0.8)
    rn.finish("Rain", rm, Cd); bk.finish("InteriorBokeh", M["bulb"], Cd)

    # ---- trapped shadows: real posed cast meshes as faded translucent ghosts (director note)
    gm = ghost_mat()
    for nm, loc, hh, fz in GHOSTS:
        rig = crowd(nm, loc, R(fz + 90), "press")          # cast forward = local +x; lantern facing fz means local +y
        if rig is None: continue
        rig.scale = (hh / 1.75,) * 3
        for o in rig.children_recursive if hasattr(rig, "children_recursive") else rig.children:
            if o.type != "MESH": continue
            for sl in o.material_slots:
                sl.link = "OBJECT"; sl.material = gm

    # ---- people
    if os.environ.get("NOPEOPLE") != "1":
        for nm, loc, rz, ps in diners:
            crowd(nm, loc, rz, ps)
        for nm, x, y, rz, ps in [("crowd_a", -10.2, -6, R(-10), "walk"), ("pedestrian", -10.8, 14, R(170), "walk"),
                                 ("crowd_b", -9.8, 2.5, R(-100), "arms_down"), ("crowd_c", 10.0, -6, R(175), "walk"),
                                 ("crowd_d", 10.4, 28, R(10), "walk"), ("waiter", 9.6, 4.0, R(90), "arms_down"),
                                 ("waiter", 9.3, 15.6, R(-90), "arms_down"), ("crowd_a", 9.0, 9.2, R(80), "sit"),
                                 ("officer", -8.2, 31, R(180), "arms_down"), ("officer", 8.2, 31, R(180), "arms_down"),
                                 ("officer", -9.6, 9.5, R(-90), "arms_down"), ("crowd_b", -2, 48, R(30), "walk"),
                                 ("crowd_c", 3, 40, R(200), "walk"), 
                                  
                                 ]:
            crowd(nm, (x, y, 0.16 if abs(x) > 8.8 and y < 32 else 0.12), rz, ps)

    # ---- cameras (shotlist_v2)
    def cam(name, loc, tgt, lens, fstop=None, focus=None):
        cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_end = 2000; cd.clip_start = 0.05
        o = bpy.data.objects.new(name, cd); sc.collection.objects.link(o); o.location = loc
        o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        if fstop:
            cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop; cd.dof.focus_distance = focus or (Vector(tgt) - Vector(loc)).length
        return o
    h = hero010
    cam("CAM_010", (h.x - 5.6, h.y - 1.3, h.z - 0.35), (h.x, h.y, h.z - 0.05), 100, 1.8)       # ECU lantern, bokeh facade
    cam("CAM_310", (2.5, -62, 13), (0, 30, 7), 24)                                                      # EWS high crane
    cam("CAM_330", (-4.2, 3.0, 1.0), (-9.4, 4.4, 3.6), 100, 2.8)                                       # low POV: lantern under sign
    cam("CAM_460", (-7.5, -6.0, 1.3), (12, 12, 7.5), 24)                                               # WS low on restaurant facade
    sc.camera = bpy.data.objects["CAM_010"]
    return sc


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    which = a[0] if a and not a[0].startswith("--") else "all"
    pct = int(a[a.index("--pct") + 1]) if "--pct" in a else 100
    sc = build()
    sc.render.resolution_percentage = pct
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "upper_street.blend"), compress=True)
    if which != "none":
        os.makedirs(OUT, exist_ok=True)
        for s in (("010", "310", "330", "460") if which == "all" else (which,)):
            sc.camera = bpy.data.objects["CAM_" + s]
            sc.render.image_settings.file_format = "PNG"
            sc.render.filepath = os.path.join(OUT, f"upper_street_{s}.png")
            t = time.time(); bpy.ops.render.render(write_still=True); print("RENDER", s, round(time.time() - t, 1), "s")
