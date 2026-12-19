"""LicensedIdentity v101 - the film: sets, acting, camera, screens.  blender -b cast.blend --python s02_film.py -- PH_DIR UI_DIR OUT.blend
One camera, 21 shots, timed to the client VO (li.py LINE_S). Sets sit far apart; the camera moves between them through
white "portal" flashes on screens (a full-frame emissive flash parented to the camera, 3 frames)."""
import bpy, sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "li.py")).read())
a_ = sys.argv[sys.argv.index("--") + 1:]
PH, UI, OUT = a_[0], a_[1], a_[2]
BRAND = os.path.join(HERE, "..", "..", "assets", "brand")
S = sc
S.frame_start, S.frame_end = 1, END
S.render.fps = 60
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 1080, 1920, 100
rnd = random.Random(7)
LOG = []


def ui(n): return os.path.join(UI, n)


# ------------------------------------------------------------------ render settings + look
S.render.engine = 'CYCLES'
cy = S.cycles
cy.samples = 64; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.04
cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transmission_bounces = 6; cy.transparent_max_bounces = 12
cy.caustics_reflective = False; cy.caustics_refractive = False
S.render.use_persistent_data = True
S.render.use_simplify = True; S.render.simplify_subdivision_render = 1; cy.texture_limit_render = '2048'
S.view_settings.view_transform = 'Standard'; S.view_settings.look = 'Medium High Contrast'; S.view_settings.exposure = -0.25
S.render.image_settings.file_format = 'PNG'; S.render.filepath = "//frames/LicensedIdentity_"

# ------------------------------------------------------------------ world: calibrated sky (camera rays), soft white light otherwise
EDGE = (0.0331, 0.5624, 0.5958); GLOW = (0.4264, 0.5901, 0.6361); NIGHT_E = (0.0197, 0.3601, 0.3902); NIGHT_G = (0.08, 0.45, 0.5)
w = D.worlds.new("LI_World"); S.world = w; w.use_nodes = True; nt = w.node_tree
for n in list(nt.nodes): nt.nodes.remove(n)
out = nt.nodes.new("ShaderNodeOutputWorld")
tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sep.inputs[0])
mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -0.05; mr.inputs["From Max"].default_value = 0.45
nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
day = nt.nodes.new("ShaderNodeMix"); day.data_type = 'RGBA'; day.inputs["A"].default_value = (*GLOW, 1); day.inputs["B"].default_value = (*EDGE, 1)
nt.links.new(mr.outputs["Result"], day.inputs["Factor"])
night = nt.nodes.new("ShaderNodeMix"); night.data_type = 'RGBA'; night.inputs["A"].default_value = (*NIGHT_G, 1); night.inputs["B"].default_value = (*NIGHT_E, 1)
nt.links.new(mr.outputs["Result"], night.inputs["Factor"])
dn = nt.nodes.new("ShaderNodeMix"); dn.data_type = 'RGBA'; dn.name = "DAYNIGHT"
nt.links.new(day.outputs["Result"], dn.inputs["A"]); nt.links.new(night.outputs["Result"], dn.inputs["B"])
bg_cam = nt.nodes.new("ShaderNodeBackground"); nt.links.new(dn.outputs["Result"], bg_cam.inputs[0])
bg_amb = nt.nodes.new("ShaderNodeBackground"); bg_amb.inputs[0].default_value = (0.92, 0.97, 1.0, 1); bg_amb.inputs[1].default_value = 0.45
bg_amb.name = "AMB"
lp = nt.nodes.new("ShaderNodeLightPath"); mx = nt.nodes.new("ShaderNodeMixShader")
nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); nt.links.new(bg_amb.outputs[0], mx.inputs[1]); nt.links.new(bg_cam.outputs[0], mx.inputs[2])
nt.links.new(mx.outputs[0], out.inputs[0])


def night_key(f, v):
    s_ = dn.inputs["Factor"]; s_.default_value = v; s_.keyframe_insert("default_value", frame=f)
    a = bg_amb.inputs[1]; a.default_value = 0.45 - 0.2 * v; a.keyframe_insert("default_value", frame=f)


