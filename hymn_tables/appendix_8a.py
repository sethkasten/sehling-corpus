# -*- coding: utf-8 -*-
"""Make the table of Appendix 8.A of LITURGICAL_AND_ECCLESIASTICAL_LIFE.md from hymns.db.

The rules are those of §8.A.2. Every Lutheran list in German, High or Low, made before 1623 is counted, to keep to the time of
Sehling's edition (1521-1620), and no other (COUNTED). The lists of that time in other languages (OTHER_LANGUAGES)
are left out. A list counts with the hymns that it gives for the day, but not with those that it keys for another place in the service than the chief hymn's (chief_hymns.py); one hymn is
one row, with the identities of the Compare by day sheet of hymns.xlsx; grouped entries are shared out; a season
counts only for the feast at its head. Each hymn has two figures, the lists that give it and the lists that give it
as the day's chief hymn (the column chief_hymn), and it is shown when in either of them it has at least three lists,
three fifths of the leading hymn's and a quarter of the day's. On a day where no hymn has, the hymn assigned in
editorial.py is shown (‡), or else the hymns that most lists give, if three do (§). Like export_xlsx.py, it needs
openpyxl.

    py hymn_tables/appendix_8a.py            print the table as Markdown
    py hymn_tables/appendix_8a.py --chief    the same, counting and choosing by the chief hymns alone
    py hymn_tables/appendix_8a.py --check    compare it with the table in the book
    py hymn_tables/appendix_8a.py --stats    the figures that §8.A.4 quotes
"""
import collections, os, re, sqlite3, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import export_xlsx as X
import traditions
from editorial import EDITORIAL

BOOK = os.path.join(HERE, '..', 'LITURGICAL_AND_ECCLESIASTICAL_LIFE.md')

# the German lists made before 1623, beside the twelve orders in Sehling (the witnesses "Sehling ..."); §8.A.1 names them all
CONCORDANCE = {'Spangenberg, Cantiones (1545)', 'Keuchenthal, Kirchengesänge (1573)', 'Selnecker',
               'Gesius, Geistliche Lieder (1601)', 'Leipzig Geistliche Lieder (1605)',
               'Stiphelius, Libellus scholasticus (1607)', 'Augsburg hymnal (1619)'}
THOMPSON = {'Antwerp (Andorff, 1567)', 'Annaberg (1579)', 'Eler, Cantica sacra (1588)'}
GERMAN = {'Ludecus, Ordo cantionum Germanicarum (1589)', 'Frankfurt an der Oder hymnal (1590)',
          'Riga church order (1592)', 'Strassburg hymnal (1616)'}
# books of new songs on the Gospels of the Sundays and feasts, one poet's work each
GERMAN_SONGS = {'Herman, Die Sontags Evangelia (1561)', 'Ringwaldt, Die Evangelia (1582)'}
COUNTED = CONCORDANCE | THOMPSON | GERMAN | GERMAN_SONGS
# the lists before 1623 in other languages, not counted
OTHER_LANGUAGES = {'Jesperssøn, Graduale (1573)', 'Bornemisza, Prédikációk (1584)', 'Graduale (Hólar, 1594)',
                   'Graduale (Hólar, 1607)', 'Závorka, Písně chval božských (1602-06)', 'Guðbrandur, Vísnabók (1612)',
                   'Finnish handbook (Sorolainen, 1614)'}

def counted(wit):
    return wit.startswith('Sehling ') or wit in COUNTED

