"""BalconyToddler v004 look pass (STYLE_ANIMATED.md): run after pipeline/anim_look.py.
Deep, saturated, clean surfaces; bright high-key light. No animation or geometry changes.
blender -b in.blend --python 01_look.py -- out.blend
"""
import bpy, sys
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = argv[0] if argv else None
TAG = "b35_v004_look"

def principled(m):
    return next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None) if m and m.node_tree else None

def tex_source(p):
    """the colour socket that originally fed Base Color (skips anim_look's Hue/Sat node)"""
    bc = p.inputs['Base Color']
    if not bc.is_linked: return None
    s = bc.links[0].from_socket
    if s.node.type == 'HUE_SAT' and s.node.inputs['Color'].is_linked:
        s = s.node.inputs['Color'].links[0].from_socket
    return s

def recolor(name, dark, light, rough=None, metal=None):
    """solid clean colour; a linked texture only keeps its light/dark shading detail"""
    m = bpy.data.materials.get(name)
    if not m: print("[look] missing", name); return
    p = principled(m); nt = m.node_tree
    src = tex_source(p)
    if src is None:
        p.inputs['Base Color'].default_value = (*light, 1)
    else:
        bw = nt.nodes.new('ShaderNodeRGBToBW'); rp = nt.nodes.new('ShaderNodeValToRGB')
        rp.color_ramp.elements[0].color = (*dark, 1); rp.color_ramp.elements[1].color = (*light, 1)
        nt.links.new(src, bw.inputs[0]); nt.links.new(bw.outputs[0], rp.inputs[0])
        nt.links.new(rp.outputs[0], p.inputs['Base Color'])
    if rough is not None and not p.inputs['Roughness'].is_linked: p.inputs['Roughness'].default_value = rough
    if metal is not None and not p.inputs['Metallic'].is_linked: p.inputs['Metallic'].default_value = metal

def hsv(name, sat, val=1.0, hue=0.5):
    m = bpy.data.materials.get(name)
    if not m: print("[look] missing", name); return
    p = principled(m)
    if p is None or not p.inputs['Base Color'].is_linked: return
    n = p.inputs['Base Color'].links[0].from_node
    if n.type != 'HUE_SAT':
        hs = m.node_tree.nodes.new('ShaderNodeHueSaturation')
        m.node_tree.links.new(p.inputs['Base Color'].links[0].from_socket, hs.inputs['Color'])
        m.node_tree.links.new(hs.outputs[0], p.inputs['Base Color']); n = hs
    n.inputs['Saturation'].default_value = sat; n.inputs['Value'].default_value = val; n.inputs['Hue'].default_value = hue

# ---- exterior: warm terracotta building, navy painted cage, cream frames
recolor("Plaster", (0.30, 0.07, 0.02), (0.62, 0.20, 0.07), rough=0.6)
recolor("Concrete", (0.45, 0.25, 0.12), (0.72, 0.46, 0.26), rough=0.55)
recolor("Steel", (0.015, 0.03, 0.10), (0.02, 0.045, 0.14), rough=0.4, metal=0.0)
recolor('FrameWhite', (0.85, 0.83, 0.78), (0.92, 0.90, 0.85), rough=0.4)
recolor('DoorWood', (0.30, 0.10, 0.03), (0.48, 0.18, 0.06), rough=0.45)
recolor('Curtain', (0.80, 0.62, 0.10), (0.95, 0.80, 0.25))
recolor('Curtain2', (0.04, 0.30, 0.75), (0.10, 0.45, 0.90))
recolor('WinGlass', (0.03, 0.16, 0.40), (0.05, 0.22, 0.50), rough=0.15)
# street
recolor('Pave', (0.42, 0.30, 0.20), (0.70, 0.55, 0.40), rough=0.7)
recolor('Asphalt', (0.06, 0.07, 0.10), (0.16, 0.18, 0.23), rough=0.7)
recolor('Kerb', (0.70, 0.70, 0.68), (0.78, 0.78, 0.75))
recolor('OppA', (0.01, 0.18, 0.22), (0.05, 0.45, 0.52))
recolor('OppB', (0.12, 0.05, 0.25), (0.35, 0.18, 0.60))
recolor('OppC', (0.45, 0.28, 0.03), (0.85, 0.60, 0.12))
recolor('SignGreen', (0.01, 0.30, 0.18), (0.02, 0.45, 0.28))
recolor('Awning', (0.70, 0.04, 0.03), (0.85, 0.08, 0.05))
recolor('RoadLine', (0.95, 0.85, 0.30), (1.0, 0.90, 0.35))
# interior: saturated teal room, warm yellow hall, honey floor
recolor('WallIn', (0.01, 0.22, 0.28), (0.02, 0.33, 0.40), rough=0.6)
recolor('Plaster3', (0.55, 0.30, 0.05), (0.82, 0.52, 0.10), rough=0.6)
recolor('Ceiling', (0.90, 0.88, 0.82), (0.95, 0.93, 0.88))
recolor('Rug', (0.55, 0.05, 0.08), (0.80, 0.10, 0.12))
recolor('Sofa', (0.40, 0.06, 0.35), (0.60, 0.10, 0.50), rough=0.6)
recolor('Picture', (0.95, 0.70, 0.10), (0.95, 0.70, 0.10))
hsv('Laminate', 1.5, 1.05)
hsv('WoodenTable_01', 1.5, 1.05); hsv('painted_wooden_chair_01', 1.6, 1.05)
hsv('potted_plant_02_leaves', 1.6); hsv('potted_plant_02_pot', 1.5)
# wardrobe: clean solid colours (MakeHuman garments kept, only their shading)
recolor("Toddler.male_casualsuit04.001", (0.45, 0.22, 0.0), (0.95, 0.62, 0.04), rough=0.7)
recolor('Toddler.shoes01.001', (0.70, 0.05, 0.05), (0.90, 0.12, 0.10))
hsv('Mother.female_elegantsuit01', 1.6, 1.05)          # grandma: striped blouse + green skirt, richer
hsv('Teen.male_casualsuit01.001', 1.9, 1.0)           # climber: blue shirt + jeans
for n in ('Crowd1.male_casualsuit03.001', 'Crowd2.male_casualsuit03.001', 'Crowd3.male_casualsuit05.001', 'Crowd4.female_sportsuit01.001'):
    hsv(n, 1.7, 1.05)

# ---- light: less flat ambient, stronger sun for readable soft shadows, a touch under on exposure
sc = bpy.context.scene
for n in sc.world.node_tree.nodes:
    if n.type == 'BACKGROUND' and not (n.inputs['Color'].is_linked and n.inputs['Color'].links[0].from_node.type == 'VALTORGB'):
        n.inputs['Strength'].default_value *= 0.6
bpy.data.objects['Sun'].data.energy *= 2.0
sc.view_settings.exposure = -0.1
sc[TAG] = 1
if out:
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
    print("[look] saved", out)
