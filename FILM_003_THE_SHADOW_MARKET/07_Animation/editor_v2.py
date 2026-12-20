"""Editor for the re-animated seq01 v2: polls the animator branches every 5 min (depth=1 fetch, git show FETCH_HEAD:path),
copies review/film/shots/<shot>_v2.mp4, rebuilds review/film/veyr_seq01_v2.mp4 (v2 shots where delivered, best v1 shot
elsewhere, same sound mix), pushes at the deadline no matter what, then again whenever a late shot lands.
    python3 07_Animation/editor_v2.py --deadline 10:59   (UTC HH:MM)
"""
import os, sys, time, subprocess, hashlib, datetime
HERE = os.path.dirname(os.path.abspath(__file__)); FILM = os.path.dirname(HERE); REPO = os.path.dirname(FILM)
SHOTS = os.path.join(FILM, "review", "film", "shots"); LOG = os.path.join(FILM, "review", "film", "_logs", "editor_v2.txt")
BRANCHES = {"claude/veyr-v2-010": ["010"], "claude/veyr-v2-020": ["020"], "claude/veyr-v2-030-040": ["040", "030"], "claude/veyr-v2-050": ["050"], "claude/veyr-v2-060": ["060"],
            "claude/veyr-v2-070-100": ["070", "100"], "claude/veyr-v2-080": ["080"], "claude/veyr-v2-090": ["090"]}
ALL = sorted(s for v in BRANCHES.values() for s in v)
BR = "claude/veyr-scene1-film"
VER = sys.argv[sys.argv.index("--ver") + 1] if "--ver" in sys.argv else "v2"
PERIOD = int(sys.argv[sys.argv.index("--period") + 1]) if "--period" in sys.argv else 300

def log(*a):
    m = f"[{datetime.datetime.utcnow():%H:%M:%S}] " + " ".join(map(str, a)); print(m, flush=True); open(LOG, "a").write(m + "\n")

def git(*a, check=True):
    r = subprocess.run(["git", "-C", REPO] + list(a), capture_output=True)
    if check and r.returncode: raise RuntimeError(r.stderr.decode()[-300:])
    return r

def rejected():
    """md5s of deliveries the editor rejected (review/film/shots/<shot>_v2_rejected*.mp4): only a NEW push replaces them"""
    import glob
    return {hashlib.md5(open(f, "rb").read()).hexdigest() for f in glob.glob(os.path.join(SHOTS, "*_v2_rejected*.mp4"))}

def poll():
    new = []; rej = rejected()
    for br, shots in BRANCHES.items():
        if git("fetch", "-q", "--depth=1", "origin", br, check=False).returncode: continue
        for sid in shots:
            for p in (f"FILM_003_THE_SHADOW_MARKET/review/film/shots/{sid}_v2.mp4", f"review/film/shots/{sid}_v2.mp4"):
                r = git("show", f"FETCH_HEAD:{p}", check=False)
                if r.returncode == 0 and len(r.stdout) > 10000:
                    dst = os.path.join(SHOTS, f"{sid}_v2.mp4")
                    old = hashlib.md5(open(dst, "rb").read()).hexdigest() if os.path.exists(dst) else None
                    h = hashlib.md5(r.stdout).hexdigest()
                    if h in rej: break
                    if h != old:
                        open(dst, "wb").write(r.stdout); new.append(sid); log("new", sid, "from", br, len(r.stdout))
                    break
    return new

def build_push(reason):
    r = subprocess.run(["python3", os.path.join(HERE, "edit_seq.py"), "seq01", "--ver", VER, "--res", "1920x1080"], capture_output=True, text=True)
    if r.returncode: log("edit failed", r.stderr[-400:]); return False
    have = [s for s in ALL if os.path.exists(os.path.join(SHOTS, f"{s}_v2.mp4"))]
    open(os.path.join(FILM, "review", "film", "V2_STATUS.txt"), "w").write(
        f"veyr_seq01_{VER}.mp4 rebuilt {datetime.datetime.utcnow():%Y-%m-%d %H:%M} UTC ({reason})\n"
        f"re-animated v2 shots in the cut: {', '.join(have) or 'none yet'}\n"
        f"still v1 (waiting for v2): {', '.join(s for s in ALL if s not in have) or 'none'}\n"
        "050 v2 first delivery was rejected (duplicate Elias in the foreground for ~4 s); "
        + ("the fixed re-delivery is in the cut.\n" if "050" in have else "v1 050 stays until a fixed one lands.\n") + "010 and 020 v2 come from claude/veyr-v2-010 and -020 if delivered.\n")
    git("add", "-f", f"FILM_003_THE_SHADOW_MARKET/review/film/veyr_seq01_{VER}.mp4", f"FILM_003_THE_SHADOW_MARKET/review/film/veyr_seq01_{VER}_contact.png",
        f"FILM_003_THE_SHADOW_MARKET/review/film/veyr_seq01_{VER}_edl.json", "FILM_003_THE_SHADOW_MARKET/review/film/V2_STATUS.txt",
        "FILM_003_THE_SHADOW_MARKET/review/film/shots", "FILM_003_THE_SHADOW_MARKET/07_Animation")
    git("commit", "-q", "-m", f"seq01 {VER} cut: {reason}\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\n"
        "Claude-Session: https://claude.ai/code/session_01XfwPSmNHUgx1qS4Gz8FFS9", check=False)
    for k in range(4):
        if git("push", "-q", "origin", BR, check=False).returncode == 0: log("pushed:", reason); return True
        time.sleep(2 ** (k + 1))
    log("push failed"); return False

def main():
    hh, mm = map(int, sys.argv[sys.argv.index("--deadline") + 1].split(":"))
    now = datetime.datetime.utcnow(); deadline = now.replace(hour=hh, minute=mm, second=0)
    pushed_deadline = False; pending = []; t_end = deadline + datetime.timedelta(hours=4)
    while datetime.datetime.utcnow() < t_end:
        try:
            pending += poll()
            now = datetime.datetime.utcnow()
            if not pushed_deadline and now >= deadline - datetime.timedelta(minutes=4):
                pushed_deadline = build_push("deadline cut, v2 shots: " + ",".join(s for s in ALL if os.path.exists(os.path.join(SHOTS, f"{s}_v2.mp4"))))
                pending = []
            elif pushed_deadline and pending:
                if build_push("late v2 shots landed: " + ",".join(sorted(set(pending)))): pending = []
        except Exception as ex:
            log("error", ex)
        time.sleep(PERIOD)

main()
