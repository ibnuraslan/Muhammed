"""TEMPORARY scratch VO (espeak-ng) so the preview can be reviewed with sound until the client's recording lands.
Each script line is synthesised, time-fitted (atempo) into its slot from the director plan's beat table, and placed.
python3 scratch_vo.py OUT_DIR -> OUT_DIR/ESC-002_scratchVO.mp3 + OUT_DIR/ESC-002_scratchVO.words.json ([start, end, word])"""
import sys, os, subprocess, json, wave
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); SR = 48000
LINES = [  # (slot start s, slot end s, text) - verbatim script
 (0.3, 9.1, "Take all the steel produced around the world in one year, melt it down, and stretch it into a wire only one centimeter thick."),
 (9.2, 13.2, "You'd end up with roughly 3 billion kilometers of wire."),
 (13.3, 21.4, "But instead of making one giant line, cut it into equal pieces and give one piece to every person on Earth."),
 (21.5, 25.8, "Each person would get around 360 meters of steel wire."),
 (26.0, 34.1, "That's enough for every single person on the planet to take their own piece and wrap it around an entire football field."),
 (34.5, 40.1, "Now take just one centimeter from every person's wire and connect those tiny pieces together."),
 (40.5, 43.8, "That alone would stretch for more than 80,000 kilometers—"),
 (44.2, 46.1, "enough to circle Earth twice."),
 (46.5, 50.5, "And everyone would still have almost their entire 360-meter piece left."),
]
import numpy as np
total = np.zeros(int(52.0 * SR), np.float32); words = []
for k, (a, b, txt) in enumerate(LINES):
    raw = f'{OUT}/l{k}.wav'; fit = f'{OUT}/l{k}_fit.wav'
    say = txt.replace('80,000', 'eighty thousand').replace('360-meter', 'three hundred sixty meter').replace('360', 'three hundred sixty').replace(' 3 ', ' three ').replace('—', '')
    subprocess.run(['espeak-ng', '-v', 'en-us+m3', '-s', '165', '-p', '38', '-w', raw, say], check=True)
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', raw], capture_output=True, text=True).stdout)
    tgt = (b - a) * 0.97; tempo = max(0.5, min(2.0, dur / tgt))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', f'atempo={tempo:.4f}', '-ar', str(SR), '-ac', '1', fit], check=True)
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', fit, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout, np.int16).astype(np.float32) / 32768
    i = int(a * SR); total[i:i + len(x)] += x[:len(total) - i]
    d = len(x) / SR; ws = txt.split(); lens = [len(w) + 2 for w in ws]; t = a
    for w, L in zip(ws, lens):
        dt = d * L / sum(lens); words.append([round(t, 3), round(t + dt, 3), w]); t += dt
pk = np.abs(total).max(); total = total / pk * 0.8
pcm = (total * 32767).astype(np.int16).tobytes()
wf = wave.open(f'{OUT}/scratch.wav', 'wb'); wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes(pcm); wf.close()
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{OUT}/scratch.wav', '-b:a', '160k', f'{OUT}/ESC-002_scratchVO.mp3'], check=True)
json.dump(words, open(f'{OUT}/ESC-002_scratchVO.words.json', 'w'))
for f in os.listdir(OUT):
    if f.startswith('l') and f.endswith('.wav') or f == 'scratch.wav': os.remove(os.path.join(OUT, f))
print('SCRATCH_VO', len(words), 'words')