night_key(1, 0.0)
sun_d = D.lights.new("Sun", 'SUN'); sun_d.energy = 2.6; sun_d.angle = math.radians(3); sun_d.color = (1.0, 0.95, 0.88)
sun = link(D.objects.new("Sun", sun_d)); sun.rotation_euler = (R_(42), 0, R_(35))


def sun_key(f, rx, rz, e):
    sun.rotation_euler = (R_(rx), 0, R_(rz)); sun.keyframe_insert("rotation_euler", frame=f)
    sun_d.energy = e; sun_d.keyframe_insert("energy", frame=f)


sun_key(1, 42, 35, 2.6)


def area(name, loc, tgt, e, size=1.5, col=(1, 1, 1), shape='RECTANGLE', sx=None):
    l = D.lights.new(name, 'AREA'); l.energy = e * 0.4; l.color = col; l.shape = shape; l.size = size
    if sx: l.size_y = sx
    o = link(D.objects.new(name, l)); o.location = loc
    c = o.constraints.new('TRACK_TO'); c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
    t = link(D.objects.new(name + "_t", None)); t.location = tgt; c.target = t
    return o


def point(name, loc, e, col=(1.0, 0.8, 0.55), r=0.1):
    l = D.lights.new(name, 'POINT'); l.energy = e * 0.6; l.color = col; l.shadow_soft_size = r
    o = link(D.objects.new(name, l)); o.location = loc; return o


# ------------------------------------------------------------------ Poly Haven assets (CC0): appended once, placed as linked copies
_PH = {}


def fix_paths(imgs, base):
    idx = {}
    for root_, _, files in os.walk(base):
        for fn in files: idx[fn] = os.path.join(root_, fn)
    for im in imgs:
        bn = os.path.basename(im.filepath.replace("\\", "/"))
        if bn in idx: im.filepath = idx[bn]

CREDITS = set()


def ph(name, loc, rz=0.0, s=1.0, lod=0):
    if name not in _PH:
        path = [os.path.join(PH, name, f) for f in os.listdir(os.path.join(PH, name)) if f.endswith(".blend")][0]
        before_img = set(D.images)
        with D.libraries.load(path, link=False) as (src, dst):
            dst.objects = list(src.objects)
        fix_paths(set(D.images) - before_img, os.path.dirname(path))
        keep = []
        for o in dst.objects:
            if o is None or o.type != 'MESH': continue
            nm = o.name
            if lod == 0 and any(k in nm for k in ("LOD1", "LOD2", "LOD3")): continue
            if lod == 1 and "LOD1" not in nm: continue
            keep.append(o)
        _PH[name] = keep
        CREDITS.add(name)
    root = link(D.objects.new("PH_" + name, None))
    for o in _PH[name]:
        c = o.copy(); link(c); mb = o.matrix_world.copy(); c.parent = root; c.matrix_parent_inverse = Matrix.Identity(4); c.matrix_basis = mb
    root.location = loc; root.rotation_euler = (0, 0, R_(rz)); root.scale = (s, s, s)
    return root


# ------------------------------------------------------------------ cast
NAMES = ["LEAD", "DBL", "EMP", "G1", "G2", "STRANGER"]
A = {n: Actor(n) for n in NAMES}
prime_faces(A.values())
LEAD, DBL, EMP, G1, G2, STR = (A[n] for n in NAMES)
PARK = {n: (-50 - 3 * i, -50) for i, n in enumerate(NAMES)}  # off-set parking when not in a shot
for n, a in A.items():
    a.stand(0, PARK[n], 0); a.arms_idle(0); a.spine(0)

# ------------------------------------------------------------------ camera + portal flash
cd = D.cameras.new("CAM"); CAM = link(D.objects.new("CAM", cd)); S.camera = CAM
cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24.0; cd.sensor_width = 13.5; cd.clip_start = 0.02; cd.clip_end = 600
CT = link(D.objects.new("CAM_tgt", None))
trk = CAM.constraints.new('TRACK_TO'); trk.target = CT; trk.track_axis = 'TRACK_NEGATIVE_Z'; trk.up_axis = 'UP_Y'
CUTS = []


