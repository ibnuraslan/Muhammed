"""Record all FILM_003 audio with ElevenLabs: dialogue (3 takes/line, auto-picked), music score, SFX.

Run from FILM_003_THE_SHADOW_MARKET/:
    /opt/venv/whisper/bin/python tools/record_audio_elevenlabs.py [dialogue|music|sfx|all]

Auth: the key is read from env ELEVENLABS_API_KEY; in the cloud studio environment the network
proxy injects the real xi-api-key, so a dummy value is sent. Never commit a real key.
Takes are picked by measurement: faster-whisper transcript must match the line exactly
(case/punctuation-insensitive), duration must fit the shot, no clipping (peak < -0.3 dBFS).
Needs ffmpeg on PATH.
"""
import json, os, re, subprocess, sys, urllib.request, urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "01_Preproduction"))
import shotlist_v2  # noqa: E402

API = "https://api.elevenlabs.io/v1"
KEY = os.environ.get("ELEVENLABS_API_KEY", "x")
AUDIO = os.path.join(ROOT, "05_Audio")
TTS_MODEL = "eleven_v3"
TAKES = 3

VOICES = {  # from 05_Audio/cast.txt
    "mara": "wbg45365RnZoHAokQOOI",
    "merchant": "xdVsnZdfqzbCqbmmjhSB",
    "officer": "7EGPjwMBNBLDzlWoUowG",
    "elias": "1tDEBGOo8EqEPApM49eJ",  # library "Leo"
}
# Minor parts reuse the officer's voice (adult male, Lower City) with different direction.
VOICES.update(baker="7EGPjwMBNBLDzlWoUowG", butcher="7EGPjwMBNBLDzlWoUowG",
              pedestrian="7EGPjwMBNBLDzlWoUowG")

# eleven_v3 audio tags per shot, matched to the acting note.
TAGS = {
    "060": "[angry] [shouting]",
    "090": "[regretful] [sighs]",
    "100": "[gently] [holding back tears]",
    "150": "[slowly] [sly]",
    "210": "[quietly] [ominous]",
    "220": "[politely] [cold]",
    "320": "[sneering] [dismissive]",
    "340": "[scared] [quietly]",
    "360": "[shouting] [angry]",
    "530": "[whispers] [tender] [relieved]",
}


def req(path, body, accept="audio/mpeg", timeout=600):
    r = urllib.request.Request(API + path, data=json.dumps(body).encode() if body is not None else None,
                               headers={"xi-api-key": KEY, "Content-Type": "application/json",
                                        "Accept": accept})
    try:
        with urllib.request.urlopen(r, timeout=timeout) as f:
            return f.read()
    except urllib.error.HTTPError as e:
        raise SystemExit(f"{path}: HTTP {e.code} {e.read()[:300]!r}")


def dialogue_lines():
    for s in shotlist_v2.SHOTS:
        m = re.match(r'\s*([A-Za-z]+)[^:]*:\s*"(.*)"\s*$', s["dialogue"] or "")
        if m:
            yield s, m.group(1).lower(), m.group(2)


def norm(t):
    return re.sub(r"[^a-z' ]", "", t.lower().replace("\u2019", "'")).split()


def probe(path):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "volumedetect", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    dur = re.search(r"Duration: (\d+):(\d+):([\d.]+)", out)
    peak = re.search(r"max_volume: ([-\d.]+) dB", out)
    d = int(dur[1]) * 3600 + int(dur[2]) * 60 + float(dur[3]) if dur else 0.0
    return d, float(peak[1]) if peak else 0.0


def dialogue():
    from faster_whisper import WhisperModel
    wm = WhisperModel("small.en", device="cpu", compute_type="int8")
    out = os.path.join(AUDIO, "dialogue")
    os.makedirs(out, exist_ok=True)
    picks = ["# shot  character  pick  (transcript | duration s / shot s | peak dBFS) -- auto-picked"]
    for s, who, text in dialogue_lines():
        results = []
        for n in range(1, TAKES + 1):
            f = os.path.join(out, f"{s['id']}_{who}_take{n}.mp3")
            if not os.path.exists(f):
                audio = req(f"/text-to-speech/{VOICES[who]}?output_format=mp3_44100_128",
                            {"text": f"{TAGS.get(s['id'], '')} {text}".strip(), "model_id": TTS_MODEL,
                             "voice_settings": {"stability": 0.5}, "seed": 1000 + n * 7})
                open(f, "wb").write(audio)
            segs, _ = wm.transcribe(f, language="en", beam_size=5)
            heard = " ".join(x.text for x in segs).strip()
            dur, peak = probe(f)
            exact = norm(heard) == norm(text)
            fits = 0.3 <= dur <= s["seconds"]
            clean = peak < -0.3
            score = exact * 100 + fits * 10 + clean * 5 - abs(dur - 0.6 * s["seconds"])
            results.append((score, n, heard, dur, peak, exact and fits and clean))
            print(s["id"], who, n, f"{dur:.2f}s", f"{peak:.1f}dB", repr(heard), "OK" if results[-1][5] else "")
        best = max(results)
        flag = "" if best[5] else "  !! no take passed all checks"
        picks.append(f"{s['id']}  {who:<10} take{best[1]}  ({best[2]!r} | {best[3]:.2f}/{s['seconds']} | "
                     f"{best[4]:.1f}){flag}")
    open(os.path.join(out, "picks.txt"), "w").write("\n".join(picks) + "\n")
    print("\n".join(picks))


def music():
    os.makedirs(os.path.join(AUDIO, "music"), exist_ok=True)
    prompt = ("Dark fantasy orchestral film score, 195 seconds. Opens very quiet: solo celesta two-note "
              "motif over soft rain-like strings. Slowly darkening, detuned and distorted as it enters a "
              "sinister underground market (low drones, chains, violet tension). Dips to near-silence in "
              "grief. Then a propulsive heist build: pizzicato, ticking percussion, rising brass, gold against "
              "black, peaking in a chase. Ends tender and warm: candlelit strings and the celesta motif "
              "returning resolved, quiet final chord. No vocals.")
    audio = req("/music", {"prompt": prompt, "music_length_ms": 195000, "model_id": "music_v1"}, timeout=900)
    open(os.path.join(AUDIO, "music", "score_take1.mp3"), "wb").write(audio)


def sfx():
    out = os.path.join(AUDIO, "sfx")
    os.makedirs(out, exist_ok=True)
    for s in shotlist_v2.SHOTS:
        if not s["sfx"]:
            continue
        f = os.path.join(out, f"{s['id']}_sfx.mp3")
        if os.path.exists(f):
            continue
        dur = max(0.5, min(22.0, float(s["seconds"])))
        audio = req("/sound-generation", {"text": f"{s['sfx']}. Cinematic, film foley, {s['set']}.",
                                          "duration_seconds": dur, "prompt_influence": 0.5})
        open(f, "wb").write(audio)
        print(s["id"], s["sfx"])


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    req_sub = urllib.request.Request(API + "/user/subscription", headers={"xi-api-key": KEY})
    try:
        print(json.loads(urllib.request.urlopen(req_sub, timeout=30).read()).get("tier"))
    except urllib.error.HTTPError as e:
        raise SystemExit(f"ElevenLabs auth failed: HTTP {e.code} {e.read()[:200]!r}")
    for step in (["dialogue", "music", "sfx"] if what == "all" else [what]):
        globals()[step]()
