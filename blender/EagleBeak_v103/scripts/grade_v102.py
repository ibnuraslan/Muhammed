# v102 colour pipeline: AgX Punchy done in the compositor for the 3D render; the approved sky gradient composited
# in display-exact (#5CCFF5 top -> #0E8FCF bottom) behind it. View transform = Standard (identity on the gradient).
import bpy
def srgb2lin(x): return ((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92
def hexlin(h): return tuple(srgb2lin(int(h[i:i+2], 16) / 255) for i in (0, 2, 4))
def setup_grade(sc, top="5CCFF5", bottom="0E8FCF"):
    # gradient image (linear float), 8 x 512, row 0 = bottom
    img = bpy.data.images.get("Sky_gradient_v102")
    if img: bpy.data.images.remove(img)
    W, H = 8, 512
    img = bpy.data.images.new("Sky_gradient_v102", W, H, alpha=True, float_buffer=True)
    img.colorspace_settings.name = "Linear Rec.709"
    t, b = hexlin(top), hexlin(bottom)
    # interpolate in display space (perceptually even), store linear
    tt = [int(top[i:i+2], 16) / 255 for i in (0, 2, 4)]; bb = [int(bottom[i:i+2], 16) / 255 for i in (0, 2, 4)]
    px = []
    for y in range(H):
        u = y / (H - 1)
        c = [srgb2lin(bb[k] + (tt[k] - bb[k]) * u) for k in range(3)]
        for x in range(W): px += c + [1.0]
    img.pixels = px; img.pack()
    sc.render.film_transparent = True
    vs = sc.view_settings; vs.view_transform = 'Standard'; vs.look = 'None'; vs.use_curve_mapping = False
    vs.exposure = 0.0; vs.gamma = 1.0
    ng = bpy.data.node_groups.new("Grade_v102", "CompositorNodeTree"); sc.compositing_node_group = ng
    ng.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor')
    N = ng.nodes; L = ng.links
    rl = N.new("CompositorNodeRLayers")
    hs = N.new("CompositorNodeHueSat"); hs.inputs["Saturation"].default_value = 1.3
    c1 = N.new("CompositorNodeConvertColorSpace"); c1.from_color_space = 'Linear Rec.709'; c1.to_color_space = 'AgX Log'
    cb = N.new("CompositorNodeColorBalance")
    try:
        cb.correction_method = 'OFFSET_POWER_SLOPE'
    except Exception: pass
    for nm in ("Power",):
        pass
    c2 = N.new("CompositorNodeConvertColorSpace"); c2.from_color_space = 'AgX Log'; c2.to_color_space = 'AgX Base sRGB'
    cu = N.new("CompositorNodeCurveRGB")
    c3 = N.new("CompositorNodeConvertColorSpace"); c3.from_color_space = 'sRGB'; c3.to_color_space = 'Linear Rec.709'
    gi = N.new("CompositorNodeImage"); gi.image = img
    sca = N.new("CompositorNodeScale")
    ao = N.new("CompositorNodeAlphaOver")
    go = N.new("NodeGroupOutput")
    return dict(ng=ng, rl=rl, hs=hs, c1=c1, cb=cb, c2=c2, cu=cu, c3=c3, gi=gi, sca=sca, ao=ao, go=go)

def wire_grade(sc, power=1.0912, curve=((0.0, 0.0), (0.22, 0.18), (0.5, 0.5), (0.78, 0.84), (1.0, 1.0)), shadow=True):
    d = setup_grade(sc)
    ng = d["ng"]; L = ng.links
    L.new(d["rl"].outputs["Image"], d["hs"].inputs["Image"])
    L.new(d["hs"].outputs[0], d["c1"].inputs[0])
    cb = d["cb"]
    for v in ("Offset/Power/Slope (ASC-CDL)", "Offset Power Slope", "OFFSET_POWER_SLOPE", "ASC CDL"):
        try:
            cb.inputs["Type"].default_value = v; break
        except Exception: pass
    # power on the AgX Log values (CDL power of the Punchy look)
    pw = [s for s in cb.inputs if s.name == "Power"]
    pw[0].default_value = 1.0 if False else pw[0].default_value
    for s in pw:
        if s.type == 'RGBA': s.default_value = (power, power, power, 1)
        else: s.default_value = 1.0
    L.new(d["c1"].outputs[0], cb.inputs["Image"])
    L.new(cb.outputs[0], d["c2"].inputs[0])
    cu = d["cu"]; c = cu.mapping.curves[3]
    while len(c.points) < len(curve): c.points.new(0.5, 0.5)
    for p_, (x, y) in zip(c.points, curve): p_.location = (x, y)
    cu.mapping.update()
    L.new(d["c2"].outputs[0], cu.inputs["Image"])
    L.new(cu.outputs[0], d["c3"].inputs[0])
    # gradient stretched to the render size
    sca = d["sca"]
    for v in ("Render Size", "RENDER_SIZE"):
        try: sca.inputs["Type"].default_value = v; break
        except Exception: pass
    for v in ("Stretch", "STRETCH"):
        try: sca.inputs["Frame Type"].default_value = v; break
        except Exception: pass
    for v in ("Bilinear", "BILINEAR"):
        try: sca.inputs["Interpolation"].default_value = v; break
        except Exception: pass
    L.new(d["gi"].outputs["Image"], sca.inputs["Image"])
    ao = d["ao"]
    L.new(sca.outputs[0], ao.inputs["Background"]); L.new(d["c3"].outputs[0], ao.inputs["Foreground"])
    L.new(ao.outputs[0], d["go"].inputs[0])
    sc.render.use_compositing = True
    try: sc.render.compositor_device = 'CPU'
    except Exception: pass
    print("GRADE types", cb.inputs["Type"].default_value, sca.inputs["Type"].default_value, sca.inputs["Frame Type"].default_value)
    return d
