"""Temporary voices (Piper TTS, offline) + automatic viseme tracks for a scene's dialogue.

PLACEHOLDER ONLY: these voices are for timing/animatic work and get replaced by the ElevenLabs takes.
Voice models (Piper, from huggingface.co/rhasspy/piper-voices) are read from $TTS_DIR.

usage: python3 tools/temp_vo.py S01
writes 05_Audio/S01/temp_vo/<line>.wav and <line>.json (duration + per-frame viseme weights at 24 fps)
The lipsync is approximate: phonemes (espeak via Piper) are spread over the voiced parts of the audio,
split at the pauses that match punctuation, then weighted by loudness so the mouth closes in silences.
Re-run the same visemes on the final takes (text is the same) and the shapes follow the real audio.
"""
import importlib.util, json, os, sys, wave
import numpy as np
from piper import PiperVoice
from piper.config import SynthesisConfig

FPS = 24
TTS = os.environ.get("TTS_DIR", "/tmp/claude-0/s/815176734357/scratchpad/tts")
CAST = {  # speaker -> (model, speaker, length_scale)   (temp casting by pitch: Aldric deepest)
    "aldric": ("en_GB-vctk-medium", "p254", 1.12),
    "kaelen": ("en_GB-alan-medium", None, 1.12),
    "adrian": ("en_GB-semaine-medium", 2, 1.0),
    "guard": ("en_GB-northern_english_male-medium", None, 1.0),
}
VIS = {}
for chars, v in [("aɑæʌɐ", "vis_A"), ("eɛɜəᵻ", "vis_E"), ("iɪj", "vis_I"), ("oɔɒ", "vis_O"), ("uʊw", "vis_U"),
                 ("mbp", "vis_MBP"), ("fv", "vis_FV")]:
    for c in chars:
        VIS[c] = v
SOFT = set("tdnlszʃʒθðkgɡhɹrtʃdʒŋ")      # consonants: small open mouth, mostly carried by neighbours
VOWELS = set("aɑæʌɐeɛɜəᵻiɪoɔɒuʊ")
PUNCT = set(",.?!;:")


def synth(speaker, text):
    model, spk, ls = CAST[speaker]
    v = PiperVoice.load(os.path.join(TTS, model + ".onnx"))
    sid = None
    if spk is not None:
        sid = spk if isinstance(spk, int) else v.config.speaker_id_map[spk]
    cfg = SynthesisConfig(speaker_id=sid, length_scale=ls)
    a = np.concatenate([c.audio_float_array for c in v.synthesize(text, syn_config=cfg)])
    phon = "".join("".join(s) for s in v.phonemize(text))
    return a, v.config.sample_rate, phon


def envelope(a, sr, hop=0.01):
    n = int(sr * hop)
    e = np.array([np.sqrt(np.mean(a[i:i + n] ** 2)) for i in range(0, len(a) - n, n)])
    return e / (e.max() + 1e-9), hop


def visemes(a, sr, phon):
    e, hop = envelope(a, sr)
    on = e > 0.06
    # speech chunks separated by pauses > 120 ms
    chunks, i = [], 0
    while i < len(on):
        if on[i]:
            j = i
            while j < len(on) and (on[j] or (j + 12 < len(on) and on[j:j + 12].any())):
                j += 1
            chunks.append((i * hop, j * hop)); i = j
        else:
            i += 1
    # phoneme groups split at punctuation
    groups, cur = [], []
    for c in phon:
        if c in PUNCT:
            if cur: groups.append(cur); cur = []
        elif c not in "ˈˌː":
            cur.append(c)
    if cur: groups.append(cur)
    W = lambda c: 1.7 if c in VOWELS else (0.35 if c == " " else 1.0)
    timeline = []                       # (t0, t1, viseme or None)
    if len(groups) == len(chunks):
        pairs = list(zip(groups, chunks))
    else:                               # fall back: everything over the whole voiced span
        pairs = [(sum(groups, []), (chunks[0][0], chunks[-1][1]))] if chunks else []
    for g, (t0, t1) in pairs:
        tot = sum(W(c) for c in g) or 1
        t = t0
        for c in g:
            d = (t1 - t0) * W(c) / tot
            timeline.append((t, t + d, VIS.get(c, "soft" if c in SOFT else None)))
            t += d
    dur = len(a) / sr
    nf = int(np.ceil(dur * FPS)) + 1
    frames = []
    for f in range(nf):
        t = f / FPS
        k = {}
        for t0, t1, v in timeline:
            if v is None or t1 < t - 0.06 or t0 > t + 0.06:
                continue
            # triangular weight around the phoneme centre (coarticulation)
            c, half = (t0 + t1) / 2, max((t1 - t0) / 2 + 0.05, 0.06)
            w = max(0.0, 1 - abs(t - c) / half)
            if v == "soft":
                k["vis_E"] = max(k.get("vis_E", 0), 0.3 * w)
            else:
                k[v] = max(k.get(v, 0), w)
        ei = min(int(t / hop), len(e) - 1)
        loud = min(1.0, e[max(0, ei - 2):ei + 3].max() * 1.6) if len(e) else 0
        for kk in list(k):
            if kk not in ("vis_MBP", "vis_FV"):
                k[kk] *= 0.35 + 0.65 * loud
            k[kk] = round(float(min(k[kk], 1.0)), 3)
        frames.append({kk: vv for kk, vv in k.items() if vv > 0.02})
    return frames


def trim(a, sr, thr=0.01, pad=0.06):
    idx = np.where(np.abs(a) > thr)[0]
    if len(idx) == 0:
        return a
    p = int(pad * sr)
    return a[max(0, idx[0] - p): idx[-1] + p]


def main(scene):
    spec = importlib.util.spec_from_file_location("lines", f"05_Audio/{scene}/lines.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    out = f"05_Audio/{scene}/temp_vo"; os.makedirs(out, exist_ok=True)
    for lid, spk, text, shots in m.LINES:
        a, sr, phon = synth(spk, text)
        a = trim(a, sr)
        a = a / (np.abs(a).max() + 1e-9) * 0.8
        with wave.open(f"{out}/{lid}.wav", "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
            w.writeframes((a * 32767).astype(np.int16).tobytes())
        fr = visemes(a, sr, phon)
        json.dump({"line": lid, "speaker": spk, "text": text, "shots": shots, "duration": float(len(a) / sr),
                   "fps": FPS, "phonemes": phon, "visemes": fr}, open(f"{out}/{lid}.json", "w"))
        print(f"{lid} {spk:7s} {len(a)/sr:5.2f}s  {text[:50]}")


if __name__ == "__main__":
    main(sys.argv[1])
