# exec'd from film.py after set.py: every story prop and its own animation (no character dependence).
def keyv(o, path, frames_vals, interp='BEZIER', index=-1):
    for f, v in frames_vals:
        if index >= 0:
            getattr(o, path)[index] = v; o.keyframe_insert(path, index=index, frame=f)
        else:
            setattr(o, path, v); o.keyframe_insert(path, frame=f)
    if interp != 'BEZIER': set_interp(o, interp)

def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)

def emit_key(mat, frames_vals, node='E', sock='Strength'):
    n = mat.node_tree.nodes[node]
    for f, v in frames_vals:
        n.inputs[sock].default_value = v; n.inputs[sock].keyframe_insert('default_value', frame=f)

# ---------------------------------------------------------------- desk dressing (positions on the desk top)
DT = DESK_TOP
LAP_P = V((-18.50, 0.0, DT))
# laptop: base + lid; screen = mix of three images keyed by two factors
M_LAPB = mat_basic('LaptopShell', '#C9CED2', 0.3, 0.7)
box('LaptopBase', (0.24, 0.34, 0.018), LAP_P + V((0, 0, 0.009)), M_LAPB, coll_=C_PROP, bev=0.004)
box('LaptopKeys', (0.11, 0.29, 0.002), LAP_P + V((-0.04, 0, 0.0185)), mat_basic('Keys', '#2A2F33', 0.6), coll_=C_PROP)
box('Trackpad', (0.07, 0.11, 0.002), LAP_P + V((0.075, 0, 0.0185)), mat_basic('Trackpad', '#B4BABE', 0.25, 0.5), coll_=C_PROP)
TRACKPAD = LAP_P + V((0.075, 0.0, 0.020))
LID_PIV = OB.new('LidPivot', None); C_PROP.objects.link(LID_PIV); LID_PIV.location = LAP_P + V((-0.12, 0, 0.018))
LID_PIV.rotation_euler = (0, math.radians(-14), 0)
lid = box('LaptopLid', (0.012, 0.34, 0.23), (0, 0, 0.115), M_LAPB, coll_=C_PROP, bev=0.003); lid.parent = LID_PIV
M_SCR = bpy.data.materials.new('Screen'); M_SCR.use_nodes = True
Ns = M_SCR.node_tree.nodes; Ls = M_SCR.node_tree.links
for n in list(Ns):
    if n.type == 'BSDF_PRINCIPLED': Ns.remove(n)
ims = []
for k, nm in enumerate(('screen_online', 'screen_offline', 'screen_reply')):
    t = Ns.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{TX}/{nm}.png'); ims.append(t)
mx1 = Ns.new('ShaderNodeMix'); mx1.data_type = 'RGBA'; mx1.name = 'OFF'; Ls.new(ims[0].outputs[0], mx1.inputs[6]); Ls.new(ims[1].outputs[0], mx1.inputs[7])
mx2 = Ns.new('ShaderNodeMix'); mx2.data_type = 'RGBA'; mx2.name = 'REPLY'; Ls.new(mx1.outputs[2], mx2.inputs[6]); Ls.new(ims[2].outputs[0], mx2.inputs[7])
es = Ns.new('ShaderNodeEmission'); es.name = 'E'; es.inputs['Strength'].default_value = 1.6; Ls.new(mx2.outputs[2], es.inputs['Color'])
Ls.new(es.outputs[0], Ns['Material Output'].inputs[0])
for f, v in ((1, 0.0), (36, 0.0), (40, 1.0)): mx1.inputs['Factor'].default_value = v; mx1.inputs['Factor'].keyframe_insert('default_value', frame=f)
for f, v in ((1, 0.0), (3770, 0.0), (3774, 1.0), (3940, 1.0), (3944, 0.0)): mx2.inputs['Factor'].default_value = v; mx2.inputs['Factor'].keyframe_insert('default_value', frame=f)
for f, v in ((3940, 1.0), (3944, 0.0)): mx1.inputs['Factor'].default_value = v; mx1.inputs['Factor'].keyframe_insert('default_value', frame=f)
scr = plane('LaptopScreen', 0.30, 0.19, (0.0075, 0, 0.12), M_SCR, coll_=C_PROP, rot=(math.pi / 2, 0, math.pi / 2)); scr.parent = LID_PIV
scr.visible_shadow = False
LAPTOP_SET = [o for o in C_PROP.objects if o.name.startswith(('Laptop', 'Trackpad', 'LidPivot'))]
# router on the cabinet behind him: box + antennas + 4 LEDs facing -X (the hook camera looks +X across the desk)
box('RouterTable', (0.42, 0.42, 0.98), V((-16.85, 0.30, 0.49)), M_WOOD, coll_=C_PROP, bev=0.01)
RT = V((-16.85, 0.30, 0.98))
box('Router', (0.17, 0.26, 0.045), RT + V((0, 0, 0.0225)), mat_basic('RouterBody', '#F2F3F0', 0.3), coll_=C_PROP, bev=0.006)
for k, dy in enumerate((-0.09, 0.09)):
    a = cyl(f'RouterAnt{k}', 0.006, 0.16, RT + V((0.06, dy, 0.12)), mat_basic('AntBlack', '#22272A', 0.4), coll_=C_PROP, seg=8)
    a.rotation_euler = (math.radians(12 if dy > 0 else -12), 0, 0)
