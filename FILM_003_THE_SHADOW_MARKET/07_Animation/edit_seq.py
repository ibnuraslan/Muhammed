"""VEYR edit + sound mix for an animated sequence.

    python3 07_Animation/edit_seq.py seq01 [--ver v1]

Picture: rendered frames (on twos) from review/film/frames/<shot>/f_####.png (020 from review/sets_final/_city_frames,
12 fps), every rendered frame held for 2 frames -> 24 fps, upscaled to 1280x720 if needed, light film finish
(vignette + fine grain), cut at shot-list timings.
Sound: per-shot SFX (05_Audio/sfx/<shot>_sfx.mp3) with J-cut pre-rolls where the shot list says J-cut, dialogue picks on
the right shots at the frame the lip-sync was keyed to, score_take1 underneath, side-chain ducked under dialogue.
Out: review/film/veyr_<seq>_<ver>.mp4 + _contact.png (frame every 0.5 s).
"""
import os, sys, glob, shutil, subprocess, json
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(FILM, "01_Preproduction"))
from shotlist_v2 import SHOTS

FR = os.path.join(FILM, "review", "film", "frames")
OUTD = os.path.join(FILM, "review", "film")
AUD = os.path.join(FILM, "05_Audio")
FPS = 24
W, H = 1280, 720

SEQS = {
    "seq01": ["010", "020", "030", "040", "050", "060", "070", "080", "090", "100"],
}
# dialogue: shot -> (file, offset into the shot in s) - offsets match the jaw keys in seq01_lower.py
DIALOGUE = {"060": ("060_butcher_take3.mp3", 0.25), "090": ("090_baker_take3.mp3", 0.6), "100": ("100_mara_take3.mp3", 1.6)}
# measured mean levels (volumedetect) -> gains that sit each SFX bed around -24..-28 dBFS under ~-14 dBFS dialogue
# v2 re-animations that moved the line (offset of the audio file start into the shot, as keyed by their l0)
DIALOGUE_V2 = {"090": 1.45, "100": 1.6}
SFX_GAIN = {"010": 0.65, "020": 1.75, "030": 0.2, "040": 5.0, "050": 1.5, "060": 0.65, "070": 0.27, "080": 1.25, "090": 0.65, "100": 0.4}
DLG_GAIN = {"060": 1.4, "090": 2.2, "100": 1.3}
JPRE = 0.6       # J-cut pre-roll of the incoming shot's sound (s)


def shot(sid):
    return next(s for s in SHOTS if s["id"] == sid)


SHOTS_DIR = os.path.join(FILM, "review", "film", "shots")     # finished shot movies from the render nodes


def node_frames(sid):
    """frames of review/film/shots/<sid>.mp4 (render-node delivery), extracted at 24 fps -> (paths, hold=1)"""
    mp4 = os.path.join(SHOTS_DIR, f"{sid}_v2.mp4")           # re-animated v2 shot wins over the v1 delivery
    tag = f"{sid}_v2"
    if not os.path.exists(mp4) or os.path.getsize(mp4) < 10000:
        mp4 = os.path.join(SHOTS_DIR, f"{sid}.mp4"); tag = sid
    if not os.path.exists(mp4) or os.path.getsize(mp4) < 10000: return None
    d = os.path.join(OUTD, "_node_frames", tag)
    stamp = os.path.join(d, ".src"); key = f"{os.path.getsize(mp4)}:{os.path.getmtime(mp4)}:{W}x{H}"
    if not (os.path.exists(stamp) and open(stamp).read() == key):
        shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
        subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-vf", f"fps={FPS},scale={W}:{H}:flags=lanczos", os.path.join(d, "f_%04d.png")], check=True)
        open(stamp, "w").write(key)
    fs = sorted(glob.glob(os.path.join(d, "f_*.png")))
    return (fs, 1) if fs else None


def src_frames(sid):
    nf = node_frames(sid)
    if nf: return nf
    if sid == "020":
        fs = sorted(f for f in glob.glob(os.path.join(FILM, "review", "sets_final", "_city_frames", "f_*.png")) if os.path.getsize(f) > 0)
        return fs, 2          # 12 fps renders -> hold 2
    fs = sorted(f for f in glob.glob(os.path.join(FR, sid, "f_*.png")) if os.path.getsize(f) > 0)   # skip in-progress placeholders
    return fs, 2


