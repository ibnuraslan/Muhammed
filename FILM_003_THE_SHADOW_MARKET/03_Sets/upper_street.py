"""VEYR — Upper City close sets: the jewellery street (LUMIERE JEWELLERS) opening onto the restaurant square
(MAISON DOREE).  Shots 310 (street, street level) and 460 (square / restaurant facade).  Dusk -> night.
Shots 010 / 330 (shadow-lantern inserts) are built by upper_insert.py (same lantern + ghost code, upper_lantern.py).

v2 (director notes): blue-violet dusk sky; every window is a real recessed opening with frame, mullions, glazing bars,
reflective glass, curtains and a warm/dim/dark room behind it (chandeliers, figures) -> upper_facades.py; shopfronts
with jewellery + shadow-lantern displays and gilt signs; pilasters, cornices, balustraded balconies, mansards;
brass shadow-lantern posts (glass lanterns with the amber storm and a trapped ghost inside; no garland bulbs);
crowd of the real cast (02_Characters/final) in walking / talking / window-shopping poses (arms down), steam
carriages, banners, wet reflective cobbles.

Layout: street along +Y, facades at x = +-FX (y -70..40), square y 40..104 (x +-30), restaurant MAISON DOREE on the
square's east side (x = +30, facing -X), domed hall closing the square at y ~ 104.

    blender -b -P 03_Sets/upper_street.py -- [310|460|all|none] [--pct 100]
    (shots 010/330: blender -b -P 03_Sets/upper_insert.py -- both)
"""
import os, sys, math, random, time
HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(FILM), "FILM_001_THE_EXECUTIONERS_SON", "lib"))
import bpy
from mathutils import Vector, Matrix
import city_gen as CG
from env_tools import collection, masonry, cobbles, srgb, cloth_banner, trim, banner_mask
from look import toon, flat
from style import setup_look
import upper_facades as UF
import upper_lantern as UL
import upper_pbr as UP

R = math.radians
OUT = os.path.join(FILM, "review", "sets_final")
CHARS = os.path.join(FILM, "02_Characters", "final")
rnd = random.Random(7)
FX = 9.0            # facade line |x|
ROAD = 5.8          # carriageway half width
CG.rnd.seed(31)


