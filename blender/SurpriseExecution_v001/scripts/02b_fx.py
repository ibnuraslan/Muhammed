# exec'd by 02_animate.py before the camera: hand-keyed particles (embers, wood dust) and the THU shatter.
# Everything is keyed (no simulation, no Scene Time), so a VO retime moves it with the beats.
import bmesh, random
from mathutils import Vector, Matrix
rng = random.Random(2424)
FXCOL = bpy.data.collections.new("FX"); sc.collection.children.link(FXCOL)
ember_m = mat("M_Ember", (0.1, 0.02, 0.0), emit=((1.0, 0.30, 0.02), 12.0))
dust_m = mat("M_WoodDust", (0.45, 0.26, 0.12), rough=0.8)
def particle(name, m, r):
    bpy.ops.mesh.primitive_ico_sphere_add(radius=r, subdivisions=1, location=(0, 0, 9))
    o = bpy.context.active_object; o.name = name; o.data.materials.append(m)
    for c in list(o.users_collection): c.objects.unlink(o)
    FXCOL.objects.link(o); o.visible_shadow = False; o["island"] = "FX"
    return o
def burst(tag_, f0, n, spawn, vel, life, m, r, grav=-1.5, drag=0.97, step=3):
    """spawn(i)->world point, vel(i)->world velocity (m/frame*60 = m/s)"""
    for i in range(n):
        o = particle("%s_%02d" % (tag_, i), m, r * rng.uniform(0.6, 1.3))
        fs0 = f0 + rng.randint(0, life // 3); L = int(life * rng.uniform(0.7, 1.2))
        p = Vector(spawn(i)); v = Vector(vel(i)) / 60.0
        vis(o, 1, False); vis(o, fs0, True); vis(o, fs0 + L + 1, False)
        for k in range(0, L + 1):
            if k % step == 0 or k == L:
                o.location = p; o.keyframe_insert("location", frame=fs0 + k)
                s_ = max(0.05, 1.0 - (k / float(L)) ** 2); o.scale = (s_, s_, s_); o.keyframe_insert("scale", frame=fs0 + k)
            p = p + v; v = v * drag + Vector((0, 0, grav / 3600.0))
        o.location = (0, 0, 9); o.keyframe_insert("location", frame=fs0 - 1)
        set_interp(o, 'LINEAR')
# ---- gavel impact: wood dust (frame 10), at the block top facing the camera
BT = Vector((X0 - 0.42, 1.10, DESK_Z + 0.036))
burst("Dust", -1, 26, lambda i: BT + Vector((rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.03), 0.0)),
      lambda i: Vector((rng.uniform(-0.25, 0.25), rng.uniform(-0.35, 0.05), rng.uniform(0.15, 0.45))), 34, dust_m, 0.0022, grav=-4.0, drag=0.94, step=2)
burst("Chip", -1, 9, lambda i: BT + Vector((rng.uniform(-0.04, 0.04), rng.uniform(-0.05, 0.0), 0.002)),
      lambda i: Vector((rng.uniform(-0.4, 0.4), rng.uniform(-0.5, -0.1), rng.uniform(0.4, 0.8))), 40, dust_m, 0.0045, grav=-6.0, drag=0.96, step=2)
# ink spray as the SURPRISE stamp slams (small red droplets thrown off the card face)
ink_m2 = mat("M_InkDrop", (0.75, 0.0, 0.02), rough=0.3, emit=((1.0, 0.02, 0.02), 0.5))
WEDM = card_world("WED")
burst("Ink", ST, 22, lambda i: WEDM @ Vector((rng.uniform(-0.12, 0.12), -0.01, rng.uniform(-0.06, 0.02))),
      lambda i: (WEDM.to_3x3() @ Vector((rng.uniform(-0.9, 0.9), -rng.uniform(0.1, 0.35), rng.uniform(-0.5, 0.7)))), 22, ink_m2, 0.0035, grav=-3.0, drag=0.9, step=2)
# ---- embers off each burning card (they drift up and out into the room, +X)
def card_point(d, u, v):
    M = card_world(d); return M @ Vector(((u - 0.5) * CW_, -0.01, (v - 0.5) * CH_))
CW_, CH_ = 0.34, 0.42
for d, (b0, dur) in BURN.items():
    burst("Emb" + d, b0 + 2, 30, lambda i, d=d, b0=b0: card_point(d, rng.random(), rng.uniform(0.0, 0.9)),
          lambda i: Vector((rng.uniform(0.10, 0.45), rng.uniform(-0.15, 0.15), rng.uniform(0.15, 0.55))), dur + 20, ember_m, 0.0028,
          grav=0.6, drag=0.985)
# THU shatter: shards burst, burn while flying, plus embers
SH_F = wf("Thursday", 3) + 2
burst("EmbTHU", SH_F, 36, lambda i: card_point("THU", rng.random(), rng.random()),
      lambda i: Vector((rng.uniform(0.2, 0.8), rng.uniform(-0.4, 0.4), rng.uniform(-0.1, 0.6))), 60, ember_m, 0.003, grav=0.0, drag=0.97)
