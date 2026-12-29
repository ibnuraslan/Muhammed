# exec'd from film.py: the one camera (per-shot key lists, PCHIP inside a shot; keys <= 4 frames apart = a hard reframe),
# compositor (highlight outlines by object index, glare, NL-K grade), render settings, save.
for o in list(OB):
    if o.type == 'CAMERA': bpy.data.objects.remove(o, do_unlink=True)
camd = bpy.data.cameras.new('FilmCam'); cam = OB.new('FilmCam', camd); sc.collection.objects.link(cam); sc.camera = cam
camd.sensor_fit = 'AUTO'; camd.sensor_width = 36; camd.clip_start = 0.01; camd.clip_end = 300
camd.dof.use_dof = False            # plan: DOF off everywhere (no blur), macros sharp
CK = {s: [] for s in SH}
def ck(s, f, loc, tgt, lens):
    CK[s].append((f, V(loc), V(tgt), lens))
def mid(a, b, t=0.5): return V(a).lerp(V(b), t)
def hw(f, up=0.07, fwd=0.05): return W.head(f, up, fwd)
def hm(f, up=0.06, fwd=0.05): return M.head(f, up, fwd)
def EYE_R(f): return eye_c('Woman_Eye_R', f)
def refl(p):                         # mirror image of a point in the bathroom mirror plane (y = WY - 0.012)
    yy = BX.y + WY - 0.012; return V((p.x, 2 * yy - p.y, p.z))

# ---- S1 (1-196) hook: 3/4 front close-up between her and the mirror (head + shoulders, eyes upper third), slow push
# v206 (director audit): a real push-in on the hook, from head + shoulders (her hand rises into frame) to the close-up
ck(1, 1, hw(1) + V((0.78, 0.46, 0.02)), hw(1) + V((0, 0, -0.10)), 40); ck(1, 70, hw(70) + V((0.55, 0.45, 0.01)), hw(70) + V((0.01, 0, -0.08)), 42)   # stays inside the room (mirror wall y 0.61)
ck(1, 130, hw(130) + V((0.36, 0.42, 0.0)), hw(130) + V((0.01, 0, -0.05)), 46); ck(1, 196, hw(196) + V((0.46, 0.22, 0.02)), hw(196) + V((0, 0, -0.04)), 42)
# ---- S2 (197-335) arc round her right side (target stays on her) to over the right shoulder, onto the reflection; push + zoom
ck(2, 197, hw(197) + V((0.46, 0.21, 0.02)), hw(197) + V((0, 0, -0.04)), 42); ck(2, 228, hw(228) + V((0.56, -0.06, 0.05)), hw(228) + V((0, -0.07, -0.03)), 36)
ck(2, 262, hw(262) + V((0.32, -0.36, 0.08)), refl(hw(262)) + V((0, 0, -0.05)), 36); ck(2, 300, hw(300) + V((0.25, -0.24, 0.07)), refl(hw(300)) + V((0.02, 0, -0.02)), 60)
ck(2, 335, hw(335) + V((0.23, -0.16, 0.065)), refl(hw(335)) + V((0.03, 0, -0.012)), 110)
# v206: the same move continues into her reflected RIGHT eye: brow, nose bridge and hair edge stay in frame; the worm moves on it
ck(2, 372, hw(372) + V((0.27, -0.15, 0.06)), refl(EYE_R(372)) + V((0.004, 0, 0.004)), 330); ck(2, 412, hw(412) + V((0.275, -0.145, 0.058)), refl(EYE_R(412)) + V((0.002, 0, 0.003)), 420)



