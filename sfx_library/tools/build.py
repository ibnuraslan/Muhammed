"""Download -> extract -> classify -> trim/normalize/encode one source pack at a time.
usage: python3 -I build.py <sel.json> <libdir> <workdir> <rows.jsonl>
Rows already in rows.jsonl (by pack path) are skipped, so the run can resume."""
import sys, os, re, json, shutil, subprocess, zipfile, hashlib, urllib.request, time, concurrent.futures as cf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from classify import RULES, SKIP, BED_SUB

SEL, LIB, WORK, ROWS = (sys.argv[1:5] + [None]*4)[:4]
RULES_C = [(re.compile(r'\b(?:' + r + ')'), c, s) for r, c, s in RULES]
SKIP_C = re.compile(r'\b(?:' + SKIP + ')')
AUD = ('.wav', '.ogg', '.mp3', '.flac', '.aif', '.aiff', '.oga', '.m4a')
MAX_ONESHOT = 20.0   # longer files become ambience beds
MIN_DUR = 0.05

def words(s):
    s = re.sub(r'([a-z])([A-Z])', r'\1 \2', s)
    s = re.sub(r'[^A-Za-z]+', ' ', s).lower()
    return ' '.join(w for w in s.split() if len(w) > 1 or w in ('a',))

def classify(fname_words, pack_words):
    for txt in (fname_words, pack_words):
        for rx, c, s in RULES_C:
            if rx.search(txt):
                return c, s
    return None, None

def probe(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=channels', '-of', 'json', path],
                       capture_output=True, text=True, timeout=60)
    try:
        j = json.loads(r.stdout); return float(j['format']['duration']), int(j['streams'][0].get('channels', 1))
    except Exception:
        return None, None

def peak_db(path):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'volumedetect', '-f', 'null', '-'],
                       capture_output=True, text=True, timeout=300)
    m = re.search(r'max_volume: ([-\d.]+) dB', r.stderr)
    return float(m.group(1)) if m else None

TRIM = ('silenceremove=start_periods=1:start_threshold=-55dB:start_silence=0.01,areverse,'
        'silenceremove=start_periods=1:start_threshold=-55dB:start_silence=0.05,areverse')

def process(job):
    src, out, bed = job['src'], job['out'], job['bed']
    tmp = out + '.tmp.wav'
    os.makedirs(os.path.dirname(out), exist_ok=True)
    try:
        if bed:
            dur = job['dur']; start = max(0.0, min(5.0, (dur - 60) / 2)) if dur > 65 else 0.0
            length = min(60.0, dur - start)
            af = f'afade=t=in:d=1.5,afade=t=out:st={length-2:.2f}:d=2'
            cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', f'{start:.2f}', '-t', f'{length:.2f}', '-i', src,
                   '-af', af, '-ac', '2', '-ar', '44100', '-c:a', 'pcm_s16le', tmp]
        else:
            cmd = ['ffmpeg', '-v', 'error', '-y', '-i', src, '-t', '20', '-af', TRIM,
                   '-ac', '1', '-ar', '44100', '-c:a', 'pcm_s16le', tmp]
        subprocess.run(cmd, check=True, capture_output=True, timeout=300)
        d, _ = probe(tmp)
        if not d or d < MIN_DUR: return None
        pk = peak_db(tmp)
        if pk is None or pk < -60: return None
        gain = -1.0 - pk
        os.makedirs(os.path.dirname(out), exist_ok=True)
        q = '4' if bed else '5'   # LAME VBR: stereo V4 ~ 165k; mono V5 ~ 100k
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', f'volume={gain:.2f}dB',
                        '-c:a', 'libmp3lame', '-q:a', q, '-ar', '44100', '-map_metadata', '-1', out],
                       check=True, capture_output=True, timeout=300)
        # fingerprint for de-dup: hash of the coarse PCM
        h = hashlib.md5(subprocess.run(['ffmpeg', '-v', 'error', '-i', tmp, '-ac', '1', '-ar', '2000', '-f', 'u8', '-'],
                                       capture_output=True, timeout=120).stdout).hexdigest()
        return dict(job, duration=round(d, 2), fp=h)
    except Exception as e:
        print('  proc fail', os.path.basename(src), str(e)[:200], flush=True); return None
    finally:
        if os.path.exists(tmp): os.remove(tmp)

def fetch(url, dst):
    for i in range(4):
        try:
            with urllib.request.urlopen(url, timeout=120) as r, open(dst, 'wb') as f:
                shutil.copyfileobj(r, f, 1 << 20)
            return True
        except Exception:
            time.sleep(5 * (i + 1))
    return False

