"""Beat table for C07. Until the client VO arrives: 2.4 words/s from 0.3 s. Each beat is keyed in its own block,
so a retime = new START frames here + re-run 02_animate.py (no keyframe warping of character animation)."""
SCRIPT = [
    ("B1", "If someone pulls the emergency door handle during a flight,"),
    ("B2", "most people think the door would suddenly fly open and passengers would be sucked outside."),
    ("B3", "But at cruising altitude, the pressure inside the cabin pushes the door so tightly into place that a person usually wouldn't be strong enough to open it."),
    ("B4", "That doesn't mean pulling the handle is harmless."),
    ("B5", "The crew can be alerted immediately, flight attendants will intervene,"),
    ("B6", "and if the situation becomes dangerous enough, the pilots may divert the aircraft and make an emergency landing."),
    ("B7", "So trying to open the door probably won't throw everyone out of the plane."),
    ("B8", "But it could still bring the entire plane back down."),
]
WPS, T0 = 2.4, 0.3
def F(t): return 1 + round(t * 60)
def table(vo_starts=None, vo_end=None):
    """vo_starts: {beat: seconds} from the client VO (transcribe.py); None = 2.4 wps blocking"""
    out = []; t = T0
    for i, (b, txt) in enumerate(SCRIPT):
        n = len(txt.split())
        s = vo_starts[b] if vo_starts else t
        out.append(dict(beat=b, start=F(s), words=n, text=txt)); t += n / WPS
    for i, d in enumerate(out):
        d["end"] = out[i + 1]["start"] - 1 if i + 1 < len(out) else F((vo_end if vo_end else t) + 0.7)
    return out
if __name__ == "__main__":
    for d in table(): print(d["beat"], d["start"], d["end"], round((d["end"] - d["start"] + 1) / 60, 2), d["words"], d["text"][:40])
