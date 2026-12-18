"""Scene 01 edit timeline: shot list conformed to the voice takes.

Dialogue shots get their length from the audio (a line spread over several shots is split by word count),
silent shots keep the planned length. Re-run after swapping temp voices for the ElevenLabs takes.

  from timeline import build
  T = build()                      # list of dicts: id, start, end (frames), cam/action/... + 'lines'
  T.lines -> [{line, speaker, start (frame), wav, json}]
"""
import importlib.util, json, os

FPS = 24
HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.normpath(os.path.join(HERE, "..", ".."))
LEAD = 0.25            # silence in the shot before the line starts (s)
TAIL = 0.30            # hold after the line ends, in its last shot (s)
GAP = 0.50             # pause between two lines in the same shot (s)


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


class Timeline(list):
    lines = []


def build(scene="S01", vo="temp_vo", start_frame=1):
    sl = _load(os.path.join(FILM, "07_Shots", scene, "shotlist.py"), "shotlist")
    ln = _load(os.path.join(FILM, "05_Audio", scene, "lines.py"), "lines")
    audio = os.path.join(FILM, "05_Audio", scene, vo)
    # per shot: list of (line, speaker, seconds of that line in this shot, is_first, is_last, meta)
    use = {}
    shot_text = {s[0]: s[7] for s in sl.SHOTS}
    for lid, spk, text, shots in ln.LINES:
        meta = json.load(open(os.path.join(audio, lid + ".json")))
        if len(shots) == 1:
            parts = [meta["duration"]]
        else:                      # a line carried over several shots: split by the words shown in each
            words = [len(shot_text[sid].split(":", 1)[1].split()) for sid in shots]
            parts = [meta["duration"] * w / (sum(words) or 1) for w in words]
        for i, (sid, part) in enumerate(zip(shots, parts)):
            use.setdefault(sid, []).append((lid, spk, part, i == 0, i == len(shots) - 1, meta))
    T = Timeline(); T.lines = []
    f = start_frame
    for sid, dur, fr, mm, cam, act, ex, line, snd in sl.SHOTS:
        d = dur
        if sid in use:
            t = 0.0
            for k, (lid, spk, part, first, last, meta) in enumerate(use[sid]):
                t += LEAD if first else 0.0
                if first:
                    T.lines.append(dict(line=lid, speaker=spk, start=f + round(t * FPS),
                                        frames=round(meta["duration"] * FPS),
                                        wav=os.path.join(audio, lid + ".wav"), json=os.path.join(audio, lid + ".json")))
                t += part + (TAIL if last else 0.0)
                if k < len(use[sid]) - 1:
                    t += GAP
            d = max(t, dur)          # never shorter than the planned beat (the action may need it)
        n = max(1, round(d * FPS))
        T.append(dict(id=sid, start=f, end=f + n - 1, frames=n, framing=fr, lens=mm, camera=cam, action=act,
                      expression=ex, line=line, sound=snd))
        f += n
    return T


if __name__ == "__main__":
    T = build()
    end = T[-1]["end"]
    print(f"{len(T)} shots, {end} frames = {end/FPS:.1f} s ({int(end/FPS//60)}:{end/FPS%60:04.1f})")
    for s in T:
        print(f'{s["id"]} {s["start"]:5d}-{s["end"]:5d} {s["frames"]/FPS:4.1f}s  {s["line"][:60]}')
