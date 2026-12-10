# SpiderBiteShot v002 stage B part 2 (exec'd by 02_animate.py): the CGI beat (B7, 1806-2091).
# Inside the shot: the navy CG dome with a glowing grid around the hand, a cyan wireframe over the hand and the spider,
# the bite (the spider's attack cycle), a small clean red mark, then the wireframe layer wipes away left to right.
CG_ON, CG_OFF = 1806, 2092
DOME, GF = O["CG_Dome"], O["CG_GridFloor"]
for o in (DOME, GF):
    vis(o, 1, False); vis(o, CG_ON, True); vis(o, CG_OFF, False)
# v002: the real table is hidden while the grid floor (on its inset top) shows, so its rim cannot poke through
TABLE_ = O["SET_Table"]; vis(TABLE_, 1, True); vis(TABLE_, CG_ON, False); vis(TABLE_, CG_OFF, True)
DOME.visible_shadow = False; GF.visible_shadow = False
DOME.scale = (1.6, 1.6, 1.6)          # wide enough to hold his head and shoulders (the face cut-in)
GF.scale = (1.35, 1.35, 1.0)
# the wipe: wires show where world x > PEEL (a keyed scene property drives every wire material through one value node)
def wire_mat(name, col, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n_ in list(nt.nodes):
        if n_.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n_)
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*col, 1); em.inputs["Strength"].default_value = strength
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
    geo = nt.nodes.new("ShaderNodeNewGeometry"); sx = nt.nodes.new("ShaderNodeSeparateXYZ")
    pv = nt.nodes.new("ShaderNodeValue"); pv.name = "Peel"; pv.outputs[0].default_value = -9.0
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = 'GREATER_THAN'
    nt.links.new(geo.outputs["Position"], sx.inputs[0]); nt.links.new(sx.outputs["X"], gt.inputs[0]); nt.links.new(pv.outputs[0], gt.inputs[1])
    nt.links.new(gt.outputs[0], mx.inputs["Fac"]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m, pv
M_WH, PV1 = wire_mat("M_CGWireHand", (0.15, 0.85, 1.0), 3.0)
M_WS, PV2 = wire_mat("M_CGWireSpider", (0.55, 1.0, 0.85), 3.5)
for pv in (PV1, PV2):
    for f, v in ((1, D.x - 0.25), (2005, D.x - 0.25), (2075, D.x + 0.25)):
        pv.outputs[0].default_value = v; pv.outputs[0].keyframe_insert("default_value", frame=f)
# the hand wireframe: a copy of his body (same armature), masked to the left hand, offset 0.8 mm, wireframe 0.6 mm
BODY = O["Actor.body"]
HW_ = BODY.copy(); HW_.data = BODY.data.copy(); HW_.name = "CG_HandWire"; sc.collection.objects.link(HW_)
for m_ in list(HW_.modifiers):
    if m_.type != 'ARMATURE': HW_.modifiers.remove(m_)
names = {b.name for b in AC.data.bones}
i2n = {g.index: g.name for g in HW_.vertex_groups if g.name in names}
vg = HW_.vertex_groups.new(name="cgwire")
sel = []
for v in HW_.data.vertices:
    best = (0, None)
    for g in v.groups:
        n_ = i2n.get(g.group)
        if n_ and g.weight > best[0]: best = (g.weight, n_)
    if best[1] and best[1].endswith(".L") and best[1].startswith(("wrist", "finger", "metacarpal")): sel.append(v.index)
vg.add(sel, 1.0, 'REPLACE')
mk = HW_.modifiers.new("mask", 'MASK'); mk.vertex_group = "cgwire"
us_ = HW_.modifiers.new("unsub", 'DECIMATE'); us_.decimate_type = 'UNSUBDIV'; us_.iterations = 1
dp = HW_.modifiers.new("push", 'DISPLACE'); dp.strength = 0.0008; dp.mid_level = 0.0
wf = HW_.modifiers.new("wire", 'WIREFRAME'); wf.thickness = 0.0007; wf.use_even_offset = True; wf.use_replace = True
HW_.data.materials.clear(); HW_.data.materials.append(M_WH)
HW_.visible_shadow = False
# the spider wireframe: a decimated copy of its mesh on the same armature
SB_ = O["Spider.body"]
SW_ = SB_.copy(); SW_.data = SB_.data.copy(); SW_.name = "CG_SpiderWire"; sc.collection.objects.link(SW_)
SW_.parent = SB_.parent; SW_.matrix_world = SB_.matrix_world.copy()
for m_ in list(SW_.modifiers): SW_.modifiers.remove(m_)
dc = SW_.modifiers.new("dec", 'DECIMATE'); dc.ratio = 0.10
bpy.ops.object.select_all(action='DESELECT'); SW_.select_set(True); bpy.context.view_layer.objects.active = SW_
with bpy.context.temp_override(object=SW_, active_object=SW_):
    bpy.ops.object.modifier_apply(modifier="dec")
am = SW_.modifiers.new("arm", 'ARMATURE'); am.object = S_ARM
ws = SB_.matrix_world.to_scale().x
wf = SW_.modifiers.new("wire", 'WIREFRAME'); wf.thickness = 0.00035 / ws; wf.use_even_offset = True; wf.use_replace = True
SW_.data.materials.clear(); SW_.data.materials.append(M_WS)
SW_.visible_shadow = False
for o in (HW_, SW_):
    vis(o, 1, False); vis(o, CG_ON, True); vis(o, CG_OFF, False)
# the bite mark: a small pink ring with two red puncture dots on the back of his hand, under the fangs at the strike
bm_ = bmesh.new(); bmesh.ops.create_circle(bm_, cap_ends=True, radius=0.006, segments=32)
me_ = bpy.data.meshes.new("BiteMark"); bm_.to_mesh(me_); bm_.free()
MARK = bpy.data.objects.new("CG_BiteMark", me_); sc.collection.objects.link(MARK)
mm = bpy.data.materials.new("M_BiteMark"); mm.use_nodes = True; nt = mm.node_tree; p_ = nt.nodes["Principled BSDF"]
tc = nt.nodes.new("ShaderNodeTexCoord"); gr = nt.nodes.new("ShaderNodeTexGradient"); gr.gradient_type = 'SPHERICAL'
mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (170, 170, 170)
nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], gr.inputs[0])
cr = nt.nodes.new("ShaderNodeValToRGB"); nt.links.new(gr.outputs["Fac"], cr.inputs["Fac"])
cr.color_ramp.elements[0].color = (0, 0, 0, 0); cr.color_ramp.elements[1].position = 0.55; cr.color_ramp.elements[1].color = (1, 1, 1, 1)
# two dots: voronoi-free, two small spheres in the gradient space
dots = []
for dx in (-0.0021, 0.0021):
    vm = nt.nodes.new("ShaderNodeVectorMath"); vm.operation = 'DISTANCE'; vm.inputs[1].default_value = (dx, 0, 0)
    nt.links.new(tc.outputs["Object"], vm.inputs[0])
    lt_ = nt.nodes.new("ShaderNodeMath"); lt_.operation = 'LESS_THAN'; lt_.inputs[1].default_value = 0.0008
    nt.links.new(vm.outputs["Value"], lt_.inputs[0]); dots.append(lt_)
