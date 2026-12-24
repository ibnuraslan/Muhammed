# exec'd from film.py (v203): 2 s end card with the credits (frames 2191-2310), built in 3D so the .blend renders it too.
# Studio cyan radial backdrop, DA KRAS FILMS logo, CC-BY model credits, Poly Haven / Freesound lines. Self-lit (emission only).
EC = V((1000.0, 0.0, 0.0)); sc['ST_EC'] = list(EC)
C_EC = coll('ST_ENDCARD')
backdrop('EndCardBack', EC + V((0, -1.0, 0)), 8, C_EC, edge='#12C6D2', glow='#B8E4EA', power=2.0, strength=1.0)
# logo plane (dark logo, transparent around the letters)
img = bpy.data.images.load(os.path.join(HERE, '..', '..', 'assets', 'brand', 'DaKrasFilms_logo_dark.png'), check_existing=True)
ml = bpy.data.materials.new('EndCardLogo'); ml.use_nodes = True; Nl = ml.node_tree.nodes; Ll = ml.node_tree.links
for n in list(Nl):
    if n.type == 'BSDF_PRINCIPLED': Nl.remove(n)
tl = Nl.new('ShaderNodeTexImage'); tl.image = img; tl.extension = 'CLIP'
el = Nl.new('ShaderNodeEmission'); el.inputs['Strength'].default_value = 1.0; Ll.new(tl.outputs['Color'], el.inputs['Color'])
trl = Nl.new('ShaderNodeBsdfTransparent'); mxl = Nl.new('ShaderNodeMixShader')
Ll.new(tl.outputs['Alpha'], mxl.inputs[0]); Ll.new(trl.outputs[0], mxl.inputs[1]); Ll.new(el.outputs[0], mxl.inputs[2])
Ll.new(mxl.outputs[0], Nl['Material Output'].inputs[0])
LW = 0.78; LH = LW * img.size[1] / img.size[0]
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
me = bpy.data.meshes.new('EndCardLogo'); bm.to_mesh(me); bm.free(); me.materials.append(ml)
uvl = me.uv_layers.new()
for poly in me.polygons:
    for li in poly.loop_indices:
        v = me.vertices[me.loops[li].vertex_index].co; uvl.data[li].uv = (v.x + 0.5, v.y + 0.5)
logo = OB.new('EndCardLogo', me); C_EC.objects.link(logo)
logo.location = EC + V((0, 0, 0.62)); logo.rotation_euler = (math.radians(90), 0, 0); logo.scale = (LW, LH, 1)
logo.visible_shadow = False
# credit lines
ink = emit_mat('EndCardInk', '#0B2E3A', 1.0); inkL = emit_mat('EndCardInkLight', '#0E4A57', 1.0)
FONT_EC = bpy.data.fonts.load(os.path.join(HERE, '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf'), check_existing=True)
LINES = [("credits", 0.075, ink, 0.20),
         ("3D models: Sketchfab, CC BY 4.0", 0.040, ink, 0.07),
         ("Anastacio Games · Konstantin_Keller", 0.034, inkL, 0.0),
         ("Eugen Vahrushin · Gregsterius · thethieme", 0.034, inkL, -0.055),
         ("Filip · maxdragonn · Harry Bond · tompat2552", 0.034, inkL, -0.110),
         ("SirWyrm · Microsoft · lancer454 · Stakler", 0.034, inkL, -0.165),
         ("Textures + props: Poly Haven (CC0)", 0.036, ink, -0.27),
         ("Sound effects: Freesound (CC0)", 0.036, ink, -0.33)]
for i, (txt, size, mat, z) in enumerate(LINES):
    cu = bpy.data.curves.new(f'EndCardLine{i}', 'FONT'); cu.body = txt; cu.font = FONT_EC; cu.size = size
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.materials.append(mat)
    t = OB.new(f'EndCardLine{i}', cu); C_EC.objects.link(t)
    t.location = EC + V((0, 0, z)); t.rotation_euler = (math.radians(90), 0, 0); t.visible_shadow = False
print('ENDCARD_DONE')
