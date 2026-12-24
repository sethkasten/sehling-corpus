# -*- coding: utf-8 -*-
"""Write the CSVs of seven nineteenth-century Lutheran lists from their drafts, all named by one table:

  Henkel_1812_Gesangbuch.csv        Paul Henkel, Das neu eingerichtete Gesang-Buch, 2nd ed. (New Market, 1812)
  Henkel_1838_Church_Hymn_Book.csv  Paul Henkel, Church Hymn Book, 2nd ed. (New Market, 1838)
  Danish_1855_High_Mass_Psalms.csv  Psalmebog til Kirke- og Huus-Andagt (1855), its High Mass psalms
  Loehe_1861_Episteln_Evangelien.csv  Wilhelm Löhe, Die Episteln und Evangelien des Kirchenjahres (Stuttgart, 1861)
  Ohio_1870_Pericope_Hymns.csv      Gesang-Buch für Gemeinden des Ev.-Luth. Bekenntnisses (Columbus, 1870)
  Altenhausen_1870_Village_Hymns.csv  Th. Plügge in Siona 27 (1902), on the village of Altenhausen
  Kern_1885_Service_Hymns.csv       F. Kern in Siona 10 (1885), on the Bavarian hymnal

names_1800s.txt: first line|kind|value|why|literal English|probable, where kind is lex (the lexicon's title), idx (a
hymnal number that names a row of the Lutheran Hymn Index), same (the title of the same hymn in another list), orig (the
full first line of the hymn), or own (a hymn no earlier list has, named by its first line).

pdf_page is the page of the archive.org PDF: the number n of the page image (.../page/n634) and one more; for Kern, the
image's number in the Munich copy. `python3.13 write_1800s.py` writes all seven; with a name (kern, ohio ...) one."""
import csv, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import regkit as K

COLS = ['seq', 'day_printed', 'day', 'reading', 'part', 'number', 'page', 'pdf_page', 'first_line', 'literal_english',
        'original', 'original_language', 'confidence', 'lexicon', 'index_ref', 'index_title', 'same_as', 'note']
G, E, B = 'Gospel', 'Epistle', 'Gospel and Epistle'
DAYS = {"New Year's Eve": "New Year's Eve (31 Dec)", 'Pentecost Eve': 'Pentecost Vigil', 'Quinquagesima': 'Quinquagesima (Estomihi)', 'New Year': 'New Year (Circumcision)',
        'Christmas (Second Day)': 'Christmas (Second Day, 26 Dec)', 'Lent 1': 'Lent 1 (Invocavit)', 'Lent 2': 'Lent 2 (Reminiscere)',
        'Lent 3': 'Lent 3 (Oculi)', 'Lent 4': 'Lent 4 (Laetare)', 'Annunciation': 'Annunciation (25 March)',
        'Easter 1': 'Easter 1 (Quasimodogeniti)', 'Easter 2': 'Easter 2 (Misericordias Domini)', 'Easter 3': 'Easter 3 (Jubilate)',
        'Easter 4': 'Easter 4 (Cantate)', 'Easter 5': 'Easter 5 (Rogate)', 'Easter 6': 'Sunday after Ascension (Exaudi)',
        'Store Bededag': 'General Prayer Day (Store Bededag)', 'All Saints': 'All Saints (1 Nov)'}

def lines(name):
    return [l.rstrip('\n') for l in open(os.path.join(HERE, name), encoding='utf-8') if l.strip() and not l.startswith('#')]
def numbered(name):
    return dict(l.split('|', 1) for l in lines(name))

NAMES = {}
for _l in lines('names_1800s.txt'):
    _p = _l.split('|'); NAMES[_p[0]] = _p[1:]
LF = {t: p[1] for t, p in NAMES.items() if p[0] == 'lex'}
IX = {t: p[1] for t, p in NAMES.items() if p[0] == 'idx'}
SM = {t: (p[1], p[2]) for t, p in NAMES.items() if p[0] == 'same'}
OR = {t: p[1] for t, p in NAMES.items() if p[0] == 'orig'}
GL = {t: p[3] for t, p in NAMES.items()}
PR = {t for t, p in NAMES.items() if p[4]}
OWN = {t for t, p in NAMES.items() if p[0] == 'own'}

