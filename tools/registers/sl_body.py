"""sl_body.py: the Silesian hymnal of 1787's body (page p is canvas p + 22): page(p) -> folded text; find(q, p) -> best fuzzy match."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from regpaths import WORK, REPO
import os, re, sys, difflib, functools, time, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, _os.path.join(REPO, 'hymn_tables'))
import deskew_lib, resolve
D = WORK + '/sl1787/body'
os.makedirs(D, exist_ok=True)
def fetch(p):
    fn = f'{D}/{p + 22}.html'
    if not (os.path.exists(fn) and os.path.getsize(fn) > 500):
        open(fn, 'wb').write(urllib.request.urlopen(f'https://api.digitale-sammlungen.de/ocr/bsb10590338/{p + 22}', timeout=60).read())
        time.sleep(0.7)
    return fn
def n(s): return re.sub(r'[^a-z]', '', resolve.fold(s))
@functools.lru_cache(None)
def page(p):
    s, g, L, R = deskew_lib.columns(fetch(p))
    return n(' '.join(L[1:] + R[1:]))
def find(q, p, k=16):
    S = page(p); q = n(q)[:k]
    if len(q) < 5: return 0.0
    best = 0.0
    for i in range(len(S) - len(q) + 1):
        if S[i] != q[0] and S[i + 1:i + 3] != q[1:3]: continue
        best = max(best, difflib.SequenceMatcher(None, q, S[i:i + len(q)], autojunk=False).ratio())
    return best
