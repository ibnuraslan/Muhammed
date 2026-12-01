"""FanCancer v012 stage B2: the video call on her phone IS the rink. Renders frame 1841 (the first rink frame after the
screen push, the woman, her phone and the cheque hidden), frames it as a call screen (dark bars, three buttons) and puts
it in her phone's CallImage, so the push into the screen at 1840 lands exactly on the same view at 1841.
blender -b b.blend --python 02b_call_screen.py -- <out_png> <out.blend>"""
import bpy, sys, os
import numpy as np
a = sys.argv[sys.argv.index("--") + 1:]
PNG, OUT = a[0], a[1]
sc = bpy.context.scene; r = sc.render; O = bpy.data.objects
F = 1841
sc.frame_set(F)
hide = [o for o in O if o.name.startswith(("Woman", "PhoneW", "Cheque"))]
saved = [(o, o.hide_render) for o in hide]
# keyed visibility would override hide_render at render time: mute those curves for this render
muted = []
for o in hide:
    ad = o.animation_data
    if not ad or not ad.action: continue
    try:
        fcs = list(ad.action.fcurves)
    except AttributeError:
        fcs = [fc for l in ad.action.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]
    for fc in fcs:
        if fc.data_path == "hide_render" and not fc.mute:
            fc.mute = True; muted.append(fc)
for o in hide: o.hide_render = True
ox, oy, op = r.resolution_x, r.resolution_y, r.resolution_percentage
samples = sc.cycles.samples
r.resolution_x, r.resolution_y, r.resolution_percentage = 504, 896, 100
sc.cycles.samples = 32
tmp = os.path.join(os.path.dirname(PNG), "_call_render.png")
r.filepath = tmp; r.image_settings.file_format = 'PNG'
bpy.ops.render.render(write_still=True)
r.resolution_x, r.resolution_y, r.resolution_percentage = ox, oy, op; sc.cycles.samples = samples
for fc in muted: fc.mute = False
for o, h in saved: o.hide_render = h
# compose 540 x 1170: the view fills the central 0.924 x 0.755 of the screen (what the camera sees at the 15 cm fill)
im = bpy.data.images.load(tmp); w, h = im.size
px = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)
W_, H_ = 540, 1170
can = np.zeros((H_, W_, 4), np.float32); can[..., :3] = (0.03, 0.03, 0.05); can[..., 3] = 1.0
cw, ch_ = int(W_ * 0.924), int(H_ * 0.755)
ys = (np.arange(ch_) * h / ch_).astype(int); xs = (np.arange(cw) * w / cw).astype(int)
crop = px[ys][:, xs]
y0 = (H_ - ch_) // 2; x0 = (W_ - cw) // 2
can[y0:y0 + ch_, x0:x0 + cw] = crop          # pixels are bottom-up, same as the canvas rows here
# call buttons in the bottom bar (red, grey, green) -- no text
yy, xx = np.mgrid[0:H_, 0:W_]
for cx, col in ((150, (0.85, 0.08, 0.10)), (270, (0.35, 0.35, 0.40)), (390, (0.10, 0.70, 0.25))):
    m = (xx - cx) ** 2 + (yy - 72) ** 2 < 30 ** 2
    can[m, :3] = col
out = bpy.data.images.new("phone_call", W_, H_, alpha=False)
out.pixels = can.ravel()
out.filepath_raw = PNG; out.file_format = 'PNG'; out.save()
img = bpy.data.images.load(PNG, check_existing=False); img.name = "phone_call_img"
for m in bpy.data.materials:
    if m.use_nodes and m.node_tree.nodes.get("CallImage"):
        m.node_tree.nodes["CallImage"].image = img
bpy.data.images.remove(im); os.remove(tmp)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("CALL_DONE", PNG)
