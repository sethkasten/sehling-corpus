"""parse_br1763.py: Brieg 1763's "Das andere Register auf die Sonn- und Festtage" (MDZ bsb11288554, canvases 728-740;
deskew_lib.columns(numcol=True), line threshold 0.38): one draft line per printed line: canvas, side, kind (HEAD, SONG,
STZ (a stanza: "v. N."), SEC (a part of the book: "Die Advents-Lieder insgemein 46"), SKIP, X), text, page, stanza."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from regpaths import WORK, REPO
import re, os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deskew_lib
D = WORK + '/br1763'
HDR = re.compile(r'^(Das andere Regi[sf]ter.*|die Sonn- und Festtage \.?|Register \.?|Am|\d{1,3} Am|Am \d{1,3})$')
out = []
for c in range(728, 741):
    sk, g, L, R = deskew_lib.columns(f'{D}/h/{c}.html', 0.38, numcol=True)
    for side, ls in (('l', L), ('r', R)):
        for l in ls:
            l = l.strip(); stz = ''
            if HDR.match(l): out.append((c, side, 'SKIP', l, '', '')); continue
            m = re.match(r'^(.*?)[\s.,]*(\d{1,3})\s*\.?$', l)
            text, num = (m.group(1).strip(), m.group(2)) if m and m.group(1).strip() else (l, '')
            ms = re.search(r'\bv\s*[.,-]?\s*(\d{1,2})\s*\.?\s*$', text)
            if ms: stz = ms.group(1); text = text[:ms.start()].strip(' .,')
            if re.match(r'^(Am|Em|Ant|Ain) ', l) and not num: kind = 'HEAD'
            elif stz: kind = 'STZ'
            elif re.search(r'Lieder|^(Von|Bon|Vom|Ron) ', text): kind = 'SEC'
            elif num: kind = 'SONG'
            else: kind = 'X'
            out.append((c, side, kind, text, num, stz))
with open(f'{D}/draft.txt', 'w', encoding='utf-8') as f:
    for r in out: f.write('\t'.join(map(str, r)) + '\n')
if __name__ == '__main__':
    print(len(out), collections.Counter(r[2] for r in out))
