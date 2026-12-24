# -*- coding: utf-8 -*-
"""Write the CSVs of the second set of nineteenth-century Lutheran registers (many hymns a day) from their drafts:

  Norwegian_Synod_1870_Psalmebog.csv  Psalmebog, udgiven af Synoden for den norske ev.-luth. Kirke i Amerika (1870), read
                                      in the printing of 1890 (the second, unchanged)
  Reuss_1897_Verzeichnis.csv          Gesangbuch für die Fürstlich Reuß-Plauischen Lande Älterer Linie (20th ed., Greiz,
                                      1897): hymns and stanzas for the Gospel and the Epistle of each day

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
    W.GL.pop(t, None)
    if _p[4]: W.GL[t] = _p[4]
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

# ---- the hymnal of the principality of Reuß, elder line -----------------------------------------------------------------
W.DAYS.update({'Lent 5': 'Lent 5 (Judica)', '2nd Christmas Day': 'Christmas (Second Day, 26 Dec)', '3rd Christmas Day': 'Christmas (Third Day, 27 Dec)',
               'Day of Repentance': 'Day of Repentance (Bußtag)', 'Purification': 'Purification of Mary (2 Feb)', 'Visitation': 'Visitation of Mary (2 July)',
               'Nativity of John the Baptist': 'St John the Baptist (24 June)', 'Michaelmas': 'St Michael (29 Sept)'})
# hymns whose opening the hymnal has rewritten, with what shows whose they are
REUSS_REV = {'1': 'the hymnal gives it to Michael Schirmer: it is his "Nun jauchzet, all ihr Frommen", rewritten',
             '90': 'the hymnal gives it as "after Paul Gerhard": his "O Haupt voll Blut und Wunden", rewritten',
             '126': 'the hymnal gives it as "after Paul Gerhard": his "Ein Lämmlein geht", rewritten',
             '173': 'Paul Gerhardt\'s "O du allersüßte Freude", rewritten by J. Peter Uz', '177': 'the older hymn "Der du uns als Vater liebest", rewritten',
             '615': 'the hymnal gives it to Andreas Keßler: his "Keinen hat Gott verlassen", rewritten',
             '705': 'the hymnal gives it to Justus Gesenius: "Vor deinen Thron tret ich hiermit", rewritten',
             '822': 'the hymnal gives it to Nikolaus Herman: his "Wenn mein Stündlein vorhanden ist", rewritten',
             '777': 'the hymnal gives it as "after Valerius Herberger", by Christoph Friedrich Neander: a new hymn on "Valet will ich dir geben"'}
def stanzas(s):
    if s.endswith('ff'): return f'stanzas {s[:-2]} ff.'
    p = s.replace('-', ' to ').split('+')
    return ('stanza ' if s.isdigit() else 'stanzas ') + (', '.join(p[:-1]) + ' and ' if p[1:] else '') + p[-1]
def reuss():
    L = W.numbered('reuss1897_lines.txt'); out = []
    pages = 'XXI XXII XXIII XXIV XXV XXVI XXVII XXVIII XXIX XXX XXXI'.split()
    for l in W.lines('reuss1897_draft.txt'):
        pdf, printed, day, rd, lesson, ns = l.split('|')
        if day == 'after the sermon': continue      # "Verse nach der Predigt": stanzas for after the sermon, on no day
        ns, _, extra = ns.partition(' ('); extra = [f'"{extra[:-1]}"'] if extra else []
        rows, secs = {}, []
        for x in ns.split():
            n, _, s = x.partition(',')
            if not n.isdigit(): secs.append(n.replace('ff', ' ff.')); continue
            rows.setdefault(n, []).append(s)
        add = 'the register adds: ' + '; '.join((['Nos. ' + ', '.join(secs)] if secs else []) + extra) if secs or extra else ''
        if not rows:                                # Maundy Thursday's Epistle has a section only
            for r in out:
                if r['day'] == day: r['note'] = ' '.join(x for x in (r['note'], f'For the {rd} the register names only Nos. {secs[0]}') if x)
            continue
        for n, ss in rows.items():
            part = [stanzas(s) for s in ss if s]
            nt = [('besides the whole hymn, ' if '' in ss else 'only ') + ' and '.join(part)] if part else []
            nt += [REUSS_REV[n]] if n in REUSS_REV else []
            nt += ['the register prints the lesson as Luk. 14, 13-35, a misprint for Luk. 24, 13-35'] if '[for' in lesson else []
            nt += [add] if add else []
            out.append(W.row(printed, day, rd, '', n, pages[int(pdf) - 35], pdf, L[n], '. '.join(x[:1].upper() + x[1:] for x in nt)))
    W.save('Reuss_1897_Verzeichnis.csv', out)

ALL = {'norw': norw, 'reuss': reuss}
if __name__ == '__main__':
    for k in sys.argv[1:] or ALL: ALL[k]()
