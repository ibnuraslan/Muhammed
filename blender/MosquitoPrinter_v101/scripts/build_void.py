"""The two 'void' islands (sky-gradient backdrop, abstract scale; 1 unit ~ a few mm of real size).
V1 BITE at x=100: forearm skin + live mosquito, tube pierces the skin (soft dimple, no blood).
V2 TUBE at x=200: the extracted tube held by huge tweezer jaws; bore fly-through; probe bend (fragile);
resin wave; needle docking."""
import bpy, math, os, bmesh
from mathutils import Vector, Matrix
from common import *
from build_props import mosquito, tube_mesh, tube_materials, PROPS

V1 = Vector((100, 0, 0))
V2 = Vector((200, 0, 0))


def skin_material():
    m = bpy.data.materials.new("Skin"); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    b.inputs["Base Color"].default_value = srgb("#E9B08C")
    b.inputs["Subsurface Weight"].default_value = 0.35
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.2)
    b.inputs["Subsurface Scale"].default_value = 0.05
    b.inputs["Roughness"].default_value = 0.42
    b.inputs["Specular IOR Level"].default_value = 0.55
    b.inputs["Coat Weight"].default_value = 0.15; b.inputs["Coat Roughness"].default_value = 0.3
    tc = N.new("ShaderNodeTexCoord")
    vor = N.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 60.0
    L.new(tc.outputs["Object"], vor.inputs["Vector"])
    noi = N.new("ShaderNodeTexNoise"); noi.inputs["Scale"].default_value = 9.0; noi.inputs["Detail"].default_value = 8
    L.new(tc.outputs["Object"], noi.inputs["Vector"])
    add = N.new("ShaderNodeMath"); add.operation = 'ADD'
    mul = N.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 0.35
    L.new(vor.outputs["Distance"], add.inputs[0]); L.new(noi.outputs["Fac"], mul.inputs[0]); L.new(mul.outputs[0], add.inputs[1])
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.18; bump.inputs["Distance"].default_value = 0.01
    L.new(add.outputs[0], bump.inputs["Height"]); L.new(bump.outputs["Normal"], b.inputs["Normal"])
    # subtle colour variation
    ramp = N.new("ShaderNodeValToRGB"); L.new(noi.outputs["Fac"], ramp.inputs[0])
    ramp.color_ramp.elements[0].color = srgb("#E2A47E"); ramp.color_ramp.elements[1].color = srgb("#F0BC98")
    L.new(ramp.outputs[0], b.inputs["Base Color"])
    return m


