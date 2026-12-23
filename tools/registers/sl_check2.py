"""sl_check2.py: the corrected rows (fix_sl1787.ROWS) against the register of songs: each song's page, each stanza's song's page."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from regpaths import WORK, REPO
import re, sys, difflib
sys.path.insert(0, _os.path.join(REPO, 'hymn_tables')); import resolve
from sl_alpha import A, BYPAGE
import fix_sl1787 as F
def n(s): return re.sub(r'[^a-z]', '', resolve.fold(s))
def sim(a, b):
    a, b = n(a), n(b)
    if len(a) < 4 or len(b) < 4: return 0
    m = min(len(a), len(b), 18)
    return difflib.SequenceMatcher(None, a[:m], b[:m]).ratio()
bad = []
for i, r in enumerate(F.ROWS):
    if r[2].startswith('SECTION:') or not isinstance(r[3], int): continue
    t = r[5][2] if len(r) > 5 else r[2]; p = r[3]
    best = max((sim(t, e) for e in BYPAGE.get(p, [])), default=0)
    if best >= 0.75: continue
    anyw = max((sim(t, e), e, q) for e, q, cc in A)
    bad.append((i, t, p, best, anyw))
for i, t, p, best, anyw in bad:
    print(f'{F.ROWLINE[i]:5} {i:4} {t[:30]:30} {p:>4} {best:.2f} | {anyw[1][:26]!r} p.{anyw[2]} {anyw[0]:.2f}')
print(len(bad), 'doubtful')