def extract(path, dst):
    low = path.lower()
    try:
        if low.endswith('.zip'):
            with zipfile.ZipFile(path) as z:
                for m in z.infolist():
                    n = m.filename
                    if m.is_dir() or '..' in n or n.startswith('/') or '__MACOSX' in n: continue
                    if not n.lower().endswith(AUD): continue
                    t = os.path.join(dst, re.sub(r'[^\w./-]', '_', n))
                    os.makedirs(os.path.dirname(t), exist_ok=True)
                    with z.open(m) as s, open(t, 'wb') as o: shutil.copyfileobj(s, o)
        elif low.endswith('.7z'):
            import py7zr
            with py7zr.SevenZipFile(path) as z:
                names = [n for n in z.getnames() if n.lower().endswith(AUD) and '..' not in n and not n.startswith('/')]
                z.extract(path=dst, targets=names)
        elif low.endswith(AUD):
            shutil.copy(path, os.path.join(dst, os.path.basename(path)))
    except Exception as e:
        print('  extract fail', os.path.basename(path), e, flush=True)

def main():
    sel = json.load(open(SEL))
    done = set()
    fps = set(); counters = {}
    if os.path.exists(ROWS):
        for l in open(ROWS):
            r = json.loads(l); done.add(r['pack']); fps.add(r['fp'])
            key = os.path.dirname(r['path']) + '/' + r['stem']
            counters[key] = max(counters.get(key, 0), r['n'])
    rows = open(ROWS, 'a')
    for i, x in enumerate(sel):
        if x['path'] in done: continue
        pdir = os.path.join(WORK, 'pack%04d' % i)
        shutil.rmtree(pdir, ignore_errors=True)
        dl, ex = os.path.join(pdir, 'dl'), os.path.join(pdir, 'ex')
        os.makedirs(dl); os.makedirs(ex)
        for url, _ in x['files']:
            fn = os.path.join(dl, re.sub(r'[^\w.-]', '_', urllib.request.unquote(url.rsplit('/', 1)[-1])))
            if not fn.lower().endswith(AUD + ('.zip', '.7z')): continue
            if fetch(url, fn): extract(fn, ex)
            os.remove(fn) if os.path.exists(fn) else None
        pack_words = words(x['title'] + ' ' + ' '.join(x['tags']) + ' ' + x['path'])
        jobs = []
        for root, _, files in os.walk(ex):
            for f in sorted(files):
                if not f.lower().endswith(AUD): continue
                p = os.path.join(root, f)
                rel = os.path.relpath(p, ex)
                fw = words(os.path.splitext(rel)[0])
                if SKIP_C.search(fw) or (SKIP_C.search(words(x['title'])) and not fw): continue
                c, s = classify(fw, pack_words)
                if not c: c, s = 'misc', 'misc'
                dur, ch = probe(p)
                if not dur: continue
                bed = dur > MAX_ONESHOT
                if bed:
                    if c != 'ambience': s = BED_SUB.get(c, s if c in ('ambience',) else 'misc') if c not in ('weather', 'water') else s
                    c = 'ambience'
                desc = '-'.join([w for w in fw.split() if not w.isdigit() and w not in s.split()][:4]) or 'clip'
                desc = re.sub(r'[^a-z-]', '', desc)[:40].strip('-') or 'clip'
                stem = f'{s}_{desc}'
                key = f'{c}/{s}/{stem}'
                n = counters.get(key, 0) + 1; counters[key] = n
                out = os.path.join(LIB, c, s, f'{stem}_{n:03d}.mp3')
                jobs.append(dict(src=p, out=out, bed=bed, dur=dur, cat=c, sub=s, stem=stem, n=n,
                                 tags=sorted(set(fw.split() + [t.lower() for t in x['tags'][:8]]))[:16],
                                 pack=x['path'], author=x['author']))
        kept = 0
        with cf.ThreadPoolExecutor(4) as exr:
            for r in exr.map(process, jobs):
                if not r: continue
                if r['fp'] in fps:
                    os.remove(r['out']); continue
                fps.add(r['fp']); kept += 1
                r['path'] = os.path.relpath(r['out'], LIB)
                for k in ('src', 'out'): r.pop(k)
                rows.write(json.dumps(r) + '\n')
        rows.write(json.dumps({'pack': x['path'], 'fp': 'packdone:' + x['path'], 'path': '_', 'stem': '_', 'n': 0, 'marker': 1}) + '\n')
        rows.flush()
        shutil.rmtree(pdir, ignore_errors=True)
        print(f'[{i+1}/{len(sel)}] {x["path"]} files={len(jobs)} kept={kept}', flush=True)

if __name__ == '__main__':
    main()
