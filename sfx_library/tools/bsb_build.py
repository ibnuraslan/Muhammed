"""BigSoundBank (CC0) -> library. usage: bsb_build.py <bsb meta.json> <libdir> <workdir> <rows.jsonl> <other rows for dedup...>"""
import sys, os, re, json, subprocess, hashlib, time, urllib.request, concurrent.futures as cf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import words, classify, probe, peak_db, TRIM, SKIP_C
META, LIB, WORK, ROWS = sys.argv[1:5]
OTHER = sys.argv[5:]
os.makedirs(WORK, exist_ok=True)

SKIP_TOP = {'Musical', 'Gore', 'Guns', 'Bullets', 'Lasers', 'Robots', 'Scifi', 'Weapons', 'Creatures', ', Creatures', 'Farts', 'Archived'}
SKIP_FULL = {'Voices / Baby', 'Voices / Crying', 'Voices / Efforts', 'Voices / Futzed', 'Voices / Male', 'Voices / Reaction',
             'Voices / Scream', 'Voices / Singing', 'Voices / Whisper', 'Human / Burp', 'Human / Vomit', 'Human / Pee',
             'Communications / Microphone', 'Communications / Phonograph', 'Games / Arcade', 'Designed / Eerie',
             'Vehicles / Military', 'Archived / Test Tone'}
