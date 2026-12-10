"""SpiderBiteShot v002: the contact repair pass on the RETIMED file (after 06_retime.py), so the checked curves are the
delivered ones. Every frame of every resting hand against its surface; a lift-only key wherever any part dips below
0.3 mm. blender -b e.blend --python 07_repair.py -- out.blend"""
import bpy, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(HERE + "/lib_anim.py").read()); exec(open(HERE + "/lib_contact.py").read())
O = bpy.data.objects
for o in O:
    for m in getattr(o, "modifiers", []):
        if m.type == 'SUBSURF': m.show_viewport = False
AC, WR, DI, AS = O["Actor"], O["Wrangler"], O["Director"], O["Assistant"]
CS_TABLE = [(bvh_of(O["SET_Table"]), 'top'), (bvh_of(O["CG_GridFloor"]), 'top')]
CS_BENCH = [(bvh_of(O[n]), 'top') for n in ("BENCH_Mat", "BENCH_Table", "BENCH_Tray")]
_LB = bvh_of(O["SET_Ladder"]); CS_LAD = [(_LB, "top"), (_LB, "solid")]      # both tests, as the scan uses
ARM = lambda ci: [(bvh_of(O["VV_DirChair_%d_Arm%d" % (ci, k)]), 'top') for k in (-1, 1)]
def log(*a): print("LOG", " ".join(str(x) for x in a), flush=True)
# frame ranges on the VO timeline: bench 1-656 (old 1-918), cap from 750 (old ~1045, the approach), crew until the claps
for rig_, s_, f0_, f1_, surf_ in ((AC, "L", 1, 2083, CS_TABLE), (AC, "R", 1, 2083, CS_TABLE), (WR, "L", 1, 656, CS_BENCH),
                                  (WR, "L", 740, 2083, CS_LAD), (DI, "L", 1, 1645, ARM(0)), (DI, "R", 1, 1645, ARM(0)),
                                  (AS, "L", 1, 1652, ARM(1)), (AS, "R", 1, 1652, ARM(1))):
    repair(rig_, s_, f0_, f1_, surf_, step=1, log=log, tag="repair-final")
# the ladder cap's mesh is not closed: around 1940-1975 the ring finger needed a tighter local pass
repair(WR, "L", 1930, 1985, CS_LAD, step=1, margin=0.0015, passes=8, log=log, tag="repair-final-cap")
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1]); print("REPAIR_DONE")