# ------------------------------------------------------------------ materials
def attr_room_mat(name, kind="room"):
    """Self-lit interior: palette per room (cream-gold / damask red / sage / teal-blue wallpaper) x warm lamp colour x
    level (dark .03 / dim .45 / lit 1.1 / bright 1.6) x face shade, with a soft wallpaper stripe pattern and a hot spot
    toward the ceiling.  Curtains: velvet colours, folds from the per-face shade."""
    m = bpy.data.materials.new(name); t = UL.NT(m)
    out = t.n("ShaderNodeOutputMaterial")
    lv = t.n("ShaderNodeAttribute", attribute_name="lvl"); rd = t.n("ShaderNodeAttribute", attribute_name="rnd")
    sh = t.n("ShaderNodeAttribute", attribute_name="shade")
    if kind == "curtain":
        col = t.ramp(rd.outputs["Fac"], [(0.0, (0.5, 0.07, 0.05)), (0.3, (0.5, 0.07, 0.05)), (0.31, (0.62, 0.42, 0.12)),
                                          (0.55, (0.62, 0.42, 0.12)), (0.56, (0.12, 0.28, 0.16)), (0.8, (0.12, 0.28, 0.16)),
                                          (0.81, (0.7, 0.58, 0.42)), (1.0, (0.7, 0.58, 0.42))])
        k = 0.75
    else:
        col = t.ramp(rd.outputs["Fac"], [(0.0, (0.95, 0.72, 0.42)), (0.32, (0.95, 0.72, 0.42)), (0.33, (0.7, 0.2, 0.13)),
                                          (0.55, (0.7, 0.2, 0.13)), (0.56, (0.45, 0.55, 0.32)), (0.75, (0.45, 0.55, 0.32)),
                                          (0.76, (0.32, 0.5, 0.52)), (1.0, (0.32, 0.5, 0.52))])
        k = 1.0
    geo = t.n("ShaderNodeNewGeometry"); sx = t.n("ShaderNodeSeparateXYZ"); t.l(geo.outputs["Position"], sx.inputs[0])
    wv = t.n("ShaderNodeTexWave", wave_type="BANDS", bands_direction="X", i_Scale=6.0, i_Distortion=0.0)
    t.l(geo.outputs["Position"], wv.inputs["Vector"])
    pat = t.math("ADD", 0.85, t.math("MULTIPLY", wv.outputs["Fac"], 0.25))
    warm = t.n("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); warm.inputs["Factor"].default_value = 1.0
    t.l(col, warm.inputs["A"]); warm.inputs["B"].default_value = (1.0, 0.68, 0.42, 1)
    lvl = t.math("MULTIPLY", lv.outputs["Fac"], sh.outputs["Fac"])
    st = t.math("MULTIPLY", t.math("MULTIPLY", lvl, pat), 2.3 * k)
    em = t.n("ShaderNodeEmission"); t.l(warm.outputs["Result"], em.inputs[0]); t.l(st, em.inputs[1])
    # dark rooms still get a faint cool bounce so they read as rooms, not holes
    dk = t.n("ShaderNodeEmission"); dk.inputs[0].default_value = (0.05, 0.06, 0.1, 1); dk.inputs[1].default_value = 0.25
    ad = t.n("ShaderNodeAddShader"); t.l(em.outputs[0], ad.inputs[0]); t.l(dk.outputs[0], ad.inputs[1])
    t.l(ad.outputs[0], out.inputs[0]); return m


def window_glass_mat():
    """reflective window glass: mostly transparent into the room, fresnel sky/scene reflection, faint cool sheen
    on dark rooms so their glass still reads"""
    m = bpy.data.materials.new("WindowGlass"); t = UL.NT(m)
    out = t.n("ShaderNodeOutputMaterial"); tr = t.n("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value = (0.92, 0.95, 1.0, 1)
    gl = t.n("ShaderNodeBsdfGlossy", i_Roughness=0.04); gl.inputs[0].default_value = (0.75, 0.8, 1.0, 1)
    lw = t.n("ShaderNodeLayerWeight", i_Blend=0.25)
    lv = t.n("ShaderNodeAttribute", attribute_name="lvl")
    dark = t.math("SUBTRACT", 1.0, t.math("MINIMUM", t.math("MULTIPLY", lv.outputs["Fac"], 1.6), 1.0))
    f = t.math("ADD", t.math("MULTIPLY", lw.outputs["Fresnel"], 0.3), t.math("MULTIPLY", dark, 0.45))
    mx = t.n("ShaderNodeMixShader"); t.l(f, mx.inputs[0]); t.l(tr.outputs[0], mx.inputs[1]); t.l(gl.outputs[0], mx.inputs[2])
    sh = t.n("ShaderNodeEmission"); sh.inputs[0].default_value = (0.25, 0.3, 0.55, 1)
    t.l(t.math("MULTIPLY", dark, t.math("MULTIPLY", lw.outputs["Facing"], 0.35)), sh.inputs[1])
    ad = t.n("ShaderNodeAddShader"); t.l(mx.outputs[0], ad.inputs[0]); t.l(sh.outputs[0], ad.inputs[1])
    # warm sheer glow of lit rooms in the glass (reads at grazing angles, stays well below clipping)
    gw = t.n("ShaderNodeEmission"); gw.inputs[0].default_value = (1.0, 0.55, 0.24, 1)
    t.l(t.math("MULTIPLY", t.math("MINIMUM", lv.outputs["Fac"], 1.2), t.math("ADD", 0.12, t.math("MULTIPLY", lw.outputs["Facing"], 0.35))), gw.inputs[1])
    ad2 = t.n("ShaderNodeAddShader"); t.l(ad.outputs[0], ad2.inputs[0]); t.l(gw.outputs[0], ad2.inputs[1]); t.l(ad2.outputs[0], out.inputs[0])
    for k, v in (("surface_render_method", "DITHERED"), ("blend_method", "HASHED"), ("use_backface_culling", False)):
        try: setattr(m, k, v)
        except Exception: pass
    return m


def night_shadows(mats, k=0.45, tint=(0.85, 0.9, 1.2)):
    """darken the painted-toon shadow tone (the unlit floor colour) for the night set, nudged toward blue-violet"""
    for m in mats:
        if not m or not m.use_nodes or m.get("_night"): continue
        nt = m.node_tree
        if not any(n.type == "SHADERTORGB" for n in nt.nodes): continue
        for n in nt.nodes:
            if n.type == "VALTORGB" and len(n.color_ramp.elements) == 4 and n.color_ramp.interpolation == "EASE":
                e = n.color_ramp.elements[0]; sh = tuple(e.color[:3])
                e.color = (*(c * k * t for c, t in zip(sh, tint)), 1)
                for n2 in nt.nodes:
                    if n2.type == "MIX" and n2.blend_type == "MULTIPLY" and getattr(n2, "data_type", "") == "RGBA":
                        b = n2.inputs["B"]
                        if not b.is_linked and all(abs(x - y) < 1e-4 for x, y in zip(b.default_value[:3], sh)):
                            b.default_value = e.color
        m["_night"] = 1


def pbr_set():
    """physically-based replacements for the painted-toon set materials (director: true 3D look)"""
    P = {}
    P["lime"] = UP.stone("PBR_Limestone", (0.6, 0.5, 0.38), mortar=(0.32, 0.28, 0.24), brick=(1.4, 0.6), var=0.08, bump=0.35, rough=0.7)
    P["stucco"] = UP.plaster("PBR_StuccoOchre", (0.6, 0.47, 0.32))
    P["stucco2"] = UP.plaster("PBR_StuccoRose", (0.55, 0.42, 0.38))
    P["rustic"] = UP.stone("PBR_Rustic", (0.5, 0.41, 0.31), mortar=(0.06, 0.05, 0.05), brick=(1.1, 0.55), var=0.18, bump=1.0, rough=0.8, dirt=0.35)
    P["lime_trim"] = UP.plaster("PBR_DressedStone", (0.7, 0.6, 0.46), rough=0.6, bump=0.15); P["trim"] = P["lime_trim"]
    P["body"] = UP.plaster("PBR_Body", (0.2, 0.18, 0.18))
    P["paving"] = UP.stone("PBR_Flagstones", (0.3, 0.28, 0.29), mortar=(0.03, 0.03, 0.03), brick=(1.0, 0.7), var=0.25, bump=0.5, rough=0.35, dirt=0.1)
    P["cobble"] = UP.cobbles("PBR_WetCobbles")
    P["frame_w"] = UP.paint("PBR_FrameCream", (0.72, 0.66, 0.54), 0.4); P["frame_g"] = UP.paint("PBR_FrameGreen", (0.05, 0.12, 0.08), 0.35)
    P["frame_k"] = UP.paint("PBR_FrameBlack", (0.02, 0.02, 0.025), 0.3)
    P["lacquer"] = UP.paint("PBR_Emerald", (0.02, 0.16, 0.1), 0.2, clear=1.0); P["oxblood"] = UP.paint("PBR_Oxblood", (0.2, 0.02, 0.02), 0.2, clear=1.0)
    P["lacquer_k"] = UP.paint("PBR_BlackLacquer", (0.01, 0.01, 0.012), 0.15, clear=1.0)
    P["bronze"] = UP.paint("PBR_Bronze", (0.5, 0.3, 0.12), 0.32, metal=1.0, bump=0.15); P["iron"] = UP.paint("PBR_Iron", (0.04, 0.045, 0.05), 0.45, metal=0.85)
    P["gold"] = UP.paint("PBR_GoldLeaf", (0.9, 0.62, 0.25), 0.25, metal=1.0)
    P["copper"] = UP.copper("PBR_Verdigris"); P["slate"] = UP.paint("PBR_Slate", (0.06, 0.065, 0.08), 0.5, bump=0.3)
    P["brick"] = UP.stone("PBR_Brick", (0.34, 0.14, 0.1), mortar=(0.3, 0.28, 0.26), brick=(0.25, 0.075), var=0.25, bump=0.6, rough=0.85)
    P["terracotta"] = UP.paint("PBR_Terracotta", (0.4, 0.16, 0.08), 0.8)
    P["wood"] = UP.paint("PBR_Mahogany", (0.16, 0.06, 0.035), 0.35, clear=0.6)
    P["velvet"] = UP.paint("PBR_Velvet", (0.28, 0.015, 0.03), 0.95); P["velvet_k"] = UP.paint("PBR_BlackVelvet", (0.015, 0.012, 0.015), 0.95)
    P["cream"] = UP.paint("PBR_Linen", (0.78, 0.72, 0.6), 0.85)
    P["awn_a"] = UP.paint("PBR_AwningCream", (0.7, 0.64, 0.5), 0.85); P["awn_b"] = UP.paint("PBR_AwningEmerald", (0.03, 0.18, 0.12), 0.85)
    P["shutter"] = UP.paint("PBR_Shutter", (0.08, 0.16, 0.12), 0.5)
    return P


def materials():
    M = CG.materials()
    T = lambda n, b, s, rim=(1.0, 0.7, 0.4), ra=0.5, paint=0.25: toon(n, srgb(b), srgb(s), rim=rim, rim_amt=ra, paint=paint)
    M["stucco"] = T("StuccoOchre", "#d2b48a", "#4a3a4c"); masonry(M["stucco"], brick_w=1.6, row_h=0.55, mortar_col=(0.6, 0.52, 0.45), var=0.08, damp_h=0.0, streaks=False)
    M["stucco2"] = T("StuccoRose", "#c9a89a", "#463a50"); masonry(M["stucco2"], brick_w=1.6, row_h=0.55, mortar_col=(0.58, 0.5, 0.48), var=0.08, damp_h=0.0, streaks=False)
    M["rustic"] = T("RusticStone", "#b89a74", "#3a3044", paint=0.3); masonry(M["rustic"], brick_w=1.1, row_h=0.55, mortar_col=(0.3, 0.26, 0.28), var=0.12, damp_h=1.2, streaks=False)
    M["body"] = T("BlockBody", "#6a5a5a", "#1e1a26")
    M["frame_w"] = T("FrameCream", "#e6dcc4", "#504858", ra=0.4, paint=0.12)
    M["frame_g"] = T("FrameGreen", "#2e4a3e", "#0c1612", ra=0.5, paint=0.12)
    M["frame_k"] = T("FrameBlack", "#24242a", "#0a0a0e", ra=0.6, paint=0.1)
    M["lacquer"] = T("EmeraldLacquer", "#1f5a48", "#06140f", rim=(1, 0.75, 0.4), ra=0.8, paint=0.12)
    M["oxblood"] = T("OxbloodLacquer", "#6a1c1c", "#1a0606", rim=(1, 0.75, 0.4), ra=0.8, paint=0.12)
    M["lacquer_k"] = T("BlackLacquer", "#1a1a20", "#050508", rim=(1, 0.75, 0.4), ra=0.9, paint=0.1)
    g = bpy.data.materials.new("Gilt"); g.use_nodes = True; b = g.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.95, 0.62, 0.22, 1); b.inputs["Metallic"].default_value = 1.0; b.inputs["Roughness"].default_value = 0.3
    b.inputs["Emission Color"].default_value = (0.6, 0.35, 0.1, 1); b.inputs["Emission Strength"].default_value = 0.12
    M["gilt"] = g
    M["wood"] = T("Mahogany", "#5a2e1c", "#1a0c08", paint=0.2)
    M["velvet"] = T("DisplayVelvet", "#7a1420", "#1c0408", rim=(1, 0.6, 0.3), ra=0.6)
    M["velvet_k"] = T("BlackVelvet", "#1c1418", "#060406", rim=(1, 0.6, 0.3), ra=0.7)
    M["glint"] = flat("GoldGlint", (1.0, 0.78, 0.42), 7.0)
    M["stormglow"] = flat("StormGlowSmall", (1.0, 0.5, 0.14), 6.0)
    M["candle"] = flat("CandleFlame", (1.0, 0.7, 0.38), 9.0)
    M["crystal"] = flat("ChandelierCrystal", (1.0, 0.88, 0.7), 5.0)
    M["shade_l"] = flat("LampShade", (1.0, 0.5, 0.2), 2.5)
    M["silh"] = T("RoomFigure", "#1a1216", "#08060a", ra=0.0, paint=0.05)
    M["shutter"] = T("ShutterGreen", "#3e5a4a", "#141e1a", ra=0.4)
    M["awn_a"] = T("AwningCream", "#e4d6b6", "#504452", rim=(1, 0.75, 0.45), ra=0.5, paint=0.2)
    M["awn_b"] = T("AwningEmerald", "#205a48", "#081a14", rim=(1, 0.75, 0.45), ra=0.5, paint=0.2)
    M["terracotta"] = T("ChimneyPot", "#9a5a3a", "#2a1612")
    M["trim"] = M["lime_trim"]
    M["cream"] = T("TableLinen", "#efe4cc", "#5a4a52", rim=(1, 0.8, 0.5), ra=0.4, paint=0.1)
    M["room"] = attr_room_mat("RoomInterior"); M["shopin"] = attr_room_mat("ShopInterior"); M["curtain"] = attr_room_mat("Curtains", "curtain")
    M["glass"] = window_glass_mat()
    if os.environ.get("TOON") != "1":                       # dark panes only: opaque reflective glass, no dither noise
        M["glass"] = UP.paint("PBR_DarkGlass", (0.008, 0.009, 0.012), 0.03, bump=0.0)
    M["sign"] = flat("SignGilt", (1.0, 0.72, 0.34), 3.0)
    M["cobble"] = T("UpperCobbles", "#6a6070", "#1c1a28", rim=(1.0, 0.65, 0.4), ra=0.3, paint=0.15)
    try: cobbles(M["cobble"], scale=3.4, gap_col=(0.12, 0.12, 0.16), puddle_col=(0.08, 0.08, 0.14), puddle_amt=0.6, sky_col=(0.2, 0.18, 0.35))
    except Exception as e: print("cobbles", e)
    M["paving"] = T("Flagstones", "#9a8c84", "#2e2a38", rim=(1, 0.7, 0.4), ra=0.3, paint=0.2)
    masonry(M["paving"], brick_w=1.0, row_h=0.7, mortar_col=(0.22, 0.2, 0.24), var=0.18, damp_h=0.0, streaks=False)
    p = bpy.data.materials.new("Puddle"); p.use_nodes = True; pb = p.node_tree.nodes["Principled BSDF"]
    pb.inputs["Base Color"].default_value = (0.01, 0.01, 0.02, 1); pb.inputs["Roughness"].default_value = 0.03
    M["puddle"] = p
    M["hedge"] = T("Hedge", "#2c4a2a", "#08120a", paint=0.45)
    M["water"] = T("FountainWater", "#2a3a5a", "#0a1020", ra=0.9)
    M["banner"] = T("BannerEmerald", "#1d5a46", "#06140f", rim=(1, 0.75, 0.4), ra=0.6)
    try: trim(M["banner"], lambda nt: banner_mask(nt, 0.09, True), (2.6, 2.0, 0.9, 1))
    except Exception as e: print("banner trim", e)
    M["banner_red"] = T("BannerCrimson", "#7a1a20", "#1a0408", rim=(1, 0.7, 0.4), ra=0.6)
    try: trim(M["banner_red"], lambda nt: banner_mask(nt, 0.09, True), (2.2, 1.9, 0.9, 1))
    except Exception as e: print("banner trim", e)
    M["brass"] = UL.mat_brass("PostBrass", (0.7, 0.45, 0.18), 0.35)
    M["lglass"] = UL.mat_glass("StreetLanternGlass", edge=2.0, streak=0.6)
    for k, v in (("surface_render_method", "DITHERED"), ("blend_method", "HASHED")):
        try: setattr(M["lglass"], k, v)
        except Exception: pass
    night_shadows(list(M.values()), float(os.environ.get("NIGHT", "0.45")))
    if os.environ.get("TOON") != "1":
        M.update(pbr_set())
    return M


# ------------------------------------------------------------------ street shadow lantern (instanced collection)
def lantern_head(M, Csrc, ghost_mesh, name="LanternHead", H=0.9):
    """one street lantern head (glass with amber storm + trapped ghost, brass crown/base, ribs) as a collection to
    instance on every post.  Origin = top hook."""
    c = bpy.data.collections.new(name); Csrc.children.link(c)
    base = Matrix.Translation((0, 0, -1.7 * H)) @ Matrix.Diagonal((H, H, H, 1))
    gp = UL.GLASS
    if os.environ.get("TOON") == "1": UL.lathe(f"{name}_glass", gp, 20, c, M["lglass"], mtx=base)
    UL.lathe(f"{name}_storm", [(r * 0.93, z) for r, z in gp[1:-1]], 20, c, UL.mat_storm(f"{name}_StormMat", strength=2.2, seed=2.0), mtx=base, flip=True, cap=True)
    UL.lathe(f"{name}_base", [(0.0, -0.3), (0.06, -0.28), (0.1, -0.22), (0.2, -0.16), (0.3, -0.1), (0.27, -0.04), (0.27, 0.0), (0.2, 0.01)], 20, c, M["brass"], mtx=base)
    UL.lathe(f"{name}_crown", [(0.17, 0.985), (0.24, 1.0), (0.25, 1.06), (0.2, 1.1), (0.21, 1.15), (0.16, 1.26), (0.09, 1.35), (0.05, 1.45),
                               (0.06, 1.5), (0.0, 1.55)], 20, c, M["brass"], mtx=base)
    UL.lathe(f"{name}_hook", [(0.0, 1.5), (0.03, 1.55), (0.03, 1.7), (0.0, 1.72)], 8, c, M["brass"], mtx=base)
    ribs = []
    for k in range(6):
        a = 2 * math.pi * k / 6
        ribs.append([((UL.glass_r(z) + 0.012) * math.cos(a), (UL.glass_r(z) + 0.012) * math.sin(a), z) for z in [i / 8 for i in range(9)]])
    o = UL.curve_obj(f"{name}_ribs", ribs, 0.014, c, M["brass"], res=2); o.matrix_world = base
    if ghost_mesh:
        g = bpy.data.objects.new(f"{name}_ghost", ghost_mesh); c.objects.link(g)
        g.matrix_world = base @ Matrix.Translation((0, -0.05, 0.05))
    return c


def bake_ghost(Csrc, cast="mara", h=0.72, variant="press"):
    """posed cast mesh -> static low-poly mesh with the ghost material (shared by every street lantern)"""
    tmp = bpy.data.collections.new("GhostTmp"); bpy.context.scene.collection.children.link(tmp)
    rig, mesh, _ = UL.ghost(cast, tmp, Matrix.Identity(4), h, variant, smoke=False, decimate=0.06, tag="StreetGhost")
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(mesh.evaluated_get(dg), depsgraph=dg)
    me.transform(mesh.matrix_world)
    gm = UL.mat_ghost("StreetGhostMat", top=h)
    me.materials.clear(); me.materials.append(gm)
    for o in list(tmp.objects): bpy.data.objects.remove(o)
    bpy.data.collections.remove(tmp)
    return me


def lantern_post(B, Cx, head, x, y, h=5.6, arms=2, rz=0.0):
    """ornate brass post: turned plinth, fluted shaft with collars, scrolled cross-arm, hanging lantern heads + crown head"""
    m = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(R(rz), 4, "Z")
    br = B["bronze"]
    br.lathe(m, [(0.34, 0.0), (0.34, 0.12), (0.3, 0.16), (0.3, 0.5), (0.24, 0.56), (0.24, 0.62), (0.18, 0.7), (0.15, 0.95), (0.18, 1.0),
                 (0.13, 1.08), (0.1, 1.2)], 14)
    br.lathe(m, [(0.095, 1.2), (0.08, h * 0.55), (0.12, h * 0.56), (0.12, h * 0.6), (0.075, h * 0.62), (0.065, h - 0.25), (0.1, h - 0.2),
                 (0.12, h - 0.1), (0.07, h)], 12)
    for k in range(8):                                                       # flutes
        a = 2 * math.pi * k / 8
        br.box(m @ Vector((math.cos(a) * 0.09, math.sin(a) * 0.09, (1.2 + h * 0.55) / 2)), (0.025, 0.025, h * 0.55 - 1.2), (0, 0, rz + math.degrees(a)))
    heads = []
    if arms:
        br.box(m @ Vector((0, 0, h - 0.15)), (2.3, 0.07, 0.07), (0, 0, rz))
        for s in (-1, 1):
            for k in range(14):                                              # scroll under the arm
                t = k / 13; a = math.pi * 1.6 * t; r = 0.32 * (1 - 0.6 * t)
                p = m @ Vector((s * (0.35 + 0.3 * t + r * 0.3 * math.sin(a)), 0, h - 0.5 + r * math.cos(a)))
                br.sphere(p, 0.03, seg=6, rings=4)
            heads.append(m @ Vector((s * 1.08, 0, h - 0.2)))
            br.box(m @ Vector((s * 1.08, 0, h - 0.17)), (0.05, 0.05, 0.1))
    heads.append(m @ Vector((0, 0, h + 1.65 * 0.9 * 0.95)))
    for i, p in enumerate(heads):
        e = bpy.data.objects.new("LanternInst", None); Cx.objects.link(e)
        e.instance_type = "COLLECTION"; e.instance_collection = head; e.location = p
        e.rotation_euler = (0, 0, R(rz + rnd.uniform(-25, 25)))
        if i == len(heads) - 1: e.rotation_euler = (R(180), 0, 0) if False else (0, 0, R(rz))
    return heads


# ------------------------------------------------------------------ crowd (real cast, instanced pose variants)
POSES = {
    "walk": [("upper_arm.L", "X", -78), ("upper_arm.R", "X", 78), ("upper_arm.L", "Y", 14), ("upper_arm.R", "Y", -14), ("forearm.R", "Y", -12),
             ("thigh.L", "Y", -20), ("thigh.R", "Y", 16), ("shin.R", "Y", 16), ("chest", "Y", 4), ("neck", "Y", 6)],
    "walk2": [("upper_arm.L", "X", -78), ("upper_arm.R", "X", 78), ("upper_arm.L", "Y", -14), ("upper_arm.R", "Y", 14), ("forearm.L", "Y", -12),
              ("thigh.R", "Y", -20), ("thigh.L", "Y", 16), ("shin.L", "Y", 16), ("chest", "Y", 4), ("neck", "Y", 6)],
    "stand": [("upper_arm.L", "X", -80), ("upper_arm.R", "X", 80), ("upper_arm.L", "Y", -6), ("upper_arm.R", "Y", -6), ("chest", "Y", 2)],
    "talk": [("upper_arm.L", "X", -80), ("upper_arm.R", "X", 62), ("upper_arm.R", "Y", -40), ("forearm.R", "Y", -55), ("neck", "Y", -4), ("head", "Z", 12)],
    "window": [("upper_arm.L", "X", -76), ("upper_arm.R", "X", 76), ("upper_arm.L", "Y", -28), ("upper_arm.R", "Y", -28), ("forearm.L", "Z", -70),
               ("forearm.R", "Z", 70), ("chest", "Y", 10), ("neck", "Y", 12), ("head", "Y", 8)],
    "point": [("upper_arm.L", "X", -80), ("upper_arm.R", "X", 20), ("upper_arm.R", "Y", -30), ("forearm.R", "Y", -10), ("chest", "Y", -4), ("head", "Y", -14)],
    "sit": [("upper_arm.L", "X", -75), ("upper_arm.R", "X", 75), ("upper_arm.L", "Y", -38), ("upper_arm.R", "Y", -38), ("forearm.L", "Y", -50),
            ("forearm.R", "Y", -50), ("thigh.L", "Y", -88), ("thigh.R", "Y", -84), ("shin.L", "Y", 88), ("shin.R", "Y", 84), ("chest", "Y", 8)],
}
SEAT = {"sit": 0.0}


def _pose_rig(rig, pose, rng):
    bpy.context.view_layer.update()
    for bn, ax, deg in POSES[pose]:
        pb = rig.pose.bones.get(bn)
        if not pb: continue
        head = rig.matrix_world @ pb.head
        Mx = Matrix.Translation(head) @ Matrix.Rotation(R(deg + rng.uniform(-4, 4)), 4, ax) @ Matrix.Translation(-head)
        pb.matrix = rig.matrix_world.inverted() @ Mx @ rig.matrix_world @ pb.matrix
        bpy.context.view_layer.update()


class Crowd:
    FAR = 0.06

    def __init__(self, names, lod=0.22):
        self.src = collection("CrowdSrc"); self.c = {}; self.lod = lod; self.rng = random.Random(3); self.me = {}
        for nm in names:
            path = os.path.join(CHARS, f"{nm}.blend")
            if not os.path.exists(path): continue
            with bpy.data.libraries.load(path, link=False) as (a, b):
                b.collections = [c for c in a.collections if c.upper() == nm.upper()]
            if not b.collections: continue
            base = b.collections[0]; self.src.children.link(base)
            rig = next((o for o in base.objects if o.type == "ARMATURE"), None); mesh = next((o for o in base.objects if o.type == "MESH"), None)
            self.c[nm] = (rig, mesh, base)
            for r_ in (lod, self.FAR):                      # bake one decimated mesh per LOD (vertex groups kept, shared by all poses)
                tmp = mesh.copy(); tmp.data = mesh.data.copy(); base.objects.link(tmp)
                if tmp.data.shape_keys: tmp.shape_key_clear()
                for md in list(tmp.modifiers): tmp.modifiers.remove(md)
                d = tmp.modifiers.new("lod", "DECIMATE"); d.ratio = r_
                dg = bpy.context.evaluated_depsgraph_get(); dg.update()
                me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
                me.name = f"{nm}_lod{int(r_ * 100)}"
                old = tmp.data; bpy.data.objects.remove(tmp); bpy.data.meshes.remove(old)
                self.me[(nm, r_)] = me

    def variant(self, nm, pose, lod=None):
        lod = lod or self.lod
        key = (nm, pose, lod)
        if key in self.c: return self.c[key]
        if nm not in self.c: return None
        rig, mesh, base = self.c[nm]
        c = bpy.data.collections.new(f"{nm.upper()}_{pose}_{int(lod * 100)}"); self.src.children.link(c)
        r2 = rig.copy(); c.objects.link(r2); m2 = mesh.copy(); m2.data = self.me[(nm, lod)]; c.objects.link(m2); m2.parent = r2
        for md in list(m2.modifiers):
            if md.type == "ARMATURE": md.object = r2
            else: m2.modifiers.remove(md)
        _pose_rig(r2, pose, self.rng)
        self.c[key] = c; return c

    CAMS = []

    def place(self, coll, nm, loc, rz, pose="walk", s=1.0, force=False):
        d = min((Vector(loc) - Vector(c_)).length for c_ in self.CAMS) if self.CAMS else 0
        if d < 9.0 and not force: return None                     # keep the lens clear of random extras
        c = self.variant(nm, pose, self.lod if d < 24 else self.FAR)
        if c is None: return None
        e = bpy.data.objects.new(f"X_{nm}_{pose}", None); coll.objects.link(e)
        e.instance_type = "COLLECTION"; e.instance_collection = c
        e.location = loc; e.rotation_euler = (0, 0, R(rz)); e.scale = (s, s, s)
        return e

    def finish(self):
        for k, v in list(self.c.items()):
            if isinstance(v, tuple):
                for o in list(v[2].objects): v[2].objects.unlink(o)
        lc = bpy.context.view_layer.layer_collection.children.get("CrowdSrc")
        if lc: lc.exclude = True


# ------------------------------------------------------------------ restaurant
def restaurant(B, f, L, rng, M):
    """MAISON DOREE ground floor: five tall arched windows into a gilded dining room (chandeliers, mirrors, white
    tables, diners), canopy, terrace; upper floors from the grammar on top."""
    gz = 6.0; T = 0.5; tb = B["lime_trim"]; gl = B["gilt"]
    nb = 5; bay = L / nb
    f.box(B["rustic"], L / 2, 0.15, 0.25, L, 0.4, 0.5)
    diners = []
    for k in range(nb):
        u = (k + 0.5) * bay; ow = bay - 1.3; spring = 4.2
        # piers + arch voussoirs
        for s in (-1, 1): f.box(B["rustic"], u + s * (bay / 2 - 0.32), -T / 2, gz / 2, 0.64, T, gz)
        for j in range(11):
            a = math.pi * j / 10
            f.box(tb, u + math.cos(a) * (ow / 2 + 0.15), 0.02, spring + math.sin(a) * (ow / 2 + 0.15), 0.36, T + 0.1, 0.32)
        f.box(tb, u, 0.12, spring + ow / 2 + 0.28, 0.3, 0.3, 0.5)             # keystone
        f.box(B["rustic"], u, -T / 2, (spring + ow / 2 + 0.3 + gz) / 2, bay - 0.6, T, gz - spring - ow / 2 - 0.3)
        for s in (-1, 1):
            f.box(B["rustic"], u + s * (ow / 2 + 0.2), -T / 2, spring + ow / 4, 0.4, T, ow / 2)
        # gilt window frame + glazing
        for s in (-1, 1): f.box(gl, u + s * ow / 2, -0.28, (0.5 + spring) / 2, 0.08, 0.1, spring - 0.5)
        f.box(gl, u, -0.28, spring, ow, 0.1, 0.07); f.box(gl, u, -0.28, 0.5, ow, 0.12, 0.08)
        f.box(gl, u, -0.29, (0.5 + spring) / 2, 0.05, 0.06, spring - 0.5)
        for j in range(1, 4): f.box(gl, u, -0.29, 0.5 + (spring - 0.5) * j / 4, ow, 0.05, 0.03)
        for j in range(5):
            a = math.pi * (j + 0.5) / 5
            gl.box(f.P(u + math.cos(a) * ow / 4, -0.29, spring + math.sin(a) * ow / 4), (0.03, 0.03, ow / 2), (0, R(0), f.rz))
        # dining room: tables, diners, chandelier
        tbl = f.P(u, -2.0, 0.0)
        B["cream"].cyl(tbl + Vector((0, 0, 0.78)), 0.55, 0.05, seg=16); B["cream"].cyl(tbl + Vector((0, 0, 0.55)), 0.56, 0.45, seg=16, r2=0.55)
        B["candle"].sphere(tbl + Vector((0, 0, 0.95)), 0.03, seg=6, rings=4); gl.cyl(tbl + Vector((0, 0, 0.86)), 0.02, 0.14, seg=6)
        for s in (-1, 1): diners.append((tbl - f.U * (s * 0.75), f.rz + (90 if s > 0 else -90)))
        c = f.P(u, -2.1, gz - 1.4)
        gl.cyl(c + Vector((0, 0, 0.6)), 0.015, 1.0, seg=5)
        for ring, (rr_, zz) in enumerate(((0.55, 0.0), (0.35, 0.35))):
            for a in range(10):
                t = 2 * math.pi * a / 10; p = c + f.U * math.cos(t) * rr_ + f.N * math.sin(t) * rr_ + Vector((0, 0, zz))
                B["candle"].sphere(p + Vector((0, 0, 0.07)), 0.03, seg=6, rings=4); gl.sphere(p, 0.03, seg=6, rings=4)
        B["crystal"].sphere(c - Vector((0, 0, 0.25)), 0.18, (1, 1, 1.7), seg=10, rings=6)
        UF.LIGHTS.append((c - Vector((0, 0, 0.4)), 180, (1.0, 0.62, 0.3), 0.6, False))
    # dining room shell: warm panelled walls, gilt mirrors
    sb = B["shopin"]; sb.cur.update(lvl=0.75, rnd=0.36, shade=1.0)
    f.box(sb, L / 2, -3.9, gz / 2, L, 0.1, gz); sb.cur["shade"] = 0.6; f.box(sb, L / 2, -2.2, gz - 0.05, L, 3.4, 0.1)
    sb.cur["shade"] = 0.35; f.box(sb, L / 2, -2.2, 0.02, L, 3.4, 0.05)
    for k in range(nb * 2):
        f.box(gl, (k + 0.5) * L / (nb * 2), -3.82, 2.8, 0.9, 0.06, 2.6)
        sb.cur["shade"] = 0.8; f.box(sb, (k + 0.5) * L / (nb * 2), -3.78, 2.8, 0.75, 0.02, 2.4)
    # cornice, sign, canopy over the door bay, terrace
    f.box(tb, L / 2, 0.25, gz + 0.15, L + 0.4, 0.7, 0.3)
    f.box(B["lacquer"], L / 2, 0.3, gz - 0.4, L * 0.55, 0.12, 0.62)
    UF.TEXTS.append(("MAISON DOREE", f.P(L / 2, 0.38, gz - 0.42), (R(90), 0, R(f.rz)), 0.62, "sign"))
    # banquettes + dark panelled wainscot inside
    f.box(B["velvet"], L / 2, -3.5, 0.45, L - 0.5, 0.6, 0.9); f.box(B["wood"], L / 2, -3.84, 0.6, L, 0.06, 1.2)
    brackets = []
    for k in range(nb + 1):                                                   # wall-bracket shadow lanterns between the arches
        u = k * bay
        if k in (0, nb): continue
        f.box(B["bronze"], u, 0.6, 4.6, 0.06, 1.2, 0.06)
        for j in range(10):
            t_ = j / 9; a = math.pi * 1.5 * t_; r_ = 0.28 * (1 - 0.6 * t_)
            B["bronze"].sphere(f.P(u, 0.25 + 0.3 * t_ + r_ * 0.4 * math.sin(a), 4.3 + r_ * math.cos(a)), 0.025, seg=6, rings=4)
        brackets.append(f.P(u, 1.1, 4.58))
    for k in range(6):
        tp = f.P(1.6 + k * (L - 3.2) / 5, 3.0, 0.0)
        B["cream"].cyl(tp + Vector((0, 0, 0.76)), 0.42, 0.04, seg=14); B["bronze"].cyl(tp + Vector((0, 0, 0.38)), 0.03, 0.76, seg=6)
        B["candle"].sphere(tp + Vector((0, 0, 0.86)), 0.025, seg=6, rings=4)
    return diners, gz, brackets


# ------------------------------------------------------------------ build
def setup_render(sc):
    setup_look(sc, ink=False)
    sc.render.resolution_x, sc.render.resolution_y = 960, 540
    e = sc.eevee
    for k, v in (("taa_render_samples", int(os.environ.get("SAMPLES", "16"))), ("use_shadows", True), ("volumetric_tile_size", "16"),
                 ("volumetric_samples", 32), ("volumetric_end", 260.0), ("volumetric_start", 0.5), ("use_volumetric_shadows", False),
                 ("use_raytracing", True), ("ray_tracing_method", "SCREEN"), ("light_threshold", 0.05),
                 ("shadow_ray_count", 1), ("shadow_step_count", 4)):
        try: setattr(e, k, v)
        except Exception as ex: print("eevee", k, ex)
    try:
        o_ = e.ray_tracing_options; o_.resolution_scale = "2"; o_.screen_trace_quality = 0.5; o_.screen_trace_thickness = 1.0; o_.trace_max_roughness = 0.25
    except Exception as ex: print("rt", ex)
    try: sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception: pass
    sc.view_settings.exposure = float(os.environ.get("EXPO", "-0.3"))
    r = sc.render; r.use_simplify = True; r.simplify_subdivision_render = 0
    if os.environ.get("TOON") != "1": UP.real3d(sc)


def sky(sc):
    """blue-violet dusk: rose-lilac glow low on the horizon, deep violet-blue zenith, soft painted cloud bands"""
    w = bpy.data.worlds.new("UpperDusk"); sc.world = w; t = UL.NT(w)
    out = t.n("ShaderNodeOutputWorld"); bg = t.n("ShaderNodeBackground")
    tc = t.n("ShaderNodeTexCoord"); sx = t.n("ShaderNodeSeparateXYZ"); t.l(tc.outputs["Generated"], sx.inputs[0])
    nm = t.n("ShaderNodeVectorMath", operation="NORMALIZE"); t.l(tc.outputs["Generated"], nm.inputs[0])
    sz = t.n("ShaderNodeSeparateXYZ"); t.l(nm.outputs[0], sz.inputs[0])
    el = sz.outputs["Z"]
    col = t.ramp(el, [(0.0, (0.5, 0.26, 0.32)), (0.05, (0.36, 0.22, 0.4)), (0.13, (0.15, 0.12, 0.36)), (0.3, (0.045, 0.055, 0.22)),
                      (0.6, (0.018, 0.024, 0.1)), (1.0, (0.008, 0.01, 0.05))])
    mp = t.n("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.0, 1.0, 6.0); t.l(nm.outputs[0], mp.inputs[0])
    cl = t.n("ShaderNodeTexNoise", i_Scale=2.2, i_Detail=5.0, i_Roughness=0.55, i_Distortion=0.4); t.l(mp.outputs[0], cl.inputs["Vector"])
    cm = t.math("MULTIPLY", t.math("MULTIPLY", t.smooth(cl.outputs["Fac"], 0.5, 0.75), 0.6), t.math("MULTIPLY", t.smooth(el, 0.02, 0.08), t.smooth(el, 0.45, 0.2)))
    mix = t.n("ShaderNodeMix", data_type="RGBA"); t.l(cm, mix.inputs["Factor"]); t.l(col, mix.inputs["A"])
    mix.inputs["B"].default_value = (0.3, 0.2, 0.36, 1)
    t.l(mix.outputs["Result"], bg.inputs["Color"])
    lp = t.n("ShaderNodeLightPath")
    wl = float(os.environ.get("WL", "0.15" if os.environ.get("TOON") == "1" else "0.25"))
    t.l(t.math("ADD", t.math("MULTIPLY", lp.outputs["Is Camera Ray"], 1.0 - wl), wl), bg.inputs["Strength"])
    t.l(bg.outputs[0], out.inputs["Surface"])


def fog(coll, name, loc, size, dens, color):
    b = UF.Batch(); b.box(loc, size); o = b.finish(name, None, coll)
    m = bpy.data.materials.new(name + "M"); t = UL.NT(m); out = t.n("ShaderNodeOutputMaterial"); v = t.n("ShaderNodeVolumePrincipled")
    v.inputs["Density"].default_value = dens; v.inputs["Color"].default_value = (*color, 1); v.inputs["Anisotropy"].default_value = 0.4
    t.l(v.outputs[0], out.inputs["Volume"]); o.data.materials.append(m); return o


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; setup_render(sc); sky(sc)
    M = materials()
    Cs = collection("Street"); Cd = collection("Dressing"); Cl = collection("Lights"); Cx = collection("Crowd")
    Csrc = collection("LanternSrc")
    CAM = {"310": ((-2.2, -46.0, 1.65), (0.8, 30.0, 7.5), 26), "460": ((6.0, 53.0, 1.25), (30.0, 65.0, 7.2), 24)}
    cw = None
    if os.environ.get("NOPEOPLE") != "1":
        t0 = time.time()
        cw = Crowd(["crowd_a", "crowd_b", "crowd_c", "crowd_d", "pedestrian", "merchant", "officer", "waiter", "mara"],
                   lod=float(os.environ.get("CROWD_LOD", "0.22")))
        Crowd.CAMS = [v[0] for v in CAM.values()]
        for nm in list(cw.c.keys()):
            for ps in POSES:
                for lod in (cw.lod, cw.FAR): cw.variant(nm, ps, lod)
        print("CROWD VARIANTS", round(time.time() - t0, 1), flush=True)
    B = UF.Bank()
    UF.TEXTS.clear(); UF.LIGHTS.clear(); UF.SILH.clear()
    rng = random.Random(21)

    # ---- ground: cobbled carriageway, flagstone pavements + kerbs, square paving, puddles
    g = UF.Batch(); g.box((0, -15, -0.1), (2 * ROAD, 120, 0.2)); g.finish("Carriageway", M["cobble"], Cs)
    for sx in (-1, 1):
        B["paving"].box((sx * (ROAD + FX) / 2, -15, 0.08), (FX - ROAD, 120, 0.16))
        B["lime_trim"].box((sx * (ROAD + 0.12), -15, 0.08), (0.24, 120, 0.18))
    g2 = UF.Batch(); g2.box((0, 72, -0.1), (64, 66, 0.2)); g2.finish("SquareCobbles", M["cobble"], Cs)
    pb = UF.Batch()
    for (x, y, r) in [(rng.uniform(-ROAD + 0.5, ROAD - 0.5), rng.uniform(-60, 38), rng.uniform(0.6, 1.8)) for _ in range(22)] + \
                     [(rng.uniform(-22, 22), rng.uniform(42, 95), rng.uniform(0.8, 2.2)) for _ in range(16)] + [(1.2, -30, 2.0), (-1.5, -20, 1.6), (0.5, 55, 2.4)]:
        n = 18; vs = [(x, y, 0.006)]
        for i in range(n):
            a = 2 * math.pi * i / n; rr_ = r * rng.uniform(0.7, 1.0)
            vs.append((x + rr_ * math.cos(a) * 1.5, y + rr_ * math.sin(a), 0.006))
        pb.add(vs, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)])
    pb.finish("Puddles", M["puddle"], Cs)

    # ---- street facades (west side faces +X, east side faces -X); hero LUMIERE on the west side
    def row(side, y0, y1, hero=None):
        y = y0
        while y < y1:
            L = rng.choice((10.0, 12.0, 13.0, 15.0))
            L = min(L, y1 - y) if y1 - y > 6 else L
            if side < 0: f = UF.F((-FX, y, 0), (0, 1, 0), (1, 0, 0))
            else: f = UF.F((FX, y + L, 0), (0, -1, 0), (-1, 0, 0))
            near = -45 < y < 38
            name = None
            if hero and hero[0] <= y < hero[0] + 1e-3: name = (hero[1], "jewel")
            UF.building(B, f, L, rng.choice((3, 4, 4, 5)), rng, kind="shop", shopname=name, near=near,
                        roof=rng.choice(("mansard", "mansard", "attic")), gfH=rng.choice((5.0, 5.4)))
            y += L
    row(-1, -72, -8); UF.building(B, UF.F((-FX, -8, 0), (0, 1, 0), (1, 0, 0)), 14.0, 4, rng, kind="shop",
                                  shopname=("LUMIERE  JEWELLERS", "jewel"), palette=("lime", "lime_trim", "frame_g"), roof="mansard", gfH=5.4)
    row(-1, 6, 40)
    row(1, -72, 40)
    # ---- square: west + east (restaurant) sides, the domed hall at the north end
    for (y, L) in ((40, 16), (56, 18), (74, 14), (88, 16)):
        UF.building(B, UF.F((-30, y, 0), (0, 1, 0), (1, 0, 0)), L, 4, rng, kind="arcade", near=False, roof="attic", gfH=5.6)
    # restaurant block: x = 30 facing -X, y 50..78
    fR = UF.F((30, 78, 0), (0, -1, 0), (-1, 0, 0))
    diners, rgz, rest_brackets = restaurant(B, fR, 28.0, rng, M)
    UF.building(B, UF.F((30, 78, 0), (0, -1, 0), (-1, 0, 0)), 28.0, 4, rng, kind="custom", near=True, roof="mansard", gfH=rgz,
                palette=("stucco", "lime_trim", "frame_w"))
    for (y0, L) in ((40, 10), (78, 26)):
        UF.building(B, UF.F((30, y0 + L, 0), (0, -1, 0), (1 * -1, 0, 0)), L, 4, rng, kind="arcade", near=False, roof="attic", gfH=5.6)
    for sx in (-1, 1):                                                  # north corners of the square beside the hall
        UF.building(B, UF.F((sx * 30 if sx < 0 else 17.5, 106, 0), (1, 0, 0), (0, -1, 0)), 12.5, 5, rng, kind="arcade", near=False, roof="mansard", gfH=5.6)
    # corner returns so the street mouth is closed
    for sx in (-1, 1):
        B["lime"].box((sx * (FX + 10.5), 40.0, 12), (21, 0.6, 24))
    # domed hall (city_gen grammar) closing the vista
    class CGBank(dict):
        def __missing__(self, k): self[k] = CG.Batch(); return self[k]
    CGB = CGBank()
    _P = CG._frame(0, 0, 0, (1, 0))[1]; flip = (_P(0, -1, 0).x < 0)
    CG.colonnade_front(CGB, 0, 108, 0.0, 34, 16, (0, 1) if flip else (0, -1), 10)
    CGB["lime"].box((0, 118, 11), (36, 16, 22)); CGB["trim"].box((0, 118, 22.4), (38, 18, 0.8))
    CG.dome(CGB, {"warm": CGB["warm"], "dark": CGB["dark"], "clock": CGB["warm"]}, 0, 120, 22.8, 8.5, colonnaded=True)
    for k, x in enumerate((-70, -30, 35, 75)):
        CG.dome(CGB, {"warm": CGB["warm"], "dark": CGB["dark"], "clock": CGB["warm"]}, x, 190 + k * 18, 22 + k * 3, 7 + k % 2 * 3)
    for nm, b in CGB.items():
        mm = {"trim": M["lime_trim"], "lit": M["win_lit"], "dark": M["win_dark"], "warm": M["win_warm"]}.get(nm, M.get(nm))
        b.finish(f"Hall_{nm}", mm, Cs)

    # ---- fountain in the square
    fz = Matrix.Translation((0, 74, 0))
    B["lime_trim"].lathe(fz, [(6.4, 0.0), (6.6, 0.15), (6.6, 0.7), (6.3, 0.8), (6.0, 0.8), (6.0, 0.3)], 48)
    wb_ = UF.Batch(); wb_.cyl((0, 74, 0.6), 6.0, 0.05, seg=48); wb_.finish("FountainWater", M["puddle"], Cs)
    B["lime_trim"].lathe(fz, [(1.3, 0.3), (1.0, 1.0), (0.7, 2.2), (2.4, 2.5), (2.6, 2.7), (0.6, 2.9), (0.5, 4.2), (1.2, 4.4), (1.3, 4.6), (0.4, 4.8), (0.0, 5.0)], 24)
    ghost_me = bake_ghost(Csrc, "mara", 0.72, "press")
    statue = bpy.data.objects.new("FountainStatue", ghost_me.copy()); Cd.objects.link(statue)
    statue.data.materials.clear(); statue.data.materials.append(M["gilt"])
    statue.matrix_world = Matrix.Translation((0, 74, 4.95)) @ Matrix.Diagonal((3.2, 3.2, 3.2, 1))

    # ---- shadow-lantern posts along both kerbs + round the fountain; wall bracket lanterns
    head = lantern_head(M, Csrc, ghost_me)
    lamp_pts = []
    for y in range(-64, 40, 13):
        for sx in (-1, 1):
            yy = y + (6.5 if sx > 0 else 0)
            lamp_pts += lantern_post(B, Cd, head, sx * (ROAD + 0.75), yy, 5.6, 2, 90 if sx < 0 else -90)
    for k in range(6):
        a = 2 * math.pi * (k + 0.5) / 6
        lamp_pts += lantern_post(B, Cd, head, 9.0 * math.cos(a), 74 + 9.0 * math.sin(a), 5.2, 2, math.degrees(a) + 90)
    for (x, y) in ((-24, 46), (24, 46), (-24, 98), (24, 98), (16, 52), (16, 76)):
        lamp_pts += lantern_post(B, Cd, head, x, y, 5.6, 2, 0)
    for p in rest_brackets:
        e = bpy.data.objects.new("LanternInst", None); Cd.objects.link(e)
        e.instance_type = "COLLECTION"; e.instance_collection = head; e.location = p; e.scale = (0.85,) * 3; lamp_pts.append(p)

    # ---- steam carriages (director-locked design from lower_market) + a fiacre-style parked one
    import lower_market as LM
    LMM = LM.materials(); night_shadows(list(LMM.values()), 0.5); LB = LM.Bank()
    if os.environ.get("TOON") != "1":
        LMM.update({"polwood": UP.paint("PBR_CoachWood", (0.2, 0.06, 0.03), 0.18, clear=1.0), "gilt": M["gold"], "brass": M["gold"],
                    "bronze": M["bronze"], "iron": M["iron"], "cream": M["cream"], "lacquer": M["lacquer_k"]})
    for (x, y, rz) in ((-3.2, -27, 28), (3.4, 4, 205), (-2.6, 28, 15), (15.5, 63.5, 55), (3.2, -12, 160)):
        LM.carriage(LB, x, y, rz)
    for nm, b in list(LB.items()): b.finish(f"Carriage_{nm}", LMM[nm], Cd)

    # ---- banners (emerald / crimson, gold border + emblem) from the upper floors
    for k, y in enumerate(range(-60, 36, 9)):
        for sx in (-1, 1):
            m = M["banner"] if (k + (sx > 0)) % 2 == 0 else M["banner_red"]
            o = cloth_banner(f"Banner{k}{sx}", Cd, m, (sx * (FX - 0.9), y + 2.0, 15.0), 1.5, 5.5, seed=k * 2 + (sx > 0))
            o.rotation_euler.z = R(90 if sx < 0 else -90)
            B["bronze"].box((sx * (FX - 0.5), y + 2.0, 15.05), (1.0, 0.06, 0.06))
    for k, uu in enumerate((4.5, 9.5, 18.5, 23.5)):                       # restaurant banners (emerald / crimson)
        p = fR.P(uu, 0.55, rgz + 8.2)
        o = cloth_banner(f"RestBanner{k}", Cd, M["banner"] if k % 3 == 0 else M["banner_red"], tuple(p), 1.4, 6.5, seed=60 + k)
        o.rotation_euler.z = R(fR.rz)
        B["bronze"].box(tuple(fR.P(uu, 0.4, rgz + 8.25)), (0.06, 0.9, 0.06), (0, 0, fR.rz))
    for k in range(3):
        for sx in (-1, 1):
            cloth_banner(f"HallBanner{sx}{k}", Cd, M["banner"], (sx * (5 + k * 4.2), 106.2, 16), 2.0, 9.0, seed=40 + k)

    # ---- finish batches
    for nm, b in list(B.items()):
        mm = M.get(nm)
        if mm is None: print("missing mat", nm); mm = M["lime"]
        smooth = nm in ("bronze", "gilt", "brass", "candle", "crystal", "glint", "stormglow")
        b.finish(f"Set_{nm}", mm, Cs if nm in ("lime", "stucco", "stucco2", "rustic", "body", "lime_trim", "copper", "slate") else Cd, smooth=smooth)
    for body, loc, rot, size, mk in UF.TEXTS:
        cu = bpy.data.curves.new("Sign", "FONT"); cu.body = body; cu.size = size; cu.extrude = 0.012; cu.align_x = "CENTER"; cu.align_y = "CENTER"
        cu.materials.append(M[mk]); o = bpy.data.objects.new("Sign_" + body[:10], cu); Cd.objects.link(o)
        o.location = loc; o.rotation_euler = rot

    # ---- crowd: real cast, instanced pose variants (arms down / at sides)
    if cw is not None:
        ex = ["crowd_a", "crowd_b", "crowd_c", "crowd_d", "pedestrian", "merchant"]
        def walker(x, y, rz):
            cw.place(Cx, rng.choice(ex), (x, y, 0.16 if abs(x) > ROAD else 0.0), rz + rng.uniform(-12, 12), rng.choice(("walk", "walk2")), rng.uniform(0.95, 1.04))
        for k in range(46):                                           # pavements: strolling both ways
            sx = rng.choice((-1, 1)); y = rng.uniform(-62, 38); x = sx * rng.uniform(ROAD + 0.6, FX - 0.9)
            walker(x, y, 90 if rng.random() < 0.5 else -90)
        for k in range(12):                                           # window-shoppers facing the displays
            sx = rng.choice((-1, 1)); y = rng.uniform(-50, 36)
            cw.place(Cx, rng.choice(ex), (sx * (FX - 1.1), y, 0.16), 180 if sx < 0 else 0, "window", rng.uniform(0.95, 1.03))
        for k in range(8):                                            # conversation pairs
            sx = rng.choice((-1, 1)); y = rng.uniform(-55, 36); x = sx * rng.uniform(ROAD + 1.0, FX - 1.5)
            cw.place(Cx, rng.choice(ex), (x, y, 0.16), 0, "talk"); cw.place(Cx, rng.choice(ex), (x + 0.9, y + 0.2, 0.16), 180, "stand")
        for k in range(6):                                            # crossing the road
            walker(rng.uniform(-ROAD + 1, ROAD - 1), rng.uniform(-50, 30), rng.choice((0, 180)))
        for k in range(34):                                           # the square: promenade, groups, terrace
            x = rng.uniform(-22, 24); y = rng.uniform(44, 96)
            if math.hypot(x, y - 74) < 7.5: continue
            if rng.random() < 0.6: walker(x, y, rng.uniform(0, 360))
            else: cw.place(Cx, rng.choice(ex), (x, y, 0.0), rng.uniform(0, 360), rng.choice(("stand", "talk", "point")))
        for (p, rz) in diners:
            cw.place(Cx, rng.choice(("crowd_b", "crowd_c", "mara", "merchant")), p, rz, "sit")
        for k in range(6):
            p = fR.P(1.6 + k * (28 - 3.2) / 5, 3.0, 0.0)
            cw.place(Cx, rng.choice(ex), p + fR.U * 0.7, fR.rz + 90, "sit"); cw.place(Cx, rng.choice(ex), p - fR.U * 0.7, fR.rz - 90, "sit")
        for p in (fR.P(3, 1.6, 0), fR.P(17, 2.0, 0)):
            cw.place(Cx, "waiter", p, fR.rz - 90, "stand")
        for (x, y, rz) in ((-7.6, 38, 180), (7.6, 38, 180), (-3, 46, 200)):
            cw.place(Cx, "officer", (x, y, 0.16), rz, "stand")
        for (loc, rz) in UF.SILH:                                     # figures behind near windows
            cw.place(Cx, rng.choice(ex), loc, rz, rng.choice(("stand", "talk")))
        cw.finish()

    # ---- lights
    for i, p in enumerate(lamp_pts):
        d = bpy.data.lights.new(f"Lantern{i:03d}", "POINT"); d.energy = 110; d.color = (1.0, 0.5, 0.16); d.shadow_soft_size = 0.35
        d.use_shadow = False; o = bpy.data.objects.new(d.name, d); Cl.objects.link(o); o.location = p - Vector((0, 0, 0.9))
    for i, (loc, en, col, rad, shd) in enumerate(UF.LIGHTS):
        d = bpy.data.lights.new(f"Int{i:03d}", "POINT"); d.energy = en; d.color = col; d.shadow_soft_size = rad; d.use_shadow = shd
        o = bpy.data.objects.new(d.name, d); Cl.objects.link(o); o.location = loc
    for k, uu in enumerate((4.5, 9.5, 14.0, 18.5, 23.5)):                   # warm facade uplights from the restaurant cornice
        d = bpy.data.lights.new(f"Uplight{k}", "SPOT"); d.energy = 600; d.color = (1.0, 0.6, 0.3); d.spot_size = R(50); d.spot_blend = 0.8
        d.use_shadow = False; d.shadow_soft_size = 0.3
        o = bpy.data.objects.new(d.name, d); Cl.objects.link(o); o.location = fR.P(uu, 1.2, rgz + 0.5)
        o.rotation_euler = (fR.P(uu, 0.0, rgz + 14) - o.location).to_track_quat("-Z", "Y").to_euler()
    def sun(name, en, col, rot, sh=False):
        d = bpy.data.lights.new(name, "SUN"); d.energy = en; d.color = col; d.angle = R(2); d.use_shadow = sh
        o = bpy.data.objects.new(name, d); Cl.objects.link(o); o.rotation_euler = rot
    sun("DuskKey", float(os.environ.get("KEY", "0.07" if os.environ.get("TOON") == "1" else "0.16")), (0.5, 0.48, 1.0), (R(62), 0, R(205)), False)   # cool violet sky light
    sun("SkyFill", float(os.environ.get("FILL", "0.07")), (0.4, 0.45, 0.9), (R(-25), 0, R(30)))
    sun("WarmBounce", 0.08, (1.0, 0.55, 0.3), (R(180), 0, 0))                # street-lamp bounce from below
    fog(Cl, "StreetHaze", (0, 20, 14), (80, 220, 32), float(os.environ.get("HAZE", "0.004")), (0.5, 0.48, 0.8))

    # ---- cameras
    def cam(name, loc, tgt, lens):
        cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_end = 1500; cd.clip_start = 0.1
        o = bpy.data.objects.new(name, cd); sc.collection.objects.link(o); o.location = loc
        o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o
    for k, (loc, tgt, lens) in CAM.items(): cam("CAM_" + k, loc, tgt, lens)
    sc.camera = bpy.data.objects["CAM_310"]
    return sc


