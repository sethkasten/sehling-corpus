# -*- coding: utf-8 -*-
"""Mark the chief hymns of hymns.db: which of the prescriptions give a day its chief hymn, the hymn of the day, and which
give it another song. Run it after traditions.py, before hymn_links.py; it adds two columns to hymn_prescriptions and can be run again.

    chief_hymn    1 or 0
    chief_basis   the rule that decided, and on what

The rules, in the order they are taken:

A  The list itself says so. It gives the hymn the chief hymn's place in the service (between the Epistle and the Gospel,
   or before the sermon of a service without an Epistle: the gradual, the sequence, "after the Epistle"), or calls it the
   chief hymn, the hymn of the day or of the week. CHIEF_LISTS are the lists of which this holds throughout, CHIEF_PLACES
   those that name several places, with the chief hymn's among them.
D  The songs that Hof, Pfalz-Zweibrücken and Hohenlohe set for the sermon services of Wednesday and Friday count as chief
   hymns, whatever their place in the service.
-  A row keyed for another place (evensong, the introit, the close, the Communion, after the sermon) is not a chief hymn,
   and is left out of the count for the two rules that follow.
B  A list that gives most occasions one hymn: the median or the mode of its hymns to an occasion is 1, or their mean is
   under 1.5. Every hymn of it is a chief hymn.
C  Of any other list, the hymn of an occasion that has only one.

An occasion's hymns are the different hymns the list gives it, as export_xlsx.py names them, so that one hymn printed in
Latin and in German, or read in two sources of the same list (Selnecker's), is one. "Gospel" and "Epistle" name the lesson that a hymn
suits, not a place in the service, so that an occasion's Gospel and Epistle hymns are counted together. A list that has
its texts, and hymns, for several years is counted for each year by itself (SERIES), and a book that holds two lists as
two (PARTED).

    python3.13 hymn_tables/chief_hymns.py           marks the rows
    python3.13 hymn_tables/chief_hymns.py --lists   prints each list's figures and rule besides
"""
import collections, os, re, sqlite3, statistics, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import export_xlsx, merge_anglican, merge_hymnals, merge_zavorka
H, A = merge_hymnals, merge_anglican

EPISTLE = 'after the Epistle'
OF_THE_DAY = 'its hymns of the day'
# A: lists that are of chief hymns throughout, and what they call them
CHIEF_LISTS = {
    'Sehling 2, Nr. 13 (Naumburg': EPISTLE,
    'Sehling 12, VIII.5 (Nördlingen': EPISTLE,
    'Sehling 1, Nr. 128 (Pirna': EPISTLE,
    'Sehling 2, Nr. 116 (Anhalt': 'before the Gospel',
    'Antwerp (Andorff, 1567)': "the chief hymn in Thompson's table",
    'Annaberg (1579)': "the chief hymn in Thompson's table",
    'Eler, Cantica sacra (1588)': "the chief hymn in Thompson's table",
    'Magdeburg (1632)': "the chief hymn in Thompson's table",
    'Finnish handbook (Sorolainen, 1614)': 'its gradual hymns',
    'Finnish handbook (Elimaeus, 1629)': 'its gradual hymns',
    'Finnish handbook (Gezelius, 1669)': 'its gradual hymns',
    'Finnish handbook (1694)': 'its gradual hymns',
    'Swedish hymnal (1695)': 'between the Epistle and the Gospel',
    'Riga church handbook (1708)': EPISTLE,
    'Hymn of the Week (SBH, 1965)': 'its hymns of the week',
    'EKD hymns of the week (2018)': 'its hymns of the week',
    'Lutheran Book of Worship (1978)': OF_THE_DAY,
    'Lutheran Service Book (2006)': OF_THE_DAY,
    'Augustana Service Book and Hymnal, Supplement (2022)': 'its chief hymns',
    'Te Laudamus (2024)': 'its chief hymns',
    'Church of Ingria calendar (2025-26)': OF_THE_DAY,
    'Finnish Evankeliumikirja (2021)': OF_THE_DAY,
    'The Hymnal 1940 (Episcopal Church)': 'the Sequence hymn',
    'Douglas, Notes on the New Hymnal (1921-22)': 'the Sequence hymn',
}
# A: the two headings of Mansfeld's list that name the place
MANSFELD = {'Common of Apostles': 'in place of the sequence, before the sermon', 'Epiphany 3': 'for the sequence'}
# A: the compilations whose tables are of the Hymn of the Day alone
CHIEF_TABLES = ('Krusemark, Hymns ABC', 'Hymn of the Day table')
# A: of the lists keyed by place, the chief hymn's
CHIEF_PLACES = {
    H.HOF: ('Mass, after the Epistle',),
    H.ZWEIBRUECKEN: ('morning service, after the Epistle',),
    H.HOHENLOHE: ('after the lesson, before the sermon',),
    H.DRESDEN: (EPISTLE,),
    H.KINGO: (EPISTLE,),
    'Marburg hymnal (1702)': (EPISTLE,),
    'Graduale (Hólar, 1594)': ('Alleluia hymn', 'Sequence', 'Sequence (Latin Mass)'),
    'Graduale (Hólar, 1607)': ('Alleluia hymn', 'Sequence', 'Sequence (Latin Mass)'),
    'Graduale (Skálholt, 1691)': ('Alleluia hymn', 'Sequence', 'Sequence (Latin Mass)'),
    # the Danish Alleluia of the villages, and the pulpit songs before the text: the hymns the workbook was agreed to take.
    # The sequence is on most days the season's standing one, *Nun bitten wir*
    H.JESPERSSON: ('Danish Alleluia', 'before the text', 'before the Passion'),
    # the sequence, or what stands in its place; the hymns after the Gospel and after the sermon are other places
    merge_zavorka.WITNESS: ('sequence', 'after the sequence', 'after an Alleluia verse', 'instead of the tract', 'after the tract',
                            'antiphon before the Introit', 'after the Passion'),
    'Riga church order (1592)': ('after the Alleluia',),
    H.KERN: ('chief hymn', 'chief and closing hymn', 'opening, chief or closing hymn'),
    H.ALTENHAUSEN: ('chief hymn', 'opening or chief hymn'),
    H.SWEDISH_1938: ('gradual',),
    H.LCMS_2024: ('of the day',),
    H.ELH: ('chief hymn',),
    'Book of Common Praise (1938)': ('Praise (Sequence)',),
    'English Hymnal (1906)': ('before the Gospel',),
    'Songs of Praise (1931)': ('C. (G)',),
    'Lowrie, A Yearly Table of Hymns (1917)': ('morning, before sermon',),
    'Horne, A Manual of Parochial Psalmody (1829)': ('Morning, before the sermon',),
    'Rorison, Hymns Adapted to the Church Services (1860)': ('Morning, before the sermon',),
    'Darling, Hymns for the Church of England (1860)': ('First hymn',),   # "the one most appropriate for the day"
}
# D: the orders whose songs for the Wednesday and Friday sermon count
WEEKDAY_SERMON = {H.HOF, H.ZWEIBRUECKEN, H.HOHENLOHE}
# the other places in the service, by which a row is not a chief hymn's
OTHER = re.compile(r'evening|evensong|vesper|afternoon|matins|opening|clos(?:e|ing)|entrance|introit|distribution|communion|procession'
                   r'|after the (?:sermon|Gospel|blessing|Passion|common prayer)|offertory|prayer|admonition|solo or anthem|Bidding|Reproaches|at the '
                   r'|before the (?:rite|Passion)|between the parts|Creed|Kyrie|register|sermon|wedding|burial|weekday|Holy Week|sequence'
                   r'|third collect', re.I)
