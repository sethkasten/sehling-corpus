"""parse_sl1787.py: the Silesian hymnal of 1787 (Breslau, Korn; MDZ bsb10590338), its "Register auf die Sonn- und Fest-Tags-
Evangelien und Episteln" (canvases 1200-1214): an entry runs over the lines up to the one that ends in a page (or a span of
pages); the draft has one entry a line: canvas, side, kind (HEAD, READ, SONG, STZ, SEC, X), text, page, song, stanza."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from regpaths import WORK, REPO
import re, os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deskew_lib
D = WORK + '/sl1787'
RUNHEAD = re.compile(r'^(Re[gh]i?[sf]?[th]?ter auf (die )?Sonn-?|und Fest\s*[-.:]?\s*Tage?s?\s*\.?|Register|auf die Sonn- und|lien und|Fest - Tags : Evanges|Episteln \.|[A-Z]?[a-z]{0,3}\s*\d?)$')
HEAD = re.compile(r'^[-.•\s]*(Am|Um|Auf|Ans|An|Bey|Bei)\b.*\.\s*$')
READ = re.compile(r'^[-.•\s]*(Evan|Epi[fs]t)')
END = re.compile(r'(?:p\s*\.\s*)?(\d{1,4}(?:\s*-\s*\d{1,4})?)\s*[.,;]?\s*$')
out = []
for c in range(1200, 1215):
    sk, g, L, R = deskew_lib.columns(f'{D}/h/{c}.html', 0.45)
    for side, ls in (('l', L), ('r', R)):
        buf = []
        for l in ls:
            l = l.strip()
            if not buf and RUNHEAD.match(l): continue
            if not buf and READ.match(l) and len(l) < 16: out.append((c, side, 'READ', l, '', '', '')); continue
            if not buf and HEAD.match(l) and not END.search(l): out.append((c, side, 'HEAD', l, '', '', '')); continue
            buf.append(l)
            m = END.search(l)
            if m and not re.search(r'\bv\s*\.\s*$', l[:m.start()]):
                text = ' '.join(buf); text = text[:len(text) - len(l) + m.start()].strip(' .,')
                page = re.sub(r'\s', '', m.group(1)); buf = []
                st = re.search(r'\bv\s*[.,]\s*(\d{1,2}|[ux]{1,3}|[IVX]{1,4})\s*[.,]?\s*', text)
                if st:
                    song = re.sub(r'^[-.•\s]*(Aus|Hus|Mus)\s+de[nm]\s+Liede\s*[:;,.]?\s*', '', text[:st.start()]).strip(' .,-')
                    out.append((c, side, 'STZ', text[st.end():].strip(' .,'), page, song, st.group(1)))
                elif re.search(r'Lieder|Liedern|gesungen', text):
                    out.append((c, side, 'SEC', text, page, '', ''))
                else:
                    out.append((c, side, 'SONG', text, page, '', ''))
        if buf: out.append((c, side, 'X', ' '.join(buf), '', '', ''))
with open(f'{D}/draft.txt', 'w', encoding='utf-8') as f:
    for r in out: f.write('\t'.join(map(str, r)) + '\n')
if __name__ == '__main__':
    print(len(out), collections.Counter(r[2] for r in out))