def ck(f, loc, tgt, lens=32.0):
    CAM.location = loc; CT.location = tgt; cd.lens = lens
    CAM.keyframe_insert("location", frame=f); CT.keyframe_insert("location", frame=f); cd.keyframe_insert("lens", frame=f)


def cut(f):
    CUTS.append(f)


def overlay(name, img, f0, f1, lens, dist=0.3, alpha=True, strength=1.0, scale=1.0, offset=(0, 0)):
    """camera-parented full-frame (9:16) overlay plane."""
    h = dist * 24.0 / lens * scale; w_ = h * 9 / 16 if img.endswith((".png",)) and scale == 1.0 else h * 9 / 16
    m = mat_img("OV_" + name, img, strength=strength, alpha=alpha)
    p = plane("OV_" + name, w_, h, (offset[0] * h, offset[1] * h, -dist), m=m)
    p.parent = CAM
    p.visible_shadow = False; p.visible_diffuse = False; p.visible_glossy = False
    vis_obj([p], f0, f1)
    return p


# portal flash = a bright dissolve, never a fully white frame (director note): emission mixed over transparency,
# its strength keyed per flash below (peak 0.55: the scene always shows through)
FLASH = D.materials.new("FLASH"); FLASH.use_nodes = True
_nt = FLASH.node_tree; [_nt.nodes.remove(n_) for n_ in list(_nt.nodes)]
_out = _nt.nodes.new("ShaderNodeOutputMaterial"); _em = _nt.nodes.new("ShaderNodeEmission"); _tr = _nt.nodes.new("ShaderNodeBsdfTransparent")
_mx = _nt.nodes.new("ShaderNodeMixShader"); _em.inputs["Color"].default_value = (1, 1, 1, 1); _em.inputs["Strength"].default_value = 1.0
_nt.links.new(_tr.outputs[0], _mx.inputs[1]); _nt.links.new(_em.outputs[0], _mx.inputs[2]); _nt.links.new(_mx.outputs[0], _out.inputs["Surface"])
FLASH_FAC = _mx.inputs[0]
flash_pl = plane("PORTAL_FLASH", 0.3, 0.3, (0, 0, -0.05), m=FLASH); flash_pl.parent = CAM
flash_pl.visible_shadow = False; flash_pl.visible_diffuse = False; flash_pl.visible_glossy = False
FLASHES = []


def portal(f):
    """white flash f-2..f+1 with the camera teleport at f."""
    FLASHES.append((f - 2, f + 1)); cut(f)


# ------------------------------------------------------------------ shared props
M_SCREEN_BLACK = mat("ScreenGlass", (0.01, 0.012, 0.015), rough=0.08)
M_PLASTIC = mat("PlasticDark", (0.03, 0.035, 0.04), rough=0.35)
M_ALU = mat("Alu", (0.75, 0.77, 0.8), rough=0.28, metal=1.0)
M_WHITE = mat("WhiteGloss", (0.85, 0.87, 0.88), rough=0.25, coat=0.3)
M_TEAL = mat("TealWall", hexc("#1AA6B7"), rough=0.6)
M_TEAL2 = mat("TealDeep", hexc("#0E7C91"), rough=0.55)


def device(name, w_, h_, d_, loc, rot, img, frame_col=M_PLASTIC, strength=1.3):
    """a phone/tablet/monitor: bevelled body + emissive screen plane on its front (+Z local)."""
    body = box(name, (w_, h_, d_), loc, m=frame_col, bevel=min(w_, h_) * 0.06, rot=rot)
    scr = plane(name + "_scr", w_ * 0.92, h_ * 0.9, (0, 0, d_ / 2 + 0.0008), m=mat_img("SCR_" + os.path.basename(img), img, strength) if img else M_SCREEN_BLACK)
    scr.parent = body
    return body, scr


