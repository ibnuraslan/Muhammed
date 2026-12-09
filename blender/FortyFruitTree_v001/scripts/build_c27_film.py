# exec'd from build_c27.py after the base tree exists (shares its globals)
PIPE = os.path.join(HERE, "..", "..", "pipeline")
bpy.context.view_layer.update()

# ================================================================== graft site on S1
S1 = SCAF_OBJ["S1"]; s1pts, s1rad, _ = SCAF_PTS["S1"]
GI = 6                                                   # index along S1 polyline (~0.36 m from the trunk)
GP = s1pts[GI].lerp(s1pts[GI + 1], 0.5); GT = (s1pts[GI + 1] - s1pts[GI]).normalized(); GR = (s1rad[GI] + s1rad[GI + 1]) / 2
_n = Vector((0.0, -0.95, -0.12)); GN = (_n - GT * _n.dot(GT)).normalized()          # bud faces the man, tilted up
GS = GT.cross(GN).normalized()
if GS.z < 0: GS = -GS                                                                # section side (camera side in B3)
print("GRAFT", GP, GT, GN, GS, GR)
FRAME_G = Matrix((GT, GS, GN)).transposed()          # columns: tangent, side, normal

def gmat(u, s, nn):  # local graft coords -> world
    return GP + GT * u + GS * s + GN * nn

# S1 bark gets its own material whose coordinates follow S1 (chip pieces copy it seamlessly)
M["bark_s1"] = young_bark("BarkS1", coord_obj=S1)
S1.data.materials[0] = M["bark_s1"]
M["freshcut"] = simple_mat("FreshCut", (0.62, 0.78, 0.38), rough=0.08, sss=0.3, sss_r=(0.3, 0.5, 0.1), coat=1.0)   # wet, glistening
M["phloem"] = simple_mat("Phloem", (0.35, 0.62, 0.12), rough=0.3, coat=0.5)
M["cambium"] = simple_mat("Cambium", (0.3, 0.9, 0.15), rough=0.3, emit=(0.4, 1.0, 0.2), emit_s=1.2)
M["wood"] = simple_mat("Sapwood", (0.62, 0.48, 0.22), rough=0.45)
M["barkcap"] = simple_mat("BarkCap", (0.35, 0.16, 0.08), rough=0.5)
M["glow"] = simple_mat("GlowThread", (0.5, 1.0, 0.3), rough=0.3, emit=(0.45, 1.0, 0.25), emit_s=12.0)

# --- inner layers (closed tubes) along S1 around the graft, for the notch and the B3 longitudinal section
seg = list(range(GI - 2, GI + 4))
LAYERS = []
for nm, frac, mt in (("Phloem", 0.92, "phloem"), ("Cambium", 0.86, "cambium"), ("Wood", 0.78, "wood")):
    V, Fc = tube([s1pts[i] for i in seg], [s1rad[i] * frac for i in seg], sides=14)
    ob = new_mesh_obj("S1_" + nm, V, Fc, COLL["Section"]); ob.data.materials.append(M[mt]); LAYERS.append(ob)

# --- notch cutter: a slanted slab below the bark (chip budding cut), deeper at the lower end, with a 45 deg lip
L_CH = 0.032; D_TOP, D_BOT = 0.0005, 0.0034
def slab(name, u0, u1, d0, d1, half_w, out=0.03):
    V = []
    for (u, d) in ((u0, d0), (u1, d1)):
        for sgn in (-1, 1):
            V.append(gmat(u, sgn * half_w, GR - d)); V.append(gmat(u, sgn * half_w, GR + out))
    # order: u0(-w in, -w out, +w in, +w out), u1(...)
    Fc = [(0, 2, 6, 4), (1, 5, 7, 3), (0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6)]
    return new_mesh_obj(name, V, Fc, COLL["Section"], smooth=False)
