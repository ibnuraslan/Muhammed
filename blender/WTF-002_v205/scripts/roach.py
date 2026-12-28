# exec'd from film.py after set.py. The cockroaches (Sketchfab CC-BY "Cockroach" by CK, with its own walk cycle),
# their backpacks (PCB + camera + LED + strap harness; #2 adds the vial, spring arm and needle), paths and gait.
C_RO = coll('ROACH')
RS = 0.036                     # model units -> metres (body ~7.5 cm, giant burrowing roach size)
STRIDE = 0.040                 # metres per walk cycle (8 action frames at 24 fps)
M_SHELL = None

def import_roach(tag):
    global M_SHELL
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(SF, 'roach.glb'))
    new = [o for o in bpy.data.objects if o not in before]
    ico = [o for o in new if o.name.startswith('Icosphere')]; new = [o for o in new if not o.name.startswith('Icosphere')]
    for o in ico: bpy.data.objects.remove(o, do_unlink=True)
    root = bpy.data.objects.new('Roach_' + tag, None); C_RO.objects.link(root); root.empty_display_size = 0.05
    for o in new:
        link_to(o, C_RO)
        if o.parent is None: o.parent = root
    arm = [o for o in new if o.type == 'ARMATURE'][0]; mesh = [o for o in new if o.type == 'MESH'][0]
    arm.name = 'RoachArm_' + tag; mesh.name = 'RoachBody_' + tag
    root.scale = (RS, RS, RS)
    # glossy dark-brown shell (giant burrowing cockroach look), warm rim from the coat layer
    m = mesh.material_slots[0].material
    if M_SHELL is None:
        p = m.node_tree.nodes.get('Principled BSDF')
        if p:
            p.inputs['Roughness'].default_value = 0.32; p.inputs['Coat Weight'].default_value = 0.6; p.inputs['Coat Roughness'].default_value = 0.15
            N = m.node_tree.nodes; L = m.node_tree.links
            lk = [l for l in L if l.to_socket == p.inputs['Base Color']]
            if lk:
                src = lk[0].from_socket; mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
                mx.inputs['Factor'].default_value = 0.55; L.new(src, mx.inputs[6]); mx.inputs[7].default_value = (*srgb('#6B3A22'), 1)
                L.new(mx.outputs[2], p.inputs['Base Color'])
        M_SHELL = m
    else:
        mesh.material_slots[0].material = M_SHELL
    # walk cycle -> NLA strip with animated time (phase driven by the distance walked)
    ad = arm.animation_data; act = ad.action; ad.action = None
    tr = ad.nla_tracks.new(); st = tr.strips.new('walk', 0, act); st.use_animated_time = True
    st.extrapolation = 'HOLD'; st.blend_type = 'REPLACE'
    return root, arm, mesh, st

def roach_path(root, strip, keys, f0=1, f1=FEND, idle_twitch=True):
    """keys: [(frame, x, y, z, yaw_deg_or_None, pitch_deg)] ; yaw None = face the direction of travel.
    Keys the root every frame (location + rotation) and the walk phase from the distance walked."""
    ks = sorted(keys); fs = [k[0] for k in ks]
    fx = pchip(fs, [k[1] for k in ks]); fy = pchip(fs, [k[2] for k in ks]); fz = pchip(fs, [k[3] for k in ks])
    fp = pchip(fs, [k[5] for k in ks])
    yaw_prev = ks[0][4] if ks[0][4] is not None else 0.0
    dist = 0.0; prev = None; yaws = []
    for f in range(f0, f1 + 1):
        p = V((fx(f), fy(f), fz(f)))
        if prev is not None:
            d = (p - prev); step = d.length; dist += step
            # explicit yaw keys win while held; else face the travel direction
            kprev = [k for k in ks if k[0] <= f][-1]
            if kprev[4] is not None and step < 0.0004: yaw_t = kprev[4]
            elif step > 0.0002: yaw_t = math.degrees(math.atan2(d.y, d.x)) + 90
            else: yaw_t = yaw_prev
            dy = (yaw_t - yaw_prev + 180) % 360 - 180; yaw_prev = yaw_prev + dy * 0.18
        root.location = p; root.rotation_euler = (math.radians(fp(f)), 0, math.radians(yaw_prev))
        root.keyframe_insert('location', frame=f); root.keyframe_insert('rotation_euler', frame=f)
        strip.strip_time = (dist / STRIDE) * 8.0 % 8.0 if True else 0
        strip.keyframe_insert('strip_time', frame=f)
        prev = p
    set_interp(root, 'LINEAR')

