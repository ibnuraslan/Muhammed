import bpy
keep={-14,0,14,28}; n=0
for o in list(bpy.data.objects):
    if o.instance_type=='COLLECTION' and o.instance_collection and o.instance_collection.name.startswith("jacaranda"):
        if round(o.location.x) not in keep: bpy.data.objects.remove(o); n+=1
print("REMOVED TREES", n)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath.replace("film_vo.blend","film_vo2.blend"), compress=True)