dd_ = nt.nodes.new("ShaderNodeMath"); dd_.operation = 'MAXIMUM'; nt.links.new(dots[0].outputs[0], dd_.inputs[0]); nt.links.new(dots[1].outputs[0], dd_.inputs[1])
cm = nt.nodes.new("ShaderNodeMix"); cm.data_type = 'RGBA'; cm.inputs["A"].default_value = (0.95, 0.30, 0.32, 1); cm.inputs["B"].default_value = (0.75, 0.0, 0.02, 1)
nt.links.new(dd_.outputs[0], cm.inputs["Factor"]); nt.links.new(cm.outputs["Result"], p_.inputs["Base Color"])
al_ = nt.nodes.new("ShaderNodeMath"); al_.operation = 'MAXIMUM'
nt.links.new(cr.outputs["Alpha"], al_.inputs[0]); nt.links.new(dd_.outputs[0], al_.inputs[1])
am_ = nt.nodes.new("ShaderNodeMath"); am_.operation = 'MULTIPLY'; am_.inputs[1].default_value = 0.85; nt.links.new(al_.outputs[0], am_.inputs[0])
nt.links.new(am_.outputs[0], p_.inputs["Alpha"]); p_.inputs["Roughness"].default_value = 0.5
MARK.data.materials.append(mm); MARK.visible_shadow = False
fs(1950)
fang = SPIDER.matrix_world @ Vector((0.0, -1.05, 0.0))
hit = bvh_eval(O["Actor.body"]).ray_cast(fang + Vector((0, 0, 0.05)), Vector((0, 0, -1)), 0.2)
MP = (hit[0] + Vector((0, 0, 0.0006))) if hit[0] is not None else fang
MARK.location = MP; MARK.rotation_euler = (0, 0, 0)
c_m = MARK.constraints.new('CHILD_OF'); c_m.target = AC; c_m.subtarget = "wrist.L"
fs(1950); c_m.inverse_matrix = (AC.matrix_world @ AC.pose.bones["wrist.L"].matrix).inverted()
for f, s_ in ((1, 0.0), (1948, 0.0), (1968, 1.0)):
    MARK.scale = (s_, s_, s_); MARK.keyframe_insert("scale", frame=f)
vis(MARK, 1, False); vis(MARK, 1948, True); vis(MARK, CG_OFF, False)
sc["MARK_P"] = MP
log("bite mark at", tuple(round(v, 4) for v in MP))
# a cool CG key light inside the dome (only while the CG layer is on)
cgl = bpy.data.lights.new("CG_Light", 'AREA'); cgl.size = 0.4; cgl.energy = 0.0; cgl.color = (0.6, 0.85, 1.0)
CGL = bpy.data.objects.new("CG_Light", cgl); sc.collection.objects.link(CGL); CGL.location = D + Vector((0.1, -0.25, 0.35))
CGL.rotation_euler = (math.radians(40), 0, math.radians(15))
for f, v in ((1, 0.0), (CG_ON - 1, 0.0), (CG_ON, 25.0), (CG_OFF - 1, 25.0), (CG_OFF, 0.0)):
    cgl.energy = v; cgl.keyframe_insert("energy", frame=f)
set_interp(cgl, 'CONSTANT')