def box(name, size, loc, mat, parent, bev=0.15):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0)); o = bpy.context.active_object; o.name = name; link_to(o, C_RO)
    o.scale = size; bpy.ops.object.transform_apply(scale=True)
    b = o.modifiers.new('Bev', 'BEVEL'); b.width = min(size) * bev; b.segments = 3
    o.data.materials.append(mat); o.parent = parent; o.location = loc
    for p in o.data.polygons: p.use_smooth = True
    return o

def tube(name, r, h, loc, mat, parent, rot=(0, 0, 0), verts=24):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=verts, location=(0, 0, 0)); o = bpy.context.active_object
    o.name = name; link_to(o, C_RO); o.data.materials.append(mat); o.parent = parent; o.location = loc
    o.rotation_euler = [math.radians(a) for a in rot]
    for p in o.data.polygons: p.use_smooth = True
    return o

M_PCB = mat_basic('PCB', '#1F8A4C', rough=0.35, coat=0.4)
M_BLACK = mat_basic('CamBlack', '#16181B', rough=0.3, coat=0.5)
M_GLASS = mat_basic('Lens', '#1B3A5A', rough=0.05, metal=0.2, coat=1.0)
M_STRAP = mat_basic('Strap', '#F1F1EC', rough=0.45)
M_GOLD = mat_basic('Gold', '#E0B24A', rough=0.25, metal=1.0)
M_LED_B = emit_mat('LED_blue', '#3FA9FF', 25.0)
M_LED_R = emit_mat('LED_red', '#FF3B2F', 25.0)
M_VIAL = mat_basic('VialGlass', '#EAF6FA', rough=0.05); M_VIAL.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value = 0.0
M_VIAL.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.35
M_DRUG = mat_basic('Drug', '#FF8A1E', rough=0.2, emit=1.2, emit_col='#FF7A10')
M_CHROME = OB['StandPost'].data.materials[0]
LOGO_W = os.path.join(BRAND, 'DaKrasFilms_logo_white.png')

