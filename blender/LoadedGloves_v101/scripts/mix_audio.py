"""Mix the client VO with on-screen SFX (CC0 studio library) into the preview MP4.
python3 mix_audio.py preview.mp4 vo.mp3 sfx_dir out.mp4
SFX events are listed in OLD (script-timed) film frames and warped to the VO timeline with C33.anchors.json."""
import sys, json, os, subprocess
here = os.path.dirname(os.path.abspath(__file__))
vid, vo, sd, out = sys.argv[1:5]
cfg = json.load(open(os.path.join(here, '..', 'C33.anchors.json')))
AN = [(o, n if n is not None else 1 + round(t * 60)) for o, n, t in cfg['anchors']]
def warp(x):
    for (a0, b0), (a1, b1) in zip(AN, AN[1:]):
        if x <= a1: return b0 + (x - a0) * (b1 - b0) / (a1 - a0)
    return AN[-1][1] + (x - AN[-1][0])
# (old frame, clip, volume)  -- every sound has a visible source on screen at that moment
EV = [(1, 'swish_qubodup-slomo_001.mp3', 0.6), (25, 'punch_clip_005.mp3', 1.0), (212, 'punch_clip_010.mp3', 0.7),
      (242, 'punch_clip_008.mp3', 0.8), (298, 'punch_clip_010.mp3', 0.6), (335, 'punch_clip_005.mp3', 0.7), (628, 'punch_clip_008.mp3', 0.7), (769, 'punch_clip_010.mp3', 0.6), (829, 'punch_clip_008.mp3', 0.6), (875, 'punch_clip_010.mp3', 0.5),
      (1205, 'cloth_ogg-handle-small-leather_001.mp3', 0.8), (1305, 'cloth_ogg-handle-small-leather_002.mp3', 1.0),
      (1345, 'cloth_ogg-handle-small-leather_001.mp3', 1.0), (1585, 'cloth_ogg-drop-leather_001.mp3', 0.8),
      (1665, 'designed_camera-move_002.mp3', 0.35), (2740, 'designed_camera-move_002.mp3', 0.45),
      (2800, 'metal_small-chain_001.mp3', 0.5), (2830, 'accent_squeakyclick_002.mp3', 0.4),
      (2960, 'metal_cast-iron-clangs-marker_001.mp3', 0.6), (3110, 'cloth_ogg-handle-small-leather_002.mp3', 0.7),
      (3545, 'cloth_ogg-handle-small-leather_001.mp3', 0.7), (3670, 'designed_camera-move_002.mp3', 0.45),
      (3712, 'swish_qubodup-slomo_001.mp3', 0.5)]
inputs = ['-i', vid, '-i', vo]; filt = []; labels = ['[1:a]volume=1.0[vo]']; mixin = ['[vo]']
for k, (f, clip, vol) in enumerate(EV):
    t = (warp(f) - 1) / 60.0
    inputs += ['-i', os.path.join(sd, clip)]
    ms = int(t * 1000)
    labels.append(f'[{k + 2}:a]volume={vol * 0.55},adelay={ms}|{ms}[s{k}]'); mixin.append(f'[s{k}]')
fc = ';'.join(labels) + ';' + ''.join(mixin) + f'amix=inputs={len(mixin)}:normalize=0:duration=first[a]'
subprocess.run(['ffmpeg', '-v', 'error', '-y'] + inputs + ['-filter_complex', fc, '-map', '0:v', '-map', '[a]', '-c:v', 'copy',
                '-c:a', 'aac', '-b:a', '192k', '-t', '47.6', out], check=True)
print('MIXED', out)