for _o in [S1] + LAYERS: fix_normals(_o)
NOTCH = slab("NotchCutter", -L_CH / 2 - 0.004, L_CH / 2, D_TOP - 0.002, D_BOT, 0.02)
NOTCH.data.materials.append(M["freshcut"]); fix_normals(NOTCH)
# lip: shift the lower end face to 45 deg by moving its inner verts
NOTCH.display_type = 'WIRE'; NOTCH.hide_render = True
# chip = S1 ∩ notch (bark only) — built by a boolean on a copy, applied
def boolean_copy(src, cutter, op, name):
    me = src.data.copy(); ob = bpy.data.objects.new(name, me); link(ob, COLL["Section"]); ob.matrix_world = src.matrix_world.copy()
    md = ob.modifiers.new("b", 'BOOLEAN'); md.operation = op; md.object = cutter; md.solver = 'EXACT'
    bpy.context.view_layer.objects.active = ob
    dg = bpy.context.evaluated_depsgraph_get(); ev_ = ob.evaluated_get(dg); m2 = bpy.data.meshes.new_from_object(ev_)
    ob.modifiers.clear(); ob.data = m2; return ob
CHIP = boolean_copy(S1, NOTCH, 'INTERSECT', "ChipCut"); fix_normals(CHIP)
for ob in [S1] + LAYERS:
    md = ob.modifiers.new("Notch", 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = NOTCH; md.solver = 'EXACT'
# the cut chip: origin at its centre for tumbling
cc = sum((CHIP.matrix_world @ v.co for v in CHIP.data.vertices), Vector()) / max(1, len(CHIP.data.vertices))
CHIP.data.transform(Matrix.Translation(CHIP.matrix_world.inverted() @ cc) .inverted()); CHIP.matrix_world = Matrix.Translation(cc)
CHIP.parent = None

# --- bud chip (peach): same chip shape + bud + flat leaf-stalk stub
BUDCHIP = boolean_copy(S1, NOTCH, 'INTERSECT', "BudChip"); fix_normals(BUDCHIP)
bc = sum((BUDCHIP.matrix_world @ v.co for v in BUDCHIP.data.vertices), Vector()) / max(1, len(BUDCHIP.data.vertices))
BUDCHIP.data.transform(Matrix.Translation(-(BUDCHIP.matrix_world.inverted() @ bc))); BUDCHIP.matrix_world = Matrix.Translation(bc)
M["bark_peach"] = simple_mat("BarkPeach", (0.42, 0.16, 0.10), rough=0.35, coat=0.3)
BUDCHIP.data.materials.clear(); BUDCHIP.data.materials.append(M["bark_peach"])
# bud: scaled cone of scales, pointing along the branch tip direction (-GT) and out
M["bud"] = simple_mat("Bud", (0.55, 0.20, 0.14), rough=0.3, coat=0.5, sss=0.2)
bud_base = gmat(-0.002, 0, GR + 0.0005)
V, Fc = [], []
n_ = 10
for i in range(6):
    t = i / 5; r = 0.0028 * (1 - t ** 1.6) + 0.0002
    for k in range(n_):
        a = 2 * math.pi * k / n_; rr = r * (1 + 0.12 * math.cos(3 * a))
        V.append(Vector((math.cos(a) * rr, math.sin(a) * rr, 0.0075 * t)))
for i in range(5):
    for k in range(n_):
        a_, b_ = i * n_ + k, i * n_ + (k + 1) % n_; Fc.append((a_, b_, b_ + n_, a_ + n_))
Fc.append(tuple(range(n_ - 1, -1, -1)))
budaxis = (GN * 0.75 - GT * 0.66).normalized()
Mb = Matrix.Translation(bud_base) @ Vector((0, 0, 1)).rotation_difference(budaxis).to_matrix().to_4x4()
BUD = new_mesh_obj("Bud", [Mb @ v for v in V], Fc, COLL["Section"]); BUD.data.materials.append(M["bud"]); fix_normals(BUD)
# petiole stub (flat strip, 12 mm) below the bud, pointing out (the gardener's handle)
st0 = gmat(0.004, 0, GR); sd = (GN * 0.9 + GT * 0.42).normalized(); sw = GS * 0.0016; sth = (sd.cross(GS)).normalized() * 0.0006
V = [st0 - sw - sth, st0 + sw - sth, st0 + sw + sth, st0 - sw + sth]
V += [v + sd * 0.013 for v in V]
STUB = new_mesh_obj("Stalk", V, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], COLL["Section"], smooth=False)
STUB.data.materials.append(simple_mat("StalkMat", (0.35, 0.45, 0.12), rough=0.4))
for ob in (BUD, STUB):
    ob.parent = BUDCHIP; ob.matrix_parent_inverse = BUDCHIP.matrix_world.inverted()