def backpack(arm, tag, kind):
    """kind 'cam' (roach #1: camera + blue LED) or 'med' (roach #2: vial + spring injector + red LED). Model units (x ~ +-1)."""
    bp = bpy.data.objects.new('BP_' + tag, None); C_RO.objects.link(bp); bp.empty_display_size = 0.5
    parts = {}
    # strap harness: two white bands around the thorax
    for i, y in enumerate((-0.05, 0.42)):
        bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.09, location=(0, 0, 0))
        t = bpy.context.active_object; t.name = f'Strap{i}_{tag}'; link_to(t, C_RO)
        t.data.materials.append(M_STRAP); t.parent = bp; t.location = (0, y, 0.50); t.rotation_euler = (math.radians(90), 0, 0)
        t.scale = (0.40, 0.32, 1.0); t.location = (0, y, 0.60)
    pcb = box('PCB_' + tag, (0.80, 0.70, 0.05), (0, 0.18, 0.93), M_PCB, bp)
    for j in range(6): box(f'Chip{j}_{tag}', (0.10, 0.10, 0.04), (-0.27 + 0.11 * j, 0.42, 0.97), M_BLACK, bp, bev=0.2)
    for j in range(4): box(f'Pin{j}_{tag}', (0.04, 0.16, 0.02), (-0.33 + 0.22 * j, -0.07, 0.96), M_GOLD, bp, bev=0.2)
    box('Batt_' + tag, (0.38, 0.24, 0.13), (0.16, 0.18, 1.02), mat_basic('Battery', '#2C6FD6', rough=0.3, coat=0.4), bp)
    led = tube('LED_' + tag, 0.055, 0.07, (-0.26, 0.06, 0.99), M_LED_B if kind == 'cam' else M_LED_R, bp)
    if kind == 'cam':
        cam = box('Cam_' + tag, (0.26, 0.24, 0.22), (0, -0.30, 1.04), M_BLACK, bp)
        lens = tube('CamLens_' + tag, 0.08, 0.06, (0, -0.44, 1.05), M_GLASS, bp, rot=(90, 0, 0))
        armr = tube('InjArm_' + tag, 0.03, 0.42, (-0.18, -0.22, 0.99), M_CHROME, bp, rot=(90, 0, 0))
        needle = tube('Needle_' + tag, 0.010, 0.34, (-0.18, -0.58, 0.97), M_CHROME, bp, rot=(90, 0, 0), verts=12)
        spring = tube('Spring_' + tag, 0.05, 0.16, (-0.18, 0.0, 0.99), M_GOLD, bp, rot=(90, 0, 0))
        parts.update(cam=cam, lens=lens, injarm=armr, needle=needle, spring=spring)
    else:
        vial = tube('Vial_' + tag, 0.10, 0.48, (0.22, 0.20, 1.08), M_VIAL, bp, rot=(90, 0, 0))
        drug = tube('Drug_' + tag, 0.085, 0.40, (0.22, 0.21, 1.08), M_DRUG, bp, rot=(90, 0, 0))
        armr = tube('InjArm_' + tag, 0.03, 0.42, (-0.18, -0.22, 0.99), M_CHROME, bp, rot=(90, 0, 0))
        needle = tube('Needle_' + tag, 0.010, 0.34, (-0.18, -0.58, 0.97), M_CHROME, bp, rot=(90, 0, 0), verts=12)
        spring = tube('Spring_' + tag, 0.05, 0.16, (-0.18, 0.0, 0.99), M_GOLD, bp, rot=(90, 0, 0))
        parts.update(vial=vial, drug=drug, injarm=armr, needle=needle, spring=spring)
    parts.update(pcb=pcb, led=led, bp=bp)
    # parent the whole pack to the thorax bone, placed on the roach's back in model space
    bp.parent = arm; bp.parent_type = 'BONE'; bp.parent_bone = 'spine_03'
    vl.update()
    pb = arm.pose.bones['spine_03']
    bone_tail_w = arm.matrix_world @ pb.matrix @ Matrix.Translation((0, pb.length, 0))
    bp.matrix_parent_inverse = bone_tail_w.inverted() @ arm.matrix_world @ Matrix.Translation((0, -0.15, -0.05))
    bp.location = (0, 0, 0)
    return parts

ROACHES = {}
for tag in ('R1', 'R2', 'LAB', 'C1', 'C2'):
    sc.frame_set(1)
    root, arm, mesh, strip = import_roach(tag)
    ROACHES[tag] = dict(root=root, arm=arm, mesh=mesh, strip=strip)
vl.update()
PK = {}
for tag, kind in (('R1', 'cam'), ('R2', 'med'), ('C1', 'cam'), ('C2', 'med')):
    PK[tag] = backpack(ROACHES[tag]['arm'], tag, kind)