LAST = 'Trinity 25–27 (the last Sundays)'
DAYS = (['Advent 1', 'Advent 2', 'Advent 3', 'Advent 4', 'Christmas Day', 'Sunday after Christmas',
         'New Year (Circumcision)', 'Sunday after New Year', 'Epiphany']
        + [f'Epiphany {i}' for i in range(1, 7)]
        + ['Septuagesima', 'Sexagesima', 'Quinquagesima (Estomihi)', 'Lent 1 (Invocavit)',
           'Lent 2 (Reminiscere)', 'Lent 3 (Oculi)', 'Lent 4 (Laetare)', 'Lent 5 (Judica)',
           'Palm Sunday', 'Maundy Thursday', 'Good Friday', 'Easter Day', 'Easter Monday',
           'Easter 1 (Quasimodogeniti)', 'Easter 2 (Misericordias Domini)', 'Easter 3 (Jubilate)',
           'Easter 4 (Cantate)', 'Easter 5 (Rogate)', 'Ascension', 'Sunday after Ascension (Exaudi)',
           'Pentecost', 'Pentecost Monday', 'Trinity Sunday']
        + [f'Trinity {i}' for i in range(1, 25)]
        + [LAST, 'Purification of Mary (2 Feb)', 'Annunciation (25 March)',
           'St John the Baptist (24 June)', 'Visitation of Mary (2 July)',
           'St Mary Magdalene (22 July)', 'St Michael (29 Sept)', "Apostles' days"])

# an occasion of hymns.db -> the day(s) of the table it counts for; any other occasion that is
# not itself a day of the table ("Advent", "Lent", "Trinity season", the Zweibrücken cycle, Hof's
# Wednesdays and Fridays) is not counted
MAP = {
 'Christmas': ['Christmas Day'], 'Christmas (Midnight)': ['Christmas Day'],
 'Christmas (Dawn)': ['Christmas Day'], 'Christmas / New Year': ['Christmas Day', 'New Year (Circumcision)'],
 'Easter': ['Easter Day'], 'Easter (Sunrise)': ['Easter Day'],
 'Advent 2 & 3': ['Advent 2', 'Advent 3'], 'Advent 3 & 4': ['Advent 3', 'Advent 4'],
 'Septuagesima & Sexagesima': ['Septuagesima', 'Sexagesima'],
 'Quinquagesima': ['Quinquagesima (Estomihi)'], 'Quinquagesima (Esto mihi)': ['Quinquagesima (Estomihi)'],
 'Lent 1-3 (Invocavit, Reminiscere, Oculi)': ['Lent 1 (Invocavit)', 'Lent 2 (Reminiscere)', 'Lent 3 (Oculi)'],
 'Lent 4 (Mid-Lent / Laetare)': ['Lent 4 (Laetare)'],
 'Lent 5 (Judica), Palm Sunday & Good Friday': ['Lent 5 (Judica)', 'Palm Sunday', 'Good Friday'],
 'Lent 5 (Judica) & Palm Sunday': ['Lent 5 (Judica)', 'Palm Sunday'],
 'Easter 5 (Rogate/Vocem jucunditatis)': ['Easter 5 (Rogate)'],
 'Pentecost & Pentecost Monday': ['Pentecost', 'Pentecost Monday'],
 'Trinity 1 & 2': ['Trinity 1', 'Trinity 2'], 'Trinity xxiiii': ['Trinity 24'],
 'Trinity 25': [LAST], 'Trinity 26': [LAST], 'Trinity 27': [LAST], 'Trinity 25 & 26': [LAST],
 'Trinity 25-27': [LAST], 'Trinity 26 & 27': [LAST], 'Last Sunday after Trinity': [LAST],
 'St Michael (29 September)': ['St Michael (29 Sept)'], 'Common of Apostles': ["Apostles' days"],
 # a season counts only for the feast at its head
 'Christmas to Purification': ['Christmas Day'], 'Christmas season': ['Christmas Day'],
 'Purification to Septuagesima': ['Purification of Mary (2 Feb)'],
 'Easter to Ascension': ['Easter Day'], 'Easter season': ['Easter Day'], 'Pentecost season': ['Pentecost'],
}

# a class of hymns, not a hymn: a witness that gives only this gives no hymn for the day
GENERIC = re.compile(r'^(\[.*\]|Passion hymns|Passionslieder und Adventslieder|'
                     r'Christmas hymns preferred over New Year)$')

def days_of(occasion):
    return MAP.get(occasion, [occasion] if occasion in DAYS else [])

