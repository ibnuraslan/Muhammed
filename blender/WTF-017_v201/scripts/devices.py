# exec'd after cast.py. Highlight devices on the named objects only (no outlines): expanding emissive rings, a glint, floor-line sweeps.
# Camera-facing rings get a Track To the FilmCam in camera.py (list FACING).
C_DEV = coll('DEVICES'); FACING = []
def ring(name, c, r, hexc, f0, f1, facing=False, strength=7.0):
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.022, major_segments=64, minor_segments=8, location=c)
    o = bpy.context.object; o.name = 'Ring_' + name; link_to(o, C_DEV); o.visible_shadow = False
    m = emit_mat('RingM_' + name, hexc, 0.0); o.data.materials.append(m); E = m.node_tree.nodes['E']
    for f, s, e in ((f0, 0.82, 0.0), (f0 + 6, 0.92, strength), (f1 - 8, 1.12, strength), (f1, 1.18, 0.0)):
        o.scale = (r * s, r * s, r * s); o.keyframe_insert('scale', frame=f)
        E.inputs['Strength'].default_value = e; E.inputs['Strength'].keyframe_insert('default_value', frame=f)
    show_ranges(o, [(f0 + 1, f1 - 1)])           # never on screen at zero emission (no dark torus)
    if facing: FACING.append(o)
    return o
def bar(name, p0, p1, hexc, f0, f1, strength=8.0):
    c = (p0 + p1) / 2; L_ = (p1 - p0).length
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.012, depth=1.0, location=c)
    o = bpy.context.object; o.name = 'Bar_' + name; link_to(o, C_DEV); o.visible_shadow = False
    o.rotation_euler = (p1 - p0).to_track_quat('Z', 'Y').to_euler()
    m = emit_mat('BarM_' + name, hexc, 0.0); o.data.materials.append(m); E = m.node_tree.nodes['E']
    for f, s, e in ((f0, 0.05, 0.0), (f0 + 12, 1.0, strength), (f1 - 6, 1.0, strength), (f1, 1.0, 0.0)):
        o.scale = (1, 1, L_ * s); o.keyframe_insert('scale', frame=f)
        E.inputs['Strength'].default_value = e; E.inputs['Strength'].keyframe_insert('default_value', frame=f)
    show_ranges(o, [(f0 + 1, f1 - 1)]); return o
CY, CREAM, ORANGE, GREEN, PURPLE, AMBER, SILVER, WARM = '#3FF0FF', '#FFF0C8', '#FF8A2A', '#4DFFA0', '#D060FF', '#FFB020', '#E8F4FF', '#FFB060'
ring('Jar', V((0, 0, 0.72)), 0.70, CY, 287, 330)
ring('Wine', V((1.50, -0.84, 0.20)), 0.17, PURPLE, 379, 405, facing=True)
ring('Oil', V((1.50, -0.84, 0.43)), 0.14, AMBER, 410, 445, facing=True)
ring('Skeleton', V((0, 0, 1.42)), 0.47, CREAM, 565, 620)
ring('Asleep', V((0, 0, 1.42)), 0.47, CY, 704, 746)
ring('Wall', V((1.90, 0.40, 0.62)), 0.34, ORANGE, 847, 905, facing=True)
ring('Glass', GLASS_P + V((0, 0, 0.02)), 0.26, GREEN, 921, 965)
ring('Bones', V((-1.35, 0.20, 0.02)), 0.42, ORANGE, 980, 1050)
ring('Ash', V((0, 0.04, 0.14)), 0.30, SILVER, 1112, 1165)
for i, fp in enumerate(FOOTPRINTS):
    ring(f'Foot{i}', fp.location + V((0, 0, 0.005)), 0.12, WARM, 1266 + i * 8, 1266 + i * 8 + 30)
ring('JarPast', V((0, 0, 0.72)), 0.82, CREAM, 1321, 1345)
ring('LidSeam', V((0, 0, JH + 0.02)), 0.50, WARM, 1430, 1480)
bar('NewFloor', V((TX0, TY0 - 0.01, GZ + 0.01)), V((TX1, TY0 - 0.01, GZ + 0.01)), CY, 1638, 1681)
ring('StillInside', V((0, 0.0, 0.62)), 0.86, CY, 1764, 1808, facing=True)
ring('Body', SKEL_C + V((0, -0.05, 0)), 0.48, CREAM, 2006, 2030, facing=True)
bar('FloorLine', V((TX0, -0.01, GZ + 0.005)), V((TX1, -0.01, GZ + 0.005)), CY, 2075, 2104)
# glint on the melted glass (camera-facing 4-point star card)
M_GL = emit_mat('GlintM', '#E8FFF4', 0.0); E = M_GL.node_tree.nodes['E']
bpy.ops.mesh.primitive_plane_add(size=1, location=GLASS_P + V((0.03, 0.0, 0.07)))
gl = bpy.context.object; gl.name = 'Glint'; link_to(gl, C_DEV); gl.data.materials.append(M_GL); gl.visible_shadow = False
bm = bmesh.new(); 
for k in range(4):
    a = k * math.pi / 2
    v0 = bm.verts.new((0, 0, 0)); v1 = bm.verts.new((math.cos(a - 0.12) * 0.03, math.sin(a - 0.12) * 0.03, 0)); v2 = bm.verts.new((math.cos(a) * 0.5, math.sin(a) * 0.5, 0)); v3 = bm.verts.new((math.cos(a + 0.12) * 0.03, math.sin(a + 0.12) * 0.03, 0))
    bm.faces.new((v0, v1, v2, v3))
bm.to_mesh(gl.data); bm.free(); gl.rotation_euler = (math.radians(90), 0, 0)
for f, s, e in ((921, 0.01, 0), (935, 0.16, 12), (945, 0.08, 6), (955, 0.18, 12), (965, 0.01, 0)):
    gl.scale = (s, s, s); gl.keyframe_insert('scale', frame=f); E.inputs['Strength'].default_value = e; E.inputs['Strength'].keyframe_insert('default_value', frame=f)
show_ranges(gl, [(921, 965)]); FACING.append(gl)
print('DEVICES_DONE')