LEDS = []
for k in range(4):
    m = emit_mat(f'RouterLED{k}', '#3CFF7A', 0.0)
    led = box(f'RouterLED{k}', (0.004, 0.018, 0.008), RT + V((-0.087, -0.075 + k * 0.05, 0.028)), m, coll_=C_PROP)
    on = 14.0
    emit_key(m, [(1, on), (30 + k * 6, on), (31 + k * 6, 0.0), (3934 + k * 4, 0.0), (3935 + k * 4, on)])
    for fc in iter_fcurves(m.node_tree.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
    LEDS.append(led)
# desk flip clock ("23:59" -> "1 DAY" at f250), faces +X toward him
FC_P = V((-18.80, 0.36, DT))
box('FlipClock', (0.11, 0.24, 0.13), FC_P + V((0, 0, 0.065)), M_DARK, coll_=C_PROP, bev=0.008)
M_FCTXT = mat_basic('FlipTxt', '#F4F1E8', 0.4, emit=0.3)
fc_a = text_obj('FlipClockA', '23:59', 0.062, FC_P + V((0.062, 0, 0.070)), (math.pi / 2, 0, math.pi / 2), M_FCTXT, C_PROP)
fc_b = text_obj('FlipClockB', '1 DAY', 0.056, FC_P + V((0.062, 0, 0.070)), (math.pi / 2, 0, math.pi / 2), mat_basic('FlipTxtY', '#F2C230', 0.4, emit=0.6), C_PROP)
show_ranges(fc_a, [(1, 251)]); show_ranges(fc_b, [(252, 2040), (3773, FEND)]); show_ranges(fc_a, [(1, 251)])
FLAP_P = OB.new('FlapPivot', None); C_PROP.objects.link(FLAP_P); FLAP_P.location = FC_P + V((0.058, 0, 0.066))
flap = box('FlipFlap', (0.004, 0.2, 0.055), (0, 0, 0.0275), M_DARK, coll_=C_PROP); flap.parent = FLAP_P
keyv(FLAP_P, 'rotation_euler', [(1, (0, 0, 0)), (246, (0, 0, 0)), (256, (0, math.radians(180), 0))])
show_ranges(flap, [(246, 256)])
# lamp + notebook moved onto the desk corner (set.py put them roughly): fix their pivots
for o in OB:
    if o.name == 'binder_notebook_PIV': o.location = V((-16.40, 0.18, ROUTER_Z)); o.rotation_euler = (0, 0, math.radians(80))
# mug + pens + sticky notes (procedural, small)
M_MUG = mat_basic('Mug', '#E8B33A', 0.3)
cyl('Mug', 0.04, 0.095, (-18.38, -0.55, DT + 0.0475), M_MUG, coll_=C_PROP, bev=0.003)
for k, col in enumerate(('#F2E86A', '#7FD3E8', '#FF9EB5')):
    box(f'Note{k}', (0.075, 0.075, 0.002), (-18.72 + k * 0.02, -0.08 + k * 0.03 - 0.5 + 0.5, DT + 0.001 + k * 0.0012), mat_basic(f'Note{k}', col, 0.8), coll_=C_PROP).rotation_euler = (0, 0, 0.2 * k)
# the logo box lying on its side on the desk, open toward him (+X); the ream slides into it in B03
BOX_P = V((-18.66, -0.40, DT))
M_BOX = img_mat('BoxLogo', f'{TX}/box_logo.png', 0.75)
M_KRAFT = mat_basic('Kraft', '#C89B63', 0.8)
bw, bd, bh, th = 0.30, 0.36, 0.26, 0.008      # y-width, x-depth, height, wall
box('BoxBottom', (bd, bw, th), BOX_P + V((0, 0, th / 2)), M_KRAFT, coll_=C_PROP)
box('BoxTop', (bd, bw, th), BOX_P + V((0, 0, bh - th / 2)), M_KRAFT, coll_=C_PROP)
box('BoxBack', (th, bw, bh), BOX_P + V((-bd / 2 + th / 2, 0, bh / 2)), M_KRAFT, coll_=C_PROP)
box('BoxSideA', (bd, th, bh), BOX_P + V((0, -bw / 2 + th / 2, bh / 2)), M_KRAFT, coll_=C_PROP)
bsb = box('BoxSideB', (bd, th, bh), BOX_P + V((0, bw / 2 - th / 2, bh / 2)), M_KRAFT, coll_=C_PROP)
# logo decal on the outer top face (seen from the hero angle above) and on the outer side toward the camera (+Y)
plane('BoxLogoTop', bd * 0.95, bw * 0.95, BOX_P + V((0, 0, bh + 0.0015)), M_BOX, coll_=C_PROP, rot=(0, 0, math.pi / 2))
plane('BoxLogoSide', bd * 0.9, bh * 0.9, BOX_P + V((0, bw / 2 + 0.0015, bh / 2)), M_BOX, coll_=C_PROP, rot=(math.pi / 2, 0, math.pi))
# reams inside the box (already filled half) + the hero ream that slides in (keyed with the hand in perf.py)
for k in range(2):
    inst(REAM, BOX_P + V((-0.02, 0, th + 0.026 + k * 0.053)), math.pi / 2, C_PROP, name=f'BoxReam{k}')
HERO_REAM = inst(REAM, V((-18.33, -0.40, DT + 0.026)), math.pi / 2, C_PROP, name='HeroReam')
HR0, HR1 = V((-18.33, -0.40, DT + 0.026)), V((-18.62, -0.40, DT + th + 0.026 + 2 * 0.053))
# the ream rests on a short paper riser block so the slide is level into the box opening (no lift needed)
box('ReamRiser', (0.32, 0.24, 0.114), V((-18.33, -0.40, DT + 0.057)), mat_basic('Riser', '#E4DED2', 0.7), coll_=C_PROP, bev=0.004)
HR0 = V((-18.33, -0.40, DT + 0.114 + 0.026))
HERO_REAM.location = HR0
keyv(HERO_REAM, 'location', [(1, HR0), (446, HR0), (474, HR1)])
for fc in iter_fcurves(HERO_REAM.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = 'BEZIER'

# ---------------------------------------------------------------- B02 envelope streams: from the continents on the wall map into the printer
M_ENV = mat_basic('Envelope', '#FFFFFF', 0.45, emit=0.25)
M_ENVF = mat_basic('EnvFlap', '#7FD3E8', 0.45, emit=0.4)
env_me = None
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(0.26, 0.004, 0.175), verts=bm.verts)
env_body = mesh_obj('EnvLib', bm, M_ENV, C_LIB)
bm = bmesh.new(); v1 = bm.verts.new((-0.128, -0.0025, 0.086)); v2 = bm.verts.new((0.128, -0.0025, 0.086)); v3 = bm.verts.new((0.0, -0.0025, -0.011))
bm.faces.new((v1, v3, v2)); flap_o = mesh_obj('EnvFlapLib', bm, M_ENVF, C_LIB)
bpy.ops.object.select_all(action='DESELECT'); env_body.select_set(True); flap_o.select_set(True); vl.objects.active = env_body; bpy.ops.object.join()
ENV = env_body
def MAPPT(lon, lat): return V((X0 + 0.03, lon / 180 * 2.2, 2.55 + lat / 90 * 1.1))
SRC = [(-100, 45), (-75, 40), (-60, -15), (-47, -20), (10, 50), (2, 47), (20, 5), (30, -20), (78, 22), (105, 35), (120, 30), (135, -25), (140, 37), (37, 55)]
PR_IN = V((PRINTER_P.x + 0.05, PRINTER_P.y, 1.34))
C_ENV = coll('ENVELOPES')
for k in range(54):
    s0 = MAPPT(*SRC[k % len(SRC)]) + V((0, rnd.uniform(-0.08, 0.08), rnd.uniform(-0.06, 0.06)))
    f0 = 118 + k * 3 + rnd.randint(0, 4); dur = rnd.randint(46, 62); f1 = f0 + dur
    if f1 > 330: continue
    o = OB.new(f'Env{k}', ENV.data); C_ENV.objects.link(o)
    mid = (s0 + PR_IN) / 2 + V((rnd.uniform(0.6, 1.2), rnd.uniform(-0.4, 0.4), rnd.uniform(0.4, 0.9)))
    for i in range(0, dur + 1, 3):
        t = i / dur; te_ = ease(t) * 0.25 + t * 0.75
        p = (1 - te_) ** 2 * s0 + 2 * (1 - te_) * te_ * mid + te_ ** 2 * PR_IN
        o.location = p; o.rotation_euler = (math.radians(rnd.uniform(-20, 20)), math.radians(10 * math.sin(t * 9 + k)), math.radians(90 + 25 * math.sin(t * 6 + k)))
        sc_ = 0.6 + 0.4 * math.sin(math.pi * min(1, t * 1.6)) if t < 0.85 else max(0.05, (1 - t) / 0.15)
        o.scale = (sc_, sc_, sc_)
        o.keyframe_insert('location', frame=f0 + i); o.keyframe_insert('rotation_euler', frame=f0 + i); o.keyframe_insert('scale', frame=f0 + i)
    show_ranges(o, [(f0, f1)])

# ---------------------------------------------------------------- B03 printer sheets -> the stack, B04 the stack becomes a tower
M_SHEET = img_mat('EmailSheet', f'{TX}/email_sheet.png', 0.6)
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5); bmesh.ops.scale(bm, vec=(0.297, 0.21, 1), verts=bm.verts)
uvl = bm.loops.layers.uv.new('UVMap')
for f_ in bm.faces:
    for lp in f_.loops: lp[uvl].uv = (lp.vert.co.y / 0.21 + 0.5, lp.vert.co.x / 0.297 + 0.5)
