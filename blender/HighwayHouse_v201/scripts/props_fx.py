# exec'd from film.py: house night windows, terrace rail, props (cheque + torn halves, mug, photo, box, car), the Grafter,
# the developer's arm, kitchen truck, devices, compositor (outlines by object index) and grade. Then shots.py.
HOUSE = OB['House']
TERR_Z = 0.5                                     # brick terrace top (plinth) in front of the house, x -1.3..6, y -4.5..-1.0
# ---------------- house windows glow warm at night (glass pixels of the 'windows' material)
mw_ = bpy.data.materials.get('windows')
if mw_ and mw_.use_nodes:
    Nw = mw_.node_tree.nodes; Lw = mw_.node_tree.links; Pw = Nw.get('Principled BSDF')
    if Pw is not None:
        Pw.inputs['Emission Color'].default_value = (*srgb('#FFB866'), 1)
        st_ = Nw.new('ShaderNodeValue'); st_.name = 'WinGlow'
        drive(st_.outputs[0], 'default_value', '0.8*night')
        Lw.new(st_.outputs[0], Pw.inputs['Emission Strength'])
for k_, (x_, y_) in enumerate(((2.5, 1.0), (-3.5, -2.5), (4.5, 2.5))):    # interior lights behind the glass
    l_ = OB.new('HouseIn%d' % k_, bpy.data.lights.new('HouseIn%d' % k_, 'POINT')); C_FX.objects.link(l_)
    l_.location = (x_, y_, 2.0); l_.data.color = srgb('#FFB060'); l_.data.shadow_soft_size = 0.5
    drive(l_.data, 'energy', '120*night')
# porch lamp by the door (on at night)
M_PL = emit_mat('PorchLamp', '#FFD08A', 0.0); drive(M_PL.node_tree.nodes['E'].inputs['Strength'], 'default_value', '12*night')
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=0.09)
me = bpy.data.meshes.new('PorchBulb'); bm.to_mesh(me); bm.free(); me.materials.append(M_PL)
pb_ = OB.new('PorchBulb', me); C_FX.objects.link(pb_); pb_.location = (-1.2, -2.6, 2.55)
pl_ = OB.new('PorchLight', bpy.data.lights.new('PorchLight', 'POINT')); C_FX.objects.link(pl_)
pl_.location = (-0.9, -2.8, 2.45); pl_.data.color = srgb('#FFC27A'); pl_.data.shadow_soft_size = 0.25
drive(pl_.data, 'energy', '15*night')

# ---------------- terrace front rail (a wooden ledge the cheque slides on)
M_RAILW = pbr('RailWood', f'{PH}/wood_floor_worn', scale=1.5)
def wbox(name, size, loc, mat, c=C_FX, bev=0.01):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    uvl = bm.loops.layers.uv.new('UVMap')
    for f in bm.faces:
        n = f.normal
        for lp in f.loops:
            co = lp.vert.co
            lp[uvl].uv = (co.y, co.z) if abs(n.x) > 0.5 else ((co.x, co.z) if abs(n.y) > 0.5 else (co.x, co.y))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    o = OB.new(name, me); c.objects.link(o); o.location = loc
    if bev: bevel_all(o, bev, 2)
    return o
RAIL_Y = -4.42; RAIL_TOP = TERR_Z + 0.88
LEDGE = wbox('PorchLedge', (5.1, 0.30, 0.05), (1.3, RAIL_Y, RAIL_TOP - 0.025), M_RAILW)
for k_ in range(6):
    wbox('PorchPost%d' % k_, (0.09, 0.09, 0.86), (-1.1 + k_ * 0.97, RAIL_Y, TERR_Z + 0.43), M_RAILW)