# keys that name a lesson, a text-year or the way the list prints a hymn, and no place in the service
NO_PLACE = {'old Gospel', 'new texts, first year', 'new texts, second year', 'Passion text, year of the old Gospel',
            'Passion text, first year', 'Passion text, second year', 'with opening', 'number only', 'three-year', 'one-year',
            'one-year and three-year', 'High Mass', 'Gospel', 'Epistle', 'songs for the day', 'Gospel song', 'another song',
            'prayer, a hymn in later books', 'After Third Collect', 'morning hymn', 'Morning', 'Second hymn', 'Third hymn', 'Fourth hymn'}
# the other hymns of a list that puts its chief hymn first (Darling): not the chief hymn, and no place in the service either
LATER = {'Further hymn'}
# counted by the year of the texts
SERIES = {'Psalmebog for Kirke og Hjem (1905)': 'series', 'Swedish Gospel book (1921)': 'part', 'Swedish Psalmbok (1819)': 'part'}
# two lists in one book: the Passion sermons' order and the hymns of the seasons; the Mass and the songs of the seasons
PARTED = {'Hermannstadt hymnal (1770)', 'Riga church order (1592)'}

def keys(w, src):
    """(the row's place in the service, or '', the text-year it belongs to, or '')"""
    if w == merge_zavorka.WITNESS: return merge_zavorka._entry(src)['slot'], ''
    m = H if w in H.WITNESSES else A if w in A.WITNESSES else None
    if m is None or ' (via ' not in src: return '', ''
    e = m._entry(src)
    if w == H.BORNEMISZA: return '' if e['kind'] in H.BORNEMISZA_KINDS else {'register': 'register of subjects', 'sermon': 'sermon', 'Creed': 'Creed'}[e['kind']], ''
    if w == 'Riga church order (1592)' and 'the Mass of the order of 1530' in src: return 'after the Alleluia', ''
    series = e.get(SERIES.get(w), '') or ''
    place = e.get('part') or e.get('use') or ''
    return place, series