# ---------------------------------------------------------------- paths (frame, x, y, z, yaw, pitch); yaw None = travel dir
HIDE = (-0.05, -1.30, 0.0)
CX, CY = CRACK.x, CRACK.y
R1 = [(1, *HIDE, 90, 0), (190, CX, -1.16, 0.0, 90, 0), (232, CX, -1.02, 0.0, 90, 0), (262, CX, -0.96, 0.0, None, 0),
      (405, CX + 0.02, -0.80, 0.0, None, 0), (482, 0.0, -0.66, 0.0, None, 0), (548, 0.02, -0.60, 0.0, None, 0),
      (758, 0.03, -0.585, 0.0, 70, 0), (1120, 0.03, -0.585, 0.0, 70, 0), (1232, 0.10, -0.46, 0.0, None, 0),
      (1290, 0.105, -0.445, 0.0, 30, 0), (FEND, 0.105, -0.445, 0.0, 30, 0)]
roach_path(ROACHES['R1']['root'], ROACHES['R1']['strip'], R1)
# lab roach: on the stand, turns its head left when the stick tilts (1000)
LABR = ROACHES['LAB']
roach_path(LABR['root'], LABR['strip'], [(1, STAND_P.x, STAND_P.y, STAND_TOP, 200, 0), (995, STAND_P.x, STAND_P.y, STAND_TOP, 200, 0),
                                         (1030, STAND_P.x, STAND_P.y, STAND_TOP, 235, 0), (FEND, STAND_P.x, STAND_P.y, STAND_TOP, 235, 0)])

# electrodes on the lab roach (shot "scientists implant electrodes"): hair-thin wires from the antenna bases and the abdomen
# to a tiny connector on the thorax, glowing cyan; pulse on "electrodes" (f805-860). Visible only until f1240 (lab close-ups).
M_ELEC = emit_mat('Electrode', '#3FF0FF', 6.0)
def electrodes(arm, tag):
    ep = bpy.data.objects.new('EL_' + tag, None); C_RO.objects.link(ep)
    for i, pts in enumerate(([(0.10, -0.50, 0.55), (0.12, -0.30, 0.80), (0.05, 0.05, 0.93)],
                             [(-0.10, -0.50, 0.55), (-0.12, -0.30, 0.80), (-0.05, 0.05, 0.93)],
                             [(0.0, 1.05, 0.72), (0.0, 0.70, 0.95), (0.0, 0.25, 0.94)])):
        cu = bpy.data.curves.new(f'Elec{i}_{tag}', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.022; cu.bevel_resolution = 2
        sp = cu.splines.new('NURBS'); sp.points.add(len(pts) - 1); sp.use_endpoint_u = True; sp.order_u = 3
        for p_, q in zip(sp.points, pts): p_.co = (*q, 1)
        o = bpy.data.objects.new(f'Elec{i}_{tag}', cu); C_RO.objects.link(o); cu.materials.append(M_ELEC); o.parent = ep
    con = box('ElecPlug_' + tag, (0.22, 0.20, 0.08), (0, 0.15, 0.95), M_BLACK, ep)
    for j in range(3): box(f'ElecPin{j}_{tag}', (0.04, 0.04, 0.05), (-0.06 + 0.06 * j, 0.15, 1.01), M_GOLD, ep, bev=0.2)
    ep.parent = arm; ep.parent_type = 'BONE'; ep.parent_bone = 'spine_03'; vl.update()
    pb = arm.pose.bones['spine_03']
    bone_tail_w = arm.matrix_world @ pb.matrix @ Matrix.Translation((0, pb.length, 0))
    ep.matrix_parent_inverse = bone_tail_w.inverted() @ arm.matrix_world @ Matrix.Translation((0, -0.15, -0.05))
    ep.location = (0, 0, 0)
    for o in [ep] + list(ep.children_recursive): show_ranges(o, [(1, 1240)])
    e = M_ELEC.node_tree.nodes['E'].inputs['Strength']
    for f, v in ((1, 4.0), (800, 4.0), (812, 16.0), (830, 6.0), (845, 16.0), (862, 6.0)):
        e.default_value = v; e.keyframe_insert('default_value', frame=f)
electrodes(LABR['arm'], 'LAB')