# ---- S4 (413-499) her face as the eye opens (logo panel behind her), arc round in front of her to behind her left shoulder:
# the doctor leaning in, examining her eye (his face to camera, the bright window behind him)
TS_CAM = V((19.05, -0.85, 1.62)); TS_TGT = V((20.05, 1.60, 1.50))
ck(4, 413, V((19.80, 0.40, 1.32)), hw(413) + V((0, 0, 0.02)), 70); ck(4, 487, V((19.92, 0.33, 1.30)), hw(487) + V((0, 0, 0.0)), 62)
# v206 story order: the doctor first appears on 'Doctors' (8.12 s, f488)
ck(4, 489, V((21.30, 0.36, 1.48)), hm(489) + V((0, 0, -0.06)), 44); ck(4, 519, V((21.36, 0.50, 1.50)), hm(519) + V((0, 0, -0.02)), 56)
# ---- S5 (500-757) fast push back into the macro: needle draws the slit, membrane arc, forceps draw the worm out, rise with it
ck(5, 520, em(0.30, -1.15, 0.02), em(0.08, 0.0, -0.01), 100); ck(5, 540, em(0.20, -0.72, -0.01), SLIT_P.lerp(base_pt(0.0, 0.0), 0.45) + E, 100)
SLT = SLIT_P.lerp(base_pt(0.0, 0.0), 0.45) + E      # between the incision and the worm's middle (world)
ck(5, 560, em(0.17, -0.66, -0.02), SLT, 100); ck(5, 600, em(0.20, -0.66, -0.01), SLT, 100)
# v207: cut to the doctor at work (his face, over her shoulder), back to the macro for the extraction, cut to her reaction
ck(5, 601, V((21.30, 0.36, 1.48)), hm(601) + V((0, 0, -0.05)), 50); ck(5, 655, V((21.34, 0.46, 1.49)), hm(655) + V((0, 0, -0.04)), 58)
ck(5, 656, em(0.25, -0.64, 0.01), SLT, 100); ck(5, 668, em(0.24, -0.66, 0.01), SLT, 100)
WMID = lambda f: E + tip_at(f) - TIPDIR * 0.055 + V((0, 0, -0.025))     # middle of the worm as it comes out (world)
ck(5, 690, em(0.26, -0.70, 0.02), SLIT_P.lerp(tip_at(690), 0.5) + E, 100)
ck(5, 712, WMID(712) + V((0.10, -0.78, 0.05)), WMID(712), 100); ck(5, 735, WMID(735) + V((0.13, -0.83, 0.07)), WMID(735), 100)
ck(5, 736, V((19.80, 0.40, 1.32)), hw(736) + V((0, 0, 0.01)), 66); ck(5, 757, V((19.86, 0.37, 1.31)), hw(757), 72)
# ---- S6 (758-905) the worm in the dish on the tick ruler (3 cm glows), from the wall side (the doctor beyond); his nod; push down
ck(6, 758, DISH_C + V((0.06, 0.12, 0.21)), DISH_C + V((0.0, 0.0, 0.003)), 70); ck(6, 820, DISH_C + V((-0.03, 0.13, 0.21)), DISH_C + V((0.0, -0.004, 0.003)), 80)
ck(6, 822, V((19.10, 2.62, 1.60)), hm(822) + V((0, 0, -0.04)), 48); ck(6, 870, V((19.02, 2.64, 1.62)), hm(870) + V((0, 0, -0.04)), 56)
ck(6, 872, DISH_C + V((0.004, 0.03, 0.17)), DISH_C + V((0, 0, 0.0)), 50); ck(6, 905, DISH_C + V((0.0, 0.002, 0.045)), DISH_C + V((0, 0, 0.0)), 50)
# ---- S7 (906-1253) gradient: the parasite floats (outline), boom down to the skin block as the fly arrives, bite, larvae, glide, whip
# v206: the parasite in context (inside the fat layer on the cut face), then up to the whole skin block
ck(7, 906, FW + V((0.04, -0.62, 0.10)), FW + V((0.02, 0, 0.0)), 45); ck(7, 950, CX + V((0.10, -1.70, 0.80)), CX + V((-0.10, -0.40, 0.25)), 40)
ck(7, 995, CX + V((0.55, -2.10, 1.10)), CX + V((0.15, -0.30, 0.38)), 40)
# v207: the doctor explains (desk side, his face) between the cutaway beats
ck(7, 996, V((19.10, 2.62, 1.60)), hm(996) + V((0, 0, -0.04)), 48); ck(7, 1035, V((19.04, 2.64, 1.61)), hm(1035) + V((0, 0, -0.04)), 55)
ck(7, 1036, CX + V((0.80, -2.05, 1.15)), CX + V((0.45, -0.40, 0.68)), 38); ck(7, 1080, CX + V((0.55, -1.75, 0.85)), BITE + V((0, -0.05, 0.10)), 42)
ck(7, 1135, CX + V((0.40, -1.60, 0.75)), BITE + V((0, -0.05, 0.02)), 45)
# v207: her reaction in the armchair (over the empty stool side), then the worm travels under the skin
ck(7, 1136, V((19.05, 0.42, 1.48)), hw(1136), 76); ck(7, 1170, V((19.12, 0.41, 1.47)), hw(1170), 84)
ck(7, 1171, CX + V((-0.05, -1.42, 0.58)), CX + V((-0.15, -0.45, 0.23)), 48); ck(7, 1234, CX + V((-0.45, -1.35, 0.55)), CX + V((-0.50, -0.45, 0.22)), 48)
ck(7, 1253, CX + V((-0.42, -1.35, 0.55)), CX + V((0.25, -0.45, 0.30)), 40)
# ---- S8 (1254-1430) the globe: his fingertip on Nigeria (glow), arc to the UK, four rings; rise over the desk end to his face
ck(8, 1254, V((17.80, 1.05, 1.25)), mid(TOUCH, hm(1254), 0.30), 46); ck(8, 1290, V((18.10, 1.52, 1.08)), TOUCH + V((0, 0, 0.03)), 70)
sc.frame_set(1300); bpy.context.view_layer.update()
ARC_MID = GLB_.matrix_world @ arcp[NA // 2]; ARC_END = GLB_.matrix_world @ arcp[-1]
ck(8, 1316, V((18.00, 1.50, 1.16)), mid(TOUCH, ARC_MID, 0.6), 58); ck(8, 1340, V((17.94, 1.50, 1.22)), mid(ARC_MID, ARC_END, 0.4), 50)
ck(8, 1376, V((17.86, 1.95, 1.30)), GLOBE_C + V((0, 0, 0.08)), 44); ck(8, 1398, V((17.88, 2.20, 1.42)), mid(GLOBE_C, hm(1398), 0.62), 36)
ck(8, 1430, V((17.92, 2.62, 1.52)), mid(GLOBE_C, hm(1430), 0.66), 34)   # his head stays in frame as the camera rises
# ---- S9 (1431-1671) behind her left shoulder onto the doctor: his open palm toward her ("inside her body"); then over his
# shoulder onto her (logo panel behind her): recoil, disbelief, head shakes
ck(9, 1431, V((21.42, 0.30, 1.47)), hm(1431) + V((0, 0, -0.08)), 42); ck(9, 1490, V((21.35, 0.34, 1.46)), hm(1490) + V((0.1, 0, -0.10)), 40)
ck(9, 1532, V((21.30, 0.38, 1.46)), hm(1532) + V((0, 0, -0.04)), 48)
ck(9, 1535, V((19.05, 0.42, 1.48)), hw(1535), 80); ck(9, 1671, V((19.16, 0.40, 1.47)), hw(1671), 92)

# ---- S10 (1672-1800) v206: ONE final shot in the mirror: extreme close-up of her reflected eye with the worm ("before she
# finally saw it in the mirror"), pulling back to her face in the mirror as she flinches; the camera keeps moving to the last frame
ck(10, 1672, hw(1672) + V((0.27, -0.15, 0.06)), refl(EYE_R(1672)) + V((0.004, 0, 0.004)), 420); ck(10, 1722, hw(1722) + V((0.27, -0.155, 0.062)), refl(EYE_R(1722)) + V((0.003, 0, 0.0)), 330)
ck(10, 1766, hw(1766) + V((0.25, -0.17, 0.065)), refl(hw(1766)) + V((0.02, 0, -0.02)), 110); ck(10, 1800, hw(1800) + V((0.26, -0.20, 0.07)), refl(hw(1800)) + V((0.03, 0, -0.04)), 85)






def key_camera():
    prev = None; cuts = set()
    for s, (a, b) in SH.items():
        ks = sorted(CK[s], key=lambda k: k[0])
        segs = [[ks[0]]]
        for k in ks[1:]:
            if k[0] - segs[-1][-1][0] <= 4: segs.append([k])
            else: segs[-1].append(k)
        for si, seg in enumerate(segs):
            f0 = a if si == 0 else seg[0][0]
            f1 = (segs[si + 1][0][0] - 1) if si + 1 < len(segs) else b
            if si + 1 < len(segs): cuts.add(f1)
            fr = [k[0] for k in seg]
            if len(fr) == 1: fr, seg = [fr[0], fr[0] + 1], [seg[0], seg[0]]
            ch = [pchip(fr, [k[1][i] for k in seg]) for i in range(3)]
            ct = [pchip(fr, [k[2][i] for k in seg]) for i in range(3)]
            cl = pchip(fr, [k[3] for k in seg])
            for f in range(f0, f1 + 1):
                loc = V([c(f) for c in ch]); tgt = V([c(f) for c in ct])
                e = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
                if prev is not None: e.make_compatible(prev)
                prev = e
                cam.location = loc; cam.rotation_euler = e; camd.lens = cl(f)
                cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f); camd.keyframe_insert('lens', frame=f)
        cuts.add(b)
    for idb in (cam, camd):
        for fc in iter_fcurves(idb.animation_data.action):
            for k in fc.keyframe_points:
                k.interpolation = 'CONSTANT' if int(round(k.co.x)) in cuts else 'LINEAR'
    return cuts