def place(w, src, p, occ):
    """'chief', 'other' or None (no place is named), and what is said of it"""
    name = next((n for n in CHIEF_LISTS if w.startswith(n)), None)
    if w == H.NOERDLINGEN_1579 and not p: return 'chief', f'A: {EPISTLE}'       # its German psalms; its Vespers are keyed
    if w in WEEKDAY_SERMON and (re.search(r'(Wednesday|Friday) sermon', p) or occ == 'Wednesdays and Fridays'): return 'chief', f'D: {p}'
    if p in CHIEF_PLACES.get(w, ()): return 'chief', f'A: {p}'
    if name: return 'chief', f'A: {CHIEF_LISTS[name]}'
    if w.startswith('Sehling 2, Grafschaft Mansfeld') and occ in MANSFELD: return 'chief', f'A: {MANSFELD[occ]}'
    if any(t in src for t in CHIEF_TABLES): return 'chief', 'A: the Hymn of the Day in its table'
    if not p or p in NO_PLACE: return None, ''
    if p in LATER: return 'other', 'one of several hymns of the occasion, not the first'
    if w in CHIEF_PLACES or OTHER.search(p): return 'other', f'another place: {p}'
    if re.match(r'Morning, (first|second|third|fourth) (hymn|psalm)', p): return None, ''
    raise SystemExit(f'chief_hymns: {w}: the place {p!r} is not known')

def main():
    db = sqlite3.connect(os.path.join(HERE, '..', 'hymns.db')); c = db.cursor()
    have = {r[1] for r in c.execute('PRAGMA table_info(hymn_prescriptions)')}
    for col, kind in (('chief_hymn', 'INTEGER'), ('chief_basis', 'TEXT')):
        if col not in have: c.execute(f'ALTER TABLE hymn_prescriptions ADD COLUMN {col} {kind}')
    marks, days = {}, collections.defaultdict(lambda: collections.defaultdict(set))
    total, unplaced = collections.Counter(), []
    for r in export_xlsx.load(everything=True):
        w, _, via = r['src'].partition(' (via '); total[w] += 1
        p, series = keys(w, r['src'])
        kind, why = place(w, r['src'], p, r['occ'])
        lst, day = (w, re.split(r'[;,]', via)[0] if w in PARTED else ''), (r['occ'], series)
        if kind != 'other': days[lst][day].add(r['ident'])
        if kind: marks[r['id']] = (int(kind == 'chief'), why)
        else: unplaced.append((r['id'], lst, day))
    lists = {}
    for lst in dict.fromkeys(lst for _i, lst, _d in unplaced):
        n = [len(v) for v in days[lst].values()]
        median, modes, mean = statistics.median(n), statistics.multimode(n), statistics.mean(n)
        if len(modes) == len(n) > 1: modes = []          # no number of hymns recurs: the list has no mode
        lists[lst] = (median == 1 or 1 in modes or mean < 1.5, f'median {median:g}, mode {" and ".join(map(str, sorted(modes))) or "none"}, mean {mean:.2f}')
    for i, lst, day in unplaced:
        one, said = lists[lst]; n = len(days[lst][day])
        marks[i] = ((1, f'B: the list gives most days one hymn ({said})') if one else (1, 'C: the only hymn of the occasion') if n == 1
                    else (0, f'one of {n} hymns of the occasion'))
    c.executemany('UPDATE hymn_prescriptions SET chief_hymn = ?, chief_basis = ? WHERE id = ?', [(k, why, i) for i, (k, why) in marks.items()])
    left = c.execute('SELECT COUNT(*) FROM hymn_prescriptions WHERE chief_hymn IS NULL').fetchone()[0]
    if left: raise SystemExit(f'chief_hymns: {left} rows are not marked')
    db.commit()
    by = collections.Counter(why[0] if k else 'other place' if why.startswith('another') else 'one of several' for k, why in marks.values())
    chief = sum(k for k, _w in marks.values())
    print(f'{chief} of {len(marks)} prescriptions are chief hymns: ' + ', '.join(f'{k} {by[k]}' for k in 'ABCD'))
    print(f'  not: {by["other place"]} keyed for another place, {by["one of several"]} one of several')
    got = collections.Counter(w for (w,) in c.execute("SELECT CASE WHEN instr(source, ' (via ') THEN substr(source, 1, instr(source, ' (via ') - 1) ELSE source END FROM hymn_prescriptions WHERE chief_hymn = 1"))
    print(f'  {len(got)} of {len(total)} lists have chief hymns, {len(total) - len(got)} have none')
    if '--lists' in sys.argv:
        rules = collections.defaultdict(collections.Counter)
        for src, k, why in c.execute('SELECT source, chief_hymn, chief_basis FROM hymn_prescriptions'):
            rules[src.split(' (via ')[0]][why[0] if k else '-'] += 1
        for w in sorted(total):
            print(f'{w[:60]:<60} {got[w]:>5} of {total[w]:>5}  {dict(rules[w])}  ' + '; '.join(f'{"B" if v[0] else "C"} {v[1]}' + (f' [{k[1][:30]}]' if k[1] else '') for k, v in lists.items() if k[0] == w))
    db.close()

if __name__ == '__main__':
    main()