# WED re-forms: embers converge onto the card (spawned in the room, flying in)
RE_C = card_world("WED")
for i in range(28):
    o = particle("EmbRE_%02d" % i, ember_m, 0.0028)
    tgt = RE_C @ Vector((rng.uniform(-0.15, 0.15), -0.01, rng.uniform(-0.19, 0.19)))
    src = tgt + Vector((rng.uniform(0.4, 1.0), rng.uniform(-0.5, 0.5), rng.uniform(-0.4, 0.4)))
    f0 = RE0 - 10 + rng.randint(0, 90); L = rng.randint(35, 60)
    vis(o, 1, False); vis(o, f0, True); vis(o, f0 + L, False)
    for k in range(0, L + 1, 3):
        u = smoothstep(k / float(L)); o.location = src.lerp(tgt, u) + Vector((0, 0, 0.08 * math.sin(math.pi * u)))
        o.keyframe_insert("location", frame=f0 + k); s_ = 0.4 + 0.6 * math.sin(math.pi * u); o.scale = (s_, s_, s_); o.keyframe_insert("scale", frame=f0 + k)
    set_interp(o, 'LINEAR')

# ---- the THU shatter: the card mesh split along random lines into shards (same origin, same burn material)
THU = CC["THU"]
me = THU.data
lines = []
for k in range(5):
    a = rng.uniform(0, math.pi); p0 = Vector((rng.uniform(-0.08, 0.08), 0, rng.uniform(-0.1, 0.1)))
    lines.append((p0, Vector((math.cos(a), 0, math.sin(a))).cross(Vector((0, 1, 0)))))
bm = bmesh.new(); bm.from_mesh(me)
for p0, n in lines:
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=p0, plane_no=n, dist=1e-6)
regions = {}
for f_ in bm.faces:
    c = f_.calc_center_median(); sig = tuple(1 if (c - p0).dot(n) > 0 else 0 for p0, n in lines)
    regions.setdefault(sig, []).append(f_.index)
bm.to_mesh(me); bm.free()
SHARDS = []
R_THU = card_world("THU")
for k, (sig, faces) in enumerate(regions.items()):
    keep = set(faces)
    m2 = me.copy(); bm = bmesh.new(); bm.from_mesh(m2); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f_ for f_ in bm.faces if f_.index not in keep], context='FACES')
    if len(bm.faces) < 4: bm.free(); continue
    cen = sum((v.co for v in bm.verts), Vector()) / len(bm.verts)
    bm.to_mesh(m2); bm.free()
    sh = bpy.data.objects.new("THU_Shard%02d" % k, m2); FXCOL.objects.link(sh); sh["island"] = "FX"
    for nm in ("burn", "glow", "cold"): sh[nm] = 0.0
    sh.rotation_mode = 'QUATERNION'
    radial = Vector((cen.x, 0, cen.z)); radial = radial.normalized() if radial.length > 1e-4 else Vector((0, 0, 1))
    v = radial * rng.uniform(0.5, 1.0) + Vector((0, -rng.uniform(0.15, 0.35), rng.uniform(0.0, 0.3)))     # local; -Y = out of the wall
    ax = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))).normalized(); w = rng.uniform(5, 12)
    b0 = SH_F + rng.randint(3, 10); b1 = b0 + rng.randint(25, 45)
    vis(sh, 1, False); vis(sh, SH_F, True); vis(sh, b1 + 2, False)
    for fr in range(SH_F, b1 + 3, 2):
        t = (fr - SH_F) / 60.0
        pos = cen + v * t + Vector((0, 0, -1.2 * t * t))
        M = R_THU @ Matrix.Translation(pos) @ Matrix.Rotation(w * t, 4, ax) @ Matrix.Translation(-cen)
        loc, q, s_ = M.decompose(); sh.location = loc; sh.rotation_quaternion = q
        sh.keyframe_insert("location", frame=fr); sh.keyframe_insert("rotation_quaternion", frame=fr)
    sh["burn"] = 0.0; sh.keyframe_insert('["burn"]', frame=b0); sh["burn"] = 1.0; sh.keyframe_insert('["burn"]', frame=b1)
    sh["glow"] = 1.2; sh.keyframe_insert('["glow"]', frame=SH_F); sh["glow"] = 0.2; sh.keyframe_insert('["glow"]', frame=b1)
    SHARDS.append(sh)
vis(THU, SH_F, False)
for ch in THU.children: vis(ch, SH_F, False)
log("THU shards", len(SHARDS))

