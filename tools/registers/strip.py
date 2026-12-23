"""strip.py out.png canvas:regex ...: crop from a register page image the deskewed column line (deskew_lib, numcol) whose
text matches regex; run with python3.13 -I."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from regpaths import WORK, REPO
import sys, math, re
sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import deskew_lib as DL
from PIL import Image
import os
D = os.environ.get('BOOK', WORK + '/br1763'); TL = float(os.environ.get('TLINE', '0.38'))
strips = []
for spec in sys.argv[2:]:
    c, rx = spec.split(':', 1)
    W, hmed, t, g, R = DL.geometry(f'{D}/h/{c}.html', numcol=True)
    for side in (0, 1):
        ws = sorted([r + (b,) for r, b in zip(R, W) if (r[0] < g) == (side == 0)], key=lambda r: r[1])
        lines = []
        for r in ws:
            if lines and abs(lines[-1][0] - r[1]) < TL * hmed:
                lines[-1][1].append(r); lines[-1][0] = sum(x[1] for x in lines[-1][1]) / len(lines[-1][1])
            else: lines.append([r[1], [r]])
        for y, rs in lines:
            s = ' '.join(r[2] for r in sorted(rs, key=lambda r: r[0]))
            if re.search(rx, s):
                bx = [r[5] for r in rs]
                x0 = min(b[0] for b in bx) - 10; x1 = max(b[2] for b in bx) + 10; y0 = min(b[1] for b in bx) - 8; y1 = max(b[3] for b in bx) + 8
                strips.append(Image.open(f'{D}/img/c{c}.jpg').crop((max(0, x0), max(0, y0), x1, y1))); print(c, s)
H = sum(s.size[1] + 4 for s in strips); Wd = max(s.size[0] for s in strips)
o = Image.new('RGB', (Wd, H), 'white'); y = 0
for s in strips: o.paste(s, (0, y)); y += s.size[1] + 4
o.save(sys.argv[1])