_ROWS = []
def rows():
    """the workbook's rows of the German lists before 1623, without those keyed for another place"""
    if not _ROWS:
        found = X.load()
        wits = {r['wit'] for r in found}
        if (COUNTED | OTHER_LANGUAGES) - wits:
            raise SystemExit(f'appendix_8a: not in hymns.db: {sorted((COUNTED | OTHER_LANGUAGES) - wits)}')
        for w in wits:                       # a list with a year before 1623 in its name must be in one of the two sets
            years = [int(y) for y in re.findall(r'\b1[4-6]\d\d\b', w)]
            if traditions.tradition(w) == 'Lutheran' and not counted(w) and w not in OTHER_LANGUAGES and years and min(years) < 1623:
                raise SystemExit(f'appendix_8a: {w} is older than 1623 and in neither COUNTED nor OTHER_LANGUAGES')
        _ROWS.extend(r for r in found if counted(r['wit']) and not r['basis'].startswith('another place')
                     and not GENERIC.match(r['ident'] or ''))
    return _ROWS

def build(exclude=(), chief=False):
    """-> [(day, [(hymn, lists, mark)], lists of the day)], {day: {hymn: lists}} and {day: {hymn: lists with it as
    chief hymn}}; mark: '' for a hymn over the line, '‡' for an assigned one, '§' for the first of a divided day.
    chief: count the chief hymns alone"""
    day_w, chief_w = collections.defaultdict(set), collections.defaultdict(set)
    day_h, chief_h = (collections.defaultdict(lambda: collections.defaultdict(set)) for _ in range(2))
    for r in rows():
        if r['wit'] in exclude: continue
        for d in days_of(r['occ']):
            if r['chief'] or not chief:
                day_w[d].add(r['wit'])
                day_h[d][r['ident']].add(r['wit'])
            if r['chief']:
                chief_w[d].add(r['wit'])
                chief_h[d][r['ident']].add(r['wit'])
    assigned = collections.defaultdict(list)
    for occasion, hymn, _note in EDITORIAL:
        assigned[occasion].append(hymn)
    table = []
    def over(hymns, total):
        lead = max(map(len, hymns.values()), default=0)
        return {h for h, w in hymns.items() if len(w) >= 3 and len(w) >= 0.6 * lead and len(w) >= 0.25 * total}
    for d in DAYS:
        total = len(day_w[d])
        items = sorted(((h, len(w)) for h, w in day_h[d].items()), key=lambda kv: (-kv[1], -len(chief_h[d].get(kv[0], ())), kv[0]))
        lead = items[0][1] if items else 0
        line = over(day_h[d], total) | over(chief_h[d], len(chief_w[d]))
        shown = [(h, n, '') for h, n in items if h in line]
        if not shown and d in assigned:
            shown = [(h, len(day_h[d].get(h, ())), '‡') for h in assigned[d]]
        if not shown and lead >= 3:
            shown = [(h, n, '§') for h, n in items if n == lead]
        table.append((d, shown, total))
    return table, day_h, chief_h, chief_w

def markdown(built):
    table, _day_h, chief_h, chief_w = built
    db = sqlite3.connect(X.DB)
    lex = {c: (lit, com) for c, lit, com in
           db.execute('SELECT canonical_title, literal_english, common_english FROM hymns')}
    carver = {c for (c,) in db.execute("SELECT canonical_title FROM translation_candidates "
                                       "WHERE chosen = 1 AND status LIKE '%matthew_carver%'")}
    out = []
    for d, shown, total in table:
        for i, (h, n, mark) in enumerate(shown):
            lit, com = lex.get(h, (None, None))
            com = com + (' †' if h in carver else '') if com else '—'
            out.append(f"| {f'**{d}**' if i == 0 else ''} | *{h}* | {lit or '—'} | {com} | "
                       f"{n} of {total}{' ' + mark if mark else ''} | {len(chief_h[d].get(h, ()))} of {len(chief_w[d])} |")
        if not shown:
            out.append(f'| **{d}** | (no hymn in three lists) | — | — | — of {total} | — of {len(chief_w[d])} |')
    return out