def row(printed, day, reading, part, number, page, pdf, line, note='', lang='German'):
    assert line in NAMES, f'names_1800s.txt lacks {line!r}'
    r = dict.fromkeys(COLS, '')
    r.update(day_printed=printed, day=DAYS.get(day, day), reading=reading, part=part, number=number, page=page, pdf_page=pdf,
             first_line=line, original_language=lang)
    n2 = K.name(line, r, LF, OWN, IX, SM, OR, GL, PR)
    if r['lexicon'] in K.lexicon.LATIN_EN: r['original_language'] = 'Latin'
    notes = [x for x in (note.strip().rstrip('.'), n2) if x]
    r['note'] = K.relabel('. '.join(n[:1].upper() + n[1:] for n in notes) + '.') if notes else ''
    return r

def save(name, rows, extra=()):
    for i, r in enumerate(rows, 1): r['seq'] = i
    with open(os.path.join(K.REPO, 'hymn_tables', name), 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, COLS[:-1] + list(extra) + COLS[-1:]); w.writeheader(); w.writerows(rows)
    n = lambda k: sum(1 for r in rows if r[k])
    print(f'{name}: {len(rows)} rows on {len({r["day"] for r in rows})} days; {len({r["first_line"] for r in rows})} first lines; '
          f'lexicon {n("lexicon")}, index {n("index_ref")}, same {n("same_as")}, own '
          f'{sum(1 for r in rows if not (r["lexicon"] or r["index_ref"] or r["same_as"] or r["original"]))}')

# ---- Paul Henkel's two books ------------------------------------------------------------------------------------------
H12 = {56: 'the hymn is on the Epistle (1 Cor. 5:6-8); the book does not say so',
       51: 'under the heading "Von der Begräbniß Jesu Christi" (of the burial of Jesus Christ), the page headed "Am Charfreytage"'}
def henkel1812():
    out = []
    for l in lines('henkel1812_draft.txt'):
        n, printed, day, page, fl = l.split('|')
        out.append(row(printed, day, E if n == '56' else G, '', n, page, int(page) + 26, fl, H12.get(int(n), '')))
    save('Henkel_1812_Gesangbuch.csv', out)
def henkel1838():
    out = []
    for l in lines('henkel1838_draft.txt'):
        n, printed, day, rd, page, fl = l.split('|')
        fl = re.sub(r"\s+([!?,;:])", r'\1', fl)
        out.append(row(printed, day, rd, '', n, page, int(page) + 18, fl, lang='German' if NAMES[fl][1] == 'TLH 108' else 'English'))
    save('Henkel_1838_Church_Hymn_Book.csv', out)

# ---- the Danish hymnal of 1855 ----------------------------------------------------------------------------------------
DK_GERMAN = {'39', '251', '289', '423', '440'}
def danish():
    L = numbered('danish1855_lines.txt'); out = []
    for l in lines('danish1855_draft.txt'):
        a, day = l.rsplit('|', 1); n, page, rom, printed = a.split(' ', 3); note = ''
        if ' V. ' in printed: printed, v = printed.split(' V. '); note = f'stanzas {v.replace(", ", " ").replace(" ", ", ")}'
        out.append(row(printed, day, '', 'High Mass', n, page, {'X': 16, 'XI': 17, 'XII': 18}[rom], L[n], note,
                       'German' if n in DK_GERMAN else 'Latin' if n in ('143', '346') else 'Danish'))
    save('Danish_1855_High_Mass_Psalms.csv', out)

