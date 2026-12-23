# ---- stage 4: highlight devices, the plate, pre-rendered panel images, set visibility, compositor grade
C_DEV = coll('DEVICES')
LIME, CYAN, RED = '#AAFF28', '#3CE6FF', '#FF3A48'
# ---- plate on the CROWE 1 cars (front bumper, +X)
def plate_on(car, name):
    if not car: return None
    vl.update(); pts = [car.matrix_world @ V(b) for b in car.bound_box]
    mx = max(p.x for p in pts); cy = sum(p.y for p in pts) / 8; mnz = min(p.z for p in pts); h = max(p.z for p in pts) - mnz
    pl = S.plane_uv(name, 0.52, 0.11, C_DEV); pl.data.materials.append(bpy.data.materials['PlateM'])
    pl.location = V((mx + 0.012, cy, mnz + h * 0.33)); S.face_dir(pl, (1, 0, 0)); pl.parent = car; pl.matrix_parent_inverse = car.matrix_world.inverted()
    return pl
ST['plate'].hide_render = True; ST['plate'].hide_viewport = True
PL1 = plate_on(CAR, 'PlateCar'); PL2 = plate_on(PARK, 'PlateParked')
if PL1: show_ranges(PL1, [(1937, 2119)])
if PL2: show_ranges(PL2, [(2960, 3065)])
def plate_box(pl, name, ranges):
    if not pl: return
    b = S.frame_border(name, 0.56, 0.15, LIME, C_DEV, 0.025, 14.0); b.parent = pl; b.location = (0, -0.006, 0); b.rotation_euler = (0, 0, 0)
    show_ranges(b, ranges)
plate_box(PL1, 'PlateLime1', [(2050, 2119)]); plate_box(PL2, 'PlateLime2', [(2995, 3012)])
# ---- outlines (inverted hull, emissive) on named objects, on their words
def ol(o, col, ranges, thick=0.006, st=12.0):
    if not o: return None
    x = S.outline(o, col, C_DEV, thick, st); x.parent = o.parent
    if o.parent: x.matrix_parent_inverse = o.matrix_parent_inverse.copy(); x.location = o.location; x.rotation_euler = o.rotation_euler; x.scale = o.scale
    show_ranges(x, ranges); return x
ol(CL['canister'], RED, [(498, 552)], 0.007, 10.0)
ol(HO['star'], LIME, [(2538, 2595), (1520, 1540)], 0.004, 16.0)
ol(ST['road_star'], LIME, [(1988, 2036)], 0.004, 16.0)
ol(HO['backpack'], LIME, [(1520, 1532)], 0.006, 6.0) if False else None
# crime panel borders pulse red as each passes the camera
for k, nm in enumerate(('PanelCash_bd_m', 'PanelWill_bd_m', 'PanelShop_bd_m')):
    e_ = bpy.data.materials[nm].node_tree.nodes['E'].inputs['Strength']
    ev_key(e_, 1, 4.0)
    for f in range(1615 + k * 12, 1840, 36): ev_key(e_, f, 4.0); ev_key(e_, f + 6, 16.0); ev_key(e_, f + 14, 4.0)
# ---- memory panel image + card states; Victor portrait overlay
CAMP = bpy.data.objects.new('PreCam', bpy.data.cameras.new('PreCam')); sc.collection.objects.link(CAMP)
PRE = os.path.join(os.path.dirname(OUT), 'pre'); os.makedirs(PRE, exist_ok=True)
def prerender(name, f, loc, tgt, lens, w, h, fstop=11):
    old = sc.camera; sc.camera = CAMP; CAMP.location = loc; CAMP.rotation_euler = (V(tgt) - V(loc)).to_track_quat('-Z', 'Y').to_euler()
    CAMP.data.lens = lens; CAMP.data.dof.use_dof = False
    r = sc.render; rx, ry, sp, ud = r.resolution_x, r.resolution_y, sc.cycles.samples, sc.cycles.use_denoising
    r.resolution_x, r.resolution_y = w, h; sc.cycles.samples = 24; sc.cycles.use_denoising = True; r.use_compositing = False
    r.image_settings.file_format = 'PNG'; p = os.path.join(PRE, name + '.png')
    if not os.path.exists(p) or os.environ.get('FIC_PRE_FORCE'):
        sc.frame_set(f); r.filepath = p; bpy.ops.render.render(write_still=True)
    r.resolution_x, r.resolution_y, sc.cycles.samples, sc.cycles.use_denoising = rx, ry, sp, ud; r.use_compositing = True; sc.camera = old
    return p
