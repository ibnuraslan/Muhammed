"""LAB props: microscope + specimen + micro-tweezers, printer (recoloured) + dispenser + logo, print substrate,
ink line, sand grain, honeycomb. Coordinates in metres. Key numbers are exported in PROPS dict."""
import bpy, math, os
from mathutils import Vector, Matrix
from common import *

PROPS = {}
MIC_LOC = Vector((-0.30, 1.78, 1.04))
PRN_LOC = Vector((0.50, 1.95, 1.04))
BENCH_TOP = 1.04


def clean_bench():
    """Remove the bench model's loose top props where our machines stand (keep shelves, bottles, pipettes)."""
    kill = ("Cube_0", "Cube_1", "Cube_2", "Circle.004", "Circle.013", "BezierCurve_0", "Plane.000", "Plane.004", "Circle.005", "Circle.006", "Icosphere.002")
    for o in list(bpy.data.objects):
        if o.parent and o.parent.name == "Bench" and any(o.name.startswith(k) for k in kill):
            bpy.data.objects.remove(o)


def tube_mesh(name, length, r_out, r_in, segs=48, rings=24, c=None, m_out=None, m_in=None, m_end=None):
    """Hollow open-ended tube along +Z from 0 to length, with wall thickness. Separate material slots
    for outer wall, inner wall and the annular cut ends."""
    import bmesh
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    def ring(r, z):
        return [bm.verts.new((r * math.cos(2 * math.pi * i / segs), r * math.sin(2 * math.pi * i / segs), z)) for i in range(segs)]
    outer = [ring(r_out, length * j / rings) for j in range(rings + 1)]
    inner = [ring(r_in, length * j / rings) for j in range(rings + 1)]
    for j in range(rings):
        for i in range(segs):
            k = (i + 1) % segs
            f = bm.faces.new((outer[j][i], outer[j][k], outer[j + 1][k], outer[j + 1][i])); f.material_index = 0
            f = bm.faces.new((inner[j][k], inner[j][i], inner[j + 1][i], inner[j + 1][k])); f.material_index = 1
    for j, flip in ((0, True), (rings, False)):
        for i in range(segs):
            k = (i + 1) % segs
            vs = (outer[j][i], outer[j][k], inner[j][k], inner[j][i])
            f = bm.faces.new(vs[::-1] if flip else vs); f.material_index = 2
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    (c or bpy.context.scene.collection).objects.link(ob)
    for m in (m_out, m_in, m_end):
        me.materials.append(m)
    return ob


def tube_materials():
    amber = mat("TubeAmber", srgb("#C8641E"), rough=0.22, spec=0.7, sss=0.3, coat=0.6)
    b = amber.node_tree.nodes["Principled BSDF"]
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.45, 0.2)
    inner = mat("TubeInner", srgb("#E0832E"), rough=0.18, spec=0.8, emit=srgb("#FF9A3C"), emit_str=0.6, coat=0.4)
    end = mat("TubeEnd", srgb("#7A3410"), rough=0.35, spec=0.6)
    if not inner.get("banded"):
        inner["banded"] = 1
        N = inner.node_tree.nodes; Lk = inner.node_tree.links; b = N["Principled BSDF"]
        tc = N.new("ShaderNodeTexCoord"); wv = N.new("ShaderNodeTexWave"); wv.wave_type = 'RINGS'; wv.rings_direction = 'Z'
        wv.inputs["Scale"].default_value = 1.0; wv.inputs["Distortion"].default_value = 0.0
        sc = N.new("ShaderNodeVectorMath"); sc.operation = 'MULTIPLY'; sc.inputs[1].default_value = (0, 0, 1)
        Lk.new(tc.outputs["Generated"], sc.inputs[0])
        wv2 = N.new("ShaderNodeTexWave"); wv2.wave_type = 'BANDS'; wv2.bands_direction = 'Z'; wv2.inputs["Scale"].default_value = 18.0
        Lk.new(tc.outputs["Generated"], wv2.inputs["Vector"])
        ramp = N.new("ShaderNodeValToRGB"); Lk.new(wv2.outputs["Fac"], ramp.inputs[0])
        ramp.color_ramp.elements[0].color = srgb("#C85A14"); ramp.color_ramp.elements[1].color = srgb("#FFB25A")
        Lk.new(ramp.outputs[0], b.inputs["Base Color"])
        bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.4
        Lk.new(wv2.outputs["Fac"], bp.inputs["Height"]); Lk.new(bp.outputs["Normal"], b.inputs["Normal"])
    return amber, inner, end


