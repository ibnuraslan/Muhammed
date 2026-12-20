"""Editor loop for seq01 while render nodes deliver shots.

    python3 07_Animation/editor_loop.py [--once] [--period 1200]

Every period: shallow-fetch claude/veyr-render-{a,b,c} (depth=1, files read with `git show FETCH_HEAD:path`, never a full
fetch), copy any new review/film/shots/<shot>.mp4 into this branch, rebuild veyr_seq01_partial.mp4 (node movies replace
slates/local renders), commit + push to claude/veyr-scene1-film.  Fallback: once the local 020 render is done, shots that
no node has delivered and that have no complete local render are rendered here (07_Animation/seq01_lower.py), one at a time.
Writes review/film/_logs/ALL_IN when every shot is covered.
"""
import os, sys, time, subprocess, glob, hashlib, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE)
REPO = os.path.dirname(FILM)
SHOTS_DIR = os.path.join(FILM, "review", "film", "shots")
LOGS = os.path.join(FILM, "review", "film", "_logs")
BRANCH = "claude/veyr-scene1-film"
NODES = {"a": ["030", "050"], "b": ["060", "070", "080"], "c": ["090", "100", "040"]}
SEQ = ["010", "020", "030", "040", "050", "060", "070", "080", "090", "100"]
FULL = {"010": 72, "020": 72, "030": 72, "040": 60, "050": 72, "060": 36, "070": 42, "080": 42, "090": 42, "100": 42}
FALLBACK_ORDER = ["070", "080", "090", "100", "060", "030", "050"]
BLENDER = sorted(glob.glob("/opt/blender/*/blender"))[0]


def log(*a):
    msg = f"[{datetime.datetime.now():%H:%M:%S}] " + " ".join(str(x) for x in a)
    print(msg, flush=True)
    open(os.path.join(LOGS, "editor.txt"), "a").write(msg + "\n")


def git(*args, check=True, capture=True):
    r = subprocess.run(["git", "-C", REPO] + list(args), capture_output=capture)
    if check and r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr.decode()[-400:]}")
    return r