BUDCHIP_HOME = BUDCHIP.matrix_world.copy()

# --- sap: glossy beads that swell in the fresh notch
M["sap"] = simple_mat("Sap", (0.85, 0.9, 0.6), rough=0.02, trans=0.85, coat=1.0)
SAP = []
for k, (u, s_) in enumerate(((0.006, 0.002), (-0.004, -0.003), (0.012, -0.001))):
    V, Fc = uv_sphere(0.0016, 0.0016, 0.0011, 12, 8)
    p = gmat(u, s_, GR - (D_TOP + (D_BOT - D_TOP) * (u + L_CH / 2) / L_CH) + 0.0004)
    ob = new_mesh_obj("Sap%d" % k, [v for v in V], Fc, COLL["Section"]); ob.location = p
    ob.rotation_euler = FRAME_G.to_euler(); ob.data.materials.append(M["sap"]); SAP.append(ob)

# ================================================================== knife (budding knife)
M["steel"] = simple_mat("Steel", (0.8, 0.8, 0.82), rough=0.18, metal=1.0)
M["handle"] = pbr_box("KnifeHandle", TX("fine_grained_wood"), None, scale=12.0, tint=(0.85, 0.55, 0.35), bump=0.2, sat=1.2)
def knife():
    # knife local: blade along +Y (tip at y=0.065), edge on +X side, handle along -Y; blade plane = XY
    V, Fc = [], []
    n = 9
    for i in range(n):
        t = i / (n - 1); y = 0.055 * t
        w = 0.015 * (1 - t ** 2.2) + 0.001; xe = 0.008 - 0.010 * t ** 2   # edge curves back toward the tip
        V += [Vector((xe, y, 0.0)), Vector((xe - w, y, 0.0019)), Vector((xe - w, y, -0.0019))]
    for i in range(n - 1):
        a = 3 * i; b = 3 * (i + 1)
        Fc += [(a, b, b + 1, a + 1), (a, a + 2, b + 2, b), (a + 1, b + 1, b + 2, a + 2)]
    Fc += [(0, 1, 2)]
    blade = new_mesh_obj("KnifeBlade", V, Fc, COLL["Props"], smooth=True); blade.data.materials.append(M["steel"]); fix_normals(blade)
    bv = blade.modifiers.new("bev", 'BEVEL'); bv.width = 0.0004; bv.segments = 2
    Vh, Fh = tube([Vector((-0.006, -0.002 - 0.095 * t / 7, 0)) for t in range(8)], [0.0085 + 0.0015 * math.sin(math.pi * t / 7) for t in range(8)], sides=12)
    hd = new_mesh_obj("KnifeHandle", [Vector((v.x, v.y, v.z * 0.72)) for v in Vh], Fh, COLL["Props"]); hd.data.materials.append(M["handle"])
    root = bpy.data.objects.new("Knife", None); link(root, COLL["Props"]); root.empty_display_size = 0.02
    for o in (blade, hd): o.parent = root
    return root, blade, hd
KNIFE, KBLADE, KHANDLE = knife()

# ================================================================== the man (MPFB)
from bl_ext.user_default.mpfb.services.humanservice import HumanService
info = HumanService._create_default_human_info_dict(); info["name"] = "Grower"; info["rig"] = "default"
info["phenotype"] = {"gender": 1.0, "age": 0.75, "muscle": 0.55, "weight": 0.55, "proportions": 0.6, "height": 0.55, "cupsize": 0.5, "firmness": 0.5,
                     "race": {"asian": 0.1, "caucasian": 0.8, "african": 0.1}}
