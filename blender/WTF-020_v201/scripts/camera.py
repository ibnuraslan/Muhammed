# WTF-020 camera (exec'd from build.py). Per-shot key poses -> PCHIP per component, baked every frame; hard cuts between shots
# (the last frame of a shot is CONSTANT so motion blur never smears across a cut). Track-to with world up: level horizon.
def wpos(o, f):
    sc.frame_set(f); bpy.context.view_layer.update(); return o.matrix_world.translation.copy()
K = {s: [] for s in SH}
UPDOWN = {5}          # S5: straight top-down with the head at the TOP of the frame (the branches hang like roots)
def ck(s, f, loc, tgt, lens=35.0): K[s].append((f, V(loc), V(tgt), lens))
bpy.context.view_layer.update()
FACE = lambda f: eyes() if True else None
def face(f):
    sc.frame_set(f); return eyes()
SPC = V((TFX + 0.36, 0.0, TRAY_Z + 0.08))
M = M0
# S1 hook: 3/4 medium from across the table, fast push in, then crane down over the opened sponge
f1 = face(1)
ck(1, 1, (TFX + 1.50, -0.85, 1.50), (TFX - 0.05, 0.05, 1.22), 30); ck(1, 70, (TFX + 1.35, -0.72, 1.46), (TFX + 0.05, 0.02, 1.18), 32)
ck(1, 130, (TFX + 1.10, -0.45, 1.30), (TFX + 0.10, 0.0, 1.12), 32); ck(1, 200, (SPC.x + 0.62, -0.16, SPC.z + 0.30), (SPC.x - 0.10, 0.0, SPC.z + 0.27), 30)
# S2 macro: hundreds of tails wriggling in their canals (upper part of the face), lateral track
TC = M + V((TIPC.x, TIPC.y, 0))
ck(2, 201, TC + V((-0.30, -0.62, 0.95)), TC + V((-0.15, -0.05, 0.0)), 30); ck(2, 340, TC + V((0.25, -0.66, 1.0)), TC + V((0.05, -0.05, 0.0)), 30)
# S3: rise to see the whole tree while the glow pulse runs to the head, then down onto the head
hpos = wpos(hroot, 500)
ck(3, 341, TC + V((0.26, -0.66, 1.0)), TC + V((0.05, -0.05, 0.0)), 30); ck(3, 420, M + V((0.2, -1.2, 4.3)), M + V((0.0, 0.2, 0.0)), 32)
ck(3, 470, M + V((0.15, -3.0, 1.35)), hpos + V((0, 0.3, 0)), 32); ck(3, 553, M + V((0.32, -3.05, 0.42)), hpos + V((0, 0.05, 0.02)), 32)
# S4: the tree regrows from the head along the tunnels; the camera rises behind the growth front
ck(4, 554, M + V((0.30, -3.10, 0.45)), hpos + V((0, 0.12, 0)), 32); ck(4, 650, M + V((0.25, -3.0, 1.1)), M + V((0.0, -1.6, 0.0)), 32)
ck(4, 780, M + V((0.15, -2.6, 2.6)), M + V((0.0, -0.3, 0.0)), 32); ck(4, 900, M + V((0.05, -2.4, 4.4)), M + V((0.0, 0.4, 0.0)), 32)
# S5: top-down, head at the top: "like the roots of a tree"
ck(5, 901, M + V((0.0, 0.25, 7.3)), M + V((0.0, 0.25, 0.0)), 30); ck(5, 970, M + V((0.0, 0.15, 6.5)), M + V((0.0, 0.15, 0.0)), 30)
# S6 deck: MAIN reacts (face + the opened sponge)
ck(6, 971, (TFX + 1.05, -0.62, 1.50), (TFX - 0.15, 0.03, 1.38), 34); ck(6, 1026, (TFX + 0.90, -0.50, 1.48), (TFX - 0.15, 0.03, 1.40), 36)
# S7 gut cutaway: orbit over the sliced fork
G = G0V
ck(7, 1027, G + V((-1.4, -2.2, 1.9)), G + V((0.1, 0.0, -0.25)), 32); ck(7, 1110, G + V((-0.2, -2.0, 1.75)), G + V((0.25, 0.0, -0.25)), 32)
ck(7, 1190, G + V((0.9, -1.75, 1.55)), G + V((0.35, 0.0, -0.25)), 34)
# S8 wide of the whole face, tips light up, counter at the top
ck(8, 1191, M + V((-0.6, -4.4, 5.0)), M + V((0.0, 0.5, 0.0)), 30); ck(8, 1420, M + V((0.6, -4.0, 5.6)), M + V((0.0, 0.6, 0.0)), 30)
# S9 deck: MAIN leans in over the sponge (low across the table)
ck(9, 1421, (TFX + 1.10, 0.46, 1.40), (TFX - 0.12, -0.02, 1.40), 32); ck(9, 1525, (TFX + 0.92, 0.38, 1.38), (TFX - 0.05, -0.02, 1.36), 33)
# S10 macro: the three stolon tails, slow 40 deg orbit
sp = sum((s[0].location for s in STOL), V()) / 3
r0 = STOL[0][0]; sc.frame_set(1); ang0 = r0.rotation_euler.z
d0 = V((math.cos(ang0), math.sin(ang0), 0)); sd0 = V((-math.sin(ang0), math.cos(ang0), 0))
def mid(f): return wpos(r0, f) + d0 * 0.27
for f, sdist, up, back in ((1526, 0.80, 0.55, 0.30), (1600, 0.52, 0.38, 0.15), (1660, 0.40, 0.30, 0.08), (1731, 0.38, 0.28, 0.05),
                           (1765, 0.45, 0.30, 0.10), (1810, 0.55, 0.34, 0.18)):
    m = mid(f); ck(10, f, m + sd0 * sdist + V((0, 0, up)) - d0 * back, m, 34)