DEFERRED_VIS = True
vis_ranges = {'SET_CLINIC': [(1, 1519)], 'SET_HOSP': [(1520, 1614), (2372, 2952)], 'SET_DREAM': [(1615, 1834), (2120, 2371)],
              'SET_STREET': [(1835, 2119), (2953, 3065)], 'SET_PENT': [(3066, FEND)]}
def set_vis(cname, ranges):
    c = bpy.data.collections.get(cname)
    for o in list(c.all_objects):
        if o.type == 'LIGHT' and o.data.type == 'SUN':
            continue
        ad = o.animation_data
        if ad and ad.action and any(fc.data_path == 'hide_render' for fc in iter_fcurves(ad.action)): continue
        show_ranges(o, ranges)
for cn, rg in vis_ranges.items(): set_vis(cn, rg)
# suns: light only their own set ranges (energy keys)
for sun, rg in ((HO['sun'], vis_ranges['SET_HOSP']), (ST['sun'], vis_ranges['SET_STREET'])):
    en = sun.data.energy; sun.data.energy = 0.0; sun.data.keyframe_insert('energy', frame=1)
    for a, b in rg:
        sun.data.energy = 0.0; sun.data.keyframe_insert('energy', frame=a - 1); sun.data.energy = en; sun.data.keyframe_insert('energy', frame=a)
        sun.data.keyframe_insert('energy', frame=b); sun.data.energy = 0.0; sun.data.keyframe_insert('energy', frame=b + 1)
    for fc in iter_fcurves(sun.data.animation_data.action):
        for k_ in fc.keyframe_points: k_.interpolation = 'CONSTANT'
A.hide_lib()
starw_ = HO['star'].matrix_world.translation.copy()
p_bed = prerender('bedside', 1525, HO['star_c'] + V((-0.15, -0.75, 0.32)), HO['star_c'] + V((0, 0, 0.0)), 32, 512, 512)
p_cross = prerender('crosswalk', 1906, W3(-12.0, -1.9, 1.25), W3(2.0, -0.6, 0.6), 24, 700, 450)
p_vic = prerender('victor', 476, EYES(VIC, 476) + VIC.WD(476, (0.62, 0.05, 0.0)), EYES(VIC, 476) + V((0, 0, -0.03)), 70, 410, 510)
p_rep = prerender('replay', 476, EYES(VIC, 476) + VIC.WD(476, (1.5, 0.75, 0.0)) + V((0, 0, -0.1)), EYES(VIC, 476) + V((0, 0, -0.25)), 34, 640, 400)
S.swap_img(THOUGHT_M, p_bed); S.swap_img(REPLAY_M, p_rep)
_mp = DR['mem_plane']
if _mp.animation_data: _mp.animation_data_clear()
states(DR['mem_m'], [(1, os.path.relpath(p_cross, UI)), (2170, 'dcard_1.png'), (2280, 'dcard_2.png')])

