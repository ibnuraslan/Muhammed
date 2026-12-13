import wave, sys
from pocketsphinx import Decoder
txt = open("align.txt").read().split()
d = Decoder(samprate=16000, bestpath=False)
d.set_align_text(" ".join(txt))
w = wave.open("C17_16k.wav"); d.start_utt(); d.process_raw(w.readframes(w.getnframes()), full_utt=True); d.end_utt()
for s in d.seg():
    if s.word not in ("<sil>", "<s>", "</s>", "(NULL)"): print(f"{s.start_frame/100:.2f} {s.word}")