CUTS = key_camera(); sc['cuts'] = sorted(CUTS)

# ---------------- compositor: outlines on the named objects (lime worm, white mirror frame, yellow fly, cyan skin, lime eye)
LIME, WHITE, YEL, CYN = '#B6FF3A', '#FFFFFF', '#FFE14D', '#4FE3FF'
ng = bpy.data.node_groups.new('CompWTF', 'CompositorNodeTree'); sc.compositing_node_group = ng
ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
N = ng.nodes; Lk = ng.links
rl_ = N.new('CompositorNodeRLayers'); out_ = N.new('NodeGroupOutput'); cur = rl_.outputs['Image']
bpy.context.view_layer.use_pass_object_index = True
def on(f, hold=36, peak=1.0, r=6): return [(1, 0.0), (f, 0.0), (f + r, peak), (f + r + hold, peak * 0.85), (f + 2 * r + hold, 0.0)]
# v202: eye outline off (director review)
DEV = [('eye', 5, LIME, [(1, 0.0)]), ('mirror', 2, WHITE, on(246, 30)), ('worm', 1, LIME, on(344, 40) + []),
       ('fly', 3, YEL, on(1078, 30)), ('skin', 4, CYN, on(1196, 30))]
WORM2 = [(1, 0.0),   # v202: worm outline off at f344-392 and f714-757 (director review)
         (776, 0.0), (782, 1.0), (812, 0.85), (818, 0.0), (925, 0.0), (931, 1.0), (961, 0.85), (967, 0.0)]