SHEET = mesh_obj('SheetLib', bm, M_SHEET, C_LIB)
CART_TOP = 0.62
box('TowerCart', (0.42, 0.34, 0.04), TOWER_P + V((0, 0, CART_TOP - 0.02)), M_DARK, bev=0.006)
for dx in (-0.18, 0.18):
    for dy in (-0.14, 0.14):
        box(f'TowerCartLeg{dx}{dy}', (0.03, 0.03, CART_TOP - 0.06), TOWER_P + V((dx, dy, (CART_TOP - 0.06) / 2 + 0.04)), M_STEEL)
        cyl(f'TowerCartWheel{dx}{dy}', 0.03, 0.025, TOWER_P + V((dx, dy, 0.03)), M_DARK, seg=10, axis='Y')
# tower: stacked-sheet edge material (fine bands + yellow wrapper every 52 mm)
M_STACK = bpy.data.materials.new('PaperStack'); M_STACK.use_nodes = True
Nt = M_STACK.node_tree.nodes; Lt = M_STACK.node_tree.links; Pt = Nt['Principled BSDF']
tct = Nt.new('ShaderNodeTexCoord'); sep = Nt.new('ShaderNodeSeparateXYZ'); Lt.new(tct.outputs['Object'], sep.inputs[0])
wv1 = Nt.new('ShaderNodeTexWave'); wv1.wave_type = 'BANDS'; wv1.bands_direction = 'Z'; wv1.inputs['Scale'].default_value = 60.0; Lt.new(tct.outputs['Object'], wv1.inputs['Vector'])
mm = Nt.new('ShaderNodeMath'); mm.operation = 'MODULO'; mm.inputs[1].default_value = 0.052; Lt.new(sep.outputs['Z'], mm.inputs[0])
lt_ = Nt.new('ShaderNodeMath'); lt_.operation = 'LESS_THAN'; lt_.inputs[1].default_value = 0.006; Lt.new(mm.outputs[0], lt_.inputs[0])
c1 = Nt.new('ShaderNodeMix'); c1.data_type = 'RGBA'; c1.inputs[6].default_value = (*srgb('#FBF9F3'), 1); c1.inputs[7].default_value = (*srgb('#DCD8CF'), 1)
Lt.new(wv1.outputs['Fac'], c1.inputs['Factor'])
c2 = Nt.new('ShaderNodeMix'); c2.data_type = 'RGBA'; Lt.new(lt_.outputs[0], c2.inputs['Factor']); Lt.new(c1.outputs[2], c2.inputs[6]); c2.inputs[7].default_value = (*srgb('#E8B33A'), 1)
Lt.new(c2.outputs[2], Pt.inputs['Base Color']); Pt.inputs['Roughness'].default_value = 0.7
bpt = Nt.new('ShaderNodeBump'); bpt.inputs['Strength'].default_value = 0.25; Lt.new(wv1.outputs['Fac'], bpt.inputs['Height']); Lt.new(bpt.outputs['Normal'], Pt.inputs['Normal'])
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(0.297, 0.21, 1.0), verts=bm.verts)
bmesh.ops.translate(bm, vec=(0, 0, 0.5), verts=bm.verts)
TOWER = mesh_obj('Tower', bm, M_STACK, C_PROP, TOWER_P + V((0, 0, CART_TOP)))
TOWER.rotation_euler = (0, 0, math.radians(90))
TOWER_TOP = 7.3 - CART_TOP
# height: 0 -> 0.06 while sheets land (B03), then grows to the tower in B04, stays tall until B13 (then a normal stack again)
tw_keys = [(1, 0.004), (336, 0.004), (420, 0.05), (512, 0.06), (520, 0.10), (600, TOWER_TOP), (2040, TOWER_TOP), (2041, 0.08), (FEND, 0.08)]
for f, h in tw_keys:
    TOWER.scale = (1, 1, h); TOWER.keyframe_insert('scale', frame=f)
