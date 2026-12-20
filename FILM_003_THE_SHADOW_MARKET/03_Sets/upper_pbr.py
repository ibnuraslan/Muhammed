"""VEYR — Upper City physically-based set materials + "real 3D" render setup (director update: true 3D look, no paint
filter).  Procedural textured materials (no downloads): triplanar dressed-stone blocks with mortar + bump, limestone
plaster, rusticated stone, wet cobbles with puddle mask, flagstones, painted timber, lacquer, brass/bronze/iron,
verdigris copper, slate, banner cloth.  real3d(sc) bypasses the studio Kuwahara paint filter (keeps a soft bloom), adds
a gentle colour grade and turns on EEVEE fast GI (bounce light + AO).
"""
import bpy
from upper_lantern import NT


def _coords(t):
    tc = t.n("ShaderNodeTexCoord"); geo = t.n("ShaderNodeNewGeometry")
    sx = t.n("ShaderNodeSeparateXYZ"); t.l(tc.outputs["Object"], sx.inputs[0])
    sn = t.n("ShaderNodeSeparateXYZ"); t.l(geo.outputs["Normal"], sn.inputs[0])
    return tc, geo, sx, sn


def _tri(t, sx, sn, scale):
    """2D (u, v) for vertical walls (picks x or y by normal) and floors -> combined vector"""
    ax = t.math("ABSOLUTE", sn.outputs["X"]); az = t.math("ABSOLUTE", sn.outputs["Z"])
    wall_u = t.n("ShaderNodeMix", data_type="FLOAT"); t.l(t.smooth(ax, 0.4, 0.6), wall_u.inputs["Factor"])
    t.l(sx.outputs["X"], wall_u.inputs[2]); t.l(sx.outputs["Y"], wall_u.inputs[3])
    u = t.n("ShaderNodeMix", data_type="FLOAT"); t.l(t.smooth(az, 0.6, 0.8), u.inputs["Factor"])
    t.l(wall_u.outputs[0], u.inputs[2]); t.l(sx.outputs["X"], u.inputs[3])
    v = t.n("ShaderNodeMix", data_type="FLOAT"); t.l(t.smooth(az, 0.6, 0.8), v.inputs["Factor"])
    t.l(sx.outputs["Z"], v.inputs[2]); t.l(sx.outputs["Y"], v.inputs[3])
    c = t.n("ShaderNodeCombineXYZ"); t.l(t.math("MULTIPLY", u.outputs[0], scale), c.inputs[0]); t.l(t.math("MULTIPLY", v.outputs[0], scale), c.inputs[1])
    return c.outputs[0]


