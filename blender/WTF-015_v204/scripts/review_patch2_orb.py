import bpy
o=bpy.data.objects['OrbA']
ad=o.animation_data; act=ad.action
fcs=[]
try:
    fcs=[fc for fc in act.fcurves if fc.data_path=='scale']
except Exception:
    for l in act.layers:
        for s in l.strips:
            for cb in s.channelbags: fcs+= [fc for fc in cb.fcurves if fc.data_path=='scale']
print('NFC',len(fcs))
for fc in fcs:
    for k in [k for k in fc.keyframe_points if 589<k.co.x<=651][::-1]:
        fc.keyframe_points.remove(k)
for f,s in ((589,1.0),(603,0.30),(640,0.16),(651,0.0)):
    o.scale=(s,s,s); o.keyframe_insert('scale',frame=f)
for fc in fcs:
    for k in fc.keyframe_points: k.interpolation='LINEAR'
bpy.ops.wm.save_mainfile(); print('PATCHED2')
