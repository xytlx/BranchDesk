"""Regenerate the original XytlxGitQuay app icons. Build dependency only: Pillow."""
from pathlib import Path
from PIL import Image, ImageDraw

root = Path(__file__).resolve().parents[1]
im = Image.new('RGBA', (512, 512))
draw = ImageDraw.Draw(im)
draw.rounded_rectangle((0, 0, 511, 511), radius=121, fill='#087969')
draw.line((157, 130, 157, 375), fill='white', width=36)
draw.line([(157, 322), (157, 298), (167, 266), (188, 245), (218, 235), (301, 235),
           (331, 225), (352, 204), (362, 171), (362, 130)], fill='white', width=36, joint='curve')
for x, y in [(157, 126), (157, 378), (362, 126)]:
    draw.ellipse((x-59, y-59, x+59, y+59), fill='white' if x==157 else '#fdbc67')
    draw.ellipse((x-24, y-24, x+24, y+24), fill='#087969')
im.resize((128, 128), Image.Resampling.LANCZOS).save(root/'xytlxgitquay/icon.png')
im.save(root/'packaging/xytlxgitquay.ico', sizes=[(s,s) for s in (16,24,32,48,64,128,256)])