info["eyes"] = "high-poly/high-poly.mhclo"; info["clothes"] = ["male_casualsuit03/male_casualsuit03.mhclo", "shoes02/shoes02.mhclo"]
info["hair"] = "short02/short02.mhclo"; info["eyebrows"] = "eyebrow001/eyebrow001.mhclo"
info["skin_mhmat"] = "middleage_caucasian_male/middleage_caucasian_male.mhmat"; info["skin_material_type"] = "ENHANCED_SSS"
st = HumanService.get_default_deserialization_settings(); st["subdiv_levels"] = 1
before = set(bpy.data.objects)
HumanService.deserialize_from_dict(info, st)
MAN_OBJS = [o for o in bpy.data.objects if o not in before]
for o in MAN_OBJS:
    for c in o.users_collection: c.objects.unlink(o)
    COLL["Man"].objects.link(o)
RIG = next(o for o in MAN_OBJS if o.type == 'ARMATURE')
exec(open(os.path.join(PIPE, "anim_lib.py")).read())
exec(open(os.path.join(PIPE, "hand_poses.py")).read())
R = make_human_ctrl(RIG); add_hand_limits(RIG); H = Human(R)
BODY = next(o for o in MAN_OBJS if o.name.endswith(".body"))

# eye fix (EnhancedEye cornea transmission -> transparent mix) + catchlight-friendly gloss
for o in MAN_OBJS:
    if o.type != 'MESH': continue
    for m in o.data.materials:
        if m is None or not m.use_nodes: continue
        for nd in list(m.node_tree.nodes):
            if nd.type == 'BSDF_PRINCIPLED' and "Transmission Weight" in nd.inputs:
                tw = nd.inputs["Transmission Weight"]
                if tw.is_linked or tw.default_value > 0.05:
                    nt = m.node_tree; out = next((x for x in nt.nodes if x.type == 'OUTPUT_MATERIAL'), None)
                    if out is None or not out.inputs["Surface"].is_linked: continue
                    src = out.inputs["Surface"].links[0].from_socket
                    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
                    if tw.is_linked: nt.links.new(tw.links[0].from_socket, mx.inputs[0])
                    else: mx.inputs[0].default_value = tw.default_value
                    for l in list(tw.links): nt.links.remove(l)
                    tw.default_value = 0.0
                    nt.links.new(src, mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs["Surface"])
                    nd.inputs["Roughness"].default_value = 0.02

# ---------------- stance: B1-B5 at the graft
MAN_POS = Vector((-0.40, -0.50, 0.0)); MAN_YAW = 180.0
def stand(f, pos=MAN_POS, yaw=MAN_YAW, flex=8.0, head=(18.0, 0.0), twist=0.0, sway=0.0):
    H.key_root(f, Vector((pos.x, pos.y, R.BN["root"].head_local.z - 0.01)), yaw=yaw, side=sway)
    H.key_spine(f, flex=flex, twist=twist, head=head)
for s_ in "LR":
    pass

# ================================================================== camera rig
cd = bpy.data.cameras.new("Cam"); cd.lens = 35; cd.clip_start = 0.004; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24
CAM = link(bpy.data.objects.new("Cam", cd)); sc.camera = CAM
TGT = link(bpy.data.objects.new("CamTarget", None)); TGT.empty_display_size = 0.03
tt = CAM.constraints.new('TRACK_TO'); tt.target = TGT; tt.track_axis = 'TRACK_NEGATIVE_Z'; tt.up_axis = 'UP_Y'
cd.dof.use_dof = True; cd.dof.focus_object = TGT; cd.dof.aperture_fstop = 2.8

if STAGE == "pre":
    bpy.ops.wm.save_as_mainfile(filepath=OUT); print("SAVED", OUT); raise SystemExit
exec(open(os.path.join(HERE, "build_c27_anim.py")).read())
