"""cith_crop.py: crops the Cithara Sanctorum (1737) register's pages (two columns of small print) into column halves that
can be read: each column is cut at the blank line nearest its middle, so no printed line is split. Run with python3.13 -I.
cith_crop.py <folder of page images p-NNN.jpg> <out folder> [scale]"""
import sys, os
from PIL import Image
import numpy as np

src, out = sys.argv[1], sys.argv[2]
scale = float(sys.argv[3]) if len(sys.argv) > 3 else 1.4
os.makedirs(out, exist_ok=True)
for f in sorted(os.listdir(src)):
    if not (f.startswith('p-') and f.endswith('.jpg')): continue
    im = Image.open(os.path.join(src, f)).convert('L'); a = np.asarray(im, dtype=np.float32)
    H, W = a.shape
    ink = a < 110
    # the column rule: the darkest long vertical line in the middle third
    mid = ink[int(H * 0.15):int(H * 0.95), W // 3: 2 * W // 3].sum(axis=0)
    rule = W // 3 + int(np.argmax(mid))
    # the text block: columns and rows with ink
    dens = ink[int(H * 0.1):int(H * 0.9)].mean(axis=0)        # share of dark pixels in each column
    txt = (dens > 0.01) & (dens < 0.5)                            # text, not margin and not the dark scan border
    left = right = rule
    gap = 0
    for x in range(rule, -1, -1):
        gap = 0 if txt[x] else gap + 1
        if gap > 40: break
        if txt[x]: left = x
    gap = 0
    for x in range(rule, W):
        gap = 0 if txt[x] else gap + 1
        if gap > 40: break
        if txt[x]: right = x
    left, right = max(left, rule - 400), min(right, rule + 400)   # a column is about 360 px wide
    rows = ink[:, left:right].sum(axis=1)
    ys = [y for y in range(H) if rows[y] > 3 and rows[y] < (right - left) * 0.6]
    top, bot = (min(ys), max(ys)) if ys else (0, H)
    for side, (x0, x1) in (('L', (max(0, left - 6), min(W, rule + 14))), ('R', (max(0, rule - 10), min(W, right + 6)))):   # overlap: the rule can lean
        band = ink[:, x0:x1].sum(axis=1)
        m = (top + bot) // 2
        cut = min(range(m - 120, m + 120), key=lambda y: (band[y - 2:y + 3].sum(), abs(y - m)))
        for half, (y0, y1) in (('a', (max(0, top - 6), cut)), ('b', (cut, min(H, bot + 6)))):
            c = im.crop((x0, y0, x1, y1))
            c = c.resize((int(c.size[0] * scale), int(c.size[1] * scale)), Image.LANCZOS)
            c.save(os.path.join(out, f'{f[2:5]}{side}{half}.png'))
    print(f, 'rule', rule, 'block', left, right, top, bot)