for fc in iter_fcurves(TOWER.animation_data.action):
    for kp in fc.keyframe_points:
        if int(kp.co.x) == 2040: kp.interpolation = 'CONSTANT'
# sheets fly out of the printer's front onto the stack (334-420)
PR_OUT = V((PRINTER_P.x + 0.36, PRINTER_P.y, 1.02))
C_SHEETS = coll('SHEETS')
for k in range(16):
    f0 = 336 + k * 5; f1 = f0 + 14
    o = OB.new(f'PrSheet{k}', SHEET.data); C_SHEETS.objects.link(o)
    land = TOWER_P + V((0, 0, CART_TOP + 0.004 + (k + 1) * 0.0031 + 0.002))
    for i in range(0, 15, 2):
        t = i / 14.0; p = PR_OUT.lerp(land, t) + V((0, 0, 0.12 * math.sin(math.pi * t)))
        o.location = p; o.rotation_euler = (math.radians(6 * math.sin(t * 8 + k)), math.radians(-20 * (1 - t)), math.radians(90 + 4 * math.sin(k)))
        o.keyframe_insert('location', frame=f0 + i); o.keyframe_insert('rotation_euler', frame=f0 + i)
    show_ranges(o, [(f0, f1)])

# ---------------------------------------------------------------- B05 scale needle (dial faces +X)
keyv(NEEDLE_P, 'rotation_euler', [(1, (0, 0, 0)), (732, (0, 0, 0)), (765, (math.radians(-318), 0, 0)), (775, (math.radians(-296), 0, 0)),
                                  (786, (math.radians(-304), 0, 0)), (800, (math.radians(-300), 0, 0))])
# platform dips 1.5 cm when he steps on (725)
keyv(SCALE_PLATE, 'location', [(1, SCALE_PLATE.location.copy()), (722, SCALE_PLATE.location.copy()), (728, SCALE_PLATE.location + V((0, 0, -0.015))),
                               (736, SCALE_PLATE.location + V((0, 0, -0.008))), (745, SCALE_PLATE.location + V((0, 0, -0.012)))])

# ---------------------------------------------------------------- dock: conveyor pallets roll into the trailer, door, truck drives off
C_CONV = coll('CONVEYOR')
for k in range(3):
    o = inst(PAL_HALF, (DXC, CONV0.y + 0.6, CONV_Z), 0.0, C_CONV, name=f'ConvPallet{k}')
    fa = 852 + k * 16; fb = fa + 46
    keyv(o, 'location', [(fa, V((DXC, CONV0.y + 0.6, CONV_Z))), (fb, V((DXC, Y1 + 2.2, CONV_Z + 0.42)))])
    set_interp(o, 'LINEAR')
    show_ranges(o, [(1, fb)])
# hall-side pallets waiting on the conveyor start (static) so the loading reads as a flow
for k in range(2): inst(PAL_HALF, (DXC + 1.6, CONV0.y - 0.4 + k * 1.4, 0.0), 0.0, C_CONV, name=f'WaitPallet{k}')
# trailer roll door: open (up) -> rolls down 906-926 (shows the logo) -> stays down
TDOOR_PIV.scale = (1, 1, 0.03)
keyv(TDOOR_PIV, 'scale', [(1, (1, 1, 0.03)), (906, (1, 1, 0.03)), (926, (1, 1, 1.0))])
# truck pulls away after the button (1205): eases out 40 m, then is gone (the grid stays)
T0 = TRUCK.location.copy()
keyv(TRUCK, 'location', [(1, T0), (1212, T0), (1250, T0 + V((0, 6, 0))), (1300, T0 + V((0, 38, 0)))])
# v205 story-order rule: the truck is not seen before the VO says 'truck' (it was visible through the dock door behind the
# 392-billion board); it is at the dock only from the whip into the dock beat (script f846)
for o in (TRUCK, TDOOR_PIV, TDOOR):
    show_ranges(o, [(846, 1310)])
for o in OB:
    if o.name in ('TrailerInside', 'TrailerLight'): show_ranges(o, [(846, 1310)])
# dock door (hall): open from the start; closed while unseen (2100); rumbles up again in B21-B22 (3395-3490)
DOCK_DOOR.scale = (1, 1, 0.03)
keyv(DOCK_DOOR, 'scale', [(1, (1, 1, 0.03)), (2100, (1, 1, 0.03)), (2101, (1, 1, 1.0)), (3395, (1, 1, 1.0)), (3490, (1, 1, 0.03))])
for fc in iter_fcurves(DOCK_DOOR.animation_data.action):
    for kp in fc.keyframe_points:
        if int(kp.co.x) == 2100: kp.interpolation = 'CONSTANT'
# yard trucks: there until the paper replaces them (hidden from 3300, unseen)
for o in C_GRID.objects: pass
C_GRID_HIDE = OB.new('GridHider', None)

# ---------------------------------------------------------------- back roll-up wall (B17: 2700-2790) + the world map rides up with it
keyv(BACK_DOOR, 'scale', [(1, (1, 1, 1.0)), (2700, (1, 1, 1.0)), (2790, (1, 1, 0.03))])
for o_ in (WMAP, WMAP_FR):
    z0 = o_.location.z
    keyv(o_, 'location', [(1, o_.location.copy()), (2700, V((o_.location.x, 0, z0))), (2790, V((o_.location.x, 0, z0 + BWH * 0.97)))])
    show_ranges(o_, [(1, 2760)])

