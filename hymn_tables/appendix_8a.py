# -*- coding: utf-8 -*-
"""Make the table of Appendix 8.A of LITURGICAL_AND_ECCLESIASTICAL_LIFE.md from hymns.db.

The rules are those of §8.A.2. Only the old witnesses are counted, and of them not the lists in
other languages than German, the Finnish, the Slovak, the Czech, the Hungarian, the Danish and the Icelandic, nor
the two books of new songs on the Gospels, Laurenti's (1700) and the Wernigerode book (1755), and of the Hermannstadt
hymnal of 1770 only its Passion-sermon hymns of Maundy Thursday and Good Friday, nor the Ulm hymnal's (1739) list of
hymns that may be sung on each day (§8.A.1); one hymn is one row, with the identities of the Compare by day sheet
of hymns.xlsx; grouped entries are shared out; a season counts only for the feast at its head;
and a hymn is shown when it has at least three witnesses, three fifths of the leading hymn's and
a quarter of the day's. Like export_xlsx.py, it needs openpyxl.

    py hymn_tables/appendix_8a.py            print the table as Markdown
    py hymn_tables/appendix_8a.py --other-languages   the same, counting the Finnish, Slovak, Czech, Hungarian, Danish and Icelandic lists
    py hymn_tables/appendix_8a.py --check    compare it with the table in the book
    py hymn_tables/appendix_8a.py --stats    the figures that §8.A.4 quotes
"""
import collections, json, os, re, sqlite3, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import export_xlsx as X
import merge_eperjes, merge_finnish, merge_hymnals, merge_slovak, merge_zavorka, traditions
from editorial import EDITORIAL
from parse_thompson import WITNESS as _TW

BOOK = os.path.join(HERE, '..', 'LITURGICAL_AND_ECCLESIASTICAL_LIFE.md')

# the witnesses of 1800 onward, which the table leaves out (§8.A.1)
MODERN = {
 'Augustana Service Book and Hymnal, Supplement (2022)', 'Church Book (1868)', 'Church of Ingria calendar (2025-26)',
 'Eckardt, The Lutheran Propers', 'Elberfeld hymnal (1898)', 'Fiedler, Kancyonał (1880)',
 'Finnish Evankeliumikirja (2021)', 'Gehrke',
 'Heczko, Kancjonał (1914)', 'The Lutheran Hymnary (1913)',
 'Hymn of the Week (SBH, 1965)', 'Icelandic hymnal (1886)', 'Ingemann, Høimesse-Psalmer (1825)', 'Judisch',
 'Krusemark, Even Year', 'Krusemark, Every Year', 'Krusemark, Odd Year', 'Krusemark, Year A',
 'Krusemark, Year B', 'Krusemark, Year C', 'LCMS Synod selections (2016-17)',
 'LSB Hymnal Committee', 'Landstad, Kirkesalmebog (1903)', 'Latvian Lutheran Proprium (2006)',
 'Lutheran Book of Worship (1978)',
 'Lutheran Service Book (2006)', 'Lutheran Worship (1982)', 'MC (private scheme)',
 'Mecklenburg hymnal (1855)', 'Psalmebog for Kirke og Hjem (1905)', 'Redeemer', 'Reuning',
 'SD (private scheme)', 'SELK hymnal',
 'Stuckwisch (sword-in-hat list)', 'Te Laudamus (2024)', 'Zion'}