# ---------------- cheque (whole), its two torn halves, ghost copy
IMG_CHQ = bpy.data.images.load(os.path.join(AS, 'cheque.png'))
CHW, CHH = 0.26, 0.114
def cheque_mat(name, ghost=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; Nn = m.node_tree.nodes; Ln = m.node_tree.links; P = Nn['Principled BSDF']
    t = Nn.new('ShaderNodeTexImage'); t.image = IMG_CHQ
    if not ghost:
        Ln.new(t.outputs['Color'], P.inputs['Base Color']); P.inputs['Roughness'].default_value = 0.55
        P.inputs['Sheen Weight'].default_value = 0.2
        return m
    for n in list(Nn):
        if n.type == 'BSDF_PRINCIPLED': Nn.remove(n)
    em = Nn.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*srgb('#5FF4FF'), 1)
    bw = Nn.new('ShaderNodeRGBToBW'); Ln.new(t.outputs['Color'], bw.inputs[0])
    inv = Nn.new('ShaderNodeMapRange'); Ln.new(bw.outputs[0], inv.inputs['Value']); inv.inputs['To Min'].default_value = 1.8; inv.inputs['To Max'].default_value = 0.18
    ms = Nn.new('ShaderNodeMath'); ms.operation = 'MULTIPLY'; ms.name = 'GhostStr'; Ln.new(inv.outputs['Result'], ms.inputs[0]); Ln.new(ms.outputs[0], em.inputs['Strength'])
    # dissolve: noise mask moving upward (Ghost value 0 -> 1 hides)
    tcn = Nn.new('ShaderNodeTexCoord'); nz = Nn.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 18; Ln.new(tcn.outputs['UV'], nz.inputs['Vector'])
    sep = Nn.new('ShaderNodeSeparateXYZ'); Ln.new(tcn.outputs['UV'], sep.inputs[0])
    add = Nn.new('ShaderNodeMath'); add.operation = 'ADD'; Ln.new(sep.outputs['Y'], add.inputs[0]); Ln.new(nz.outputs['Fac'], add.inputs[1])
    thr = Nn.new('ShaderNodeValue'); thr.name = 'Dissolve'
    gt = Nn.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; Ln.new(add.outputs[0], gt.inputs[0]); Ln.new(thr.outputs[0], gt.inputs[1])
    alpha = Nn.new('ShaderNodeMath'); alpha.operation = 'MULTIPLY'; alpha.inputs[1].default_value = 0.7; Ln.new(gt.outputs[0], alpha.inputs[0]); alpha.name = 'Alpha'
    tr = Nn.new('ShaderNodeBsdfTransparent'); mx = Nn.new('ShaderNodeMixShader'); Ln.new(alpha.outputs[0], mx.inputs[0])
    Ln.new(tr.outputs[0], mx.inputs[1]); Ln.new(em.outputs[0], mx.inputs[2]); Ln.new(mx.outputs[0], Nn['Material Output'].inputs[0])
    return m
M_CHQ = cheque_mat('Cheque')
TEAR = [(0.5 + 0.035 * ((-1) ** i) * (0.5 + 0.5 * ((i * 37) % 5) / 4), i / 10) for i in range(11)]   # jagged tear line (u, v)
def cheque_mesh(name, part, mat):
    """part: 'all', 'L', 'R'. Local frame: X along the cheque width, Y along its height, printed face +Z, origin at the centre."""
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap')
    if part == 'all': poly = [(0, 0), (1, 0), (1, 1), (0, 1)]
    elif part == 'L': poly = [(0, 0)] + list(TEAR) + [(0, 1)]
    else: poly = [(1, 0), (1, 1)] + list(TEAR)[::-1]
    vs = [bm.verts.new(((u - 0.5) * CHW, (v - 0.5) * CHH, 0)) for (u, v) in poly]
    f = bm.faces.new(vs)
    f.normal_update()
    if f.normal.z < 0: f.normal_flip()
    for lp in f.loops: lp[uvl].uv = (lp.vert.co.x / CHW + 0.5, lp.vert.co.y / CHH + 0.5)
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.0006)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    o = OB.new(name, me); C_FX.objects.link(o); return o
CHQ = cheque_mesh('Cheque', 'all', M_CHQ)
CHQ_L = cheque_mesh('ChequeL', 'L', M_CHQ); CHQ_R = cheque_mesh('ChequeR', 'R', M_CHQ)
M_GHOST = cheque_mat('ChequeGhost', ghost=True)
GH_L = cheque_mesh('GhostL', 'L', M_GHOST); GH_R = cheque_mesh('GhostR', 'R', M_GHOST)
for o in (GH_L, GH_R): o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False
CHQ.pass_index = 3; CHQ_L.pass_index = 3; CHQ_R.pass_index = 3