def comp_dev(name, idx, col, ramp):
    global cur
    idm = N.new('CompositorNodeIDMask'); idm.name = 'IDM_' + name
    Lk.new(rl_.outputs['Object Index'] if 'Object Index' in rl_.outputs else rl_.outputs['IndexOB'], idm.inputs['ID value'])
    idm.inputs['Index'].default_value = idx; idm.inputs['Anti-Alias'].default_value = True
    mb_ = N.new('CompositorNodeBlur'); mb_.name = 'MBL_' + name; Lk.new(idm.outputs['Alpha'], mb_.inputs['Image']); mb_.inputs['Size'].default_value = (4, 4)
    th = N.new('ShaderNodeMapRange'); th.clamp = True; th.inputs['From Min'].default_value = 0.3; th.inputs['From Max'].default_value = 0.65
    Lk.new(mb_.outputs['Image'], th.inputs['Value']); msk = th.outputs['Result']
    st = N.new('ShaderNodeValue'); st.name = 'STR_' + name
    for f, v in ramp:
        st.outputs[0].default_value = v; st.outputs[0].keyframe_insert('default_value', frame=f)
    dl = N.new('CompositorNodeDilateErode'); dl.name = 'DIL_' + name; Lk.new(msk, dl.inputs['Mask'])
    try: dl.inputs['Type'].default_value = 'Distance'
    except Exception: pass
    dl.inputs['Size'].default_value = 5
    sub = N.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'; sub.use_clamp = True; Lk.new(dl.outputs['Mask'], sub.inputs[0]); Lk.new(msk, sub.inputs[1])
    bl = N.new('CompositorNodeBlur'); bl.name = 'BLR_' + name; Lk.new(sub.outputs[0], bl.inputs['Image']); bl.inputs['Size'].default_value = (3, 3)
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; Lk.new(bl.outputs['Image'], mul.inputs[0]); Lk.new(st.outputs[0], mul.inputs[1])
    mul2 = N.new('ShaderNodeMath'); mul2.operation = 'MULTIPLY'; Lk.new(mul.outputs[0], mul2.inputs[0]); mul2.inputs[1].default_value = 1.6
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'ADD'; mx.clamp_factor = False
    Lk.new(mul2.outputs[0], mx.inputs['Factor']); Lk.new(cur, mx.inputs[6]); mx.inputs[7].default_value = (*srgb(col), 1)
    cur = mx.outputs[2]
