# -*- coding: utf-8 -*-
"""Write the CSVs of the second set of nineteenth-century Lutheran registers (many hymns a day) from their drafts:

  Norwegian_Synod_1870_Psalmebog.csv  Psalmebog, udgiven af Synoden for den norske ev.-luth. Kirke i Amerika (1870), read
                                      in the printing of 1890 (the second, unchanged)

They are named as write_1800s.py names its seven, by names_1800s.txt and, first, names_1800s_2.txt (the same columns).
pdf_page is the page of the archive.org PDF, which is also the page of its djvu.xml. `python3.13 write_1800s_2.py`
writes all of them; with a name (norw ...) one."""
import sys
import write_1800s as W

for _l in W.lines('names_1800s_2.txt'):
    _p = _l.split('|'); assert len(_p) == 6, _l
    t, k = _p[0], _p[1]
    W.NAMES[t] = _p[1:]
    for d in (W.LF, W.IX, W.SM, W.OR): d.pop(t, None)
    W.OWN.discard(t); W.PR.discard(t)
    if k == 'lex': W.LF[t] = _p[2]
    elif k == 'idx': W.IX[t] = _p[2]
    elif k == 'same': W.SM[t] = (_p[2], _p[3])
    elif k == 'orig': W.OR[t] = _p[2]
    else: assert k == 'own', _l; W.OWN.add(t)
    W.GL[t] = _p[4]
    if _p[5]: W.PR.add(t)

def rng(s):
    out = []
    for x in s.split():
        a, _, b = x.partition('-'); out += range(int(a), int(b or a) + 1)
    return out

# ---- the Norwegian Synod's hymnal -------------------------------------------------------------------------------------
W.DAYS.update({'Reformation': 'Reformation (31 Oct)', 'Trinity Sunday': 'Trinity Sunday'})
NORW_LANG = {'Conditor alme siderum': 'Latin', 'Puer natus in Bethlehem': 'Latin', 'Christum wir sollen loben schon': 'German',
             'Iam maesta quiesce querela': 'Latin'}
def norw():
    L = W.numbered('norw1890_lines.txt'); P = W.numbered('norw1890_pages.txt'); O = W.numbered('norw1890_originals.txt'); out = []
    for l in W.lines('norw1890_draft.txt'):
        p = l.lstrip('@').split('|'); parts = ('', '', 'by reference') if l[0] == '@' else ('High Mass', 'evensong', '')
        for part, ns in zip(parts, p[2:]):
            for n in rng(ns):
                n = str(n); cited = part == 'by reference'
                r = W.row(p[0], p[1], '', '' if cited else part, n, '', P[n], L[n], 'cited there by its number ("Se Nr. ...")' if cited else '', O.get(n, 'Danish'))
                if r['lexicon'] in NORW_LANG: r['original_language'] = NORW_LANG[r['lexicon']]
                out.append(r)
    W.save('Norwegian_Synod_1870_Psalmebog.csv', out)

ALL = {'norw': norw}
if __name__ == '__main__':
    for k in sys.argv[1:] or ALL: ALL[k]()