def microscope():
    c = coll("MICROSCOPE")
    root, ms = import_glb(os.path.join(ASSETS, "glb", "microscope.glb"), "Microscope", c, size=0.458, loc=MIC_LOC)
    PROPS["mic_root"] = root
    stage_z = MIC_LOC.z + 0.196
    sc = Vector((MIC_LOC.x, MIC_LOC.y + 0.007, stage_z))
    # glass slide
    bpy.ops.mesh.primitive_cube_add(size=1, location=(sc.x, sc.y, stage_z + 0.0006))
    sl = bpy.context.object; sl.name = "Slide"; sl.scale = (0.075, 0.025, 0.0011)
    bpy.ops.object.transform_apply(scale=True)
    bev = sl.modifiers.new("bev", 'BEVEL'); bev.width = 0.0004; bev.segments = 2
    assign(sl, mat("SlideGlass", (0.85, 0.97, 1.0, 1), rough=0.03, transmission=1.0, ior=1.5)); link(sl, c)
    # slide backlight (the condenser lamp) - keyed up for the light-wipe at f343
    lamp = bpy.data.lights.new("StageLamp", 'POINT'); lamp.energy = 0.0; lamp.shadow_soft_size = 0.005; lamp.color = (0.85, 0.95, 1.0)
    lo = bpy.data.objects.new("StageLamp", lamp); lo.location = (sc.x, sc.y, stage_z - 0.01); c.objects.link(lo)
    PROPS["stage_lamp"] = lo
    sl_d = bpy.data.lights.new("StageKey", 'AREA'); sl_d.energy = 1.6; sl_d.size = 0.025; sl_d.color = (1, 0.95, 0.88)
    sk = bpy.data.objects.new("StageKey", sl_d); sk.location = (sc.x + 0.05, sc.y - 0.07, stage_z + 0.035); c.objects.link(sk)
    sk.rotation_euler = (sc - sk.location).to_track_quat('-Z', 'Y').to_euler()
    sr_d = bpy.data.lights.new("StageRim", 'AREA'); sr_d.energy = 0.8; sr_d.size = 0.02; sr_d.color = (0.55, 0.9, 1.0)
    sr = bpy.data.objects.new("StageRim", sr_d); sr.location = (sc.x - 0.05, sc.y + 0.05, stage_z + 0.03); c.objects.link(sr)
    sr.rotation_euler = (sc - sr.location).to_track_quat('-Z', 'Y').to_euler()
    PROPS["stage"] = sc + Vector((0, 0, 0.0012))
    PROPS["eyepiece"] = MIC_LOC + Vector((0, -0.135, 0.452))
    return root


