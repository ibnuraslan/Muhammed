"""v204 size pass 4 (< 95 MB): identical prop copies share one mesh (plants, shrubs, pots)."""
import bpy
def kids(t): return sorted([o for o in t.children_recursive if o.type == 'MESH'], key=lambda o: o.name)
groups = [['Plant', 'PlantO', 'PlantR', 'Shrub0', 'Shrub1', 'Shrub2', 'Shrub3'], ['Plant2', 'BalcPot0', 'BalcPot1']]
for g in groups:
    objs = [bpy.data.objects[n] for n in g if n in bpy.data.objects]
    base = kids(objs[0])
    for t in objs[1:]:
        ks = kids(t)
        if len(ks) != len(base): continue
        for a, b in zip(base, ks):
            if len(a.data.vertices) == len(b.data.vertices) and a.data != b.data:
                mats = [s.material for s in b.material_slots]; b.data = a.data
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_mainfile(compress=True)
print('SLIM4 DONE')
