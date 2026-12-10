# SneezeSpine v001 stage B part 2b (exec'd by 02_animate.py after 02b_fx, before 02c_camera): THE X-RAY.
# Director round 3: no spine macros without her. The anatomy island (rupture, red nerve, cage, screws, rod, blue nerve) is moved
# INSIDE Nora at real scale (1/3 of the island), riding her lumbar spine (Child Of spine04), and a soft x-ray window opens in her
# skin / clothes (and in the OR drape and table pad) around it: she stays in frame, the spine shows through her back.
XR_OBJS = [o for o in O if o.name.startswith("SP_") and o.type in ('MESH', 'CURVE') and o.name != "SP_Dome" and o.parent is None]
bpy.ops.object.empty_add(location=(0, 0, 0)); XROOT = bpy.context.active_object; XROOT.name = "SP_XRayRoot"
for o in XR_OBJS:
    o.parent = XROOT; o.matrix_parent_inverse = Matrix.Identity(4)

def _centre(o):
    vs = [v.co for v in o.data.vertices]; return sum(vs, Vector()) / len(vs)
FR = JOLT + 30
fs(FR)
up_i = (_centre(O["SP_L01"]) - _centre(O["SP_Sacrum"])).normalized()
po_i = (PO45 - up_i * PO45.dot(up_i)).normalized(); la_i = po_i.cross(up_i)
up_n = (Wh(NORA, "spine02") - Wh(NORA, "spine05")).normalized()
po_n = -fwdb; po_n = (po_n - up_n * po_n.dot(up_n)).normalized(); la_n = po_n.cross(up_n)
Bi = Matrix((la_i, po_i, up_i)).transposed(); Bn = Matrix((la_n, po_n, up_n)).transposed()
R3 = Bn @ Bi.transposed()
LUMB0 = BACKP + fwdb * 0.095                       # the L4-L5 disc: about 7 cm in from the skin of her lower back
XS = 1.0 / 3.0
Mdes = Matrix.Translation(LUMB0) @ R3.to_4x4() @ Matrix.Diagonal((XS, XS, XS, 1.0)) @ Matrix.Translation(-C45)
bw = NORA.matrix_world @ NORA.pose.bones["spine04"].matrix
cx = XROOT.constraints.new('CHILD_OF'); cx.target = NORA; cx.subtarget = "spine04"
cx.inverse_matrix = bw.inverted() @ Mdes
XROOT.matrix_world = Matrix.Identity(4)
# the x-ray window centre rides the same bone
bpy.ops.object.empty_add(location=LUMB0); XC = bpy.context.active_object; XC.name = "FX_XRayCentre"
cc = XC.constraints.new('CHILD_OF'); cc.target = NORA; cc.subtarget = "spine04"
cc.inverse_matrix = bw.inverted() @ XC.matrix_world.copy(); XC.matrix_world = Matrix.Identity(4)
def LUMB(f): fs(f); return XC.matrix_world.translation.copy()
def XAX(f):
    """world lateral / posterior / up of the x-rayed spine at frame f"""
    fs(f); m = XROOT.matrix_world.to_3x3()
    return (m @ LA45).normalized(), (m @ po_i).normalized(), (m @ up_i).normalized()
def XPT(p, f): fs(f); return XROOT.matrix_world @ Vector(p)

# x-ray windows: the rupture (living room) and the cage surgery (OR)
XW = [(X1 - 6, X1 + 2, X2 - 16, X2 - 4), (X5, X5 + 6, X6 - 8, X6)]
def in_window(f): return any(a <= f <= d for a, b, c, d in XW)
# only L3..sacrum tell the story; the upper column would leave her body above the lumbar curve -> never shown
UPPER = ("SP_T11", "SP_T12", "SP_L01", "SP_L02", "SP_Disc_T11_T12", "SP_Disc_T12_L01", "SP_Disc_L01_L02", "SP_Disc_L02_L03",
         "SP_Root_T11_L", "SP_Root_T11_R", "SP_Root_T12_L", "SP_Root_T12_R", "SP_Root_L01_L", "SP_Root_L01_R", "SP_Root_L02_L", "SP_Root_L02_R", "SP_Sacrum")   # the sacrum tip leaves her body below the waist

# anatomy visible only while an x-ray window is open (merged with the props' own visibility keys)
for o in XR_OBJS + [o for o in O if o.name.startswith("SP_ScrewHead_")]:
    own = []
    for f in range(1, END + 1):
        hid = False
        if o.animation_data and o.animation_data.action:
            for fc in iter_fcurves(o.animation_data.action):
                if fc.data_path == "hide_render": hid = fc.evaluate(f) > 0.5
        own.append(hid)
    if o.animation_data and o.animation_data.action:
        for fc in list(iter_fcurves(o.animation_data.action)):
            if fc.data_path in ("hide_render", "hide_viewport"): fc.keyframe_points.clear()
    prev = None
    for f in range(1, END + 1):
        show = (not own[f - 1]) and in_window(f) and o.name not in UPPER
        if show != prev:
            vis(o, f, show); prev = show