# ---------------------------------------------------------------- floor map D: the convoy of miniature trucks along I-95 + the trail
pts = I95_W
seg = [(pts[i + 1] - pts[i]).length for i in range(len(pts) - 1)]
L_I95 = sum(seg)
def path_at(s):
    s = max(0.0, min(L_I95, s)); acc = 0.0
    for i, l in enumerate(seg):
        if acc + l >= s:
            t = (s - acc) / l; p = pts[i].lerp(pts[i + 1], t); d = (pts[i + 1] - pts[i]).normalized(); return p, d
        acc += l
    return pts[-1], (pts[-1] - pts[-2]).normalized()
MINI_S = 1 / 70.0; SP = 0.22
S_END = L_I95 - 0.55                           # "almost" Miami: the line stops ~0.55 m short of the pin
def head(f):
    ks = [(1316, 1.0), (1427, 1.4), (1627, 2.0), (1700, 2.0 + (S_END - 2.0) * 0.45), (1790, S_END)]
    if f <= ks[0][0]: return ks[0][1]
    for (fa, sa), (fb, sb) in zip(ks, ks[1:]):
        if f <= fb: return sa + (sb - sa) * (f - fa) / (fb - fa)
    return S_END
NMINI = int(S_END / SP) + 1
C_MINI = coll('MINITRUCKS')
MINIS = []
for i in range(NMINI):
    o = OB.new(f'Mini{i:03d}', SEMI.data); C_MINI.objects.link(o); o.scale = (MINI_S,) * 3
    MINIS.append(o)
    first = None; last_vis = None
    for f in list(range(1310, 1800, 3)) + [1800]:
        s = head(f) - i * SP
        vis = s >= 0.0
        if vis and first is None: first = f
        p, d = path_at(max(0.0, s))
        o.location = p + V((0, 0, 0.006)); o.rotation_euler = (0, 0, math.atan2(d.x, -d.y))
        o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    set_interp(o, 'LINEAR')
    show_ranges(o, [(first or 1800, 2060)])
# glowing yellow trail along the line (bevel end keyed to the head)
cu = bpy.data.curves.new('Trail', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.011; cu.bevel_resolution = 2
sp_ = cu.splines.new('POLY'); sp_.points.add(len(pts) - 1)
for i, p in enumerate(pts):
    dd = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); nn = V((-dd.y, dd.x, 0))
    q = p + nn * 0.06; sp_.points[i].co = (q.x, q.y, 0.012, 1)
cu.use_fill_caps = True
TRAIL = OB.new('Trail', cu); C_MAP.objects.link(TRAIL); cu.materials.append(emit_mat('TrailGlow', '#FFD43A', 5.0)); TRAIL.visible_shadow = False
for f in list(range(1640, 1800, 4)) + [1800]:
    cu.bevel_factor_end = max(0.001, head(f) / L_I95); cu.keyframe_insert('bevel_factor_end', frame=f)
cu.bevel_factor_end = 0.001; cu.keyframe_insert('bevel_factor_end', frame=1639)
show_ranges(TRAIL, [(1640, 2060)])
# pins (red head on a steel pin) + flags
def pin(name, p, col):
    piv = OB.new(name, None); C_MAP.objects.link(piv); piv.location = p
    s = cyl(name + 'Stem', 0.008, 0.36, (0, 0, 0.18), M_STEEL, coll_=C_MAP, seg=10); s.parent = piv
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=0.045)
    h = mesh_obj(name + 'Head', bm, mat_basic(name + 'M', col, 0.3), C_MAP, (0, 0, 0.38)); h.parent = piv
    for pp in h.data.polygons: pp.use_smooth = True
    return piv
PIN_DC = pin('PinDC', DC_P + V((0.05, 0.0, 0.0)), '#E23B3B')
PIN_MIA = pin('PinMIA', MIA_P, '#E23B3B')
def flag(name, txt, p, rz):
    piv = OB.new(name, None); C_MAP.objects.link(piv); piv.location = p; piv.rotation_euler = (0, 0, rz)
    w_ = 0.12 + 0.052 * len(txt)
    b = box(name + 'Board', (w_, 0.012, 0.14), (w_ / 2 + 0.02, 0, 0.46), mat_basic(name + 'BM', '#FFFFFF', 0.4), coll_=C_MAP, bev=0.004); b.parent = piv
    t = text_obj(name + 'Txt', txt, 0.085, (w_ / 2 + 0.02, -0.0075, 0.46), (math.pi / 2, 0, 0), mat_basic(name + 'TM', '#1F2A30', 0.5), C_MAP); t.parent = piv
    return piv
FLAG_DC = flag('FlagDC', 'WASHINGTON, D.C.', DC_P + V((0.05, 0.0, 0.0)), 0.0)
FLAG_MIA = flag('FlagMIA', 'MIAMI', MIA_P, 0.0)
# bracket over the gap (lime), 1790+
p_end, _ = path_at(S_END)
GAP_C = (p_end + MIA_P) / 2

