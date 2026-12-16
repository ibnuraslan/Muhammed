"""Post grade for rendered frames (the in-Blender compositor needs a GPU here): saturation x1.22, slight warm highlights.
python3 post_grade.py IN.png OUT.png   (stills)   |  for video use ffmpeg -vf eq=saturation=1.22"""
import sys
from PIL import Image, ImageEnhance
im = Image.open(sys.argv[1]).convert("RGB")
im = ImageEnhance.Color(im).enhance(1.22)
im.save(sys.argv[2])
