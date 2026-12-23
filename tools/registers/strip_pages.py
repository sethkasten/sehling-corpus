"""strip_pages.py out.png label|canvas|page ...: crop from a register's page images (BOOK env: the book folder, with h/ and
img/) every column line that ends in the given page, labelled; run with python3.13 -I."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from regpaths import WORK, REPO
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deskew_lib as DL
from PIL import Image, ImageDraw
D = os.environ['BOOK']; TL = float(os.environ.get('TLINE', '0.45'))
strips = []
for spec in sys.argv[2:]:
    lab, c, pg = spec.split('|')
    W, hmed, t, g, R = DL.geometry(f'{D}/h/{c}.html', numcol=False)
    for side in (0, 1):
        ws = sorted([r + (b,) for r, b in zip(R, W) if (r[0] < g) == (side == 0)], key=lambda r: r[1])
        lines = []
        for r in ws:
            if lines and abs(lines[-1][0] - r[1]) < TL * hmed:
                lines[-1][1].append(r); lines[-1][0] = sum(x[1] for x in lines[-1][1]) / len(lines[-1][1])
            else: lines.append([r[1], [r]])
        for y, rs in lines:
            s = ' '.join(r[2] for r in sorted(rs, key=lambda r: r[0]))
            if re.search(r'(^|\D)' + re.escape(pg) + r'\s*[.,]?\s*$', s):
                bx = [r[5] for r in rs]
                x0 = min(b[0] for b in bx) - int(os.environ.get("LEFT", "8")); x1 = max(b[2] for b in bx) + 8; y0 = min(b[1] for b in bx) - 22; y1 = max(b[3] for b in bx) + 6
                strips.append((lab, Image.open(f'{D}/img/c{c}.jpg').crop((max(0, x0), max(0, y0), x1, y1))))
Wd = max(s.size[0] for l, s in strips) + 44; H = sum(s.size[1] + 3 for l, s in strips)
o = Image.new('RGB', (Wd, H), 'white'); dw = ImageDraw.Draw(o); y = 0
for l, s in strips: dw.text((2, y + s.size[1] // 2 - 5), l, fill='red'); o.paste(s, (44, y)); y += s.size[1] + 3
o.save(sys.argv[1]); print(len(strips), 'strips', o.size)