# ---------------------------------------------------------------- desk zone, the lone reader (B13-B16): stand, feeder, timer, dust, webs
STAND_P = V((-18.47, 0.0, DT))
C_READ = coll('READER_DESK')
box('StandBase', (0.20, 0.36, 0.02), STAND_P + V((0, 0, 0.01)), M_DARK, coll_=C_READ, bev=0.004)
STAND = box('StandBoard', (0.012, 0.34, 0.30), STAND_P + V((-0.05, 0, 0.17)), mat_basic('StandBoard', '#3A4A52', 0.4), coll_=C_READ, bev=0.003)
STAND.rotation_euler = (0, math.radians(-28), 0)
box('StandLip', (0.05, 0.34, 0.012), STAND_P + V((0.04, 0, 0.035)), M_DARK, coll_=C_READ)
FEED_P = V((-18.74, 0.36, DT))
box('Feeder', (0.26, 0.26, 0.20), FEED_P + V((0, 0, 0.10)), mat_basic('FeederBody', '#E8E6DF', 0.35), coll_=C_READ, bev=0.012)
box('FeederSlot', (0.004, 0.22, 0.012), FEED_P + V((0.131, -0.0, 0.17)), M_DARK, coll_=C_READ)
FEED_LED = box('FeederLED', (0.004, 0.02, 0.02), FEED_P + V((0.131, 0.09, 0.08)), emit_mat('FeedLED', '#3CFF7A', 8.0), coll_=C_READ)
box('FeederStack', (0.21, 0.297, 0.06), FEED_P + V((0, 0, 0.23)), M_STACK, coll_=C_READ)
TRAY_P = V((-18.44, -0.38, DT))
box('ReadTray', (0.26, 0.32, 0.02), TRAY_P + V((0, 0, 0.01)), mat_basic('Tray', '#2E9BAA', 0.4), coll_=C_READ, bev=0.004)
READ_PILE = box('ReadPile', (0.21, 0.297, 0.02), TRAY_P + V((0, 0, 0.03)), M_STACK, coll_=C_READ)
keyv(READ_PILE, 'scale', [(2053, (1, 1, 0.2)), (2630, (1, 1, 3.5)), (2654, (1, 1, 3.5))])
# timer on the desk (LCD readout added in devices.py)
TIMER_P = V((-18.36, 0.42, DT))
box('Timer', (0.12, 0.08, 0.07), TIMER_P + V((0, 0, 0.035)), mat_basic('TimerBody', '#E8B33A', 0.35), coll_=C_READ, bev=0.008)
TIMER_LCD = plane('TimerLCD', 0.10, 0.045, TIMER_P + V((0, 0.0605, 0.038)), emit_mat('TimerLCDm', '#1D2B25', 0.5), coll_=C_READ, rot=(math.pi / 2, 0, math.pi))   # faces +Y (north): readable from the open side
# sheets on the stand: each one comes out of the feeder slot, slides onto the stand, is read, then slides into the tray
STAND_M = STAND.matrix_world
def stand_frame(f):
    return STAND_P + V((-0.045, 0, 0.185))
SW_TIMES = [2053, 2110, 2160, 2300, 2350, 2400, 2445, 2490, 2535, 2580, 2625]
C_RS = coll('READ_SHEETS')
for k, f_in in enumerate(SW_TIMES):
    o = OB.new(f'ReadSheet{k}', SHEET.data); C_RS.objects.link(o)
    f_out = SW_TIMES[k + 1] if k + 1 < len(SW_TIMES) else 2654
    p_slot = FEED_P + V((0.15, 0, 0.17)); p_st = stand_frame(f_in) + V((0.004, 0, 0)); p_tr = TRAY_P + V((0, 0, 0.05 + k * 0.003))
    r_st = (0, math.radians(90 - 28), math.radians(90))
    keyv(o, 'location', [(f_in - 10, p_slot), (f_in, p_st), (f_out, p_st), (f_out + 8, p_st + V((0.06, -0.2, -0.1))), (f_out + 14, p_tr)])
    keyv(o, 'rotation_euler', [(f_in - 10, (0, math.radians(90), math.radians(90))), (f_in, r_st), (f_out, r_st), (f_out + 14, (0, 0, math.radians(90)))])
    show_ranges(o, [(max(2041, f_in - 10), min(2654, f_out + 14))])
for o in C_READ.objects: show_ranges(o, [(2041, 2690)])
# laptop + flip clock + lamp hidden while the reading kit is on the desk (the kit takes their place)
for o in LAPTOP_SET + [scr, lid]:
    show_ranges(o, [(1, 2040), (2691, FEND)])
for o in OB:
    if o.name.startswith(('FlipClock', 'FlipFlap')) and o.name not in ('FlipClockA', 'FlipClockB'): show_ranges(o, [(1, 2040), (2691, FEND)])
# dust: a grey noise film over the desk, printer and feeder; webs in three corners (alpha keyed 2440-2630, gone by 2700)
M_DUST = bpy.data.materials.new('Dust'); M_DUST.use_nodes = True; M_DUST.blend_method = 'BLEND' if hasattr(M_DUST, 'blend_method') else None
Nd = M_DUST.node_tree.nodes; Ld = M_DUST.node_tree.links; Pd = Nd['Principled BSDF']
nz = Nd.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 160.0; nz.inputs['Detail'].default_value = 8
crd = Nd.new('ShaderNodeValToRGB'); crd.color_ramp.elements[0].position = 0.35; crd.color_ramp.elements[1].position = 0.7
Ld.new(nz.outputs['Fac'], crd.inputs['Fac'])
DUSTV = Nd.new('ShaderNodeValue'); DUSTV.name = 'DustAmt'
mlt = Nd.new('ShaderNodeMath'); mlt.operation = 'MULTIPLY'; Ld.new(crd.outputs['Color'], mlt.inputs[0]); Ld.new(DUSTV.outputs[0], mlt.inputs[1])
Pd.inputs['Base Color'].default_value = (*srgb('#B9B2A6'), 1); Pd.inputs['Roughness'].default_value = 1.0
Ld.new(mlt.outputs[0], Pd.inputs['Alpha'])
for f, v in ((1, 0.0), (2440, 0.0), (2630, 0.6), (2660, 0.6), (2700, 0.0)):
    DUSTV.outputs[0].default_value = v; DUSTV.outputs[0].keyframe_insert('default_value', frame=f)
C_DUST = coll('DUST')
for nm, w_, h_, lc in (('DustPrinter', 0.62, 1.10, V((PRINTER_P.x, PRINTER_P.y, 1.302))),
                       ('DustFeeder', 0.26, 0.30, FEED_P + V((0, 0, 0.262))), ('DustCab', 0.5, 1.2, V((-16.35, 0.55, ROUTER_Z + 0.001)))):
    d_ = plane(nm, w_, h_, lc, M_DUST, coll_=C_DUST); d_.visible_shadow = False