def mosquito(c, name, length, loc, rotz=0.0, keep_proboscis=False):
    """Deduped, decimated striped mosquito. Its own proboscis is removed (we add a separate tube).
    Model axes: head at -Y, up +Z; proboscis runs head (y=-.3,z=.25) -> tip (y=-.5,z=.11) in unit model space."""
    root, ms = import_glb(os.path.join(ASSETS, "glb", "mosquito_hi.glb"), name, c, size=1.0, axis=1, decimate=0.35)
    seen = {}
    for o in ms:
        mn, mx = bbox([o])
        k = tuple(round(v, 2) for v in tuple(mn) + tuple(mx))
        if k in seen:
            a = seen[k]
            if len(o.data.vertices) > len(a.data.vertices):
                bpy.data.objects.remove(a); seen[k] = o
            else:
                bpy.data.objects.remove(o)
        else:
            seen[k] = o
    ms = list(seen.values())
    body = mat("MosBody", srgb("#3A2414"), rough=0.3, spec=0.6, coat=0.5, sss=0.1)
    stripe = mat("MosStripe", srgb("#F2E6D0"), rough=0.35, spec=0.5)
    wing = mat("MosWing", srgb("#BFF2FF"), rough=0.1, spec=0.8, transmission=0.85, ior=1.4, coat=0.3)
    leg = mat("MosLeg", srgb("#2A1A10"), rough=0.35, spec=0.5)
    keep = []
    for o in ms:
        mn, mx = bbox([o])
        sx = mx.x - mn.x
        if not keep_proboscis and mx.x - mn.x < 0.01 and mn.y < -0.45:
            bpy.data.objects.remove(o); continue
        if (mx.z - mn.z) < 0.09 and sx > 0.5 and mn.z > 0.25:
            PROPS.setdefault(name + "_wings", []).append(o)
        keep.append(o)
    nt = body.node_tree; N = nt.nodes; L = nt.links
    b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sep.inputs[0])
    wave = N.new("ShaderNodeTexWave"); wave.wave_type = 'BANDS'; wave.bands_direction = 'Y'
    wave.inputs["Scale"].default_value = 3.0; L.new(tc.outputs["Generated"], wave.inputs["Vector"])
    ramp = N.new("ShaderNodeValToRGB"); L.new(wave.outputs["Fac"], ramp.inputs[0])
    ramp.color_ramp.elements[0].position = 0.78; ramp.color_ramp.elements[0].color = srgb("#3A2414")
    ramp.color_ramp.elements[1].position = 0.82; ramp.color_ramp.elements[1].color = srgb("#EADCC4")
    L.new(ramp.outputs[0], b.inputs["Base Color"])
    s = length
    root.scale = (s, s, s)
    root.location = loc
    root.rotation_euler.z = rotz
    bpy.context.view_layer.update()
    # proboscis axis in world space
    M = root.matrix_world
    PROPS[name + "_pb_base"] = M @ Vector((0, -0.30, 0.25))
    PROPS[name + "_pb_tip"] = M @ Vector((0, -0.50, 0.11))
    return root, keep


def place_tube_between(ob, a, b, length):
    d = (b - a).normalized()
    q = Vector((0, 0, 1)).rotation_difference(d)
    ob.matrix_world = Matrix.Translation(a) @ q.to_matrix().to_4x4()


def specimen():
    """Dead mosquito specimen on the slide + its tube (separate object), + stand-mounted micro-tweezers."""
    c = coll("SPECIMEN")
    st = PROPS["stage"]
    root, ms = mosquito(c, "Specimen", 0.012, st + Vector((-0.002, 0.0, 0.0)), rotz=math.radians(90))
    a, b = PROPS["Specimen_pb_base"], PROPS["Specimen_pb_tip"]
    L = (b - a).length
    amber, inner, end = tube_materials()
    t = tube_mesh("SpecTube", L, 0.00009, 0.00005, segs=24, rings=6, c=c, m_out=amber, m_in=inner, m_end=end)
    place_tube_between(t, a, b, L)
    PROPS["spec_tube"] = t
    PROPS["spec_tube_a"] = a; PROPS["spec_tube_b"] = b
    return root


