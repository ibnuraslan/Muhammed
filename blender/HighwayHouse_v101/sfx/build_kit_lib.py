import json, subprocess, numpy as np, os, wave, sys
SR = 48000
m = json.load(open('sfx_map.json')); out = 'sfx/kit_lib'; os.makedirs(out, exist_ok=True)
def dec(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 's16le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.int16).reshape(-1, 2).astype(np.float32)/32768
def env(x, w=0.01):
    a = np.abs(x).max(1); k = int(w*SR); return np.convolve(a, np.ones(k)/k, 'same')
def onsets(x, n):
    e = env(x, 0.02); thr = e.max()*0.35; idx = []; i = 0
    while i < len(e) and len(idx) < n:
        if e[i] > thr:
            j = i + int(0.05*SR); seg = e[i:j]; idx.append(i + int(np.argmax(seg))); i += int(0.35*SR)
        else: i += 1
    return idx
def write(name, y):
    y = y / max(1e-6, np.abs(y).max()) * 0.89   # -1 dBFS peak (cue gains set the level)
    with wave.open(f'{out}/{name}.wav', 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y*32767).astype(np.int16).tobytes())
SYNC = {}
for name, spec in m.items():
    x = dec('sfxlib/raw/' + spec[0].replace('/', '_')); mode = spec[1]
    if mode == 'bed':
        y = x[: 20*SR].copy(); f = int(0.5*SR); y[:f] *= np.linspace(0, 1, f)[:, None]; y[-f:] *= np.linspace(1, 0, f)[:, None]
        write(name, y); continue
    pre, post = spec[2], spec[3]
    if mode == 'head': c = int(pre*SR)
    elif mode == 'peak': c = int(np.argmax(env(x)))
    else: c = onsets(x, 3)[int(mode[-1]) - 1]
    s = max(0, c - int(pre*SR)); e = min(len(x), c + int(post*SR)); y = x[s:e].copy()
    fi, fo = int(0.004*SR), int(min(0.15, post/3)*SR); y[:fi] *= np.linspace(0, 1, fi)[:, None]; y[-fo:] *= np.linspace(1, 0, fo)[:, None]
    write(name, y); SYNC[name] = round((c - s)/SR, 3)
json.dump(SYNC, open('sfx/kit_lib/SYNC.json', 'w'), indent=0); print('KIT', len(m), SYNC)
