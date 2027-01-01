#!/usr/bin/env python3
"""Render the wallpapers for your own resolution: generate.py 3440x1440 [name ...]
Needs numpy and pillow, rsvg-convert for "logo", and DotGothic16 or Noto Sans CJK for the signs."""
import io, os, subprocess, sys
from PIL import Image
import scenes, screensavers
HERE = os.path.dirname(os.path.abspath(__file__))

def logo(W, H, k=2):
    h = int(H * .36) // k
    svg = subprocess.run(['rsvg-convert', '-h', str(h * 8), HERE + '/windows95.svg'], capture_output=True, check=True).stdout
    g = Image.open(io.BytesIO(svg)).convert('RGBA'); g = g.crop(g.getbbox()); g = g.resize((round(g.width * h / g.height), h), Image.BOX)
    mask = g.getchannel('A').point(lambda v: 255 * (v > 127)); flat = g.convert('RGB').quantize(16, dither=Image.Dither.NONE).convert('RGB')
    size = (g.width * k, h * k); out = Image.new('RGB', (W, H), (0, 128, 128))
    out.paste(flat.resize(size, 0), ((W - size[0]) // 2, (H - size[1]) // 2), mask.resize(size, 0)); return out

if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    W, H = map(int, sys.argv[1].split('x')); every = [*scenes.SCENES, *screensavers.SCENES, 'logo']
    for n in sys.argv[2:] or every:
        im = logo(W, H) if n == 'logo' else (scenes if n in scenes.SCENES else screensavers).render(n, W, H)
        im.save(f'{HERE}/../{n}@{W}x{H}.png', optimize=True); print(n)