# ---- flame tongues riding each card's burn front (keyed, flickering), and the scorch left on the board
flame_m = bpy.data.materials.new("M_FlameTongue"); flame_m.use_nodes = True; nt = flame_m.node_tree; N = nt.nodes
pr = N["Principled BSDF"]; pr.inputs["Base Color"].default_value = (0, 0, 0, 1); pr.inputs["Emission Strength"].default_value = 1.6
tcn = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); nt.links.new(tcn.outputs["Generated"], sep.inputs[0])
rp = N.new("ShaderNodeValToRGB"); nt.links.new(sep.outputs["Z"], rp.inputs["Fac"])
rp.color_ramp.elements[0].color = (1.0, 0.22, 0.0, 1); rp.color_ramp.elements[1].color = (0.85, 0.03, 0.0, 1)
emn = N.new("ShaderNodeEmission"); emn.inputs["Strength"].default_value = 3.0
nt.links.new(rp.outputs["Color"], emn.inputs["Color"])
tr = N.new("ShaderNodeBsdfTransparent"); ms = N.new("ShaderNodeMixShader"); mr = N.new("ShaderNodeMapRange")
mr.inputs["From Min"].default_value = 0.80; mr.inputs["From Max"].default_value = 1.0; nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
nt.links.new(mr.outputs[0], ms.inputs["Fac"]); nt.links.new(emn.outputs[0], ms.inputs[1]); nt.links.new(tr.outputs[0], ms.inputs[2])
nt.links.new(ms.outputs[0], N["Material Output"].inputs["Surface"])
scorch_m = bpy.data.materials.new("M_Scorch"); scorch_m.use_nodes = True; nt = scorch_m.node_tree; N = nt.nodes
pr = N["Principled BSDF"]; pr.inputs["Base Color"].default_value = (0.07, 0.035, 0.018, 1); pr.inputs["Roughness"].default_value = 0.95
tcn = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 6.0; nz.inputs["Detail"].default_value = 8.0
nt.links.new(tcn.outputs["Object"], nz.inputs["Vector"])
gr = N.new("ShaderNodeTexGradient"); gr.gradient_type = 'SPHERICAL'; mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (4.2, 4.2, 3.4)
nt.links.new(tcn.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], gr.inputs["Vector"])
ad = N.new("ShaderNodeMath"); ad.operation = 'ADD'; nt.links.new(gr.outputs["Fac"], ad.inputs[0]); nt.links.new(nz.outputs["Fac"], ad.inputs[1])
gt = N.new("ShaderNodeMath"); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.85; nt.links.new(ad.outputs[0], gt.inputs[0])
tr = N.new("ShaderNodeBsdfTransparent"); ms = N.new("ShaderNodeMixShader")
nt.links.new(gt.outputs[0], ms.inputs["Fac"]); nt.links.new(tr.outputs[0], ms.inputs[1]); nt.links.new(pr.outputs[0], ms.inputs[2])
nt.links.new(ms.outputs[0], N["Material Output"].inputs["Surface"])

def burn_at(d, f):
    b0, dur = BURN[d]; return max(0.0, min(1.0, (f - b0) / float(dur)))
for d, (b0, dur) in BURN.items():
    Mc = card_world(d)
    # scorch decal between the card and the board (local +Y = toward the board)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); sd = bpy.context.active_object; sd.name = "Scorch_" + d
    sd.scale = (0.40, 0.50, 1); bpy.ops.object.transform_apply(scale=True)
    sd.data.materials.append(scorch_m)
    for c_ in list(sd.users_collection): c_.objects.unlink(sd)
    FXCOL.objects.link(sd); sd["island"] = "FX"
    sd.matrix_world = Mc @ Matrix.Translation((0, 0.0035, 0)) @ Matrix.Rotation(math.radians(90), 4, 'X')
    vis(sd, 1, False); vis(sd, b0 + int(dur * 0.25), True)
    if d == "WED": vis(sd, RE1, False)
    if d == "THU": continue
    for i in range(9):
        bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.022, radius2=0.0, depth=0.09, location=(0, 0, 9))
        fl = bpy.context.active_object; fl.name = "Flame_%s_%d" % (d, i)
        fl.data.transform(Matrix.Translation((0, 0, 0.045))); fl.data.materials.append(flame_m)
        for c_ in list(fl.users_collection): c_.objects.unlink(fl)
        FXCOL.objects.link(fl); fl["island"] = "FX"; fl.visible_shadow = False
        x = -0.15 + 0.3 * (i + rng.uniform(-0.3, 0.3)) / 8.0
        vis(fl, 1, False); vis(fl, b0 + 2, True); vis(fl, b0 + dur - 2, False)
        fl.rotation_mode = 'QUATERNION'
        for fr in range(b0, b0 + dur + 1, 2):
            bb = burn_at(d, fr) * 1.25 - 0.12
            vfront = max(0.0, min(1.0, (bb - 0.18) / 0.55)); z = (vfront - 0.5) * CH_
            h = rng.uniform(0.6, 1.5) * (0.4 + 0.6 * math.sin(math.pi * min(1.0, burn_at(d, fr) * 1.2)))
            M = Mc @ Matrix.Translation((x + rng.uniform(-0.006, 0.006), -0.012, z)) @ Matrix.Diagonal((1.0, 0.35, max(0.05, h), 1.0))
            loc, q, s_ = M.decompose(); fl.location = loc; fl.rotation_quaternion = q; fl.scale = s_
            for k_ in ("location", "rotation_quaternion", "scale"): fl.keyframe_insert(k_, frame=fr)
log("FX flames+scorch done")