def screen_states(body, name, w_, h_, d_, imgs, frames, strength=1.3, end=None):
    """stacked screen planes on a device; image i visible from frames[i] to frames[i+1]-1."""
    planes = []
    for i, (img, f0) in enumerate(zip(imgs, frames)):
        f1 = frames[i + 1] - 1 if i + 1 < len(frames) else (end or END)
        p = plane("%s_s%d" % (name, i), w_ * 0.92, h_ * 0.9, (0, 0, d_ / 2 + 0.0009 + 0.0002 * i), m=mat_img("SCR_" + os.path.basename(img), img, strength))
        p.parent = body; vis_obj([p], f0, f1); planes.append(p)
    return planes


def own(obj, f, actor=None, bone=None):
    owner_switch(obj, f, actor.obj if actor else None, bone, log=lambda *x: LOG.append(x))


exec(open(os.path.join(HERE, "f_sets.py")).read())
exec(open(os.path.join(HERE, "f_shots_a.py")).read())
exec(open(os.path.join(HERE, "f_shots_b.py")).read())

# per-set render visibility: only the active set is in the scene for a frame (render cost + memory)
SET_ACTIVE = [((-30, 30), [(1, L[2] + 2), (L[39] - 2, END)]),          # booth
              ((85, 115), [(L[2] - 2, L[3] + 2), (L[13] - 2, L[39] + 2)]),  # office
              ((165, 260), [(L[3] - 2, L[8] + 2)]),                       # street
              ((285, 320), [(L[8] - 2, L[9] + 2), (L[11] - 2, L[13] + 2)]),  # apartment
              ((385, 420), [(L[9] - 2, L[10] + 2)]),                       # bank
              ((470, 540), [(L[10] - 2, L[11] + 2)])]                      # rally
skip = set()
for a in A.values():
    skip.update(o.name for o in a.objs)
for o in D.objects:
    if o.constraints and any(c.type == 'CHILD_OF' for c in o.constraints):
        skip.add(o.name); skip.update(c.name for c in o.children_recursive)
    if o.parent == CAM: skip.add(o.name)
skip.update({"CAM", "CAM_tgt", "Sun", "PORTAL_FLASH"})
S.frame_set(1)
nset = 0
for o in list(D.objects):
    if o.name in skip or o.type not in ('MESH', 'LIGHT', 'CURVE'): continue
    x = o.matrix_world.translation.x
    for (x0, x1), rngs in SET_ACTIVE:
        if x0 <= x <= x1:
            own_r = VIS.get(o.name, [(1, END)])
            out_r = []
            for a0, b0 in own_r:
                for a1, b1 in rngs:
                    lo, hi = max(a0, a1), min(b0, b1)
                    if lo <= hi: out_r.append((lo, hi))
            VIS[o.name] = out_r if out_r else [(END + 5, END + 5)]
            nset += 1
            break
print("SET_VIS objects", nset)
# style grade on asset textures (STYLE_BIBLE: +20-40 % saturation on environments; characters untouched)
CHAR_MATS = set()
for a in A.values():
    for o in a.objs:
        if o.type == 'MESH':
            CHAR_MATS.update(m.name for m in o.data.materials if m)
nsat = 0
for m in D.materials:
    if m.name in CHAR_MATS or not m.use_nodes or m.name.startswith(("SCR_", "OV_", "SIGN_", "PAD", "PANEL", "HOLO", "LIC", "PASS", "Logo", "Echoself")):
        continue
    nt_ = m.node_tree
    for nd in list(nt_.nodes):
        if nd.type == 'TEX_IMAGE' and nd.image and any(k in nd.image.name.lower() for k in ("diff", "albedo", "color", "col_")):
            for lk in list(nd.outputs['Color'].links):
                hs = nt_.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 1.38; hs.inputs['Value'].default_value = 1.06
                nt_.links.new(nd.outputs['Color'], hs.inputs['Color']); nt_.links.new(hs.outputs['Color'], lk.to_socket); nsat += 1
print("STYLE_SAT", nsat)