def book_rows():
    text = open(BOOK, encoding='utf-8').read()
    seg = text[text.index('#### <a id="s8-a-3"></a>'):text.index('#### <a id="s8-a-4"></a>')]
    return [l for l in seg.splitlines() if l.startswith('| ') and re.search(r' (\d+|—) of \d+', l)]

def names(shown):
    return [(h, f'{n}{mark}') for h, n, mark in shown]

def compare(label, table, other):
    """print the days on which the hymns shown differ"""
    new = {d: (shown, total) for d, shown, total in other}
    print(f'{label}:')
    for d, shown, total in table:
        s2, t2 = new[d]
        if [h for h, _n, _m in shown] != [h for h, _n, _m in s2]:
            print(f'   {d} ({total} -> {t2}): {names(shown)} -> {names(s2)}')

def stats(built):
    table, day_h, chief_h, chief_w = built
    wits = {r['wit'] for r in rows()}
    print(f'{len(wits)} lists give a hymn; {len({r["wit"] for r in rows() if r["chief"]})} of them have chief hymns; on days of '
          f'the table, {len({r["wit"] for r in rows() if days_of(r["occ"])})}')
    print('lists to a day:', ', '.join(f'{d} {t}' for d, _s, t in table if t < 15))
    own = [(d, shown, total) for d, shown, total in table if shown and not shown[0][2]]
    print('shown for the chief-hymn figure alone:', [(d, h, n, len(chief_h[d][h]), len(chief_w[d])) for d, s, t in own for h, n, _m in s
          if not (n >= 0.6 * max(x for _h, x, _m2 in s) and n >= 0.25 * t)])
    print(f'{len(own)} of {len(table)} days have a hymn over the line; divided §:',
          [(d, names(s), t) for d, s, t in table if s and s[0][2] == '§'])
    print('assigned ‡:', [(d, names(s), t) for d, s, t in table if s and s[0][2] == '‡'],
          '| none:', [(d, t) for d, s, t in table if not s])
    print('half the lists or more:', [(d, s[0][0], s[0][1], t) for d, s, t in own if s[0][1] >= t / 2])
    print('one hymn alone:', len([1 for _d, s, _t in own if len(s) == 1]))
    lead = {}
    for d in DAYS:
        items = sorted(((len(w), h) for h, w in chief_h[d].items()), reverse=True)
        lead[d] = [h for n, h in items if n == items[0][0]], items[0][0], len(chief_w[d])
    print('the chief hymns of most lists are not among the hymns shown:')
    for d, shown, _t in table:
        if shown and lead[d][1] >= 3 and not set(lead[d][0]) & {h for h, _n, _m in shown}:
            print(f'   {d}: {lead[d]}, shown {names(shown)}')
    print('... are shown, but not first:', [(d, lead[d]) for d, s, _t in table
          if s and lead[d][1] >= 3 and s[0][0] not in lead[d][0] and set(lead[d][0]) & {h for h, _n, _m in s}])
    days = collections.defaultdict(list)
    for d, shown, _t in own:
        for h, _n, _m in shown: days[h].append(d)
    print('hymns shown on three days or more:', {h: ds for h, ds in days.items() if len(ds) >= 3})
    only = build(chief=True)[0]
    print('by the chief hymns alone,', sum(1 for _d, s, _t in only if s and not s[0][2]), 'days have a hymn over the line')
    compare('without the two books of new songs', table, build(exclude=GERMAN_SONGS)[0])
    compare('without Antwerp and Riga', table, build(exclude={'Antwerp (Andorff, 1567)', 'Riga church order (1592)'})[0])

if __name__ == '__main__':
    built = build(chief='--chief' in sys.argv)
    lines = markdown(built)
    if '--check' in sys.argv:
        book = book_rows()
        if lines == book:
            print(f'{len(lines)} rows; the table in the book is current')
        else:
            print(f'{len(lines)} rows made, {len(book)} in the book; they differ:')
            for line in [l for l in book if l not in lines]: print('  book:', line)
            for line in [l for l in lines if l not in book]: print('  made:', line)
            sys.exit(1)
    elif '--stats' in sys.argv:
        stats(built)
    else:
        print('\n'.join(lines))
