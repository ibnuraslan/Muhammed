"""Per-shot set visibility: only the set in view is synced by Cycles (memory + speed).
Keys hide_render/hide_viewport on every object of each SET_* collection (and extras by nearest set origin)."""
import bpy
from mathutils import Vector
SETS = {  # collection: (origin, frame ranges in use)
    'SET_BOOTH': (Vector((0, 0, 0)), [(1, 316), (6006, 6113)]),
    'SET_OFFICE': (Vector((200, 0, 0)), [(317, 703), (2503, 6005)]),
    'SET_STREET': (Vector((0, 200, 0)), [(704, 1630)]),
    'SET_APT': (Vector((200, 200, 0)), [(1631, 1815), (2091, 2502)]),
    'SET_BANK': (Vector((400, 0, 0)), [(1816, 1955)]),
    'SET_RALLY': (Vector((400, 200, 0)), [(1956, 2090)]),
}
FEND = 6113
def _key(o, ranges):
    def setk(f, hidden):
        o.hide_render = hidden; o.hide_viewport = hidden
        o.keyframe_insert('hide_render', frame=f); o.keyframe_insert('hide_viewport', frame=f)
    ad = o.animation_data
    if ad and ad.action:
        from hlib import iter_fcurves
        if any(fc.data_path in ('hide_render', 'hide_viewport') for fc in iter_fcurves(ad.action)): return   # has its own visibility
    setk(1, True)
    for a, b in ranges:
        setk(a, False); setk(b + 1, True)
def apply():
    n = 0
    origins = {k: v[0] for k, v in SETS.items()}
    for cname, (O, ranges) in SETS.items():
        c = bpy.data.collections.get(cname)
        if not c: continue
        for o in list(c.all_objects):
            if o.type == 'LIGHT' and o.data.type == 'SUN': continue
            _key(o, ranges); n += 1
    ex = bpy.data.collections.get('EXTRAS')
    if ex:
        for o in list(ex.objects):
            best = min(SETS, key=lambda k: (Vector((o.location.x, o.location.y, 0)) - origins[k]).length)
            _key(o, SETS[best][1]); n += 1
    print('VIS keyed', n)