FULL = {
 'Musical / Chime': ('magic', 'chime'), 'Voices / Laugh': ('crowd', 'laugh'), 'Voices / Whisper': None,
 'Crowds / Applause': ('crowd', 'cheer'), 'Crowds / Cheering': ('crowd', 'cheer'), 'Crowds / Laughter': ('crowd', 'laugh'),
 'Crowds / Panic': ('crowd', 'gasp'), 'Crowds / Walla': ('crowd', 'walla'), 'Crowds / Children': ('crowd', 'children'),
 'Crowds / Conversation': ('crowd', 'walla'),
 'Vehicles / Brake': ('vehicles', 'brakes'), 'Vehicles / Skid': ('vehicles', 'brakes'), 'Vehicles / Bus': ('vehicles', 'truck'),
 'Vehicles / Freight': ('vehicles', 'truck'), 'Vehicles / Truck Van & Suv': ('vehicles', 'truck'),
 'Vehicles / Construction': ('construction', 'heavy'), 'Vehicles / Farm': ('vehicles', 'tractor'), 'Vehicles / Door': ('doors', 'car'),
 'Vehicles / Atv': ('vehicles', 'motorbike'), 'Vehicles / Motorcycle': ('vehicles', 'motorbike'),
 'Motors / Combustion': ('vehicles', 'engine'), 'Motors / Turbine': ('vehicles', 'engine'), 'Motors / Antique': ('vehicles', 'engine'),
 'Motors / Servo': ('tech', 'servo'), 'Horns / Air Powered': ('vehicles', 'horn'), 'Motors / Electric': ('tech', 'machine'),
 'Fight / Impact': ('impacts', 'punch'), 'Fight / Bodyfall': ('impacts', 'bodyfall'), 'Explosions / Real': ('impacts', 'explosion'),
 'Glass / Break': ('impacts', 'glass-break'), 'Ceramics / Break': ('impacts', 'break'), 'Ceramics / Crash & Debris': ('impacts', 'break'),
 'Plastic / Break': ('impacts', 'break'), 'Wood / Break': ('impacts', 'break'), 'Ice / Break': ('impacts', 'break'),
 'Metal / Crash & Debris': ('impacts', 'break'),
 'Machines / Construction': ('construction', 'machine'), 'Machines / Industrial': ('construction', 'machine'),
 'Machines / Elevator': ('tech', 'elevator'), 'Machines / Escalator': ('tech', 'elevator'), 'Machines / Fan': ('tech', 'fan'),
 'Machines / Hvac': ('tech', 'fan'), 'Machines / Appliance': ('tech', 'appliance'),
 'Communications / Telephone': ('tech', 'phone'), 'Communications / Cellphone': ('tech', 'phone'),
 'Communications / Camera': ('tech', 'camera'), 'Communications / Typewriter': ('tech', 'typing'),
 'Communications / Audio Visual': ('tech', 'av'),
 'Computers / Keyboard & Mouse': ('tech', 'typing'), 'Alarms / Clock': ('tech', 'clock'),
 'Bells / Doorbell': ('doors', 'doorbell'), 'Human / Breath': ('body', 'breath'), 'Human / Heartbeat': ('body', 'heartbeat'),
 'Footsteps / Horse': ('animals', 'horse'), 'Foley / Feet': ('footsteps', 'step'), 'Footsteps / Human': ('footsteps', 'step'),
 'Objects / Keys': ('foley', 'keys'), 'Objects / Zipper': ('foley', 'zipper'), 'Objects / Coin': ('foley', 'money'),
 'Objects / Book': ('foley', 'paper'), 'Objects / Writing': ('foley', 'writing'), 'Games / Board': ('foley', 'dice'),
 'Drawers / Metal': ('doors', 'drawer'), 'Drawers / Wood': ('doors', 'drawer'), 'Windows / Covering': ('doors', 'window'),
 'Windows / Knock': ('doors', 'knock'), 'Windows / Wood': ('doors', 'window'), 'Doors / Knock': ('doors', 'knock'),
 'Water / Drip': ('water', 'drip'), 'Water / Pour': ('water', 'pour'), 'Water / Splash': ('water', 'splash'),
 'Water / Impact': ('water', 'splash'), 'Water / Bubbles': ('water', 'bubbles'), 'Liquid & Mud / Bubbles': ('water', 'bubbles'),
 'Water / Plumbing': ('water', 'tap'), 'Water / Drain': ('water', 'tap'), 'Water / Spray': ('water', 'spray'),
 'Weather / Thunder': ('weather', 'thunder'), 'Weather / Storm': ('weather', 'thunder'),
}
TOP = {
 'Ambience': 'ambience', 'Animals': 'animals', 'Birds': ('animals', 'bird'), 'Wings': ('animals', 'wings'),
 'Vehicles': 'vehicles', 'Trains': ('vehicles', 'train'), 'Aircraft': ('vehicles', 'aircraft'), 'Boats': ('vehicles', 'boat'),
 'Food & Drink': 'kitchen', 'Water': 'water', 'Rain': ('weather', 'rain'), 'Wind': ('weather', 'wind'),
 'Weather': ('weather', 'weather'), 'Fire': ('weather', 'fire'), 'Fireworks': ('impacts', 'fireworks'),
 'Crowds': 'crowd', 'Human': 'body', 'Footsteps': 'footsteps', 'Doors': 'doors', 'Objects': ('foley', 'object'),
 'Paper': ('foley', 'paper'), 'Plastic': ('foley', 'plastic'), 'Glass': ('foley', 'glass'), 'Metal': ('foley', 'metal'),
 'Wood': ('foley', 'wood'), ', Wood': ('foley', 'wood'), ', Metal': ('foley', 'metal'), 'Cloth': ('foley', 'cloth'),
 'Rope': ('foley', 'rope'), 'Chains': ('foley', 'metal'), 'Rubber': ('foley', 'rubber'), 'Ice': ('kitchen', 'ice'),
 'Vegetation': ('foley', 'leaves'), 'Rocks': ('impacts', 'stone'), 'Dirt & Sand': ('impacts', 'stone'),
 'Movement': ('foley', 'movement'), 'Sports': ('foley', 'sports'), 'Equipment': ('foley', 'equipment'),
 'Tools': ('construction', 'tools'), 'Machines': ('tech', 'machine'), 'Mechanical': ('tech', 'mechanical'),
 'Electricity': ('tech', 'electric'), 'Communications': ('tech', 'radio'), 'Computers': ('tech', 'computer'),
 'Alarms': ('tech', 'alarm'), 'Clocks': ('tech', 'clock'), 'Beeps': ('ui', 'beep'), 'User Interface': ('ui', 'alert'),
 'Bells': ('magic', 'bell'), 'Cartoon': 'cartoon', 'Swooshes': ('whoosh', 'swish'), 'Air': ('whoosh', 'air'),
 'Whistles': ('cartoon', 'whistle'), 'Horns': ('cartoon', 'horn'), 'Toys': ('cartoon', 'toy'), 'Designed': ('magic', 'tonal'),
 'Games': ('foley', 'game'),
}
BED_UCS = re.compile(r'^(Ambience|Rain|Wind|Weather / Storm)|Water / (Flow|Wave|Waterfall|Fountain|Lap)|Crowds / (Walla|Conversation|Children)|Fire / Burning|Animals / Insect|Trains / Interior|Vehicles / Interior|Machines / (Fan|Hvac)')

def slug(s): return re.sub(r'[^a-z]+', '-', s.lower()).strip('-')

def map_ucs(ucs, title):
    full = re.sub(r' \(.*', '', ucs).strip()
    top = full.split(' / ')[0]
    sub = full.split(' / ')[1] if ' / ' in full else ''
    if top in SKIP_TOP or full in SKIP_FULL: return None
    if full in FULL: return FULL[full]
    m = TOP.get(top)
    if isinstance(m, tuple): return m
    if isinstance(m, str): return (m, slug(sub) or 'misc')
    c, s = classify(words(title), '')
    return (c, s) if c else ('misc', 'misc')

def secs(t):
    try:
        p = [int(x) for x in t.split(':')]; return p[0] * 60 + p[1]
    except Exception: return 0

def fetch(url, dst, nbytes):
    for i in range(4):
        try:
            req = urllib.request.Request(url, headers={'Range': f'bytes=0-{nbytes}'})
            with urllib.request.urlopen(req, timeout=120) as r: data = r.read()
            open(dst, 'wb').write(data); return True
        except Exception: time.sleep(4 * (i + 1))
    return False