# ---------------- mug (ceramic, procedural)
M_MUG = mat_basic('Mug', '#C8452E', 0.22, coat=0.7)
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=0.042, radius2=0.045, depth=0.10)
bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, 0.05))
me = bpy.data.meshes.new('Mug'); bm.to_mesh(me); bm.free(); me.materials.append(M_MUG)
for p in me.polygons: p.use_smooth = True
MUG = OB.new('Mug', me); C_FX.objects.link(MUG); bevel_all(MUG, 0.004, 2)
cu = bpy.data.curves.new('MugHandle', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.007; cu.bevel_resolution = 3
sp = cu.splines.new('POLY'); pts_ = [(0.042 + 0.025 * math.sin(math.pi * k / 8), 0, 0.025 + 0.05 * k / 8) for k in range(9)]; sp.points.add(len(pts_) - 1)
for i, p in enumerate(pts_): sp.points[i].co = (*p, 1)
mh = OB.new('MugHandle', cu); C_FX.objects.link(mh); cu.materials.append(M_MUG); mh.parent = MUG
M_TEA = mat_basic('Tea', '#5A2E12', 0.05)
bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=32, radius=0.040); bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, 0.085))
me = bpy.data.meshes.new('TeaSurf'); bm.to_mesh(me); bm.free(); me.materials.append(M_TEA)
tea = OB.new('TeaSurf', me); C_FX.objects.link(tea); tea.parent = MUG

# ---------------- the photo (house in green fields) in the kitchen frame
PHOTO_PIV = OB['hanging_picture_frame_02_PIV']
photo_img = os.path.join(AS, 'photo_house.png')
for o in PHOTO_PIV.children_recursive:
    if o.type == 'MESH':
        o.pass_index = 5
        for m in o.data.materials:
            if m and m.use_nodes and os.path.exists(photo_img):
                for n in m.node_tree.nodes:
                    if n.type == 'TEX_IMAGE' and n.image and 'diff' in n.image.name.lower() and 'picture' in m.name.lower():
                        pass