def bite_island():
    c = coll("V1_BITE")
    # forearm skin: a wide gently curved sheet (cylinder section r=6) running along X, top at z=0 at x=V1.x
    me = bpy.data.meshes.new("Forearm"); bm = bmesh.new()
    R = 6.0; nx, na = 120, 90
    span = 0.75
    grid = []
    for i in range(nx + 1):
        x = -6 + 12 * i / nx
        row = []
        for j in range(na + 1):
            a = -span + 2 * span * j / na
            row.append(bm.verts.new((x, R * math.sin(a), R * math.cos(a) - R)))
        grid.append(row)
    for i in range(nx):
        for j in range(na):
            f = bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1])); f.smooth = True
    bm.to_mesh(me); bm.free()
    arm = bpy.data.objects.new("Forearm", me); c.objects.link(arm); arm.location = V1
    sd = arm.modifiers.new("sub", 'SUBSURF'); sd.levels = 1; sd.render_levels = 2
    assign(arm, skin_material())
    # mosquito standing on the skin, head toward -Y
    root, ms = mosquito(c, "BiteMos", 1.0, V1 + Vector((0, 0.35, 0)), rotz=0.0)
    PROPS["bite_mos"] = root
    base = PROPS["BiteMos_pb_base"]
    target = V1 + Vector((0, 0.35 - 0.62, 0.0))  # skin point under the proboscis
    d = (target - base)
    amber, inner, end = tube_materials()
    t = tube_mesh("BiteTube", 1.0, 0.0065, 0.0035, segs=24, rings=4, c=c, m_out=mat("BiteTubeDark", srgb("#2E1A0E"), rough=0.3, spec=0.6, coat=0.4), m_in=inner, m_end=end)
    q = Vector((0, 0, 1)).rotation_difference(d.normalized())
    t.matrix_world = Matrix.Translation(base) @ q.to_matrix().to_4x4()
    t.parent = root; t.matrix_parent_inverse = root.matrix_world.inverted()
    PROPS["bite_tube"] = t
    L0 = d.length
    # tube length: hovering (0.86 L0) -> touches (1.0) -> in (1.05) -> withdraw
    for f, s in ((1, 0.88), (40, 0.97), (70, 1.06), (95, 1.06), (112, 0.9)):
        t.scale = (1, 1, L0 * s); t.keyframe_insert("scale", frame=f)
    # skin dimple shape key around the target
    arm.shape_key_add(name="Basis")
    sk = arm.shape_key_add(name="Dimple")
    tl = target - V1
    for v, kv in zip(me.vertices, sk.data):
        r2 = (v.co.x - tl.x) ** 2 + (v.co.y - tl.y) ** 2
        kv.co = v.co + Vector((0, 0, -0.035 * math.exp(-r2 / 0.004)))
    for f, val in ((1, 0.0), (45, 0.0), (70, 1.0), (95, 1.0), (112, 0.0)):
        sk.value = val; sk.keyframe_insert("value", frame=f)
    # mosquito: slight dip while feeding, then lifts off up and toward the lens (f100-150)
    root.location = V1 + Vector((0, 0.35, 0)); root.keyframe_insert("location", frame=1)
    root.rotation_euler = (0, 0, 0); root.keyframe_insert("rotation_euler", frame=1)
    root.rotation_euler = (math.radians(-3), 0, 0); root.keyframe_insert("rotation_euler", frame=70)
    root.keyframe_insert("location", frame=100)
    root.rotation_euler = (math.radians(14), 0, 0); root.keyframe_insert("rotation_euler", frame=120)
    root.location = V1 + Vector((0.05, 0.1, 0.55)); root.keyframe_insert("location", frame=122)
    root.location = V1 + Vector((0.40, -0.38, 0.78)); root.keyframe_insert("location", frame=133)
    root.rotation_euler = (math.radians(16), 0, math.radians(40)); root.keyframe_insert("rotation_euler", frame=133)
    root.location = V1 + Vector((0.56, -0.62, 0.80)); root.keyframe_insert("location", frame=138)
    # wing flutter during take-off: wing objects rock fast (visible as blur)
    for o in PROPS.get("BiteMos_wings", []):
        if True:
            o.rotation_mode = 'XYZ'
            base_rot = o.rotation_euler.copy()
            for f in range(96, 146, 2):
                o.rotation_euler = base_rot; o.rotation_euler.y += math.radians(18 if (f // 2) % 2 else -18)
                o.keyframe_insert("rotation_euler", frame=f)
            o.rotation_euler = base_rot; o.keyframe_insert("rotation_euler", frame=95)
    # bright key + rim for the island
    k = bpy.data.lights.new("V1Key", 'AREA'); k.energy = 900; k.size = 3; k.color = (1, 0.92, 0.82)
    ko = bpy.data.objects.new("V1Key", k); c.objects.link(ko); ko.location = V1 + Vector((-2.5, -3, 4))
    ko.rotation_euler = (V1 - ko.location).to_track_quat('-Z', 'Y').to_euler()
    r = bpy.data.lights.new("V1Rim", 'AREA'); r.energy = 600; r.size = 2; r.color = (0.6, 0.9, 1.0)
    ro = bpy.data.objects.new("V1Rim", r); c.objects.link(ro); ro.location = V1 + Vector((2.5, 3, 2.0))
    ro.rotation_euler = (V1 - ro.location).to_track_quat('-Z', 'Y').to_euler()
    PROPS["bite_target"] = target
    return c


def tube_island():
    """Tube along +X from V2 (x=0) to x=2.0. Held near x=0.55 by huge tweezer jaws coming from -Y/below."""
    c = coll("V2_TUBE")
    amber, inner, end = tube_materials()
    T = tube_mesh("VoidTube", 2.0, 0.07, 0.045, segs=64, rings=60, c=c, m_out=amber, m_in=inner, m_end=end)
    T.matrix_world = Matrix.Translation(V2) @ Matrix.Rotation(math.radians(90), 4, 'Y')
    PROPS["void_tube"] = T
    # fragility bend: Simple Deform BEND around an empty at the tweezer grip (x=0.55)
    piv = bpy.data.objects.new("BendPivot", None); c.objects.link(piv)
    piv.location = V2 + Vector((0.55, 0, 0)); piv.rotation_euler = (math.radians(-90), 0, 0)
    bd = T.modifiers.new("bend", 'SIMPLE_DEFORM'); bd.deform_method = 'BEND'; bd.origin = piv; bd.deform_axis = 'Z'
    bd.angle = 0.0
    bd.limits = (0.275, 1.0)
    PROPS["tube_bend"] = bd
    # stress glow on the outer material (keyed emission strength)
    b = amber.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = srgb("#FF3A12"); b.inputs["Emission Strength"].default_value = 0.0
    PROPS["amber_bsdf"] = b
    # tweezer jaws (steel) pinching the tube at x=0.55 from below-front
    tw_root, tw = import_glb(os.path.join(ASSETS, "glb", "tweezers2.glb"), "VoidTweezers", c, size=3.2, axis=2)
    steel = mat("TweezerSteel", (0.55, 0.58, 0.62, 1), rough=0.32, metal=1.0)
    for o in tw:
        assign(o, steel)
    # model: tips at the bottom (z=0) and handle up; flip so tips point up to the tube, legs opening along X
    tw_root.location = V2 + Vector((0.55, 0, 0.07))
    PROPS["void_tweezers"] = tw_root
    # probe (rounded steel rod on a stand from above) for the fragility test
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.05, depth=3.0, location=(0, 0, 1.5))
    pr = bpy.context.object; pr.name = "Probe"; assign(pr, mat("ProbeSteel", (0.6, 0.62, 0.66, 1), rough=0.3, metal=1.0)); link(pr, c)
    bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05, location=(0, 0, 0), segments=48, ring_count=24)
    tip = bpy.context.object; tip.name = "ProbeTip"; assign(tip, pr.data.materials[0]); link(tip, c); bpy.ops.object.shade_smooth()
    probe = bpy.data.objects.new("ProbeRig", None); c.objects.link(probe)
    for o in (pr, tip):
        o.parent = probe
    PROPS["probe"] = probe
    # resin sleeve (slightly larger, clear amber-gold), revealed left->right by a keyed value through an object-X mask
    resin = bpy.data.materials.new("ResinSleeve"); resin.use_nodes = True
    N = resin.node_tree.nodes; Lk = resin.node_tree.links
    bs = N["Principled BSDF"]
    bs.inputs["Base Color"].default_value = srgb("#FFB347"); bs.inputs["Roughness"].default_value = 0.04
    bs.inputs["Transmission Weight"].default_value = 0.55; bs.inputs["IOR"].default_value = 1.5; bs.inputs["Coat Weight"].default_value = 1.0
    bs.inputs["Specular IOR Level"].default_value = 0.9
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); Lk.new(tc.outputs["Object"], sep.inputs[0])
    front = N.new("ShaderNodeValue"); front.name = "ResinFront"; front.outputs[0].default_value = -0.1
    cmp = N.new("ShaderNodeMath"); cmp.operation = 'LESS_THAN'
    Lk.new(sep.outputs[2], cmp.inputs[0]); Lk.new(front.outputs[0], cmp.inputs[1])
    tr = N.new("ShaderNodeBsdfTransparent"); mix = N.new("ShaderNodeMixShader")
    out = N["Material Output"]
    Lk.new(cmp.outputs[0], mix.inputs[0]); Lk.new(tr.outputs[0], mix.inputs[1]); Lk.new(bs.outputs[0], mix.inputs[2])
    Lk.new(mix.outputs[0], out.inputs["Surface"])
    PROPS["resin_front"] = front
    S = tube_mesh("ResinSleeve", 2.0, 0.085, 0.0705, segs=64, rings=60, c=c, m_out=resin, m_in=resin, m_end=resin)
    S.matrix_world = T.matrix_world.copy()
    bd2 = S.modifiers.new("bend", 'SIMPLE_DEFORM'); bd2.deform_method = 'BEND'; bd2.origin = piv; bd2.deform_axis = 'Z'; bd2.angle = 0.0; bd2.limits = (0.275, 1.0)
    PROPS["resin_sleeve"] = S
    # wave-front bulge ring travelling with the front
    bpy.ops.mesh.primitive_torus_add(major_radius=0.083, minor_radius=0.022, major_segments=64, minor_segments=24)
    ring = bpy.context.object; ring.name = "ResinWave"; assign(ring, mat("ResinWaveMat", srgb("#FFB347"), rough=0.03, spec=0.9, transmission=0.5, coat=1.0)); link(ring, c)
    bpy.ops.object.shade_smooth()
    ring.rotation_euler = (0, math.radians(90), 0)
    PROPS["resin_ring"] = ring
    # dispenser needle (void copy) coming along +X onto the tube end; blue hub
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.11, depth=3.0, location=(0, 0, 0))
    nd = bpy.context.object; nd.name = "VoidNeedle"; assign(nd, mat("Steel", (0.8, 0.82, 0.85, 1), rough=0.18, metal=1.0)); link(nd, c)
    bpy.ops.object.shade_smooth()
    nd.rotation_euler = (0, math.radians(90), 0)
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.6, depth=1.2, location=(0, 0, 0))
    hub = bpy.data.objects[bpy.context.object.name]; hub.name = "VoidHub"; assign(hub, bpy.data.materials["LuerHub"] if "LuerHub" in bpy.data.materials else mat("LuerHub", srgb("#1E6BFF"), rough=0.25)); link(hub, c)
    hub.rotation_euler = (0, math.radians(90), 0)
    needle = bpy.data.objects.new("VoidNeedleRig", None); c.objects.link(needle)
    nd.parent = needle; nd.location = (1.5, 0, 0)
    hub.parent = needle; hub.location = (3.6, 0, 0)
    PROPS["void_needle"] = needle
    bpy.ops.mesh.primitive_torus_add(major_radius=0.105, minor_radius=0.05, major_segments=64, minor_segments=24)
    jb = bpy.context.object; jb.name = "VoidJointBead"; assign(jb, bpy.data.materials["ResinWaveMat"]); link(jb, c)
    bpy.ops.object.shade_smooth(); jb.rotation_euler = (0, math.radians(90), 0)
    PROPS["void_bead"] = jb
    # lights for the island
    k = bpy.data.lights.new("V2Key", 'AREA'); k.energy = 700; k.size = 3; k.color = (1, 0.93, 0.84)
    ko = bpy.data.objects.new("V2Key", k); c.objects.link(ko); ko.location = V2 + Vector((0.5, -3.5, 3.5))
    ko.rotation_euler = (V2 + Vector((1, 0, 0)) - ko.location).to_track_quat('-Z', 'Y').to_euler()
    r = bpy.data.lights.new("V2Rim", 'AREA'); r.energy = 500; r.size = 2; r.color = (0.55, 0.9, 1.0)
    ro = bpy.data.objects.new("V2Rim", r); c.objects.link(ro); ro.location = V2 + Vector((1.5, 3.0, 1.0))
    ro.rotation_euler = (V2 + Vector((1, 0, 0)) - ro.location).to_track_quat('-Z', 'Y').to_euler()
    return c