# cobweb texture (PIL-free: drawn with a procedural radial/ring mask in the shader)
M_WEB = bpy.data.materials.new('Web'); M_WEB.use_nodes = True
Nw = M_WEB.node_tree.nodes; Lw = M_WEB.node_tree.links; Pw = Nw['Principled BSDF']
tcw = Nw.new('ShaderNodeTexCoord'); g1 = Nw.new('ShaderNodeTexGradient'); g1.gradient_type = 'RADIAL'; Lw.new(tcw.outputs['UV'], g1.inputs['Vector'])
w1 = Nw.new('ShaderNodeMath'); w1.operation = 'MULTIPLY'; w1.inputs[1].default_value = 14.0; Lw.new(g1.outputs['Fac'], w1.inputs[0])
w2 = Nw.new('ShaderNodeMath'); w2.operation = 'PINGPONG'; w2.inputs[1].default_value = 0.5; Lw.new(w1.outputs[0], w2.inputs[0])
w3 = Nw.new('ShaderNodeMath'); w3.operation = 'LESS_THAN'; w3.inputs[1].default_value = 0.04; Lw.new(w2.outputs[0], w3.inputs[0])
g2 = Nw.new('ShaderNodeTexGradient'); g2.gradient_type = 'SPHERICAL'; Lw.new(tcw.outputs['UV'], g2.inputs['Vector'])
wv2 = Nw.new('ShaderNodeTexWave'); wv2.wave_type = 'RINGS'; wv2.inputs['Scale'].default_value = 6.0; Lw.new(tcw.outputs['UV'], wv2.inputs['Vector'])
w4 = Nw.new('ShaderNodeMath'); w4.operation = 'GREATER_THAN'; w4.inputs[1].default_value = 0.93; Lw.new(wv2.outputs['Fac'], w4.inputs[0])
w5 = Nw.new('ShaderNodeMath'); w5.operation = 'MAXIMUM'; Lw.new(w3.outputs[0], w5.inputs[0]); Lw.new(w4.outputs[0], w5.inputs[1])
WEBV = Nw.new('ShaderNodeValue'); WEBV.name = 'WebAmt'
w6 = Nw.new('ShaderNodeMath'); w6.operation = 'MULTIPLY'; Lw.new(w5.outputs[0], w6.inputs[0]); Lw.new(WEBV.outputs[0], w6.inputs[1])
Pw.inputs['Base Color'].default_value = (0.92, 0.92, 0.9, 1); Lw.new(w6.outputs[0], Pw.inputs['Alpha'])
for f, v in ((1, 0.0), (2470, 0.0), (2630, 0.85), (2660, 0.85), (2700, 0.0)):
    WEBV.outputs[0].default_value = v; WEBV.outputs[0].keyframe_insert('default_value', frame=f)
for nm, lc, rot, s_ in (('WebLamp', (-18.62, 0.67, DT + 0.17), (math.pi / 2, 0, 0), 0.30),
                        ('WebPrinter', (PRINTER_P.x + 0.34, PRINTER_P.y + 0.36, 1.12), (math.pi / 2, 0, math.radians(45)), 0.36),
                        ('WebCab', (-16.62, 0.0, ROUTER_Z + 0.16), (math.pi / 2, 0, math.pi / 2), 0.34)):
    w_ = plane(nm, s_, s_, lc, M_WEB, coll_=C_DUST, rot=rot); w_.visible_shadow = False
for o in C_DUST.objects: show_ranges(o, [(FEND + 5, FEND + 6)])     # dust + webs read as see-through overlays near the lens: removed (year counter + clock carry the beat)
# wall-clock hands over the Poly Haven clock face (spin fast in B15-B16)
vl.update()
cpts = [o.matrix_world @ V(c) for o in CLOCK.children_recursive if o.type == 'MESH' for c in o.bound_box]
CL_C = V(((min(p.x for p in cpts) + max(p.x for p in cpts)) / 2, max(p.y for p in cpts) + 0.004, (min(p.z for p in cpts) + max(p.z for p in cpts)) / 2))
CL_R = (max(p.x for p in cpts) - min(p.x for p in cpts)) / 2
HAND_H = OB.new('ClockHourPiv', None); C_PROP.objects.link(HAND_H); HAND_H.location = CL_C
HAND_M = OB.new('ClockMinPiv', None); C_PROP.objects.link(HAND_M); HAND_M.location = CL_C + V((0, 0.003, 0))
hh = box('ClockHour', (0.022, 0.004, CL_R * 0.5), (0, 0, CL_R * 0.22), M_DARK, coll_=C_PROP); hh.parent = HAND_H
hm = box('ClockMin', (0.014, 0.004, CL_R * 0.78), (0, 0, CL_R * 0.36), M_RED, coll_=C_PROP); hm.parent = HAND_M
keyv(HAND_M, 'rotation_euler', [(1, (0, math.radians(60), 0)), (2364, (0, math.radians(60 + 30), 0)), (2430, (0, math.radians(60 + 30 + 360 * 4), 0)),
                                (2630, (0, math.radians(60 + 30 + 360 * 40), 0))], 'LINEAR')
keyv(HAND_H, 'rotation_euler', [(1, (0, math.radians(300), 0)), (2364, (0, math.radians(302), 0)), (2430, (0, math.radians(302 + 120), 0)),
                                (2630, (0, math.radians(302 + 1200), 0))], 'LINEAR')
# hide the clock's own baked hands? (they are part of its mesh; ours sit on top, close to the face)

# ---------------------------------------------------------------- field E: readers' units (figures added in perf.py), calendar, podium, DONE pile
CAL_P = V((-27.5, -7.0, 0.0))
C_CAL = coll('CALENDAR')
M_CALF = mat_basic('CalFrame', '#2E9BAA', 0.4)
for dy in (-1.75, 1.75):
    box(f'CalPost{dy}', (0.2, 0.2, 5.2), CAL_P + V((0, dy, 2.6)), M_CALF, coll_=C_CAL, bev=0.02)
