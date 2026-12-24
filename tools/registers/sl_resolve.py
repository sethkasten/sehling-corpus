"""sl_resolve.py: for each doubtful row (sl_check2), where does its song stand in the body: on the cited page or on the page
the register of songs gives?"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from regpaths import WORK, REPO
import sys, re
import sl_check2 as C, sl_body as B, fix_sl1787 as F
out = []
for i, t, p, best, (sc, e, q) in C.bad:
    rp = B.find(t, p) if isinstance(p, int) and 0 < p < 1160 else 0.0
    rq = B.find(t, q) if sc >= 0.85 and q != p and 0 < q < 1160 else 0.0
    v = 'OK' if rp >= 0.8 else (f'->{q}' if rq >= 0.8 else '??')
    out.append((F.ROWLINE[i], i, t, p, q, rp, rq, v))
    print(f'{F.ROWLINE[i]:5} {t[:28]:28} {p!s:>5} {rp:.2f} | {q:>4} {rq:.2f} {v}', flush=True)