for nm in ('crosswalk', 'victor', 'replay', 'bedside'): pass
POR = S.plane_uv('VictorPortrait', 0.41, 0.51, C_DEV); POR.data.materials.append(S.img_mat('VictorPortraitM', p_vic, 1.3)); POR.parent = DR['panel_mem']
POR.location = (-0.385, -0.006, 0.005); show_ranges(POR, [(2170, 2371)])
# ---- compositor: glare, grade, memory/dream teal grade, bright bloom/flare transitions, vignette
ng = bpy.data.node_groups.new('Comp', 'CompositorNodeTree'); sc.compositing_node_group = ng
ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
N = ng.nodes; Lk = ng.links; rl_ = N.new('CompositorNodeRLayers'); out_ = N.new('NodeGroupOutput'); cur = rl_.outputs['Image']
gl = N.new('CompositorNodeGlare'); Lk.new(cur, gl.inputs['Image'])
try: gl.inputs['Type'].default_value = 'Fog Glow'; gl.inputs['Threshold'].default_value = 1.0; gl.inputs['Strength'].default_value = 0.5
except Exception as e: print('glare', e)
cur = gl.outputs['Image']
cv = N.new('CompositorNodeCurveRGB'); cv.name = 'Grade'; Lk.new(cur, cv.inputs['Image'])
c = cv.mapping.curves[3]; c.points[0].location = (0.0, 0.0); c.points[1].location = (1.0, 1.0)
c.points.new(0.06, 0.04); c.points.new(0.25, 0.21); c.points.new(0.75, 0.82); cv.mapping.update()
hs = N.new('CompositorNodeHueSat'); hs.name = 'Sat'; Lk.new(cv.outputs['Image'], hs.inputs['Image'])
MEMR = [(1615, 1834), (1835, 2119), (2120, 2371)]
sat = hs.inputs['Saturation']
def rkey(inp, ranges, v_in, v_out):
    inp.default_value = v_out; inp.keyframe_insert('default_value', frame=1)
    for a, b in ranges:
        inp.default_value = v_out; inp.keyframe_insert('default_value', frame=a - 1); inp.default_value = v_in; inp.keyframe_insert('default_value', frame=a)
        inp.keyframe_insert('default_value', frame=b); inp.default_value = v_out; inp.keyframe_insert('default_value', frame=b + 1)
rkey(sat, MEMR, 0.62, 1.08)
cur = hs.outputs['Image']
tint = N.new('ShaderNodeMix'); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'; Lk.new(cur, tint.inputs[6]); tint.inputs[7].default_value = (*srgb('#BFF4FF'), 1)
rkey(tint.inputs['Factor'], MEMR, 0.8, 0.0)
cur = tint.outputs[2]
lift = N.new('ShaderNodeMix'); lift.data_type = 'RGBA'; lift.blend_type = 'SCREEN'; Lk.new(cur, lift.inputs[6]); lift.inputs[7].default_value = (*srgb('#2F7F8C'), 1)
rkey(lift.inputs['Factor'], MEMR, 0.22, 0.0)
cur = lift.outputs[2]
# bright transitions (never black): bloom into the dream, the flare, bloom out of the dream
fl = N.new('ShaderNodeMix'); fl.data_type = 'RGBA'; fl.blend_type = 'MIX'; Lk.new(cur, fl.inputs[6]); fl.inputs[7].default_value = (*srgb('#E9FFFF'), 1)
ff = fl.inputs['Factor']
for f, v in ((1, 0), (1600, 0), (1608, 0.85), (1612, 0.9), (1620, 0), (1922, 0), (1928, 0.92), (1933, 0.9), (1940, 0), (2362, 0), (2368, 0.85), (2374, 0.6), (2380, 0)):
    ff.default_value = v; ff.keyframe_insert('default_value', frame=f)
cur = fl.outputs[2]
el = N.new('CompositorNodeEllipseMask'); el.inputs['Size'].default_value = (0.95, 0.85)
bl = N.new('CompositorNodeBlur'); Lk.new(el.outputs['Mask'], bl.inputs['Image']); bl.inputs['Size'].default_value = (220, 220); bl.name = 'BLR_vig'
vm = N.new('ShaderNodeMapRange'); Lk.new(bl.outputs['Image'], vm.inputs['Value']); vm.inputs['To Min'].default_value = 0.88; vm.inputs['To Max'].default_value = 1.0
vx = N.new('ShaderNodeMix'); vx.data_type = 'RGBA'; vx.blend_type = 'MULTIPLY'; vx.inputs['Factor'].default_value = 1.0
Lk.new(cur, vx.inputs[6]); Lk.new(vm.outputs['Result'], vx.inputs[7]); cur = vx.outputs[2]
Lk.new(cur, out_.inputs[0])
print('DEV_DONE')
