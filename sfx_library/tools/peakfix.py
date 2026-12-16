import sys, os, re, subprocess, concurrent.futures as cf
libs = sys.argv[1:]
files = [os.path.join(r, f) for L in libs for r, _, fs in os.walk(L) for f in fs if f.endswith('.mp3')]
def peak(p):
    m = re.search(r'max_volume: ([-\d.]+)', subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'volumedetect', '-f', 'null', '-'], capture_output=True, text=True).stderr)
    return float(m.group(1)) if m else None
def fix(p):
    pk0 = peak(p)
    if pk0 is None or -1.6 <= pk0 <= -0.8: return 0
    q = '4' if '/ambience/' in p else '5'
    tmp = p + '.fix.mp3'; g = -1.2 - pk0; best = None
    for _ in range(5):
        # limiter keeps clipped/broadband sources from overshooting after the MP3 round-trip
        af = f'volume={g:.2f}dB,alimiter=limit=0.89:attack=1:release=20:level=false'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-af', af, '-c:a', 'libmp3lame', '-q:a', q, '-ar', '44100',
                        '-map_metadata', '-1', tmp], check=True)
        pk = peak(tmp)
        if pk is None: break
        if best is None or abs(pk + 1.2) < abs(best + 1.2): best = pk; os.replace(tmp, p + '.best.mp3')
        if -1.6 <= pk <= -0.8: break
        g += (-1.2 - pk)
    if os.path.exists(tmp): os.remove(tmp)
    if best is not None: os.replace(p + '.best.mp3', p)
    return 1
with cf.ThreadPoolExecutor(4) as ex: n = sum(ex.map(fix, files))
print('files', len(files), 'fixed', n)