box('CalBeam', (0.3, 3.9, 0.3), CAL_P + V((0, 0, 5.2)), M_CALF, coll_=C_CAL, bev=0.02)
CAL_BOARD = box('CalBoard', (0.08, 3.3, 3.6), CAL_P + V((0, 0, 3.2)), mat_basic('CalPage', '#FBF8F0', 0.6), coll_=C_CAL)
box('CalHeader', (0.09, 3.3, 0.7), CAL_P + V((0.005, 0, 4.7)), mat_basic('CalHead', '#D8332F', 0.45), coll_=C_CAL)
for k in range(6): cyl(f'CalRing{k}', 0.035, 0.12, CAL_P + V((0.06, -1.25 + k * 0.5, 5.05)), M_STEEL, coll_=C_CAL, seg=10, axis='X')
text_obj('CalHeadTxt', 'DAY', 0.5, CAL_P + V((0.06, 0, 4.7)), (math.pi / 2, 0, math.pi / 2), mat_basic('CalHeadT', '#FFFFFF', 0.4, emit=0.3), C_CAL)
# 23 page flaps fall over the top (each a thin page rotating about the ring line, 3020-3150)
CAL_PG = []
for k in range(23):
    piv = OB.new(f'CalPagePiv{k}', None); C_CAL.objects.link(piv); piv.location = CAL_P + V((0.06 + 0.002 * (23 - k), 0, 4.35))
    pg = box(f'CalPage{k}', (0.004, 3.2, 3.3), (0, 0, -1.65), mat_basic('CalPage', '#FBF8F0', 0.6), coll_=C_CAL); pg.parent = piv
    f0 = 3020 + round(k * 130 / 23)
    keyv(piv, 'rotation_euler', [(1, (0, math.radians(-35), 0)), (f0, (0, math.radians(-35), 0)), (f0 + 3, (0, math.radians(-190), 0))])
    CAL_PG.append(pg)
PODIUM_P = V((-22.9, 2.4, 0.0))
box('Podium', (0.45, 0.45, 1.1), PODIUM_P + V((0, 0, 0.55)), M_YELLOW, coll_=C_FIELD, bev=0.02)
box('PodiumTop', (0.5, 0.5, 0.06), PODIUM_P + V((0, 0, 1.13)), M_DARK, coll_=C_FIELD, bev=0.01)
BTN_FIELD = cyl('ButtonField', 0.08, 0.06, PODIUM_P + V((0, 0, 1.19)), M_GREENB, coll_=C_FIELD)
# field board on the back beam (faces the field, -X): "1,000,000 READERS" then "READ" turns green (devices.py adds readouts)
FB_P = V((X0 - 0.5, 0, BWH + 1.1))
FBOARD = box('FieldBoard', (0.15, 8.0, 1.6), FB_P, M_DARK, coll_=C_FIELD, bev=0.03)
# ---------------------------------------------------------------- B22: paper mountains where the trucks stood
C_PAPER = coll('PAPER')
M_MOUNT = M_STACK.copy(); M_MOUNT.name = 'PaperMountain'
Nm = M_MOUNT.node_tree.nodes
for n in Nm:
    if n.type == 'MATH' and n.operation == 'MODULO': n.inputs[1].default_value = 0.6
    if n.type == 'MATH' and n.operation == 'LESS_THAN': n.inputs[1].default_value = 0.07
    if n.type == 'TEX_WAVE': n.inputs['Scale'].default_value = 4.0
def mountain(name, c, r, h, seed):
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=48, y_segments=48, size=r)
    rr = random.Random(seed)
    ph = [rr.uniform(0, 6.28) for _ in range(4)]
    for v in bm.verts:
        d = math.sqrt(v.co.x ** 2 + v.co.y ** 2) / r
        bump = 0.08 * math.sin(v.co.x * 0.35 + ph[0]) * math.sin(v.co.y * 0.3 + ph[1]) + 0.05 * math.sin(v.co.x * 0.9 + ph[2])
        v.co.z = h * max(0.0, (1 - d ** 1.6)) * (1 + bump)
        # terraced (stacked reams): quantise height to 0.6 m steps a little
        v.co.z = round(v.co.z / 0.6) * 0.6 * 0.5 + v.co.z * 0.5
    o = mesh_obj(name, bm, M_MOUNT, C_PAPER, c)
    for p in o.data.polygons: p.use_smooth = True
    return o
MTS = []
for k, (dx, dy, r, h) in enumerate(((0, 70, 45, 32), (-70, 110, 60, 48), (60, 120, 55, 42), (-150, 190, 80, 60), (140, 210, 85, 66),
                                    (-20, 260, 110, 85), (230, 320, 120, 90), (-260, 330, 130, 95), (0, 420, 160, 120), (-46, 30, 30, 22), (48, 36, 32, 26))):
    MTS.append(mountain(f'Mountain{k}', V((DXC + dx, Y1 + dy, 0)), r, h, 40 + k))
# a ream-covered apron in front of the door + loose ream drifts (near-camera detail)
for k in range(140):
    ang = rnd.uniform(0, math.tau); rr_ = rnd.uniform(3.0, 22.0)
    p = V((DXC + rnd.uniform(-14, 14), Y1 + 5 + rnd.uniform(0, 20), 0))
    src = PAL_FULL if rnd.random() < 0.5 else PAL_HALF
    o = inst(src, p, rnd.uniform(0, 6.28), C_PAPER, s=rnd.uniform(1.0, 1.6))
# avalanche: a sheet-slab of loose reams slides off the nearest mountain flank (3560-3610)
AVA = []
for k in range(36):
    p0 = V((DXC - 6 + rnd.uniform(-3, 3), Y1 + 28 + rnd.uniform(-2, 2), 9 + rnd.uniform(0, 5)))
    p1 = V((DXC - 4 + rnd.uniform(-5, 5), Y1 + 12 + rnd.uniform(-3, 3), 0.03))
    o = inst(REAM, p0, rnd.uniform(0, 6.28), C_PAPER, s=1.0, name=f'Ava{k}')
    f0 = 3556 + rnd.randint(0, 14)
    keyv(o, 'location', [(1, p0), (f0, p0), (f0 + 34, p1)])
    keyv(o, 'rotation_euler', [(1, (0, 0, o.rotation_euler.z)), (f0, (0, 0, o.rotation_euler.z)), (f0 + 34, (rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4), o.rotation_euler.z + rnd.uniform(-2, 2)))])
    AVA.append(o)
for o in C_PAPER.objects: show_ranges(o, [(3300, FEND)])
for o in C_GRID.objects: show_ranges(o, [(1, 3299)])
print('PROPS_DONE minis', NMINI, 'L_I95', round(L_I95, 2))