# ---- Wilhelm Löhe -----------------------------------------------------------------------------------------------------
READ = {'E': E, 'G': G, '-': ''}
SECTION = {'Buss- und Passionslieder': 'the penitential and Passion hymns', 'Passionslieder': 'the Passion hymns'}
def loehe():
    out, days, now = [], {}, None
    def add(rd, fl, note):
        nonlocal now
        fix = {'Nun bittten wir den heiligen Geist': 'Nun bitten wir den heiligen Geist'}
        if fl in fix: fl, note = fix[fl], '; '.join(x for x in (note, 'printed "bittten"') if x)
        if now['gap'] and rd != '-': note = '; '.join(x for x in (note, 'a gap stands where other days have the rule between the hymns for the Epistle and those for the Gospel') if x)
        r = row(now['printed'], now['day'], READ[rd], '', '', now['page'], now['image'] + 1, fl, note)
        r['psalms'] = now['psalms']; out.append(r); days.setdefault(now['day'], []).append((fl, note))
    for l in lines('loehe1861_draft.txt'):
        if l.startswith('@'):
            im, printed, day, ps = l[1:].split('|'); im = int(im)
            now = dict(image=im, page=im - 15, printed=printed, day=day, psalms=ps, gap=False)
        elif l == 'GAP': now['gap'] = True
        elif l.startswith('NOTE:'): continue
        elif l.startswith('REF '):
            day, q = re.match(r'REF (.+?) ("[^"]*")', l).groups()
            for fl, note in list(days[day]): add('-', fl, '; '.join(x for x in (note, f'by reference: {q}') if x))
        else:
            rd, fl = l.split(' ', 1); fl, _, note = fl.partition(' # '); add(rd, fl, note)
    save('Loehe_1861_Episteln_Evangelien.csv', out, ('psalms',))

# ---- the Ohio Synod's hymnal ------------------------------------------------------------------------------------------
def ohio():
    L = numbered('ohio1870_lines.txt'); out = []
    for l in lines('ohio1870_draft.txt'):
        page, printed, day, ep, go = l.split('|')
        for rd, ns in ((E, ep), (G, go)):
            for n in ns.split(): out.append(row(printed, day, rd, '', n, page, int(page) + 28, L[n]))
    save('Ohio_1870_Pericope_Hymns.csv', out)

# ---- Altenhausen ------------------------------------------------------------------------------------------------------
CODE = {'EPI': 'one of the hymns of the Sundays after Epiphany; the author can no longer tell which Sunday or place each had',
        'JUB': 'opened the chief services from Jubilate to Exaudi',
        'TRI': 'the chief hymn of one of the Sundays after Trinity, not known which'}
SPREAD = {'ADV': (['Advent 1', 'Advent 2', 'Advent 3', 'Advent 4'], 'the opening hymn of every Sunday in Advent'),
          'PASS': (['Lent 1 (Invocavit)', 'Lent 2 (Reminiscere)', 'Lent 3 (Oculi)', 'Lent 4 (Laetare)', 'Lent 5 (Judica)',
                    'Palm Sunday', 'Good Friday'], 'the opening hymn of every chief service in Passiontide')}
def altenhausen():
    out = []
    for l in lines('altenhausen1870_draft.txt'):
        page, printed, day, part, fl, note = l.split('|')
        ds, sn = SPREAD.get(day, ([day], ''))
        for d in ds: out.append(row(printed, d, '', part, '', page, int(page) + 7, fl, CODE.get(note, note) or sn))
    save('Altenhausen_1870_Village_Hymns.csv', out)

# ---- F. Kern ----------------------------------------------------------------------------------------------------------
PLACE = {'O': 'opening hymn', 'C': 'chief hymn', 'X': 'chief and closing hymn', 'S': 'closing hymn', 'V': 'closing stanzas',
         'A': 'after the sermon', 'W': 'opening, chief or closing hymn', 'R': 'before the rite'}
def kern():
    L = numbered('kern1885_lines.txt'); out = []
    for l in lines('kern1885_draft.txt'):
        if l.startswith('@'): page, printed, day = l[1:].split('|'); continue
        rd, pl, rest = l.split(' ', 2)
        for x in rest.split('; '):
            n, st, note = re.match(r'(\d+)(?: st\. ([^{]+?))?(?: \{(.*)\})?$', x.strip()).groups()
            s = f'stanza{"s" if re.search("[,-]", st) else ""} {st}' if st else ''
            out.append(row(printed, day, {'G': G, 'E': E, 'B': B}[rd], PLACE[pl], n, page, int(page) + 4, L[n],
                           '; '.join(y for y in (s, note) if y)))
    save('Kern_1885_Service_Hymns.csv', out)

ALL = {'henkel1812': henkel1812, 'henkel1838': henkel1838, 'danish': danish, 'loehe': loehe, 'ohio': ohio,
       'altenhausen': altenhausen, 'kern': kern}
if __name__ == '__main__':
    for k in sys.argv[1:] or ALL: ALL[k]()
