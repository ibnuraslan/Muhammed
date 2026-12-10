# CarWontStop v001: beat timing. exec'd by the build scripts.
# Blocking timing (no VO yet): 2.4 words per second from 0.3 s, +0.4 s for each "..." pause.
# When the client VO arrives, vo_beats.json (beat -> start/end seconds from transcribe.py) replaces this table and
# every script is re-run: the whole film is generated from these numbers, so nothing is time-stretched afterwards.
import json, os
FPS = 60
BEAT_TEXT = [
    ("B1", "The freeway ended in half a mile... and his car was still doing 120 miles an hour."),
    ("B2", "Mark Saylor was driving a loaner car with his wife, daughter, and brother-in-law"),
    ("B3", "when the brakes suddenly stopped slowing them down."),
    ("B4", "His brother-in-law called 911 from inside the speeding car, telling the dispatcher they couldn't stop."),
    ("B5", "Mark kept trying the brakes..."),
    ("B6", "but ahead of them was an intersection filled with stopped vehicles."),
    ("B7", "And at 120 miles an hour, half a mile disappears in about 15 seconds."),
    ("B8", "The last thing his brother-in-law told the dispatcher was that they were approaching the intersection..."),
    ("B9", "and then told everyone inside the car to hold on."),
]
def _blocking():
    t = 0.3; out = []
    for b, txt in BEAT_TEXT:
        words = len(txt.replace("...", " ").split())
        d = words / 2.4 + 0.4 * txt.count("...")
        out.append((b, t, t + d)); t += d
    return out
_HERE = globals().get("HERE") or os.path.dirname(os.path.abspath(__file__))
_VO = os.path.join(_HERE, "vo_beats.json")
if os.path.exists(_VO):
    _j = json.load(open(_VO)); BEATS_S = [(b["beat"], b["start"], b["end"]) for b in _j["beats"]]; VO_END_S = _j["end"]
else:
    BEATS_S = _blocking(); VO_END_S = BEATS_S[-1][2]
def F(t): return 1 + round(t * FPS)
B = {b: (F(s), F(e)) for b, s, e in BEATS_S}          # beat -> (first frame, end frame)
END_BLACK = F(VO_END_S) + 4                             # the hard cut to black right after "hold on"
FRAME_END = END_BLACK + 20                              # a short black tail, then the film ends
def bf(b, u):
    """frame at fraction u of beat b"""
    a, e = B[b]; return a + (e - a) * u
if __name__ == "__main__":
    for b, s, e in BEATS_S: print(b, round(s, 2), round(e, 2), B[b])
    print("END_BLACK", END_BLACK, "FRAME_END", FRAME_END)

# ---- the car's ground speed (m/s) per beat; the world scrolls past the car (the car stays at the origin facing +Y)
SPEED = {"B1": 52.0, "B2": 40.0, "B3": 40.0, "B4": 40.0, "B5": 46.0, "B6": 46.0, "B7": 52.0, "B8": 36.0, "B9": 36.0}
def speed(f):
    order = [b for b, _, _ in BEATS_S]
    v = SPEED[order[0]]
    for i, b in enumerate(order[1:], 1):
        a = B[b][0]; u = min(1.0, max(0.0, (f - (a - 20)) / 40.0)); u = u * u * (3 - 2 * u)
        v = v + (SPEED[b] - SPEED[order[i - 1]]) * u
    return v
_S = [0.0, 0.0]
for _f in range(2, FRAME_END + 400): _S.append(_S[-1] + speed(_f - 0.5) / FPS)
def S(f):
    """distance driven (m) at frame f (fractional ok); S(1) = 0"""
    f = max(1.0, min(len(_S) - 2.0, float(f))); i = int(f); u = f - i
    return _S[i] * (1 - u) + _S[i + 1] * u

# ---- blocking -> VO mapping: action offsets were authored on the blocking timeline; each beat scales by its own ratio
_BLK = {b: (F(s), F(e)) for b, s, e in _blocking()}
_BLK["B1"] = (1, _BLK["B1"][1])
def _ratio(b): return (B[b][1] - B[b][0]) / float(_BLK[b][1] - _BLK[b][0])
def T(b, k):
    """frame of an action authored k frames after the start of beat b (blocking timeline)"""
    return B[b][0] + k * _ratio(b)
def TE(b, k):
    """frame of an action authored k frames before the end of beat b"""
    return B[b][1] - k * _ratio(b)
def T1(f):
    """an absolute blocking frame inside B1 (the opening), mapped to the VO timeline"""
    return T("B1", f - 1)
G_RATIO = FRAME_END / 2815.0