# S11: low, looking up as the stolons swim off into the water
s0 = lambda f: wpos(STOL[0][0], f)
ck(11, 1811, sp + V((0.15, -0.80, 0.30)), s0(1811).lerp(sp, 0.3), 30); ck(11, 1845, sp + V((0.1, -0.85, 0.36)), s0(1845).lerp(sp, 0.35), 30)
ck(11, 1880, sp + V((0.05, -0.95, 0.42)), s0(1880).lerp(sp, 0.4), 30)
# S12 deck: back to the frame-1 composition, slow drift in (no static ending)
ck(12, 1881, (TFX + 1.65, -0.92, 1.50), (TFX - 0.05, 0.05, 1.24), 30); ck(12, FEND, (TFX + 1.40, -0.76, 1.46), (TFX - 0.04, 0.04, 1.26), 32)

def key_camera():
    CAM.rotation_mode = 'XYZ'; cd = CAM.data; cd.sensor_fit = 'AUTO'; cd.sensor_width = 36; cd.clip_start = 0.02; cd.clip_end = 2000
    for s, (a, b) in SH.items():
        ks = sorted(K[s], key=lambda k: k[0]); fs = [k[0] for k in ks]
        if fs[0] > a: ks.insert(0, (a,) + ks[0][1:]); fs.insert(0, a)
        if fs[-1] < b: ks.append((b,) + ks[-1][1:]); fs.append(b)
        fl = [pchip(fs, [k[1][i] for k in ks]) for i in range(3)]
        ft = [pchip(fs, [k[2][i] for k in ks]) for i in range(3)]
        fn = pchip(fs, [k[3] for k in ks])
        for f in range(a, b + 1):
            loc = V([g(f) for g in fl]); tgt = V([g(f) for g in ft])
            CAM.location = loc
            if s in UPDOWN:
                fwd = (tgt - loc).normalized(); up = V((0, -1, 0)); x = up.cross(-fwd).normalized(); y = (-fwd).cross(x)
                CAM.rotation_euler = Matrix((x, y, -fwd)).transposed().to_euler('XYZ')
            else:
                CAM.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
            cd.lens = fn(f)
            CAM.keyframe_insert('location', frame=f); CAM.keyframe_insert('rotation_euler', frame=f); cd.keyframe_insert('lens', frame=f)
    cuts = {b for (a, b) in SH.values()}
    for idb in (CAM, cd):
        for fc in iter_fcurves(idb.animation_data.action):
            for k in fc.keyframe_points:
                k.interpolation = 'CONSTANT' if int(round(k.co.x)) in cuts else 'LINEAR'
    for fc in iter_fcurves(CAM.animation_data.action):
        if fc.data_path == 'rotation_euler':
            prev = None
            for k in fc.keyframe_points:
                if prev is not None:
                    while k.co.y - prev > math.pi: k.co.y -= 2 * math.pi
                    while k.co.y - prev < -math.pi: k.co.y += 2 * math.pi
                prev = k.co.y
    cd.dof.use_dof = False
key_camera()
sc.frame_set(1)
