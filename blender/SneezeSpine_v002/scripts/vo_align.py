"""Fallback word timing when the whisper model can't be downloaded: split the known script at the VO's measured pauses
(energy, >=0.12 s) and spread each phrase's words by syllable weight. Writes vo_words.json [{word,start,end,frame}]."""
import sys, json, re, subprocess
import numpy as np
vo, script_txt, out = sys.argv[1:4]
raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", vo, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"])
x = np.frombuffer(raw, np.float32); hop = 160; n = len(x) // hop
db = 20 * np.log10(np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-6); sp = db > db.max() - 38
on = np.flatnonzero(sp); t0, t1 = on[0] / 100, (on[-1] + 1) / 100
runs, i = [], 0
while i < n:                       # speech runs separated by >=0.12 s of silence
    if sp[i]:
        j = i
        while j < n and (sp[j] or (j + 12 <= n and sp[j:j + 12].any())): j += 1
        runs.append((i / 100, j / 100)); i = j
    else: i += 1
phrases = [p.strip() for p in re.split(r"(?<=[.,;!?])\s+", open(script_txt).read().strip()) if p.strip()]
syl = lambda w: max(1, len(re.findall(r"[aeiouy]+", w.lower().rstrip("e"))))
# merge phrases until the number of phrases matches the speech runs (greedy by matching duration share)
assert len(phrases) >= len(runs), (len(phrases), len(runs))
tot_syl = sum(syl(w) for p in phrases for w in p.split()); tot_dur = sum(b - a for a, b in runs)
groups, k = [], 0
for ri, (a, b) in enumerate(runs):
    left = len(runs) - ri - 1; g = [phrases[k]]; k += 1
    while len(phrases) - k > left:
        cur = sum(syl(w) for p in g for w in p.split()) / tot_syl * tot_dur
        nxt = sum(syl(w) for w in phrases[k].split()) / tot_syl * tot_dur
        if abs(cur + nxt - (b - a)) < abs(cur - (b - a)): g.append(phrases[k]); k += 1
        else: break
    groups.append(" ".join(g))
words = []
for (a, b), g in zip(runs, groups):
    ws = g.split(); wt = [syl(w) + 0.6 for w in ws]; T = sum(wt); c = a
    for w, q in zip(ws, wt):
        d = (b - a) * q / T; words.append({"word": re.sub(r"[^\w']", "", w), "start": round(c, 3), "end": round(c + d, 3), "frame": int(round(c * 60)) + 1}); c += d
json.dump(words, open(out, "w"), indent=0)
for (a, b), g in zip(runs, groups): print(f"{a:6.2f}-{b:6.2f}  {g}")
print("speech", t0, t1, "words", len(words))