for d_ in DEV:
    comp_dev(d_[0], d_[1], d_[2], [(1, 0.0)])   # v205: every outline off (MASTER_CHECKLIST Dec 28: no stray glowing outlines)
# (no glare node: Fog Glow cost ~5 s/frame on CPU; emissive devices are bright enough without it)
cv = N.new('CompositorNodeCurveRGB'); cv.name = 'Grade'; Lk.new(cur, cv.inputs['Image'])
c_ = cv.mapping.curves[3]; c_.points[0].location = (0.0, 0.0); c_.points[1].location = (1.0, 1.0)
c_.points.new(0.06, 0.035); c_.points.new(0.25, 0.18); c_.points.new(0.75, 0.82); cv.mapping.update()
hs = N.new('CompositorNodeHueSat'); hs.name = 'Sat'; Lk.new(cv.outputs['Image'], hs.inputs['Image']); hs.inputs['Saturation'].default_value = 1.25
Lk.new(hs.outputs['Image'], out_.inputs[0])
sc.render.use_compositing = True; sc.render.compositor_device = 'CPU'
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = -1.75

# ---------------- render cost: Burley SSS (random-walk SSS cost ~6 s per macro frame on CPU; the look is near identical)
for m_ in bpy.data.materials:
    if m_.node_tree:
        for n_ in m_.node_tree.nodes:
            if n_.type == 'BSDF_PRINCIPLED':
                try: n_.subsurface_method = 'BURLEY'
                except Exception: pass
# ---------------- render settings (final) + VO strip
r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 60; sc.frame_start = 1; sc.frame_end = FEND
sc.cycles.samples = 64; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transparent_max_bounces = 12
sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
r.use_motion_blur = False; r.use_persistent_data = True
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'
r.filepath = '//render/WTF007_####.png'
if bpy.data.collections.get('LIB'): bpy.data.collections['LIB'].hide_render = True
if not sc.sequence_editor: sc.sequence_editor_create()
for s_ in list(sc.sequence_editor.strips_all if hasattr(sc.sequence_editor, 'strips_all') else []):
    sc.sequence_editor.strips.remove(s_)
if os.path.exists(VO):
    try: sc.sequence_editor.strips.new_sound('VO', VO, 1, 1)
    except Exception as e: print('VO strip', e)
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('FILM_SAVED', OUT, 'cuts', sorted(CUTS))