def build_picture(seq, tmp):
    os.makedirs(tmp, exist_ok=True)
    n = 0; cuts = []; t = 0.0
    for sid in SEQS[seq]:
        s = shot(sid); nf = int(round(float(s["seconds"]) * FPS))
        fs, hold = src_frames(sid)
        cuts.append((sid, t, s["seconds"]))
        if not fs:
            print("MISSING frames for", sid)
            im = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(im); d.text((40, 40), f"{sid} not rendered", fill=(255, 255, 255))
            p = os.path.join(tmp, f"_missing_{sid}.png"); im.save(p); fs = [p]
        for k in range(nf):
            src = fs[min(len(fs) - 1, k // hold)]
            dst = os.path.join(tmp, f"{n:05d}.png")
            if os.path.lexists(dst): os.remove(dst)
            os.symlink(os.path.abspath(src), dst)
            n += 1
        t += float(s["seconds"])
    return n, cuts, t


def build_audio(seq, cuts, total, out_wav):
    inputs = []; filt = []; mix = []; dlg = []
    def add(path):
        inputs.extend(["-i", path]); return len(inputs) // 2 - 1
    for i, (sid, t0, dur) in enumerate(cuts):
        p = os.path.join(AUD, "sfx", f"{sid}_sfx.mp3")
        if not os.path.exists(p):
            p = os.path.join(AUD, "sfx", "090_sfx.mp3")     # 100 has no SFX take: reuse the bakery/street bed, low
        k = add(p)
        pre = JPRE if (i > 0 and shot(cuts[i - 1][0])["transition"] == "J-cut") else 0.0
        st = max(0.0, t0 - pre); L = dur + pre + 0.25
        g = SFX_GAIN.get(sid, 0.8)
        filt.append(f"[{k}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{L:.3f},asetpts=PTS-STARTPTS,"
                    f"afade=t=in:st=0:d={0.4 if pre else 0.08},afade=t=out:st={max(0, L - 0.3):.3f}:d=0.3,volume={g},"
                    f"adelay={int(st * 1000)}|{int(st * 1000)}[s{i}]")
        mix.append(f"[s{i}]")
        if sid in DIALOGUE:
            fn, off = DIALOGUE[sid]
            if os.path.exists(os.path.join(SHOTS_DIR, f"{sid}_v2.mp4")) and sid in DIALOGUE_V2:
                off = DIALOGUE_V2[sid]          # re-animated shot: jaw keyed to a different line start
            kd = add(os.path.join(AUD, "dialogue", fn))
            ds = int((t0 + off) * 1000)
            filt.append(f"[{kd}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={DLG_GAIN.get(sid, 1.5)},adelay={ds}|{ds}[d{i}]")
            dlg.append(f"[d{i}]")
    km = add(os.path.join(AUD, "music", "score_take1.mp3"))
    filt.append(f"[{km}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{total:.3f},asetpts=PTS-STARTPTS,"
                f"volume=0.55,afade=t=in:st=0:d=1.0,afade=t=out:st={total - 2.5:.3f}:d=2.5[mus]")
    filt.append(f"{''.join(dlg)}amix=inputs={len(dlg)}:normalize=0,apad=whole_dur={total:.3f}[dl]")
    filt.append("[dl]asplit=2[dl1][dlsc]")
    filt.append("[mus][dlsc]sidechaincompress=threshold=0.02:ratio=8:attack=20:release=400:makeup=1[musd]")
    filt.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0[sfx]")
    filt.append(f"[sfx][musd][dl1]amix=inputs=3:normalize=0,atrim=0:{total:.3f},alimiter=limit=0.89[out]")
    cmd = ["ffmpeg", "-y", "-v", "error"] + inputs + ["-filter_complex", ";".join(filt), "-map", "[out]", "-ar", "48000", out_wav]
    subprocess.run(cmd, check=True)


def contact(video, out, cuts, total, step=0.5, cols=10, tw=256):
    th = tw * 9 // 16
    tmp = os.path.join(OUTD, "_contact_tmp"); shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf", f"fps=1/{step},scale={tw}:{th}", os.path.join(tmp, "c_%04d.png")], check=True)
    fs = sorted(glob.glob(os.path.join(tmp, "c_*.png")))
    rows = (len(fs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * (th + 16)), (12, 12, 14)); d = ImageDraw.Draw(sheet)
    try: fnt = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 11)
    except Exception: fnt = ImageFont.load_default()
    for i, f in enumerate(fs):
        t = i * step + step / 2 if False else i * step
        sid = next((c[0] for c in cuts if c[1] <= t < c[1] + c[2]), cuts[-1][0])
        x, y = (i % cols) * tw, (i // cols) * (th + 16)
        sheet.paste(Image.open(f), (x, y + 16)); d.text((x + 4, y + 2), f"{sid}  {t:05.1f}s", fill=(220, 220, 220), font=fnt)
    sheet.save(out); shutil.rmtree(tmp, ignore_errors=True)
    return fs


def main():
    seq = sys.argv[1] if len(sys.argv) > 1 else "seq01"
    ver = sys.argv[sys.argv.index("--ver") + 1] if "--ver" in sys.argv else "v1"
    global W, H
    if "--res" in sys.argv:                     # e.g. --res 1920x1080 (conform up from shot movies / renders)
        W, H = map(int, sys.argv[sys.argv.index("--res") + 1].split("x"))
    tmp = os.path.join(OUTD, f"_pic_{seq}")
    shutil.rmtree(tmp, ignore_errors=True)
    n, cuts, total = build_picture(seq, tmp)
    print("frames", n, "dur", total, cuts)
    wav = os.path.join(OUTD, f"_{seq}_mix.wav")
    build_audio(seq, cuts, total, wav)
    out = os.path.join(OUTD, f"veyr_{seq}_{ver}.mp4")
    vf = (f"scale={W}:{H}:flags=lanczos,vignette=angle=0.55:mode=forward,"
          f"noise=c0s=5:c0f=t+u,format=yuv420p")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", os.path.join(tmp, "%05d.png"), "-i", wav,
                    "-vf", vf, "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", "-shortest", out], check=True)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out],
                               capture_output=True, text=True).stdout or 0)
    if dur < total - 0.5:
        raise SystemExit(f"encode too short: {dur} < {total}")
    contact(out, os.path.join(OUTD, f"veyr_{seq}_{ver}_contact.png"), cuts, total)
    shutil.rmtree(tmp, ignore_errors=True)
    json.dump({"cuts": cuts, "total": total}, open(os.path.join(OUTD, f"veyr_{seq}_{ver}_edl.json"), "w"), indent=1)
    print("WROTE", out)


if __name__ == "__main__":
    main()