# a photo card in front of the frame's picture area (its own image, so the frame's texture is untouched)
M_PHOTO = bpy.data.materials.new('PhotoCard'); M_PHOTO.use_nodes = True
pt_ = M_PHOTO.node_tree.nodes.new('ShaderNodeTexImage')
if os.path.exists(photo_img): pt_.image = bpy.data.images.load(photo_img)
M_PHOTO.node_tree.links.new(pt_.outputs['Color'], M_PHOTO.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
M_PHOTO.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.25
bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap')
vs_ = [bm.verts.new((x, 0, z)) for x, z in ((-0.155, -0.11), (0.155, -0.11), (0.155, 0.085), (-0.155, 0.085))]
f_ = bm.faces.new(vs_)
for lp in f_.loops: lp[uvl].uv = ((lp.vert.co.x + 0.155) / 0.31, (lp.vert.co.z + 0.11) / 0.195)
me = bpy.data.meshes.new('PhotoCard'); bm.to_mesh(me); bm.free(); me.materials.append(M_PHOTO)
PCARD = OB.new('PhotoCard', me); C_FX.objects.link(PCARD); PCARD.parent = PHOTO_PIV; PCARD.location = (0, -0.045, -0.015)
PCARD.scale = (1 / 0.55 * 0.55, 1, 1); PCARD.pass_index = 5

# ---------------- cardboard box for packing (S12)
BOX = append_box = None
with bpy.data.libraries.load(os.path.join(PH, 'cardboard_box_01', 'cardboard_box_01_1k.blend'), link=False) as (src, dst):
    dst.objects = [n for n in src.objects]
BOXP = OB.new('PackBox', None); C_FX.objects.link(BOXP)
for o in dst.objects:
    if o is None or o.hide_render or o.type != 'MESH': continue
    C_FX.objects.link(o); o.parent = BOXP; o.location = o.location - Vector((0, 0, 0.18)) + Vector((0, 0, 0.18))
BOXP.scale = (0.85, 0.85, 0.85)

# ---------------- the hero car (silver wagon) on the service lane, the box on the passenger seat
CAR = car_instance('WAGON', 'HeroCar')
for ch in CAR.children: link_to(ch, C_FX)
link_to(CAR, C_FX)
CAR_Y = -36.5
# glass on the hero car's driver side fully open (camera at the window)
for f, x in ((1, -6.0), (2366, -6.0), (2380, -5.6), (2440, -1.0), (2543, 6.5)):
    CAR.location = (x, CAR_Y, 0.03); CAR.keyframe_insert('location', frame=f)
CAR.rotation_euler = (0, 0, 0)
set_interp(CAR, 'BEZIER')
show_ranges(CAR, [(1, 121), (2070, FEND)])
for ch in CAR.children: show_ranges(ch, [(1, 121), (2070, FEND)])

# ---------------- the Grafter + IK
GROOT, RIGO, BODY = append_grafter(RIG, C_CH)
IKT = add_ik(RIGO, C_CH)
for s_ in ('R', 'L'): IKT[s_][2].pole_angle = 0.0
BODY.pass_index = 0
# the developer: a second copy of the cast rig in a navy shirt; only his forearm and hand ever enter the frame
with bpy.data.libraries.load(RIG, link=False) as (src, dst):
    dst.collections = [c for c in src.collections if c == 'Main']
DEVC = dst.collections[0]; DEVC.name = 'Developer'; C_CH.children.link(DEVC)
DEV_RIG = [o for o in DEVC.objects if o.type == 'ARMATURE'][0]
DEV_ROOT = OB.new('Dev_ROOT', None); C_CH.objects.link(DEV_ROOT)
_off = DEV_RIG.location.copy(); DEV_RIG.parent = DEV_ROOT; DEV_RIG.location = _off
for o in DEVC.objects:
    if o.type == 'MESH':
        for m in o.data.materials:
            if m and 'Shirt' in m.name:
                for n in m.node_tree.nodes:
                    if n.type == 'GROUP' and n.node_tree and n.node_tree.name.startswith('ShirtSwap'):
                        n.inputs['Use Original'].default_value = 0.0; n.inputs['Shirt Colour'].default_value = (*srgb('#1E2A44'), 1)
        if 'Hair' in o.name or 'Eye' in o.name or 'Teeth' in o.name or 'Tongue' in o.name or 'Mouth' in o.name:
            o.hide_render = True; o.hide_viewport = True
for o in DEVC.objects:                       # same skin exposure on the developer's arm
    if o.type == 'MESH':
        for m in o.data.materials:
            if m and 'Skin' in m.name and m.use_nodes:
                Pd = m.node_tree.nodes.get('Principled BSDF')
                if Pd and Pd.inputs['Base Color'].links:
                    dk = m.node_tree.nodes.new('ShaderNodeMix'); dk.data_type = 'RGBA'; dk.blend_type = 'MULTIPLY'; dk.inputs['Factor'].default_value = 1.0
                    m.node_tree.links.new(Pd.inputs['Base Color'].links[0].from_socket, dk.inputs[6]); dk.inputs[7].default_value = (0.66, 0.64, 0.62, 1)
                    m.node_tree.links.new(dk.outputs[2], Pd.inputs['Base Color'])
DEV_IK = {}
fa_ = DEV_RIG.pose.bones['mixamorig:RightForeArm']
tgt_ = OB.new('DevIK_R', None); C_CH.objects.link(tgt_); pole_ = OB.new('DevPole_R', None); C_CH.objects.link(pole_)
ik_ = fa_.constraints.new('IK'); ik_.target = tgt_; ik_.pole_target = pole_; ik_.chain_count = 2; ik_.use_tail = True; ik_.influence = 0.0
cr_ = DEV_RIG.pose.bones['mixamorig:RightHand'].constraints.new('COPY_ROTATION'); cr_.target = tgt_; cr_.influence = 0.0
DEV_IK['R'] = (tgt_, pole_, ik_, cr_)
DEV_OBJS = [o for o in DEVC.objects] + [DEV_ROOT]
def dev_visible(ranges):
    for o in DEVC.objects:
        if o.type == 'MESH' and not o.hide_render: show_ranges(o, ranges)

# ---------------- kitchen truck outside the window (S10) with the DA KRAS FILMS trailer
TRUCK = car_instance('LORRY', 'KTruck'); link_to(TRUCK, C_FX)
for ch in TRUCK.children: link_to(ch, C_FX)
M_TRAILER = pbr('TrailerSide', f'{PH}/concrete_wall_008', scale=0.5, tint='#E8EEF2', tint_fac=0.9, bright=1.6)
TRAILER = wbox('Trailer', (12.0, 2.5, 3.2), (0, 0, 0), M_TRAILER, bev=0.04)
TRAILER.parent = TRUCK; TRAILER.location = (-3.34 - 6.2, 0, 1.0 + 1.6)
logo_font = bpy.data.fonts.load(os.path.join(HERE, '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf'))
def logo(parent, loc, rz, size=0.9):
    cu = bpy.data.curves.new('Logo', 'FONT'); cu.body = 'DA KRAS FILMS'; cu.font = logo_font; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    cu.extrude = 0.01
    o = OB.new('Logo', cu); C_FX.objects.link(o); o.parent = parent; o.location = loc; o.rotation_euler = (math.radians(90), 0, rz)
    cu.materials.append(mat_basic('LogoRed', '#D2232A', 0.35))
    return o
logo(TRAILER, (0, -1.26, 0.2), 0.0); logo(TRAILER, (0, 1.26, 0.2), math.radians(180))
KT_Y = K.y + 2.2 + 4.2
for f, x in ((1, K.x + 40), (1660, K.x + 26), (1690, K.x + 14), (1760, K.x - 4), (1830, K.x - 22), (1900, K.x - 40)):
    TRUCK.location = (x, KT_Y, -0.35); TRUCK.keyframe_insert('location', frame=f)
TRUCK.rotation_euler = (0, 0, math.radians(180))
set_interp(TRUCK, 'LINEAR')
show_ranges(TRUCK, [(1647, 1889)]); [show_ranges(c, [(1647, 1889)]) for c in TRUCK.children_recursive]
KHEAD = OB.new('KTruckHead', bpy.data.lights.new('KTruckHead', 'SPOT')); C_FX.objects.link(KHEAD)
KHEAD.parent = TRUCK; KHEAD.location = (3.4, 0, 1.2); KHEAD.rotation_euler = (0, math.radians(-90), 0)
KSTREET = OB.new('KStreet', bpy.data.lights.new('KStreet', 'SPOT')); C_FX.objects.link(KSTREET)
KSTREET.location = K + Vector((2.0, 3.2, 4.5)); KSTREET.rotation_euler = (math.radians(-35), 0, math.radians(0)); KSTREET.data.energy = 1500
KSTREET.data.spot_size = math.radians(100); KSTREET.data.color = srgb('#FFC07A')
KHEAD.data.energy = 4000; KHEAD.data.spot_size = math.radians(70); KHEAD.data.color = srgb('#FFF1D8')
# one lorry with the logo also rides the deck in the hook (S1, f10-110)
HOOK_TRUCK = car_instance('LORRY', 'HookTruck'); link_to(HOOK_TRUCK, C_FX)
HT_TRAILER = wbox('HookTrailer', (12.0, 2.5, 3.2), (0, 0, 0), M_TRAILER, bev=0.04); HT_TRAILER.parent = HOOK_TRUCK
HT_TRAILER.location = (-3.34 - 6.2, 0, 2.6)
logo(HT_TRAILER, (0, 1.26, 0.2), math.radians(180), 1.2); logo(HT_TRAILER, (0, -1.26, 0.2), 0.0, 1.2)
hp, hs = LANES[3]
for f in range(1, 140, 2):
    p, yaw = at(hp, hs, 105 + 18.0 * (f - 1) / 60.0); HOOK_TRUCK.location = p; HOOK_TRUCK.rotation_euler = (0, 0, yaw)
    HOOK_TRUCK.keyframe_insert('location', frame=f); HOOK_TRUCK.keyframe_insert('rotation_euler', frame=f)
set_interp(HOOK_TRUCK, 'LINEAR')
show_ranges(HOOK_TRUCK, [(1, 121)]); [show_ranges(c, [(1, 121)]) for c in HOOK_TRUCK.children_recursive]

for o in OB:
    if o.name.startswith(('Pipe', 'Headwall', 'TunnelStrip', 'TunnelLight')) and o.name != 'PipeCut':
        show_ranges(o, [(1, 121), (789, FEND)])
for o in OB:
    if o.type == 'LIGHT' and o.data.type == 'AREA': o.visible_camera = False
exec(open(os.path.join(HERE, 'shots.py')).read())
