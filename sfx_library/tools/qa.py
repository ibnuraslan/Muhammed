import sys, os, csv, json, subprocess, random, re, concurrent.futures as cf
LIB = sys.argv[1]
rows = list(csv.DictReader(open(os.path.join(LIB, 'INDEX.csv'))))
files = set()
for root, _, fs in os.walk(LIB):
    for f in fs:
        if f.endswith('.mp3'): files.add(os.path.relpath(os.path.join(root, f), LIB))
idx = {r['path'] for r in rows}
print('index rows', len(rows), 'files', len(files), 'missing', len(idx - files), 'unindexed', len(files - idx))
bad_name = [p for p in idx if not re.fullmatch(r'[a-z]+/[a-z-]+/[a-z-]+_[a-z-]+_\d{3}\.mp3', p)]
print('bad names', len(bad_name), bad_name[:5])
def chk(r):
    p = os.path.join(LIB, r['path'])
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=channels,sample_rate,codec_name:format=duration,bit_rate',
                                   '-of', 'json', p], capture_output=True, text=True).stdout)
    if not j.get('streams'): return r['path'], r['category'], 'BROKEN', 0, 0, 0.0, None, 0
    s = j['streams'][0]; d = float(j['format']['duration'])
    m = re.search(r'max_volume: ([-\d.]+)', subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'volumedetect', '-f', 'null', '-'],
                                                            capture_output=True, text=True).stderr)
    return r['path'], r['category'], s['codec_name'], int(s['channels']), int(s['sample_rate']), d, float(m.group(1)) if m else None, int(j['format'].get('bit_rate', 0))
with cf.ThreadPoolExecutor(4) as ex: res = list(ex.map(chk, rows))
probs = []
for p, c, codec, ch, sr, d, pk, br in res:
    bed = c.startswith('ambience/')
    if codec != 'mp3' or sr != 44100: probs.append((p, 'codec/sr', codec, sr))
    if bed and (ch != 2 or d < 19.5 or d > 61): probs.append((p, 'bed', ch, round(d, 1)))
    if not bed and (ch != 1 or d > 20.5 or d < 0.04): probs.append((p, 'oneshot', ch, round(d, 2)))
    if pk is None or pk > -0.5 or pk < -3.5: probs.append((p, 'peak', pk))
print('problems', len(probs)); [print(' ', x) for x in probs[:25]]
beds = [x for x in res if x[1].startswith('ambience/')]
print('beds', len(beds), 'avg dur', round(sum(x[5] for x in beds) / len(beds), 1), 'avg kbps', round(sum(x[7] for x in beds) / len(beds) / 1000))
one = [x for x in res if not x[1].startswith('ambience/')]
print('one-shots', len(one), 'avg dur', round(sum(x[5] for x in one) / len(one), 2), 'avg kbps', round(sum(x[7] for x in one) / len(one) / 1000))