def printer():
    c = coll("PRINTER")
    root, ms = import_glb(os.path.join(ASSETS, "glb", "printer.glb"), "Printer", c, size=0.45, loc=PRN_LOC)
    orange = mat("PrinterOrange", srgb("#F07A1A"), rough=0.28, spec=0.6, coat=0.5)
    dark = mat("PrinterDark", srgb("#1E2A33"), rough=0.35, spec=0.5)
    for o in ms:
        for i, m in enumerate(o.data.materials):
            if m and m.name.startswith("Black_base") and "table" not in m.name:
                o.data.materials[i] = orange
            elif m and m.name.startswith("Black_resin"):
                o.data.materials[i] = dark
            elif m and "table" in m.name:
                o.data.materials[i] = mat("BedTeal", srgb("#127C8C"), rough=0.12, spec=0.7, coat=0.6)
    # the moving head group (carriage on the top X rail)
    head = bpy.data.objects.new("PrintHead", None); c.objects.link(head)
    hx = Vector((PRN_LOC.x, PRN_LOC.y + 0.05, PRN_LOC.z + 0.38))
    head.location = hx
    for o in ms:
        mn, mx = bbox([o]); cc = (mn + mx) / 2
        if abs(cc.x - PRN_LOC.x) < 0.03 and cc.z > PRN_LOC.z + 0.34 and cc.y > PRN_LOC.y + 0.015 and (mx.x - mn.x) < 0.06:
            mw = o.matrix_world.copy(); o.parent = head; o.matrix_parent_inverse = head.matrix_world.inverted(); o.matrix_world = mw
    PROPS["head"] = head
    # dispenser: syringe barrel (cartridge) + blue luer hub + steel blunt needle, hanging in front of the carriage
    cx, cy = hx.x, PRN_LOC.y + 0.05
    z_top, z_hub = PRN_LOC.z + 0.352, PRN_LOC.z + 0.215
    barrel_m = mat("Barrel", (0.95, 0.98, 1.0, 1), rough=0.02, transmission=1.0, ior=1.3)
    ink_m = mat("Ink", srgb("#FF6A10"), rough=0.15, spec=0.7, emit=srgb("#FF6A10"), emit_str=0.6, coat=0.5)
    hub_m = mat("LuerHub", srgb("#1E6BFF"), rough=0.25, spec=0.6, transmission=0.3)
    disp = bpy.data.objects.new("Dispenser", None); c.objects.link(disp); disp.location = (cx, cy, z_hub)
    def cyl(name, r, z0, z1, m, verts=48):
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=z1 - z0, location=(cx, cy, (z0 + z1) / 2))
        o = bpy.context.object; o.name = name; assign(o, m); link(o, c)
        bpy.ops.object.shade_smooth()
        bv = o.modifiers.new("bev", 'BEVEL'); bv.width = min(r * 0.15, 0.0015); bv.segments = 2
        o.parent = disp; o.matrix_parent_inverse = disp.matrix_world.inverted()
        return o
    cyl("Barrel", 0.0115, z_hub + 0.012, z_top, barrel_m)
    ink = cyl("BarrelInk", 0.0105, z_hub + 0.014, z_hub + 0.11, ink_m)
    PROPS["barrel_ink"] = ink
    plunger = cyl("Plunger", 0.0104, z_hub + 0.11, z_hub + 0.125, mat("PlungerRubber", srgb("#2B2F36"), rough=0.5))
    PROPS["plunger"] = plunger
    cyl("PlungerRod", 0.004, z_hub + 0.125, z_top, mat("PlungerRod", (0.9, 0.9, 0.92, 1), rough=0.3))
    cyl("BarrelTaper", 0.006, z_hub + 0.004, z_hub + 0.012, barrel_m)
    cyl("LuerHub", 0.0042, z_hub - 0.012, z_hub + 0.004, hub_m, 8)
    needle_len = 0.032
    cyl("Needle", 0.00045, z_hub - 0.012 - needle_len, z_hub - 0.012, mat("Steel", (0.8, 0.82, 0.85, 1), rough=0.18, metal=1.0), 32)
    tip_z = z_hub - 0.012 - needle_len
    # mosquito tube nozzle on the needle tip (resin-coated) + the resin bead at the joint
    amber, inner, end = tube_materials()
    tube_len = 0.0045
    t = tube_mesh("NozzleTube", tube_len, 0.00012, 0.00006, segs=32, rings=8, c=c, m_out=amber, m_in=inner, m_end=end)
    t.matrix_world = Matrix.Translation((cx, cy, tip_z)) @ Matrix.Rotation(math.pi, 4, 'X')
    t.parent = disp; t.matrix_parent_inverse = disp.matrix_world.inverted()
    resin = mat("Resin", srgb("#FFB347"), rough=0.05, spec=0.8, transmission=0.6, ior=1.5, coat=1.0)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0007, location=(cx, cy, tip_z - 0.0002), segments=32, ring_count=16)
    bead = bpy.context.object; bead.name = "ResinBead"; bead.scale = (1, 1, 0.8); assign(bead, resin); link(bead, c)
    bpy.ops.object.shade_smooth()
    bead.parent = disp; bead.matrix_parent_inverse = disp.matrix_world.inverted()
    PROPS["disp"] = disp
    PROPS["nozzle_tip"] = Vector((cx, cy, tip_z - tube_len))
    PROPS["needle_tip"] = Vector((cx, cy, tip_z))
    PROPS["hub"] = Vector((cx, cy, z_hub))
    # print substrate: teal glass plate on an aluminium riser block on the bed
    sub_top = tip_z - tube_len - 0.00015
    bed_z = PRN_LOC.z + 0.13
    bpy.ops.mesh.primitive_cube_add(size=1, location=(cx, cy, (bed_z + sub_top - 0.003) / 2))
    rb = bpy.context.object; rb.name = "Riser"; rb.scale = (0.06, 0.05, sub_top - 0.003 - bed_z)
    bpy.ops.object.transform_apply(scale=True); bv = rb.modifiers.new("bev", 'BEVEL'); bv.width = 0.002; bv.segments = 3
    assign(rb, mat("Alu", (0.75, 0.78, 0.82, 1), rough=0.3, metal=1.0)); link(rb, c)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(cx, cy, sub_top - 0.0015))
    gp = bpy.context.object; gp.name = "Substrate"; gp.scale = (0.07, 0.055, 0.003)
    bpy.ops.object.transform_apply(scale=True); bv = gp.modifiers.new("bev", 'BEVEL'); bv.width = 0.0006; bv.segments = 2
    assign(gp, mat("SubstrateGlass", srgb("#0B6F86"), rough=0.12, spec=0.6, coat=0.5)); link(gp, c)
    PROPS["sub_top"] = sub_top
    # DA KRAS FILMS logo plate on the printer's top crossbar front (dark plate + white logo)
    logo_img = bpy.data.images.load(os.path.join(BRAND, "DaKrasFilms_logo_white.png"), check_existing=True)
    lw, lh = 0.19, 0.19 * 414 / 967
    bpy.ops.mesh.primitive_plane_add(size=1, location=(PRN_LOC.x, PRN_LOC.y - 0.0195, PRN_LOC.z + 0.405), rotation=(math.radians(90), 0, 0))
    lp = bpy.context.object; lp.name = "LogoPlate"; lp.scale = (lw + 0.016, lh + 0.008, 1)
    assign(lp, mat("LogoPlateMat", srgb("#0B3C5A"), rough=0.25, spec=0.6, coat=0.6)); link(lp, c)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(PRN_LOC.x, PRN_LOC.y - 0.0205, PRN_LOC.z + 0.405), rotation=(math.radians(90), 0, 0))
    lg = bpy.context.object; lg.name = "Logo"; lg.scale = (lw, lh, 1)
    m = bpy.data.materials.new("LogoMat"); m.use_nodes = True; N = m.node_tree.nodes; Lk = m.node_tree.links
    b = N["Principled BSDF"]; tx = N.new("ShaderNodeTexImage"); tx.image = logo_img
    Lk.new(tx.outputs["Color"], b.inputs["Base Color"]); Lk.new(tx.outputs["Alpha"], b.inputs["Alpha"])
    Lk.new(tx.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 0.6
    b.inputs["Roughness"].default_value = 0.3
    assign(lg, m); link(lg, c)
    PROPS["logo"] = lg
    return root


if __name__ == "__main__":
    pass
