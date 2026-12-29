import bpy,sys
out=sys.argv[sys.argv.index('--')+1]
m=bpy.data.materials['Main_Hair']; nt=m.node_tree
b=nt.nodes['Principled BSDF']
b.inputs['Sheen Weight'].default_value=0.04
b.inputs['Specular IOR Level'].default_value=0.30
mx=nt.nodes['Mix.001']; print(mx.blend_type,[tuple(i.default_value) for i in mx.inputs if i.name=='B' and i.type=='RGBA'])
for i in mx.inputs:
    if i.name=='B' and i.type=='RGBA': i.default_value=(0.11,0.095,0.085,1)
bpy.ops.wm.save_as_mainfile(filepath=out,compress=True)