# the bones and discs read as an x-ray: a faint cool self-glow (they sit inside a lit room now, not on the island)
for mn, col, st in (("M_Bone", (0.85, 0.93, 1.0), 2.2), ("M_Annulus", (0.70, 0.85, 1.0), 1.3), ("M_Nucleus", (0.95, 0.85, 0.45), 0.9), ("M_PEEK", (0.0, 0.90, 0.80), 3.5), ("M_Titanium", (0.90, 0.95, 1.0), 2.5)):
    if mn in bpy.data.materials:
        pb_ = [n for n in bpy.data.materials[mn].node_tree.nodes if n.type == 'BSDF_PRINCIPLED']
        for p_ in pb_:
            if not p_.inputs["Emission Color"].is_linked: p_.inputs["Emission Color"].default_value = (*col, 1)
            if not p_.inputs["Emission Strength"].is_linked: p_.inputs["Emission Strength"].default_value = st

# the x-ray shader: inside a soft sphere round the lumbar spine the surface turns to glass with a cool fresnel rim
XR_KEYS = [(1, 0.0)]
for a, b, c, d in XW: XR_KEYS += [(a, 0.0), (b, 0.94), (c, 0.94), (d, 0.0)]
def xray_material(m, r0=0.13, r1=0.24, tint=(0.55, 0.66, 0.82), rim=1.2):
    if not m or not m.use_nodes or m.get("xray"): return
    nt = m.node_tree; outs = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL']
    if not outs or not outs[0].inputs["Surface"].is_linked: return
    out = outs[0]; src = out.inputs["Surface"].links[0].from_socket
    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.object = XC
    ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = 'LENGTH'; nt.links.new(tc.outputs["Object"], ln.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = r0; mr.inputs["From Max"].default_value = r1
    mr.inputs["To Min"].default_value = 1.0; mr.inputs["To Max"].default_value = 0.0; mr.clamp = True
    nt.links.new(ln.outputs["Value"], mr.inputs["Value"])
    vv = nt.nodes.new("ShaderNodeValue"); vv.name = "XRAY_ON"; vv.outputs[0].default_value = 0.0
    mu = nt.nodes.new("ShaderNodeMath"); mu.operation = 'MULTIPLY'; nt.links.new(mr.outputs["Result"], mu.inputs[0]); nt.links.new(vv.outputs[0], mu.inputs[1])
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.inputs["Color"].default_value = (*tint, 1)   # each layer darkens what is behind it: the bones pop
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.35, 0.75, 1.0, 1); em.inputs["Strength"].default_value = rim
    rim = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(lw.outputs["Facing"], rim.inputs["Fac"])
    nt.links.new(tr.outputs[0], rim.inputs[1]); nt.links.new(em.outputs[0], rim.inputs[2])
    fin = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(mu.outputs[0], fin.inputs["Fac"])
    nt.links.new(src, fin.inputs[1]); nt.links.new(rim.outputs[0], fin.inputs[2]); nt.links.new(fin.outputs[0], out.inputs["Surface"])
    for f, v in XR_KEYS: key_val(vv.outputs[0], f, v)
    if m.name == "Nora.female_casualsuit01":
        # v002: the OR gown wraps her lower back 10-20 cm off the spine -> a wider glass window in the OR only (the tee window is approved)
        for f, a_, b_ in ((1, r0, r1), (X5 - 1, r0, r1), (X5, 0.26, 0.36), (X6 - 1, 0.26, 0.36), (X6, r0, r1)):
            key_val(mr.inputs["From Min"], f, a_); key_val(mr.inputs["From Max"], f, b_)
        for fc in iter_fcurves(nt.animation_data.action):
            if "From M" in fc.data_path or fc.data_path.endswith('inputs[1].default_value') or fc.data_path.endswith('inputs[2].default_value'):
                for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
    m["xray"] = 1
XR_MATS = set()
for ob in O:
    if ob.type == 'MESH' and (ob.parent == NORA or ob.name.startswith("Nora")) or ob.name in ("OR_Drape", "OR_Table", "OR_Pillow"):
        for sl in ob.material_slots:
            if sl.material: XR_MATS.add(sl.material)
for m in XR_MATS:
    if m.name in ("M_Drape", "M_ORPillow"): xray_material(m, 0.24, 0.34, (1.0, 1.0, 1.0), 0.0)        # drape ~20 cm off the spine: clear glass, no milky rim
    elif m.name in ("M_ORPad", "M_Steel"): xray_material(m, 0.24, 0.34, (0.04, 0.06, 0.12), 0.0)    # v002: the table under her goes near-black = the x-ray backdrop
    elif m.name == "Nora.female_casualsuit01": xray_material(m, tint=(0.95, 0.97, 1.0), rim=0.15)
    else: xray_material(m)                                    # her skin carries the x-ray tint
log("xray", len(XR_OBJS), "anatomy objects inside Nora;", len(XR_MATS), "x-ray materials:", sorted(m.name for m in XR_MATS))
