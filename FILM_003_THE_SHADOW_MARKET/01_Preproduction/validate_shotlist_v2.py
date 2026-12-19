"""Validate shotlist_v2.py against STUDIO_PLAYBOOK targets."""
from collections import Counter, defaultdict
from shotlist_v2 import SHOTS

GROUP = {"EWS":"EWS","WS":"WS","MS":"MS","MCU":"MCU/CU","CU":"MCU/CU","ECU":"MCU/CU",
         "INSERT":"INSERT","POV":"POV/OTS","OTS":"POV/OTS"}
TARGET = {"EWS":10,"WS":15,"MS":20,"MCU/CU":25,"INSERT":20,"POV/OTS":10}
n, tot = len(SHOTS), sum(s["seconds"] for s in SHOTS)
print(f"Shots: {n} (target 50-60)   Total: {tot:.1f} s (target 180-195)   ASL: {tot/n:.2f} s")
sc = defaultdict(float)
for s in SHOTS: sc[s["scene"]] += s["seconds"]
print("Per scene:", "  ".join(f"S{k}={v:.1f}s" for k, v in sorted(sc.items())))
c = Counter(GROUP[s["size"]] for s in SHOTS)
print("Size mix:", "  ".join(f"{g}={100*c[g]/n:.0f}% (t{t})" for g, t in TARGET.items()))
acts = defaultdict(list)
for s in SHOTS: acts[s["act"]].append(s["seconds"])
for a in ("setup","market","heist","reunion"):
    v = acts[a]; print(f"  {a:8s} {len(v):2d} shots  avg {sum(v)/len(v):.2f} s  min {min(v)}  max {max(v)}")
print("Final shot:", SHOTS[-1]["seconds"], "s")
rep = [(a["id"], b["id"]) for a, b in zip(SHOTS, SHOTS[1:]) if a["size"] == b["size"] and a["transition"] != "smash-to-black"]
print("Same size back-to-back (excl. across smash-to-black act breaks):", rep or "none")
keys = "id scene set seconds size angle lens_mm move foreground subject background key_light palette action acting dialogue sfx music_cue transition render_cost tech".split()
print("Missing keys:", [s["id"] for s in SHOTS if any(k not in s for k in keys)] or "none")
print("Foreground framing:", f"{100*sum(bool(s['foreground']) for s in SHOTS)/n:.0f}%",
      " Hand beats:", sum("HAND" in s["action"] for s in SHOTS),
      " Flash transitions:", sum(s["transition"]=="flash" for s in SHOTS))
