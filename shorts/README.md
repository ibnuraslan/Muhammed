# Vertical "crumpled paper" shorts

Recreates the style of the reference short: a 9:16 video with a dark crumpled-paper
background, your clip in a band across the middle, and bold italic captions that
appear word by word with green / cyan highlight words.

| Element | Value (1080x1920) |
|---|---|
| Background | `assets/background.png` (dark crumpled paper, made by `make_background.py`) |
| Clip band | full width, 1100 px tall, top at y=436, cropped to fill |
| Caption font | Rubik ExtraBold Italic, ALL CAPS, ~45 px |
| Caption position | centred at y=1180 (just under the middle); a 2nd line goes underneath |
| Colours | white `#EEEEEE`, green `#98F064`, cyan `#38F8F8` |
| Animation | each word fades in (0.12 s) when spoken, the line fades out (0.2 s) |

## Make a video

```
python3 make_short.py MY_CLIP.mp4 MY_SCRIPT.txt -o my_short.mp4
```

Options: `--start 12 --end 70` (use part of the clip), `--bg other.png`,
`--music track.mp3` (quiet music under the clip), `--no-upper`, `--keep-ass`.

## Script format

One caption per row: `START END text` (seconds, or `m:ss.xx`).

```
# *green*   [cyan]   / = line break   word@12.3 = exact time that word appears
0.00  1.25   I've never seen a gun like it.
1.70  3.40   *A European* design, isn't it?
3.45  5.90   [That would] make it illegal.
11.20 13.70  *You will* tell me / [who sold you that gun.]
```

* START = first word appears, END = caption is gone.
* Without `@` times, the words are spread over the caption automatically.
* `examples/reference_script.txt` is the full reference video, timed word by word.

Requires Python 3 with Pillow and numpy, and ffmpeg (with libass).
