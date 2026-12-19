"""Render all shots in parallel subprocesses (crash-safe, skips shots already rendered).
python3 FILM_003_THE_SHADOW_MARKET/06_Animatic/render_all.py [--still] [--force] [-j 3] [ids...]"""
import os, sys, subprocess, time
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "01_Preproduction"))
from shotlist_v2 import SHOTS

args = sys.argv[1:]
still = "--still" in args
force = "--force" in args
j = int(args[args.index("-j") + 1]) if "-j" in args else 3
ids = [a for a in args if a.isdigit() and len(a) == 3] or [s["id"] for s in SHOTS]
LOG = os.path.join(HERE, "renders", "logs"); os.makedirs(LOG, exist_ok=True)


def done(sid):
    if still:
        return os.path.exists(os.path.join(HERE, "renders", "stills", sid + ".png"))
    return os.path.isdir(os.path.join(HERE, "renders", sid))


def run(sid):
    if done(sid) and not force:
        return sid, "skip", 0
    t = time.time()
    cmd = [sys.executable, os.path.join(HERE, "render_shot.py"), sid] + (["--still"] if still else [])
    with open(os.path.join(LOG, sid + ("_still" if still else "") + ".log"), "w") as f:
        r = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT)
    st = "ok" if r.returncode == 0 and done(sid) else "FAIL"
    print(sid, st, round(time.time() - t), "s", flush=True)
    return sid, st, time.time() - t


t0 = time.time()
with ThreadPoolExecutor(j) as ex:
    res = list(ex.map(run, ids))
print("failed:", [r[0] for r in res if r[1] == "FAIL"])
print("total", round(time.time() - t0), "s")
