# -*- coding: utf-8 -*-
"""Write the CSVs of the second set of nineteenth-century Lutheran registers (many hymns a day) from their drafts:

  Norwegian_Synod_1870_Psalmebog.csv  Psalmebog, udgiven af Synoden for den norske ev.-luth. Kirke i Amerika (1870), read
                                      in the printing of 1890 (the second, unchanged)
  Goerlitz_1807_Anweisung.csv         Das vermehrte Görlitzische Gesang-Buch (Görlitz, 1807): hymns for the Gospel and
                                      the Epistle of each day
  Lueneburg_1800_Register.csv         Lüneburgisches Gesangbuch (12th ed., Lüneburg: Stern, 1800): hymns for the Gospel and
                                      the Epistle of each day, first with their openings, then further ones by number only
  Magdeburg_1817_Register.csv         the Magdeburg hymnal (Faber, 1817): hymns for the Gospel and the Epistle of each day,
                                      cited by the page of the hymnal
  Reuss_1897_Verzeichnis.csv          Gesangbuch für die Fürstlich Reuß-Plauischen Lande Älterer Linie (20th ed., Greiz,
                                      1897): hymns and stanzas for the Gospel and the Epistle of each day
  Swedish_1819_Psalmbok_Register.csv  Svenska Psalm-Boken af 1819 (Chicago, 1884): hymns for the High Mass texts of each
                                      day, the old Gospel and the two series of new texts

They are named as write_1800s.py names its seven, by names_1800s.txt and, first, names_1800s_2.txt (the same columns).
pdf_page is the page of the archive.org PDF, which is also the page of its djvu.xml. `python3.13 write_1800s_2.py`
writes all of them; with a name (norw ...) one."""
import re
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
W.DAYS.update({'Christmas Day': 'Christmas', 'Easter Day': 'Easter', 'Ascension Day': 'Ascension', 'Lent 5': 'Lent 5 (Judica)', '2nd Christmas Day': 'Christmas (Second Day, 26 Dec)', '3rd Christmas Day': 'Christmas (Third Day, 27 Dec)',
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

# Görlitz, 1807: "Die vor dem Sternlein stehenden Lieder gehören zum Evangelio, die darauf folgenden aber zur Epistel."
GOER_NOTE = {'816': 'the register opens it "Erwürgtes Lamm, das"; the hymn of that number opens "Erwürgtes Lamm, an einem Kreuz erhöhet"',
             '96': 'the register opens it "Liebster Heyland, bist du"; the hymn of that number opens "Liebster Heyland, du bist mein"'}
def goerlitz():
    """each hymn the register names with its first line and number; its subject groups ("Vom Glauben, n. 197-201") are
    noted on the day's hymns for that reading, not written out"""
    L = W.numbered('goerlitz1807_lines.txt'); out = []; pdf = printed = day = rd = ''; block = []; secs = []
    def flush():
        nonlocal block, secs
        add = 'the register adds: ' + '; '.join(f'{a}, Nos. {n.replace("=", "-")}' for a, n in secs) if secs else ''
        if secs and not block:                      # a reading with subject groups only: told on the day's other reading
            rest.append((rd, add.replace('the register adds: ', '')))
        for p, n, note in block:
            nt = [x for x in (GOER_NOTE.get(n, ''), add) if x]
            out.append(W.row(printed, day, rd, '', n, '', p, L[n], '. '.join(x[:1].upper() + x[1:] for x in nt)))
        block, secs = [], []
    rest = []
    def close():
        for r0, t in rest:
            for r in out:
                if r['day'] == W.DAYS.get(day, day): r['note'] = ' '.join(x for x in (r['note'], f'For the {r0} the register names only {t}.') if x)
        rest.clear()
    for l in open('goerlitz1807_draft.txt', encoding='utf-8'):
        l = l.rstrip('\n')
        if not l or l.startswith('# '): continue
        if l[0] == '@': pdf = l[1:]
        elif l.startswith('## '): flush(); close(); printed, day = l[3:].split('|'); rd = 'Gospel'
        elif l == '*': flush(); rd = 'Epistle'
        elif l == '~': rd = ''                      # weddings
        elif l[0] == '§': secs.append(tuple(l[1:].split('|')))
        else: a, n = l.split('|'); block.append((pdf, n, a))
    flush(); close()
    W.save('Goerlitz_1807_Anweisung.csv', out)

# pages the register misprints: (opening, page printed): (page of the hymn, note)
MAGD_FIX = {
    ('Tröstet, tröstet meine Lieben', '204'): ('205', 'The register prints p. 204'),
    ("O Heil'ger Geist, o heil'ger Gott", '158'): ('185', 'The register prints p. 158'),
    ('O du allertiefste Liebe', '445'): ('454', 'The register prints p. 445')}
MAGD_DAY_FIX = {
    ('Pentecost Monday', 'Freuet euch, ihr Christen alle', '49'): ('174', 'The register prints p. 49, the Christmas hymn that '
        'opens with the same words; the hymn of p. 174, on the gift of the Holy Ghost, fits the Epistle (Acts 10)')}
def magdeburg():
    """each hymn the register names with its first line and the page of the hymnal: the register gives no hymn numbers"""
    import difflib
    L = {}; key = lambda s: re.sub('[^a-z]', '', re.sub('^wie menschen', 'wir menschen', re.sub(r'h\.', 'heiliger', s.lower())
        .replace('ä', 'a').replace('ö', 'o').replace('ü', 'u').replace('ß', 'ss').replace('jugend', 'tugend').replace('wann ich', 'wenn ich')))
    for n, l in W.numbered('magdeburg1817_lines.txt').items(): L.setdefault(n.rstrip('abcdefgh'), []).append(l)
    out = []; pdf = printed = day = rd = ''
    for l in open('magdeburg1817_draft.txt', encoding='utf-8'):
        l = l.rstrip('\n')
        if not l or l.startswith('# '): continue
        if l[0] == '@': pdf = l[1:]
        elif l.startswith('## '): printed, day = l[3:].split('|'); rd = ''
        elif re.match('[GE] ', l): rd = {'G': 'Gospel', 'E': 'Epistle'}[l[0]]
        else:
            t, p = l.rsplit('|', 1); note = ''
            p, note = MAGD_DAY_FIX.get((day, t, p)) or MAGD_FIX.get((t, p)) or (p, '')
            a = key(t.rstrip('.')); c = sorted(((difflib.SequenceMatcher(None, a, key(x)[:len(a)], autojunk=False).ratio(), x) for x in L[p]), reverse=True)
            assert c[0][0] > .7 and (len(c) == 1 or c[0][0] - c[1][0] > .08), (day, t, p, c[:3])
            out.append(W.row(printed, day, rd, '', '', p, pdf, c[0][1], note))
    W.save('Magdeburg_1817_Register.csv', out)

# hymns the register cites by a wrong number: (day, opening or number printed): (number of the hymn, note)
LUEN_FIX = {
    ('Palm Sunday', '175 O lamm'): ('115', 'The register prints no. 175, a hymn on the burial of Christ; *O Lamm Gottes* is no. 115'),
    ('Lent 3 (Oculi)', '380 O seele'): ('384', 'The register prints no. 380, which is *Gott ist mein Hort*; the hymn named is no. 384'),
    ('Septuagesima', '1000b'): ('1001b', 'The register prints no. 1000 b; only no. 1001 has a second hymn so marked')}
LUEN_DAY = {
    'Lent 5 (Judica)': 'The register heads it "Am Sonntage Lätare, vorhin am Sonntage Judica" (on Laetare, formerly on Judica), with '
        "Judica's Gospel, John 8, 46-59",
    'Reformation (31 Oct)': 'For the morning sermon (Ps. 119, 29-52) on the 20th Sunday after Trinity, kept "als am Reformations-Feste"',
    'Trinity 20': 'The register keeps the day "als am Reformations-Feste"; these hymns stand under its Epistle'}
def lueneburg():
    """each hymn with its first line and number; part tells those the register names with their openings from the further
    ones it gives by number only; the parts of the hymnal it refers to are noted on the reading's hymns, not written out"""
    L = W.numbered('lueneburg1800_lines.txt'); out = []; pdf = printed = day = rd = lec = ''; block = []; secs = []; have = set()
    def flush():
        nonlocal block, secs
        add = 'the register adds: ' + '; '.join(secs) if secs else ''
        if secs and not block: raise SystemExit((day, rd, secs))
        for p, n, part, note in block:
            nt = [x for x in (note, LUEN_DAY.get(day, ''), lec, add) if x]
            out.append(W.row(printed, day, rd, part, n, '', p, L[n], '. '.join(x[:1].upper() + x[1:] for x in nt)))
        block, secs = [], []
    def add(n, part, note, key):
        n, fx = LUEN_FIX.get((day, key), (n, ''))
        if (day, rd, n) in have: twice.append((day, rd, n)); return
        have.add((day, rd, n)); block.append((pdf, n, part, '. '.join(x for x in (fx, note) if x)))
    twice = []
    for l in open('lueneburg1800_draft.txt', encoding='utf-8'):
        l = l.rstrip('\n')
        if not l or l.startswith('# '): continue
        if l[0] == '@': pdf = l[1:]
        elif l.startswith('## '): flush(); printed, day = l[3:].split('|'); rd = lec = ''
        elif re.match('[GELVN] ', l):
            flush(); rd = {'G': 'Gospel', 'E': 'Epistle', 'L': 'Epistle'}.get(l[0], '')
            lec = 'the lesson in the Epistle\'s place ("Lect."): ' + l[2:] if l[0] == 'L' else \
                'for the morning lesson ("Vorm."): ' + l[2:] if l[0] == 'V' and day == 'Palm Sunday' else ''
        elif l[0] == '~': secs.append('"' + l[2:].replace('GOtt', 'Gott').replace('JEsu', 'Jesu') + '"')
        elif l[0] == '=':
            for x in l[1:].split():
                m = re.fullmatch(r'(\d+b?)(?:-(\d+)|(\+))?', x); assert m, (day, x)
                add(m[1], 'number only', f'and the following to no. {m[2]}' if m[2] else 'and the following' if m[3] else '', x)
        else:
            m = re.fullmatch(r'(\d+)(\+?) (.*?)(?: \[bis (.*)\])?', l); assert m, (day, l)
            add(m[1], 'with opening', f'and the following to no. {m[4]}' if m[4] else 'and the following' if m[2] else '',
                m[1] + ' ' + ' '.join(m[3].split()[:2]))
    flush(); print('named twice for one reading, written once:', twice)
    W.save('Lueneburg_1800_Register.csv', out)

# ---- the Swedish hymnal of 1819 ---------------------------------------------------------------------------------------
SWED_PART = {'A': 'old Gospel', 'I': 'new texts, first year', 'II': 'new texts, second year'}
# (day, series, number printed, the number before it): (number meant, note); 0 is a number damaged in the scan
SWED_FIX = {
    ('Trinity Sunday', 'II', 0, 110): (114, 'the number is damaged in the scan: 114 is probable'),
    ('Transfiguration', 'II', 0, 328): (364, 'the number is damaged in the scan: 364 is probable'),
    ('All Saints (1 Nov)', 'I', 0, 425): (430, 'the number is damaged in the scan: 430 is probable'),
    ('Trinity 2', 'II', 174, 163): (164, 'printed 174, between 163 and 165, a misprint for 164'),
    ('Trinity 6', 'A', 133, 182): (183, 'printed 133, between 182 and 188, a misprint for 183'),
    ('Trinity 22', 'A', 397, 289): (307, 'printed 397 (a prayer in time of drought), between 289 and 330, a misprint: 307, "how good '
                                    'and pleasant it is for brethren to dwell together", suits the Gospel of the unforgiving '
                                    'servant best; 297 and 327 are possible too')}
SWED_LESSON = {
    ('Epiphany 1', 'Luk. 4: 42-52'): 'for Luke 2:42-52', ('Sexagesima', 'Matt. 36: 10-16'): 'for Matt. 13:10-16',
    ('Quinquagesima (Estomihi)', 'Luk. 18: 21-43'): 'for Luke 18:31-43', ('Lent 4 (Laetare)', 'Luk. 6: 1-15'): 'for John 6:1-15',
    ('Trinity 17', 'Matt. 2: 18-3: 5'): 'for Mark 2:18-3:5'}
def swedish():
    """one row for each number; the lists run in ascending order, so that no hymn is put first. The old text is the old
    Gospel of the day, but Palm Sunday's, which is 1 Cor. 11"""
    L = W.numbered('swedish1819_lines.txt'); out = []; pdf = printed = day = ''; have = set(); twice = []; fixed = set(); les = set()
    O = {l.split('|')[0]: l.split('|')[1:] for l in W.lines('swedish1819_originals.txt')}; assert set(O) <= set(L)
    for l in open('swedish1819_draft.txt', encoding='utf-8'):
        l = l.rstrip('\n')
        if not l or l.startswith('# '): continue
        if l[0] == '@': pdf = l[1:]; continue
        if l.startswith('## '): printed, day = l[3:].split('|'); continue
        m = re.fullmatch(r'(A|I|II) ([^|]+)\|([\d ]+)', l); assert m, l
        lesson = m[2]; add = ''
        if (day, lesson) in SWED_LESSON: les.add((day, lesson)); add = f'the lesson is printed "{lesson}", {SWED_LESSON[day, lesson]}'
        elif m[1] == 'A' and lesson.startswith('1 Kor'): add = 'the old text of the day here is the Epistle of the institution of the Supper'
        prev = 0
        for n in map(int, m[3].split()):
            k = (day, m[1], n, prev); note = ''
            if k in SWED_FIX: fixed.add(k); n, note = SWED_FIX[k]
            elif n == prev: twice.append((day, m[1], n)); continue
            assert n > prev and (day, m[1], n) not in have, k
            have.add((day, m[1], n)); prev = n
            n = str(n); lang, author, about = O.get(n, ('', '', ''))
            r = W.row(printed, day, 'Epistle' if '1 Kor' in lesson else 'Gospel', SWED_PART[m[1]], n, '', pdf, L[n], '. '.join(
                x[:1].upper() + x[1:] for x in (note, add, about, author and f'the printing of 1885 names {author} as its author') if x))
            if r['original_language'] == 'German': r['original_language'] = lang or ('German' if r['lexicon'] else 'Swedish')
            r['lesson'] = lesson; out.append(r)
    assert fixed == set(SWED_FIX) and les == set(SWED_LESSON), (set(SWED_FIX) - fixed, set(SWED_LESSON) - les)
    print('printed twice for one lesson, written once:', twice)
    W.save('Swedish_1819_Psalmbok_Register.csv', out, extra=('lesson',))

ALL = {'norw': norw, 'reuss': reuss, 'goer': goerlitz, 'magd': magdeburg, 'luen': lueneburg,
       'swed': swedish}
if __name__ == '__main__':
    for k in sys.argv[1:] or ALL: ALL[k]()