def process(job):
    src = os.path.join(WORK, job['id'] + '.mp3'); out = job['out']; tmp = out + '.tmp.wav'
    os.makedirs(os.path.dirname(out), exist_ok=True)
    try:
        if not fetch('https://bigsoundbank.com' + job['mp3'], src, 3_200_000 if job['bed'] else 1_200_000): return None
        dur, ch = probe(src)
        if not dur: return None
        if job['bed']:
            start = 4.0 if dur > 55 else 0.0
            length = min(60.0, dur - start - 0.3)
            if length < 20: return None
            af = f'afade=t=in:d=1.5,afade=t=out:st={length-2:.2f}:d=2'
            cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', f'{start:.2f}', '-t', f'{length:.2f}', '-i', src, '-af', af,
                   '-ac', '2', '-ar', '44100', '-c:a', 'pcm_s16le', tmp]
        else:
            af = TRIM + ',atrim=0:12,areverse,afade=t=in:d=0.15,areverse' if dur > 12.5 else TRIM
            cmd = ['ffmpeg', '-v', 'error', '-y', '-i', src, '-af', af, '-ac', '1', '-ar', '44100', '-c:a', 'pcm_s16le', tmp]
        subprocess.run(cmd, check=True, capture_output=True, timeout=300)
        d, _ = probe(tmp)
        if not d or d < 0.05: return None
        pk = peak_db(tmp)
        if pk is None or pk < -60: return None
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', f'volume={-1.0 - pk:.2f}dB', '-c:a', 'libmp3lame',
                        '-q:a', '5', '-ar', '44100', '-map_metadata', '-1', out], check=True, capture_output=True, timeout=300)
        h = hashlib.md5(subprocess.run(['ffmpeg', '-v', 'error', '-i', tmp, '-ac', '1', '-ar', '2000', '-f', 'u8', '-'],
                                       capture_output=True, timeout=120).stdout).hexdigest()
        return dict(job, duration=round(d, 2), fp=h)
    except Exception as e:
        print('  fail', job['id'], str(e)[:150], flush=True); return None
    finally:
        for f in (tmp, src):
            if os.path.exists(f): os.remove(f)

def main():
    meta = json.load(open(META))
    fps, done, counters = set(), set(), {}
    for rf in OTHER + [ROWS]:
        if not os.path.exists(rf): continue
        for l in open(rf):
            r = json.loads(l); fps.add(r['fp'])
            if rf == ROWS: done.add(r.get('id'))
            if not r.get('marker'):
                key = os.path.dirname(r['path']) + '/' + r['stem']; counters[key] = max(counters.get(key, 0), r['n'])
    jobs = []
    for k, v in sorted(meta.items()):
        if k in done or not v['licence'].startswith('CC0') or not v['mp3']: continue
        if SKIP_C.search(words(v['title'])): continue
        m = map_ucs(v['ucs'], v['title'])
        if not m: continue
        c, s = m
        L = secs(v['length'])
        bed = L > 25 and bool(BED_UCS.search(v['ucs']))
        if bed and c != 'ambience':
            s = {'weather': s, 'water': 'water', 'crowd': 'walla', 'animals': 'nature', 'vehicles': 'transport', 'tech': 'room'}.get(c, s)
            c = 'ambience'
        tw = words(v['title'])
        desc = '-'.join([w for w in tw.split() if w not in s.split('-')][:4]) or 'clip'
        desc = re.sub(r'[^a-z-]', '', desc)[:40].strip('-') or 'clip'
        stem = f'{s}_{desc}'; key = f'{c}/{s}/{stem}'
        n = counters.get(key, 0) + 1; counters[key] = n
        ucs_words = words(re.sub(r'\(.*', '', v['ucs']))
        tags = sorted(set(tw.split() + ucs_words.split()))[:16]
        jobs.append(dict(id=k, mp3=v['mp3'], bed=bed, cat=c, sub=s, stem=stem, n=n, tags=tags,
                         out=os.path.join(LIB, c, s, f'{stem}_{n:03d}.mp3'), pack='bsb:' + k,
                         src_url='https://bigsoundbank.com' + v['path'], author=v['author'] or 'Joseph SARDIN', ucs=v['ucs']))
    print('jobs', len(jobs), 'beds', sum(j['bed'] for j in jobs), flush=True)
    rows = open(ROWS, 'a'); kept = 0
    with cf.ThreadPoolExecutor(3) as ex:
        for i, r in enumerate(ex.map(process, jobs)):
            if not r: continue
            if r['fp'] in fps: os.remove(r['out']); continue
            fps.add(r['fp']); kept += 1
            r['path'] = os.path.relpath(r['out'], LIB); r.pop('out')
            rows.write(json.dumps(r) + '\n'); rows.flush()
            if i % 100 == 0: print(i, kept, flush=True)
    print('done kept', kept, flush=True)

if __name__ == '__main__':
    main()