def animate_tube_island():
    """Keys for SH2-SH4 (frames from the plan)."""
    T = PROPS["void_tube"]; bd = PROPS["tube_bend"]; b = PROPS["amber_bsdf"]
    probe = PROPS["probe"]; P = V2 + Vector((1.55, 0, 0))
    # probe lowers f600-700, presses f700-800, lifts f820-870, gone by f940
    # probe sphere (r .05) rests on the tube top (r .07): z = 0.12 - 0.334*angle while in contact
    for f, z in ((560, 1.6), (600, 1.2), (700, 0.12), (790, 0.12 - 0.334 * 0.45), (812, 0.12 - 0.334 * 0.42), (840, 0.5), (900, 1.8)):
        probe.location = P + Vector((0, 0, z)); probe.keyframe_insert("location", frame=f)
    # bend angle: follow the probe, then damped spring-back once it lifts (f812)
    keys = [(560, 0.0), (700, 0.0), (790, 0.45), (812, 0.42), (824, -0.16), (836, 0.10), (848, -0.06), (860, 0.03), (874, 0.0)]
    for f, a in keys:
        bd.angle = a; T.keyframe_insert('modifiers["bend"].angle', frame=f)
        PROPS["resin_sleeve"].modifiers["bend"].angle = 0.0
    for f, e in ((700, 0.0), (760, 2.5), (800, 3.0), (840, 0.6), (880, 0.0)):
        b.inputs["Emission Strength"].default_value = e; b.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
    # resin front: object-local Z of the sleeve runs 0..2.0 along the tube
    fr = PROPS["resin_front"].outputs[0]; ring = PROPS["resin_ring"]
    for f, z in ((955, -0.05), (975, 0.0), (1140, 2.02), (1150, 2.1)):
        fr.default_value = z; fr.keyframe_insert("default_value", frame=f)
        ring.location = V2 + Vector((min(max(z, 0.0), 2.0), 0, 0)); ring.keyframe_insert("location", frame=f)
    key_vis(ring, [(975, 1139)])
    # needle docks f1170-1290 along -X onto the tube end (tube end x=2.0; needle mouth starts x=2.0+...)
    nd = PROPS["void_needle"]
    for o in [nd] + list(nd.children):
        key_vis(o, [(1150, 1335)])
    for f, x in ((1150, 2.75), (1170, 2.7), (1270, 1.92 + 0.08), (1290, 1.88)):
        nd.location = V2 + Vector((x, 0, 0)); nd.keyframe_insert("location", frame=f)
    jb = PROPS["void_bead"]; jb.location = V2 + Vector((1.86, 0, 0))
    for f, s in ((1290, 0.01), (1305, 1.0)):
        jb.scale = (s, s, s); jb.keyframe_insert("scale", frame=f)
    key_vis(jb, [(1290, 1340)])


