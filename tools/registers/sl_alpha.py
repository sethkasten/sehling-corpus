"""sl_alpha.py: the Silesian hymnal of 1787's register of its songs ("Register derer Lieder", canvases 1181-1199):
A = [(text, page, canvas)], BYPAGE = {page: [text]}."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from regpaths import WORK, REPO
import re, sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deskew_lib as DL
D = WORK + '/sl1787/h'
A, X = [], []
for c in range(1181, 1200):
    if not os.path.exists(f'{D}/{c}.html'): continue
    s, g, L, R = DL.columns(f'{D}/{c}.html', 0.45, numcol=True)
    for l in L + R:
        l = l.strip()
        if l in ('Register', 'derer Lieder .') or len(l) < 4: continue
        m = re.match(r'^(.*?)[\s.,;:)/|\'-]*(\d{1,4})[\s.,;:)/|I\'D-]*$', l)
        if m and m.group(1).strip():
            t = m.group(1).strip(' .,=')
            if X and X[-1][0] == c and X[-1][2]: t = X.pop()[1] + ' ' + t
            A.append((t, int(m.group(2)), c))
        else: X.append((c, l, bool(re.match(r'^[A-ZÄÖÜD]', l))))
BYPAGE = collections.defaultdict(list)
for t, p, c in A: BYPAGE[p].append(t)
if __name__ == '__main__':
    print(len(A), 'entries;', len(X), 'unparsed; pages', min(BYPAGE), '-', max(BYPAGE))