def tint_mat(match, col, fac):
    """mix an asset material's base colour toward a flat saturated colour (grey/black assets cannot be saturated by HSV)."""
    n_ = 0
    for o in D.objects:
        if o.type != 'MESH' or not o.parent or not o.parent.name.startswith("PH_" + match): continue
        for m in o.data.materials:
            if not m or not m.use_nodes or m.get("tinted"): continue
            b = m.node_tree.nodes.get("Principled BSDF")
            if not b: continue
            src = b.inputs["Base Color"].links[0].from_socket if b.inputs["Base Color"].is_linked else None
            mx = m.node_tree.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MIX'
            mx.inputs['Factor'].default_value = fac; mx.inputs['B'].default_value = (*col, 1)
            if src: m.node_tree.links.new(src, mx.inputs['A'])
            else: mx.inputs['A'].default_value = b.inputs["Base Color"].default_value
            m.node_tree.links.new(mx.outputs['Result'], b.inputs["Base Color"]); m["tinted"] = 1; n_ += 1
    return n_


print("TINT", tint_mat("metal_office_desk", (0.95, 0.42, 0.12), 0.55), tint_mat("modern_arm_chair", (0.85, 0.25, 0.08), 0.6),
      tint_mat("sofa_02", (0.9, 0.35, 0.1), 0.5), tint_mat("steel_frame_shelves", (0.95, 0.6, 0.1), 0.5))
finalize_vis()
# ------------------------------------------------------------------ finish: flashes, camera cuts, interpolation, VO
for f0, f1 in FLASHES:
    for f, v in ((f0 - 1, False), (f0, True), (f1 + 1, False)):
        flash_pl.hide_render = not v; flash_pl.hide_viewport = not v
        flash_pl.keyframe_insert("hide_render", frame=f); flash_pl.keyframe_insert("hide_viewport", frame=f)
set_interp(flash_pl, 'CONSTANT', "hide")
for f0, f1 in FLASHES:          # f0 = f-2 .. f1 = f+1, teleport at f
    for f, v in ((f0 - 1, 0.0), (f0, 0.35), (f0 + 1, 0.55), (f1 - 1, 0.55), (f1, 0.3), (f1 + 1, 0.0)):   # 0.8 still clipped to pure white
        FLASH_FAC.default_value = v; FLASH_FAC.keyframe_insert("default_value", frame=f)
flash_pl.hide_render = True
for idb in (CAM, CT, cd):
    ad = idb.animation_data
    for fc in iter_fcurves(ad.action):
        for kp in fc.keyframe_points:
            kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
        fc.update()
        kps = sorted(fc.keyframe_points, key=lambda k: k.co.x)
        for f in CUTS:
            for k0, k1 in zip(kps, kps[1:]):
                if k0.co.x < f and abs(k1.co.x - f) < 0.5:
                    k0.interpolation = 'CONSTANT'
for a in A.values():
    quat_continuity(a.obj)
    fcs = [fc for fc in iter_fcurves(a.obj.animation_data.action)]
    rootx = [fc for fc in fcs if fc.data_path == 'pose.bones["root"].location']
    jumps = set()
    for fc in rootx:
        kps = sorted(fc.keyframe_points, key=lambda k: k.co.x)
        for k0, k1 in zip(kps, kps[1:]):
            if abs(k1.co.y - k0.co.y) > 4.0: jumps.add((k0.co.x, k1.co.x))
    for fc in fcs:
        if not any(t in fc.data_path for t in ('"root"', 'IK_', 'Pole_')): continue
        kps = sorted(fc.keyframe_points, key=lambda k: k.co.x)
        for k0, k1 in zip(kps, kps[1:]):
            for a0, a1 in jumps:
                if k0.co.x >= a0 - 0.5 and k1.co.x <= a1 + 0.5: k0.interpolation = 'CONSTANT'
    LOG.append(("teleports", a.name, sorted(jumps)))
    print("TELEPORTS", a.name, sorted(jumps))
# desk clamp: done after saving, by s03_desk_clamp.py (needs the saved file's evaluation)
se = S.sequence_editor_create()
VO = os.path.join(HERE, "..", "LicensedIdentity_v101_VO.mp3")
if os.path.exists(VO):
    strips = se.strips if hasattr(se, "strips") else se.sequences
    strips.new_sound("VO", VO, channel=1, frame_start=1)
S.frame_set(1)
open(os.path.join(os.path.dirname(OUT), "ph_used.txt"), "w").write("\n".join(sorted(CREDITS)))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("FILM_SAVED", OUT, "cuts", CUTS)
