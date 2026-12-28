# ---- v205 (client rule Dec 28): the CC-BY credit line, composited in the .blend over the last 2 s of the final action shot.
# textures/credit_line.png (make_credit.py) is a full-frame 1080x1920 RGBA layer: R = 1 on the text, 0 on its soft shadow, A = coverage.
# It is scaled to the render size (so the 540 preview and the 1080 farm render match) and mixed over the graded image:
# out = img * (1 - A*on) + (R * CRED_LIN) * A*on, where CRED_LIN is the scene-linear level that the AgX view (exposure -1) shows as
# 55 % white (tuned: text pixels 166 vs 166 target on f2103), and on (0 -> 1 over 6 frames from f2101) switches it on for the last 2 s only.
import os
CRED_LIN = float(os.environ.get('CRED_LIN', '2.0')); CRED_GAIN = float(os.environ.get('CRED_GAIN', '1.0'))
CRED_ON = 2101
ng = sc.compositing_node_group; N, Lk = ng.nodes, ng.links
gout = [n for n in N if n.bl_idname == 'NodeGroupOutput'][0]
src = gout.inputs[0].links[0].from_socket
cimg = bpy.data.images.load(os.path.join(HERE, '..', 'textures', 'credit_line.png'), check_existing=True)
cimg.colorspace_settings.name = 'Non-Color'; cimg.alpha_mode = 'STRAIGHT'
ci = N.new('CompositorNodeImage'); ci.name = 'CREDIT_IMG'; ci.image = cimg
cs = N.new('CompositorNodeScale'); cs.name = 'CREDIT_SCALE'; cs.inputs['Type'].default_value = 'Render Size'; cs.inputs['Frame Type'].default_value = 'Stretch'
Lk.new(ci.outputs['Image'], cs.inputs['Image'])
sp = N.new('CompositorNodeSeparateColor'); Lk.new(cs.outputs['Image'], sp.inputs['Image'])
on = N.new('ShaderNodeMath'); on.name = 'CREDIT_ON'; on.operation = 'MULTIPLY'; Lk.new(sp.outputs['Alpha'], on.inputs[0])
k = on.inputs[1]
for f, v in ((CRED_ON - 1, 0.0), (CRED_ON + 5, CRED_GAIN)):
    k.default_value = v; k.keyframe_insert('default_value', frame=f)
for fc in ng.animation_data.action.fcurves if hasattr(ng.animation_data.action, 'fcurves') else []:
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
col = N.new('ShaderNodeMath'); col.operation = 'MULTIPLY'; Lk.new(sp.outputs['Red'], col.inputs[0]); col.inputs[1].default_value = CRED_LIN
mx = N.new('ShaderNodeMix'); mx.name = 'CREDIT_MIX'; mx.data_type = 'RGBA'; mx.blend_type = 'MIX'
Lk.new(on.outputs[0], mx.inputs['Factor']); Lk.new(src, mx.inputs[6]); Lk.new(col.outputs[0], mx.inputs[7])
Lk.new(mx.outputs[2], gout.inputs[0])
print('CREDIT_DONE', CRED_LIN, CRED_GAIN, cs.inputs['Type'].default_value)
