"""sl_check.py: compare the Silesian register's songs (and the songs its stanzas name) with the register of songs on the page."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from regpaths import WORK, REPO
import re, sys, difflib
from sl_alpha import A, BYPAGE
sys.path.insert(0, _os.path.join(REPO, 'hymn_tables')); import resolve
D = WORK + '/sl1787'
def n(s): return re.sub(r'[^a-z]', '', resolve.fold(s))
def sim(a, b):
    a, b = n(a), n(b)
    if len(a) < 4 or len(b) < 4: return 0
    m = min(len(a), len(b), 18)
    return difflib.SequenceMatcher(None, a[:m], b[:m]).ratio()
rows = [l.rstrip('\n').split('\t') for l in open(f'{D}/draft.txt', encoding='utf-8')]
bad = 0
for i, (c, side, kind, text, page, song, v) in enumerate(rows, 1):
    if kind not in ('SONG', 'STZ') or not re.fullmatch(r'\d{1,4}', page): continue
    t = song if kind == 'STZ' else text; p = int(page)
    best = max((sim(t, e) for e in BYPAGE.get(p, [])), default=0)
    if best >= 0.75: continue
    anyw = max((sim(t, e), e, q) for e, q, cc in A)
    bad += 1
    print(f'{i:4} {kind[:2]} {t[:30]:30} {p:>4} {best:.2f} | {anyw[1][:26]!r} p.{anyw[2]} {anyw[0]:.2f}')
print(bad, 'doubtful')