# the old lists in other languages than German: the Finnish church handbooks of 1614, 1629, 1669 and
# 1694, the Slovak lists of 1674 and c. 1674-1720, in Czech, and the Rubryka of Závorka's Czech
# hymnal (Prague, 1602-06), the Hungarian gradual of Eperjes (1635) and Bornemisza's Hungarian postil (1584),
# Jesperssøn's Danish gradual (1573),
# Guldberg's Danish hymnal (1778), Guðbrandur's Icelandic Vísnabók (1612) and the Icelandic Graduale (Hólar, 1594
# and 1607; Skálholt, 1691).
# The table is of the German orders and hymnals (§8.A.1); --other-languages and --stats show them counted
FINNISH, SLOVAK = set(merge_finnish.WITNESSES), set(merge_slovak.WITNESSES)
CZECH, HUNGARIAN = {merge_zavorka.WITNESS}, {merge_eperjes.WITNESS, merge_hymnals.BORNEMISZA}
DANISH = {merge_hymnals.JESPERSSON, merge_hymnals.GULDBERG}
ICELANDIC = {merge_hymnals.VISNABOK, *merge_hymnals.GRADUALE}
OTHER_LANGUAGES = FINNISH | SLOVAK | CZECH | HUNGARIAN | DANISH | ICELANDIC
# the old German books of new songs for the Sundays, which name none of the hymns the other witnesses choose among:
# Laurenti's "Evangelia melodica" (1700) and the Wernigerode "Betrachtungen der Sonn- und Festtäglichen Evangelien in
# Liedern" (1755). Not counted (§8.A.1)
NEW_SONGS = {merge_hymnals.LAURENTI, merge_hymnals.WERNIGERODE}
# witnesses counted only on some of their occasions: the Hermannstadt hymnal of 1770 for the Passion sermons of
# Maundy Thursday and Good Friday, not for its groups of the feasts and seasons or the weekday sermons of Lent (§8.A.1)
ONLY_ON = {merge_hymnals.HERMANNSTADT: {'Maundy Thursday', 'Good Friday'}}
# old German hymnals whose list for the Sundays and feasts offers hymns that may be sung on the day, beside the season's
# section of the book, without making one of them the day's hymn: Ulm 1739's "Anweisung der Gesänge" ("in der Kirchen
# oder zu Haus"). Not counted (§8.A.1)
NOT_A_DAYS_HYMN = {merge_hymnals.ULM}
# Appendix 8.A is frozen until it is redone at the end of the project: a witness loaded from here on goes in LATER and
# is not counted, whatever its date or language, so that the table stays as it is, and the appendix's text is not
# changed for it
LATER = {merge_hymnals.MARBURG, merge_hymnals.GOTHA, merge_hymnals.LEIPZIG, merge_hymnals.MITAU,
         merge_hymnals.LAUBAN, merge_hymnals.FRANKFURT_ODER,
         merge_hymnals.HERMAN, merge_hymnals.RINGWALDT, merge_hymnals.DRESDEN, merge_hymnals.MARBURG_1702, merge_hymnals.STRASSBURG,
         merge_hymnals.MEININGEN, merge_hymnals.LUENEBURG, merge_hymnals.REVAL, merge_hymnals.CRUGER,
         merge_hymnals.WAGNER, merge_hymnals.KINGO, merge_hymnals.DRESDEN_1726, merge_hymnals.NUERNBERG,
         merge_hymnals.ALTDORF, merge_hymnals.WEISSENFELS, merge_hymnals.GREIZ, merge_hymnals.GERA,
         merge_hymnals.NOERDLINGEN, merge_hymnals.HILDBURGHAUSEN, merge_hymnals.SCHWEINFURT, merge_hymnals.FRANKFURT_MAIN,
         merge_hymnals.SCHLEUSINGEN, merge_hymnals.STRIEGAU, merge_hymnals.NUERNBERG_1778,
         merge_hymnals.FREYLINGHAUSEN, merge_hymnals.COBURG, merge_hymnals.ALTENBURG, merge_hymnals.BRAUNSCHWEIG,
         merge_hymnals.BRIEG, merge_hymnals.SILESIA, merge_hymnals.CITHARA_1737, merge_hymnals.SWEDISH_1695,
         merge_hymnals.RIGA_1708, merge_hymnals.RIGA_1643, merge_hymnals.MANCELIUS,
         merge_hymnals.REVAL_1706, merge_hymnals.TALLINN, merge_hymnals.RIGA_1764, merge_hymnals.TARTU,
         merge_hymnals.COURLAND, merge_hymnals.HENKEL_1812, merge_hymnals.HENKEL_1838, merge_hymnals.DANISH_1855,
         merge_hymnals.LOEHE, merge_hymnals.OHIO, merge_hymnals.ALTENHAUSEN, merge_hymnals.KERN,
         merge_hymnals.NORWEGIAN_SYNOD, merge_hymnals.REUSS, merge_hymnals.GOERLITZ, merge_hymnals.MAGDEBURG,
         merge_hymnals.LUENEBURG_1800, merge_hymnals.SWEDISH_1819,
         merge_hymnals.OHIO_1908, merge_hymnals.COMMON_SERVICE, merge_hymnals.SWEDISH_1921, merge_hymnals.SWEDISH_1938,
         merge_hymnals.ELH, merge_hymnals.LCMS_2024, merge_hymnals.EKD}
# the lists of Thompson's dissertation that are not Sehling orders, which --stats sets aside
THOMPSON = {w for w, sehling in _TW.values() if not sehling}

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
# not itself a day of the table ("Advent", "Lent", "Trinity season", the Zweibrücken cycle) is
# not counted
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
 'Trinity 25-27': [LAST], 'Trinity 26 & 27': [LAST],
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
def build(exclude=(), count=()):
    """-> [(day, [(hymn, witnesses, assigned?)], witnesses of the day)], and the counts by day"""
    day_w = collections.defaultdict(set)
    day_h = collections.defaultdict(lambda: collections.defaultdict(set))
    if not _ROWS:
        # Hof's order (1592) was loaded in full after this appendix was frozen: here it keeps the rows it had, one hymn a day
        _ROWS.extend(r for r in X.load() if r['wit'] != merge_hymnals.HOF)
        with open(os.path.join(HERE, 'appendix_8a_hof_1592.json'), encoding='utf-8') as f:
            _ROWS.extend({'occ': occ, 'ident': ident, 'orig': orig, 'wit': merge_hymnals.HOF} for occ, ident, orig in json.load(f))
    for r in _ROWS:
        if (r['wit'] in MODERN or r['wit'] in NEW_SONGS or r['wit'] in NOT_A_DAYS_HYMN or r['wit'] in LATER
                or r['wit'] in exclude or GENERIC.match(r['ident'] or '')):
            continue
        if traditions.tradition(r['wit']) != 'Lutheran': continue     # an Anglican or Moravian list
        if r['wit'] in OTHER_LANGUAGES and r['wit'] not in count: continue
        if r['wit'] in ONLY_ON and r['occ'] not in ONLY_ON[r['wit']]: continue
        for d in days_of(r['occ']):
            day_w[d].add(r['wit'])
            day_h[d][r['ident']].add(r['wit'])
    assigned = collections.defaultdict(list)
    for occasion, hymn, _note in EDITORIAL:
        assigned[occasion].append(hymn)
    table = []
    for d in DAYS:
        total = len(day_w[d])
        items = sorted(((h, len(w)) for h, w in day_h[d].items()), key=lambda kv: (-kv[1], kv[0]))
        lead = items[0][1] if items else 0
        shown = [(h, n, False) for h, n in items if n >= 3 and n >= 0.6 * lead and n >= 0.25 * total]
        if not shown and d in assigned:
            shown = [(h, len(day_h[d].get(h, ())), True) for h in assigned[d]]
        table.append((d, shown, total))
    return table, day_h

