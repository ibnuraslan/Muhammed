"""Turn any clip + a timed script into a vertical "crumpled paper" short.

Layout (copied from the reference video, scaled to 1080x1920):
  * full-frame dark crumpled-paper background (assets/background.png)
  * the clip, cropped to fill a 1080x1100 band starting at y=436
  * captions in heavy italic caps, centred at y~1180, revealed word by word
    (each word fades in), whole line fades out at its end time
  * accent words in green or cyan, the rest off-white

Script format (one caption line per row, blank lines / # comments ignored):

    START END  text
    0.00  1.20  I've never seen a gun like it.
    1.75  3.30  *A European* design, isn't it?
    3.50  5.90  [That would] make it illegal.

  - times are seconds (12.5) or m:ss(.xx) (0:12.5); START = first word appears,
    END = line is gone
  - *words* = green, [words] = cyan, everything else white
  - add "/" where you want to force a line break
  - optional per-word timing: put @t after a word, e.g.  "you@50.0 dead-eyed,@50.25"

Usage:
  python3 make_short.py CLIP.mp4 SCRIPT.txt -o out.mp4
      [--bg image.png] [--start 12.0 --end 70.0] [--no-upper] [--music track.mp3]
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile

from PIL import ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_FILE = os.path.join(HERE, "assets", "Rubik_800ExtraBold_Italic.ttf")
FONT_NAME = "Rubik ExtraBold"
W, H = 1080, 1920
BAND_Y, BAND_H = 436, 1100          # where the clip sits
CAP_X, CAP_Y = 540, 1180            # caption centre
FONT_SIZE = 45                      # true pixel cap size (used to measure wraps)
ASS_FONT_SIZE = 70                  # libass size that renders FONT_SIZE px text
LINE_GAP = 52                       # baseline-to-baseline for 2-line captions
MAX_LINE_W = 980                    # wrap width in px
WORD_FADE_MS = 120                  # each word's fade-in
LINE_FADE_MS = 200                  # line fade-out
COLORS = {                          # ASS colours are &HBBGGRR&
    "white": "&HEEEEEE&",
    "green": "&H64F098&",           # rgb(152,240,100)
    "cyan": "&HF8F838&",            # rgb(56,248,248)
}


def parse_time(s):
    if ":" in s:
        m, sec = s.split(":", 1)
        return int(m) * 60 + float(sec)
    return float(s)


def parse_script(path):
    lines = []
    for n, raw in enumerate(open(path, encoding="utf-8"), 1):
        raw = raw.strip()
        if not raw or raw.startswith("#"):
            continue
        m = re.match(r"^([\d:.]+)\s*(?:-|\s)\s*([\d:.]+)\s+(.+)$", raw)
        if not m:
            sys.exit(f"script line {n}: expected 'START END text', got: {raw}")
        lines.append((parse_time(m[1]), parse_time(m[2]), m[3]))
    return lines


def tokenize(text):
    """-> list of (word, colour, explicit_time_or_None, break_before)."""
    out, colour, brk = [], "white", False
    for tok in text.split():
        if tok == "/":
            brk = True
            continue
        word = tok
        start_c = None
        if word.startswith("*"):
            start_c, word = "green", word[1:]
        elif word.startswith("["):
            start_c, word = "cyan", word[1:]
        if start_c:
            colour = start_c
        t = None
        m = re.match(r"^(.*)@([\d:.]+)$", word)
        if m:
            word, t = m[1], parse_time(m[2])
        ends = word.endswith("*") or word.endswith("]")
        # allow closing mark before trailing punctuation: *design*, / [it]?
        m2 = re.match(r"^(.*?)([*\]])([^\w]*)$", word)
        if m2:
            word, ends = m2[1] + m2[3], True
        out.append([word, colour, t, brk])
        brk = False
        if ends:
            colour = "white"
    return out


def wrap(words, font, upper):
    """Greedy wrap by rendered width; returns list of lines (lists of idx)."""
    lines, cur = [], []
    for i, w in enumerate(words):
        if w[3] and cur:
            lines.append(cur)
            cur = []
        trial = " ".join((words[j][0].upper() if upper else words[j][0]) for j in cur + [i])
        if cur and font.getlength(trial) > MAX_LINE_W:
            lines.append(cur)
            cur = []
        cur.append(i)
    if cur:
        lines.append(cur)
    return lines


def ass_time(t):
    t = max(t, 0)
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def build_ass(script, upper=True, offset=0.0):
    font = ImageFont.truetype(FONT_FILE, FONT_SIZE)
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{FONT_NAME},{ASS_FONT_SIZE},&H00EEEEEE,&H00EEEEEE,&H96000000,&H96000000,0,0,0,0,100,100,0,0,1,1.2,2,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    for start, end, text in script:
        start, end = start - offset, end - offset
        if end <= 0:
            continue
        words = tokenize(text)
        if not words:
            continue
        # reveal times: explicit @t, else spread over first 75% of the line,
        # weighted by word length (long words take longer to say)
        reveal_span = max((end - start) * 0.75 - 0.25, 0.01)
        weights = [max(len(re.sub(r"\W", "", w[0])), 1) ** 0.6 for w in words]
        acc, total = 0.0, sum(weights)
        for w, wt in zip(words, weights):
            if w[2] is None:
                w[2] = start + reveal_span * acc / total
            else:
                w[2] -= offset
            acc += wt
        rows = wrap(words, font, upper)
        dur_ms = int((end - start) * 1000)
        for r, idxs in enumerate(rows):
            y = CAP_Y + r * LINE_GAP          # extra lines hang below the first
            parts = []
            for i in idxs:
                word, colour, t, _ = words[i]
                word = word.upper() if upper else word
                word = word.replace("'", "\u2019")  # curly apostrophe like the reference
                t0 = int((t - start) * 1000)
                parts.append(
                    "{\\c%s\\alpha&HFF&\\t(%d,%d,\\alpha&H00&)}%s"
                    % (COLORS[colour], t0, t0 + WORD_FADE_MS, word.replace("{", "(").replace("}", ")"))
                )
            body = "{\\pos(%d,%d)\\fad(0,%d)}" % (CAP_X, y, min(LINE_FADE_MS, dur_ms // 2)) + " ".join(parts)
            ev.append(f"Dialogue: 0,{ass_time(start)},{ass_time(end)},Cap,,0,0,0,,{body}")
    return head + "\n".join(ev) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("clip")
    ap.add_argument("script")
    ap.add_argument("-o", "--out", default="short.mp4")
    ap.add_argument("--bg", default=os.path.join(HERE, "assets", "background.png"))
    ap.add_argument("--start", type=float, default=0.0, help="cut clip from here (s)")
    ap.add_argument("--end", type=float, default=None, help="cut clip until here (s)")
    ap.add_argument("--no-upper", action="store_true", help="keep caption case as written")
    ap.add_argument("--music", help="optional background music, mixed quietly under the clip audio")
    ap.add_argument("--music-volume", type=float, default=0.15)
    ap.add_argument("--keep-ass", action="store_true", help="also write the .ass caption file")
    a = ap.parse_args()

    if not os.path.exists(a.bg):
        subprocess.run([sys.executable, os.path.join(HERE, "make_background.py"), a.bg], check=True)

    ass = build_ass(parse_script(a.script), upper=not a.no_upper, offset=a.start)
    tmpdir = tempfile.mkdtemp()
    ass_path = os.path.join(tmpdir, "caps.ass")
    open(ass_path, "w", encoding="utf-8").write(ass)
    if a.keep_ass:
        open(os.path.splitext(a.out)[0] + ".ass", "w", encoding="utf-8").write(ass)

    fontsdir = os.path.join(HERE, "assets").replace("\\", "/").replace(":", "\\:")
    esc_ass = ass_path.replace("\\", "/").replace(":", "\\:")
    cut = ["-ss", str(a.start)] + (["-to", str(a.end)] if a.end else [])
    cmd = ["ffmpeg", "-y", "-loglevel", "error", *cut, "-i", a.clip,
           "-loop", "1", "-i", a.bg]
    fc = (
        f"[1:v]scale={W}:{H},format=yuv420p[bg];"
        f"[0:v]scale={W}:{BAND_H}:force_original_aspect_ratio=increase,"
        f"crop={W}:{BAND_H},setsar=1[clip];"
        f"[bg][clip]overlay=0:{BAND_Y}:shortest=1,"
        f"ass='{esc_ass}':fontsdir='{fontsdir}',fps=30,format=yuv420p[v]"
    )
    amap = ["-map", "0:a?"]
    if a.music:
        cmd += ["-stream_loop", "-1", "-i", a.music]
        fc += f";[2:a]volume={a.music_volume}[m];[0:a][m]amix=inputs=2:duration=first:normalize=0[a]"
        amap = ["-map", "[a]"]
    cmd += ["-filter_complex", fc, "-map", "[v]", *amap, "-c:v", "libx264", "-preset", "medium",
            "-crf", "19", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", a.out]
    subprocess.run(cmd, check=True)
    print("\nwrote", a.out)


if __name__ == "__main__":
    main()