def stone(name, col, mortar=(0.18, 0.16, 0.15), brick=(1.2, 0.5), rough=0.75, var=0.15, bump=0.6, dirt=0.25):
    """dressed stone blocks / bricks: per-block tone, mortar joints, chips, dirt streaks running down, bump"""
    m = bpy.data.materials.new(name); t = NT(m)
    out = t.n("ShaderNodeOutputMaterial"); b = t.n("ShaderNodeBsdfPrincipled")
    tc, geo, sx, sn = _coords(t)
    uv = _tri(t, sx, sn, 1.0)
    br = t.n("ShaderNodeTexBrick", offset=0.5, squash=1.0)
    br.inputs["Scale"].default_value = 1.0; br.inputs["Brick Width"].default_value = brick[0]; br.inputs["Row Height"].default_value = brick[1]
    br.inputs["Mortar Size"].default_value = 0.012; br.inputs["Mortar Smooth"].default_value = 0.3; br.inputs["Bias"].default_value = 0.0
    br.inputs["Color1"].default_value = (1, 1, 1, 1); br.inputs["Color2"].default_value = (1 - var, 1 - var, 1 - var, 1)
    br.inputs["Mortar"].default_value = (*mortar, 1)
    t.l(uv, br.inputs["Vector"])
    nz = t.n("ShaderNodeTexNoise", i_Scale=7.0, i_Detail=8.0, i_Roughness=0.6); t.l(tc.outputs["Object"], nz.inputs["Vector"])
    st = t.n("ShaderNodeMapping"); st.inputs["Scale"].default_value = (3.0, 3.0, 0.25); t.l(tc.outputs["Object"], st.inputs[0])
    streak = t.n("ShaderNodeTexNoise", i_Scale=2.0, i_Detail=3.0); t.l(st.outputs[0], streak.inputs["Vector"])
    base = t.n("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); base.inputs["Factor"].default_value = 1.0
    base.inputs["A"].default_value = (*col, 1); t.l(br.outputs["Color"], base.inputs["B"])
    d = t.n("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
    t.l(t.math("MULTIPLY", t.smooth(streak.outputs["Fac"], 0.45, 0.7), dirt), d.inputs["Factor"])
    t.l(base.outputs["Result"], d.inputs["A"]); d.inputs["B"].default_value = (0.35, 0.3, 0.3, 1)
    g = t.n("ShaderNodeMix", data_type="RGBA", blend_type="OVERLAY"); g.inputs["Factor"].default_value = 0.25
    t.l(d.outputs["Result"], g.inputs["A"]); t.l(nz.outputs["Color"], g.inputs["B"])
    t.l(g.outputs["Result"], b.inputs["Base Color"])
    t.l(t.math("ADD", rough - 0.1, t.math("MULTIPLY", nz.outputs["Fac"], 0.2)), b.inputs["Roughness"])
    bp = t.n("ShaderNodeBump", i_Strength=bump, i_Distance=0.02)
    t.l(t.math("ADD", br.outputs["Fac"], t.math("MULTIPLY", nz.outputs["Fac"], 0.15)), bp.inputs["Height"])
    t.l(t.math("SUBTRACT", 1.0, br.outputs["Fac"]), bp.inputs["Height"])
    t.l(bp.outputs[0], b.inputs["Normal"]); t.l(b.outputs[0], out.inputs[0]); return m


def plaster(name, col, rough=0.8, bump=0.25):
    m = bpy.data.materials.new(name); t = NT(m)
    out = t.n("ShaderNodeOutputMaterial"); b = t.n("ShaderNodeBsdfPrincipled"); tc, geo, sx, sn = _coords(t)
    nz = t.n("ShaderNodeTexNoise", i_Scale=3.0, i_Detail=10.0, i_Roughness=0.65); t.l(tc.outputs["Object"], nz.inputs["Vector"])
    fine = t.n("ShaderNodeTexNoise", i_Scale=60.0, i_Detail=4.0); t.l(tc.outputs["Object"], fine.inputs["Vector"])
    st = t.n("ShaderNodeMapping"); st.inputs["Scale"].default_value = (4.0, 4.0, 0.2); t.l(tc.outputs["Object"], st.inputs[0])
    streak = t.n("ShaderNodeTexNoise", i_Scale=2.0, i_Detail=3.0); t.l(st.outputs[0], streak.inputs["Vector"])
    c = t.n("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); t.l(t.math("MULTIPLY", t.smooth(streak.outputs["Fac"], 0.5, 0.75), 0.3), c.inputs["Factor"])
    c.inputs["A"].default_value = (*col, 1); c.inputs["B"].default_value = (0.5, 0.45, 0.45, 1)
    g = t.n("ShaderNodeMix", data_type="RGBA", blend_type="OVERLAY"); g.inputs["Factor"].default_value = 0.2
    t.l(c.outputs["Result"], g.inputs["A"]); t.l(nz.outputs["Color"], g.inputs["B"]); t.l(g.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    bp = t.n("ShaderNodeBump", i_Strength=bump, i_Distance=0.01); t.l(fine.outputs["Fac"], bp.inputs["Height"]); t.l(bp.outputs[0], b.inputs["Normal"])
    t.l(b.outputs[0], out.inputs[0]); return m


def cobbles(name, col=(0.16, 0.15, 0.17), scale=3.2, wet=0.6):
    """wet setts: voronoi stones (rounded via distance), dark wet joints, low-roughness puddle mask (mirror patches)"""
    m = bpy.data.materials.new(name); t = NT(m)
    out = t.n("ShaderNodeOutputMaterial"); b = t.n("ShaderNodeBsdfPrincipled"); tc, geo, sx, sn = _coords(t)
    mp = t.n("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale * 1.4, scale); t.l(tc.outputs["Object"], mp.inputs[0])
    vo = t.n("ShaderNodeTexVoronoi", feature="F1", i_Randomness=0.85); t.l(mp.outputs[0], vo.inputs["Vector"])
    ve = t.n("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE", i_Randomness=0.85); t.l(mp.outputs[0], ve.inputs["Vector"])
    edge = t.smooth(ve.outputs["Distance"], 0.02, 0.12)                          # 0 in joints, 1 on stone
    pud = t.n("ShaderNodeTexNoise", i_Scale=0.35, i_Detail=4.0, i_Roughness=0.55); t.l(tc.outputs["Object"], pud.inputs["Vector"])
    pm = t.smooth(pud.outputs["Fac"], 0.5, 0.56)                                 # puddles
    tone = t.n("ShaderNodeMix", data_type="RGBA"); t.l(vo.outputs["Color"], tone.inputs["Factor"])
    tone.inputs["A"].default_value = (*col, 1); tone.inputs["B"].default_value = (col[0] * 1.6, col[1] * 1.5, col[2] * 1.45, 1)
    j = t.n("ShaderNodeMix", data_type="RGBA"); t.l(edge, j.inputs["Factor"]); j.inputs["A"].default_value = (0.03, 0.03, 0.035, 1)
    t.l(tone.outputs["Result"], j.inputs["B"])
    w = t.n("ShaderNodeMix", data_type="RGBA"); t.l(t.math("MULTIPLY", pm, 0.85), w.inputs["Factor"]); t.l(j.outputs["Result"], w.inputs["A"])
    w.inputs["B"].default_value = (0.02, 0.02, 0.025, 1); t.l(w.outputs["Result"], b.inputs["Base Color"])
    r = t.math("ADD", t.math("MULTIPLY", t.math("SUBTRACT", 1.0, edge), -0.25), 0.45 - wet * 0.25)
    t.l(t.math("MAXIMUM", t.math("MULTIPLY", r, t.math("SUBTRACT", 1.0, pm)), 0.02), b.inputs["Roughness"])
    bp = t.n("ShaderNodeBump", i_Strength=0.9, i_Distance=0.04)
    t.l(t.math("MULTIPLY", t.math("POWER", edge, 0.5), t.math("SUBTRACT", 1.0, pm)), bp.inputs["Height"]); t.l(bp.outputs[0], b.inputs["Normal"])
    t.l(b.outputs[0], out.inputs[0]); return m


def paint(name, col, rough=0.45, metal=0.0, clear=0.0, bump=0.08):
    m = bpy.data.materials.new(name); t = NT(m)
    out = t.n("ShaderNodeOutputMaterial"); b = t.n("ShaderNodeBsdfPrincipled"); tc, geo, sx, sn = _coords(t)
    nz = t.n("ShaderNodeTexNoise", i_Scale=25.0, i_Detail=6.0); t.l(tc.outputs["Object"], nz.inputs["Vector"])
    g = t.n("ShaderNodeMix", data_type="RGBA", blend_type="OVERLAY"); g.inputs["Factor"].default_value = 0.12
    g.inputs["A"].default_value = (*col, 1); t.l(nz.outputs["Color"], g.inputs["B"]); t.l(g.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = metal
    t.l(t.math("ADD", rough - 0.05, t.math("MULTIPLY", nz.outputs["Fac"], 0.1)), b.inputs["Roughness"])
    try: b.inputs["Coat Weight"].default_value = clear
    except Exception: pass
    bp = t.n("ShaderNodeBump", i_Strength=bump, i_Distance=0.005); t.l(nz.outputs["Fac"], bp.inputs["Height"]); t.l(bp.outputs[0], b.inputs["Normal"])
    t.l(b.outputs[0], out.inputs[0]); return m


def copper(name):
    """aged copper roof: verdigris green with darker bronze showing in streaks, standing seams via wave bump"""
    m = bpy.data.materials.new(name); t = NT(m)
    out = t.n("ShaderNodeOutputMaterial"); b = t.n("ShaderNodeBsdfPrincipled"); tc, geo, sx, sn = _coords(t)
    nz = t.n("ShaderNodeTexNoise", i_Scale=4.0, i_Detail=8.0, i_Roughness=0.6); t.l(tc.outputs["Object"], nz.inputs["Vector"])
    col = t.ramp(nz.outputs["Fac"], [(0.35, (0.12, 0.08, 0.05)), (0.5, (0.16, 0.32, 0.26)), (0.7, (0.3, 0.5, 0.42))])
    t.l(col, b.inputs["Base Color"])
    t.l(t.math("SUBTRACT", 1.0, t.math("MULTIPLY", t.smooth(nz.outputs["Fac"], 0.5, 0.35), 0.6)), b.inputs["Metallic"])
    b.inputs["Roughness"].default_value = 0.55
    wv = t.n("ShaderNodeTexWave", wave_type="BANDS", i_Scale=1.6); t.l(tc.outputs["Object"], wv.inputs["Vector"])
    bp = t.n("ShaderNodeBump", i_Strength=0.4, i_Distance=0.02); t.l(wv.outputs["Fac"], bp.inputs["Height"]); t.l(bp.outputs[0], b.inputs["Normal"])
    t.l(b.outputs[0], out.inputs[0]); return m


def real3d(sc, kuwahara=False, grade=True):
    """drop the paint filter from the studio compositor (keep bloom), add a gentle filmic grade, fast GI on"""
    tree = getattr(sc, "compositing_node_group", None) or (sc.node_tree if sc.use_nodes else None)
    if tree and not kuwahara:
        rl = next((n for n in tree.nodes if n.type == "R_LAYERS"), None)
        glare = next((n for n in tree.nodes if n.type == "GLARE"), None)
        for n in list(tree.nodes):
            if n.type == "KUWAHARA" or (n.type == "MIX" and n.bl_idname == "ShaderNodeMix"):
                tree.nodes.remove(n)
        if rl and glare:
            src = rl.outputs["Image"]
            if grade:
                cb = tree.nodes.new("CompositorNodeColorBalance")
                cols = [i for i in cb.inputs if i.type == "RGBA" and i.name not in ("Image",)]
                vals = {"Lift": (0.985, 0.99, 1.02, 1), "Gamma": (1.0, 0.99, 1.0, 1), "Gain": (1.03, 1.0, 0.96, 1)}
                for i in cols:
                    if i.name in vals:
                        try: i.default_value = vals[i.name]
                        except Exception as ex: print("grade", i.name, ex)
                tree.links.new(src, cb.inputs["Image"] if "Image" in cb.inputs else cb.inputs[1]); src = cb.outputs[0]
            tree.links.new(src, glare.inputs[0])
            print("REAL3D compositor: Kuwahara bypassed")
    e = sc.eevee
    for k, v in (("use_fast_gi", True), ("fast_gi_method", "GLOBAL_ILLUMINATION"), ("fast_gi_distance", 4.0), ("fast_gi_ray_count", 2),
                 ("fast_gi_step_count", 8), ("fast_gi_resolution", "4"), ("shadow_resolution_scale", 0.5), ("use_shadows", True)):
        try: setattr(e, k, v)
        except Exception as ex: print("eevee", k, ex)