def cull(sc, cam):
    """per-shot visibility: hide instanced crowd/lanterns and point lights outside the camera frustum (render cost)"""
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update()
    n = 0
    for o in sc.objects:
        if not ((o.type == "EMPTY" and o.instance_collection) or (o.type == "LIGHT" and o.data.type == "POINT")):
            continue
        p = world_to_camera_view(sc, cam, o.location)
        d = (o.location - cam.location).length
        vis = p.z > -1.0 and -0.35 < p.x < 1.35 and -0.6 < p.y < 1.6 and d < (90 if o.type == "LIGHT" else 160)
        if o.type == "LIGHT" and d < 7: vis = True
        o.hide_render = not vis; n += (not vis)
    lam = sorted((o for o in sc.objects if o.type == "LIGHT" and o.data.type == "POINT" and not o.hide_render),
                 key=lambda o: (o.location - cam.location).length)
    ns = int(os.environ.get("NSHADOW", "10"))
    for i, o in enumerate(lam): o.data.use_shadow = i < ns and o.name.startswith("Lantern")
    print("CULLED", cam.name, n, "shadowed", ns)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    which = a[0] if a and not a[0].startswith("--") else "all"
    pct = int(a[a.index("--pct") + 1]) if "--pct" in a else 100
    t0 = time.time(); sc = build(); print("BUILD", round(time.time() - t0, 1), flush=True)
    sc.render.resolution_percentage = pct
    if "--save" in a: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "upper_street.blend"), compress=True)
    if which != "none":
        os.makedirs(OUT, exist_ok=True)
        for s in (("310", "460") if which == "all" else which.split(",")):
            sc.camera = bpy.data.objects["CAM_" + s]; cull(sc, sc.camera)
            sc.render.image_settings.file_format = "PNG"
            sc.render.filepath = os.path.join(OUT, f"upper_street_{s}.png")
            t = time.time(); bpy.ops.render.render(write_still=True); print("RENDER", s, round(time.time() - t, 1), "s", flush=True)
