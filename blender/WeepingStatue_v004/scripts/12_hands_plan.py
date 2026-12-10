# Contact plan for 12_hands.py (exec'd there; `events` = qa_finger_scan.py events on the staged file).
# Every run of frames where a hand's fingertip skin is inside a surface or within 10 mm of it is one contact:
#  - a set piece, prop or the person's own clothes: the fingertips settle ON it at 1.5 mm (hand resting on the hip,
#    clasped hands on the jacket, the S08 fingertip on the wet stone, ...);
#  - another person: never touch; pushed 15 mm clear.
owners = {}
for o in bpy.data.objects:
    if o.type == 'ARMATURE':
        for c in o.children_recursive: owners[c.name] = o.name
runs = {}
for e in sorted(events, key=lambda e: e["f"]):
    key = (e["rig"], e["tip"][-1], e["surf"])
    rs = runs.setdefault(key, [])
    if rs and e["f"] - rs[-1][-1] <= MAXGAP: rs[-1].append(e["f"])
    else: rs.append([e["f"]])
# order: largest corrections first is irrelevant (each run only moves its own hand); process by time
todo = sorted(((k, r) for k, rs in runs.items() for r in rs), key=lambda kr: kr[1][0])
done = set()
for (rig, side, surf), fr in todo:
    other = owners.get(surf.split("#")[0]) not in (None, rig)
    tgt = 0.015 if other else TARGET
    if (rig, side, surf, fr[0]) in done: continue
    fix_contact(rig, side, surf, sorted(set(fr)), target=tgt)
    done.add((rig, side, surf, fr[0]))
# Story contacts that must touch whatever the scan window says (the scan only lists tips already within 10 mm):
# S08 "and touching the statue": the man's fingertip ON the wet stone beside the statue's foot.
FORCED = [("CrowdM4", "R", "S1_CrossBeam", list(range(676, 693)))]
for rig, side, surf, fr in FORCED:
    if not any(k[0] == rig and k[1] == side and SURF_ALIAS.get(k[2], k[2]) == surf and k[3] <= fr[-1] and k[3] >= fr[0] - 20 for k in done):
        fix_contact(rig, side, surf, fr, target=TARGET)