def md5(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest() if os.path.exists(p) else None


def fetch_nodes():
    os.makedirs(SHOTS_DIR, exist_ok=True)
    new = []
    for node, shots in NODES.items():
        br = f"claude/veyr-render-{node}"
        ok = False
        for k in range(4):
            r = git("fetch", "--depth=1", "origin", br, check=False)
            if r.returncode == 0: ok = True; break
            if b"couldn't find remote ref" in r.stderr: break
            time.sleep(2 ** (k + 1))
        if not ok:
            log("no branch yet:", br); continue
        for sid in shots:
            for path in (f"FILM_003_THE_SHADOW_MARKET/review/film/shots/{sid}.mp4", f"review/film/shots/{sid}.mp4"):
                r = git("show", f"FETCH_HEAD:{path}", check=False)
                if r.returncode == 0 and len(r.stdout) > 10000:
                    dst = os.path.join(SHOTS_DIR, f"{sid}.mp4")
                    if hashlib.md5(r.stdout).hexdigest() != md5(dst):
                        open(dst, "wb").write(r.stdout); new.append(sid); log("new shot", sid, "from", br, len(r.stdout), "bytes")
                    break
    return new


def local_complete(sid):
    if sid == "020":
        d = os.path.join(FILM, "review", "sets_final", "_city_frames")
    else:
        d = os.path.join(FILM, "review", "film", "frames", sid)
    return len([f for f in glob.glob(os.path.join(d, "f_*.png")) if os.path.getsize(f) > 0]) >= FULL[sid]


def covered(sid):
    return os.path.exists(os.path.join(SHOTS_DIR, f"{sid}.mp4")) or local_complete(sid)


T_START = time.time()


def covered_final(sid):
    """040 is being redone on node C (blob hand): wait up to 3 h for it before accepting the local v1 render"""
    if sid == "040" and not os.path.exists(os.path.join(SHOTS_DIR, "040.mp4")):
        return local_complete(sid) and time.time() - T_START > 3 * 3600
    return covered(sid)


def blender_running(pattern):
    return subprocess.run(["pgrep", "-f", pattern], capture_output=True).returncode == 0


def maybe_fallback():
    if blender_running("city_gen.py") or blender_running("seq01_lower.py"):
        return
    for sid in FALLBACK_ORDER:
        if not covered(sid):
            samples = "8" if sid in ("030", "050", "060") else "12"
            log("fallback render", sid)
            subprocess.Popen(f"cd {FILM} && {BLENDER} -b -P 07_Animation/seq01_lower.py -- {sid} --samples {samples} > {LOGS}/{sid}.log 2>&1",
                             shell=True, start_new_session=True)
            return


def rebuild_and_push(reason):
    r = subprocess.run(["nice", "-n", "15", "python3", os.path.join(HERE, "edit_seq.py"), "seq01", "--ver", "partial"],
                       capture_output=True, text=True)
    if r.returncode != 0:
        log("edit failed", r.stderr[-500:]); return
    status = {sid: ("node" if os.path.exists(os.path.join(SHOTS_DIR, f"{sid}.mp4")) else ("local" if local_complete(sid) else "partial/slate")) for sid in SEQ}
    note = os.path.join(FILM, "review", "film", "PARTIAL_NOTE.txt")
    open(note, "w").write("veyr_seq01_partial.mp4 - work-in-progress cut, rebuilt automatically by 07_Animation/editor_loop.py\n"
                          f"updated {datetime.datetime.now():%Y-%m-%d %H:%M} ({reason})\n\n" +
                          "\n".join(f"  {sid}: {st}" for sid, st in status.items()) +
                          "\n\nnode = shot movie delivered by a render node (review/film/shots/<shot>.mp4); local = rendered on this branch;"
                          "\npartial/slate = not finished yet (held frame or 'not rendered' slate). Sound mix is complete throughout.\n")
    git("add", "-f", "FILM_003_THE_SHADOW_MARKET/review/film/veyr_seq01_partial.mp4", "FILM_003_THE_SHADOW_MARKET/review/film/veyr_seq01_partial_contact.png",
        "FILM_003_THE_SHADOW_MARKET/review/film/veyr_seq01_partial_edl.json", "FILM_003_THE_SHADOW_MARKET/review/film/PARTIAL_NOTE.txt")
    if os.path.isdir(SHOTS_DIR):
        git("add", "FILM_003_THE_SHADOW_MARKET/review/film/shots")
    if git("diff", "--cached", "--quiet", check=False).returncode == 0:
        log("nothing changed"); return
    git("commit", "-q", "-m", f"seq01 partial cut: {reason}\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\n"
        "Claude-Session: https://claude.ai/code/session_01XfwPSmNHUgx1qS4Gz8FFS9")
    for k in range(4):
        r = git("push", "-q", "origin", BRANCH, check=False)
        if r.returncode == 0: log("pushed:", reason); return
        time.sleep(2 ** (k + 1))
    log("push failed", r.stderr.decode()[-300:])


def main():
    period = int(sys.argv[sys.argv.index("--period") + 1]) if "--period" in sys.argv else 1200
    os.makedirs(LOGS, exist_ok=True)
    last_local = None
    while True:
        try:
            new = fetch_nodes()
            maybe_fallback()
            loc = tuple(sid for sid in SEQ if local_complete(sid))
            if new or loc != last_local:
                rebuild_and_push(("new from nodes: " + ",".join(new) + "; " if new else "") + "complete locally: " + ",".join(loc))
                last_local = loc
            if all(covered_final(s) for s in SEQ):
                open(os.path.join(LOGS, "ALL_IN"), "w").write(datetime.datetime.now().isoformat())
                log("ALL SHOTS IN"); break
        except Exception as ex:
            log("loop error", ex)
        if "--once" in sys.argv: break
        time.sleep(period)


if __name__ == "__main__":
    main()