V3 = Vector((300, 0, 0))
S3 = 0.122            # V3 tube length / V2 tube length (2.0)
PINCH = 0.275         # grip point as a fraction of the tube length from the base (matches V2 tweezers at x=0.55)


def field_island():
    """Microscope field: the dead specimen on a glass slab, tweezers (from above) pinch the tube near the head,
    draw it out, lift and turn it horizontal (+X, base end toward -X) so the camera can push into the cut end
    and match-move into V2 at f372."""
    c = coll("V3_FIELD")
    root, ms = mosquito(c, "FieldMos", 1.0, V3, rotz=math.radians(25))
    a, b = PROPS["FieldMos_pb_base"], PROPS["FieldMos_pb_tip"]
    L3 = 2.0 * S3
    ax0 = (b - a).normalized()
    # glass slab under the specimen (clear, slightly cyan) with a soft cyan edge glow
    bpy.ops.mesh.primitive_cube_add(size=1, location=V3 + Vector((0, 0, -0.03)))
    gl = bpy.context.object; gl.name = "FieldSlide"; gl.scale = (4.0, 2.2, 0.06)
    bpy.ops.object.transform_apply(scale=True); bv = gl.modifiers.new("bev", 'BEVEL'); bv.width = 0.02; bv.segments = 3
    assign(gl, mat("FieldGlass", srgb("#8FD8EE"), rough=0.45, spec=0.25)); link(gl, c)
    amber, inner, end = tube_materials()
    t = tube_mesh("FieldTube", L3, 0.07 * S3, 0.045 * S3, segs=48, rings=12, c=c, m_out=amber, m_in=inner, m_end=end)
    grip = bpy.data.objects.new("FieldGrip", None); c.objects.link(grip)
    # grip frame: local X = tube axis (base->tip), local Z = up-ish perpendicular
    def frame_quat(xax):
        z = Vector((0, 0, 1)); z = (z - xax * z.dot(xax)).normalized(); y = z.cross(xax)
        from mathutils import Matrix as M3
        m = M3((xax, y, z)).transposed()
        return m.to_quaternion()
    pinch0 = a + ax0 * (PINCH * L3)
    grip.rotation_mode = 'QUATERNION'
    q0 = frame_quat(ax0); q1 = frame_quat(Vector((1, 0, 0)))
    # tube child: its +Z axis -> grip +X, base at grip x = -PINCH*L3
    t.parent = grip
    t.matrix_parent_inverse = Matrix.Identity(4)
    t.location = (-PINCH * L3, 0, 0); t.rotation_euler = (0, math.radians(90), 0)
    tw_root, tw = import_glb(os.path.join(ASSETS, "glb", "tweezers2.glb"), "FieldTweezers", c, size=3.2 * S3, axis=2)
    steel = mat("TweezerSteel", (0.55, 0.58, 0.62, 1), rough=0.32, metal=1.0)
    for o in tw:
        assign(o, steel)
    tw_root.parent = grip; tw_root.matrix_parent_inverse = Matrix.Identity(4)
    # approach from above f228-252 (in grip space)
    for f, z in ((1, 0.12), (228, 0.12), (252, 0.07 * S3)):
        tw_root.location = (0, 0, z); tw_root.keyframe_insert("location", frame=f)
    pulled = pinch0 + ax0 * 0.20
    final = pulled + Vector((0.05, 0.0, 0.30))
    for f, p, q in ((1, pinch0, q0), (252, pinch0, q0), (300, pulled, q0), (348, final, q1), (371, final + Vector((0.004, 0, 0.002)), q1)):
        grip.location = p; grip.rotation_quaternion = q
        grip.keyframe_insert("location", frame=f); grip.keyframe_insert("rotation_quaternion", frame=f)
    PROPS["field_final"] = final
    PROPS["field_pinch0"] = pinch0
    PROPS["field_ax0"] = ax0
    k = bpy.data.lights.new("V3Key", 'AREA'); k.energy = 500; k.size = 2.5; k.color = (1, 0.93, 0.84)
    ko = bpy.data.objects.new("V3Key", k); c.objects.link(ko); ko.location = V3 + Vector((1.0, -2.5, 3.0))
    ko.rotation_euler = (V3 - ko.location).to_track_quat('-Z', 'Y').to_euler()
    r = bpy.data.lights.new("V3Rim", 'AREA'); r.energy = 350; r.size = 2; r.color = (0.55, 0.9, 1.0)
    ro = bpy.data.objects.new("V3Rim", r); c.objects.link(ro); ro.location = V3 + Vector((-1.5, 2.5, 1.5))
    ro.rotation_euler = (V3 - ro.location).to_track_quat('-Z', 'Y').to_euler()
    return c