def markdown(table):
    db = sqlite3.connect(X.DB)
    lex = {c: (lit, com) for c, lit, com in
           db.execute('SELECT canonical_title, literal_english, common_english FROM hymns')}
    carver = {c for (c,) in db.execute("SELECT canonical_title FROM translation_candidates "
                                       "WHERE chosen = 1 AND status LIKE '%matthew_carver%'")}
    out = []
    for d, shown, total in table:
        for i, (h, n, assigned) in enumerate(shown):
            lit, com = lex.get(h, (None, None))
            com = com + (' †' if h in carver else '') if com else '—'
            out.append(f"| {f'**{d}**' if i == 0 else ''} | *{h}* | {lit} | {com} | "
                       f"{n} of {total}{' ‡' if assigned else ''} |")
    return out

def book_rows():
    text = open(BOOK, encoding='utf-8').read()
    seg = text[text.index('#### <a id="s8-a-3"></a>'):text.index('#### <a id="s8-a-4"></a>')]
    return [l for l in seg.splitlines() if l.startswith('| ') and re.search(r' \d+ of \d+', l)]

def stats(table):
    chosen = [(d, shown, total) for d, shown, total in table if shown and not shown[0][2]]
    two_thirds = [d for d, shown, total in chosen if shown[0][1] >= 2 * total / 3]
    print(f'{len(two_thirds)} of the {len(chosen)} days the witnesses choose have a hymn with '
          f'two thirds of the day\'s witnesses')
    without, _ = build(exclude=THOMPSON)
    first = {d: shown[0][0] for d, shown, _t in table if shown and not shown[0][2]}
    first2 = {d: shown[0][0] if shown else None for d, shown, _t in without}
    print('without Thompson\'s lists, the leading hymn changes on:',
          [d for d in first if first[d] != first2[d]])
    a = {d: {h for h, _n, _e in shown} for d, shown, _t in table}
    b = {d: {h for h, _n, _e in shown} for d, shown, _t in without}
    changed = [(d, sorted(a[d] - b[d]), sorted(b[d] - a[d])) for d in a if a[d] != b[d]]
    print(f'and the hymns shown change on {len(changed)} days:')
    for d, lose, gain in changed:
        print(f'   {d}: loses {lose}, gains {gain}')
    for label, group in (('the Finnish handbooks', FINNISH), ('the Slovak lists', SLOVAK),
                         ('Závorka\'s hymnal', CZECH), ('the Eperjes gradual', {merge_eperjes.WITNESS}),
                         ('Bornemisza\'s postil', {merge_hymnals.BORNEMISZA}), ('the Hungarian books', HUNGARIAN),
                         ('the Danish books', DANISH), ('the Icelandic books', ICELANDIC),
                         ('all six', OTHER_LANGUAGES)):
        counted, _ = build(count=group)
        c = {d: (shown, total) for d, shown, total in counted}
        print(f'counting {label}:')
        for d, shown, total in table:
            s2, t2 = c[d]
            if [(h, e) for h, _n, e in shown] != [(h, e) for h, _n, e in s2]:
                print(f'   {d} ({total} -> {t2} witnesses): '
                      f'{[(h, n) for h, n, _e in shown]} -> {[(h, n) for h, n, _e in s2]}')

if __name__ == '__main__':
    table, _ = build(count=OTHER_LANGUAGES if '--other-languages' in sys.argv else ())
    rows = markdown(table)
    if '--check' in sys.argv:
        book = book_rows()
        if rows == book:
            print(f'{len(rows)} rows; the table in the book is current')
        else:
            print(f'{len(rows)} rows made, {len(book)} in the book; they differ:')
            for line in [l for l in book if l not in rows]: print('  book:', line)
            for line in [l for l in rows if l not in book]: print('  made:', line)
            sys.exit(1)
    elif '--stats' in sys.argv:
        stats(table)
    else:
        print('\n'.join(rows))
