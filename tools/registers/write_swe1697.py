"""Write hymn_tables/Swedish_1695_Psalms_of_the_Day.csv: Then Swenska Psalm-Boken of 1695, in the printing of 1697 with
its music (Stockholm, Burchardi press; Gothenburg University Library, GUPEA 2077/62592; archive.org
koralpsalmboken-1697-swedish-gupea-2077-62592). Its "Evangelia och Epistler" print, for each Sunday and feast, the
collect, the Epistle, then the psalms (each by its opening words and its page in the book), then the Gospel. The psalms
are the rows: first_line as the list prints it, page as the list prints it, and number, the psalm's own number in the
book, read on that page.

Naming goes by the psalm's number, from swe1697_psalms.txt: the original that Lars Högmarck names in his Psalmopoeographia
(Stockholm, 1736), called what the lexicon, the Lutheran Hymn Index or another list calls it; a psalm born Swedish is named
by its own first line. pdf_page is the page of the scan's PDF (leaf n of the viewer + 1).

  python3 write_swe1697.py          check the page of every entry against the psalm that stands on it, write the CSV and
                                    run merge_hymnals.check() on it
  python3 write_swe1697.py days     each day and its psalms, by number"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import collections, csv, difflib, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import regkit as K
K.exclude_from('Swedish_1695_Psalms_of_the_Day')
CSV = 'Swedish_1695_Psalms_of_the_Day.csv'

DAYMAP = {
    'Första Söndagen i Adwentet': 'Advent 1', '2 Söndagen i Adwentet': 'Advent 2', '3 Söndagen i Adwentet': 'Advent 3',
    '4 Söndagen i Adwentet': 'Advent 4', 'Jule Dagh': 'Christmas', 'H. Stephani Dagh, II Dagh Juul': 'St Stephen (26 Dec)',
    'H. Johannis Evangelistæ Dagh, III Dagh Juul': 'St John the Evangelist (27 Dec)',
    'The Meenlösa Barns Dagh, IV Dagh Juul': 'Holy Innocents (28 Dec)', 'Näste Söndagen efter Juul': 'Sunday after Christmas',
    'Nyåhrs Dagh': 'New Year (Circumcision)', 'Näste Söndagen efter Nyåhrs Dagen': 'Sunday after New Year',
    'Trettonde-Dagen': 'Epiphany', 'Första Söndagen efter 13 Dagh': 'Epiphany 1', '2 Söndagen efter 13 Dagen': 'Epiphany 2',
    '3 Söndagen efter 13 Dagen': 'Epiphany 3', '4 Söndagen efter 13 Dagen': 'Epiphany 4',
    '5 Söndagen efter 13 Dagen': 'Epiphany 5', 'Söndagen Septuagesima': 'Septuagesima', 'Söndagen Sexagesima': 'Sexagesima',
    'Fastelags-Söndag': 'Quinquagesima (Estomihi)', 'Första Söndagen i Faston': 'Lent 1 (Invocavit)',
    'Andre Söndagen i Faston': 'Lent 2 (Reminiscere)', 'Tredie Söndagen i Faston': 'Lent 3 (Oculi)',
    'Midfasto Söndagh': 'Lent 4 (Laetare)', 'Femte Söndagen i Faston': 'Lent 5 (Judica)', 'Palm-Söndag': 'Palm Sunday',
    'Lång-Fredagh': 'Good Friday', 'Påska-Dagh': 'Easter', 'Annan dagh Påska': 'Easter Monday',
    'Tredie Dagh Påska': 'Easter Tuesday', 'Fierde Dagh Påska': 'Easter Wednesday',
    '1 Söndagen efter Påska': 'Easter 1 (Quasimodogeniti)', '2 Söndagen efter Påska': 'Easter 2 (Misericordias Domini)',
    '3 Söndagen efter Påska': 'Easter 3 (Jubilate)', '4 Söndagen efter Påska': 'Easter 4 (Cantate)',
    'Böne-Söndagh': 'Easter 5 (Rogate)', 'Christi Himmelsfärds-Dagh': 'Ascension',
    '6 Söndagen efter Påska': 'Sunday after Ascension (Exaudi)', 'Pinges-Dagh': 'Pentecost',
    'Annan Dagh Pingesd.': 'Pentecost Monday', 'Tredie Dagh Pingesd.': 'Pentecost Tuesday',
    'Fierde Dagh Pingesd.': 'Pentecost Wednesday', 'Helga Trefallighets Dagh': 'Trinity Sunday',
    'Om Christi Förklaring': 'Transfiguration', 'Then Hel. Andree Dagh': 'St Andrew (30 Nov)',
    'Then Hel. Thome Dagh': 'St Thomas (21 Dec)', 'Then Hel. Pauli omwändelse Dagh': 'Conversion of St Paul (25 Jan)',
    'Jungfru Marie Kyrckiogång eller Kyndermässo Dagh': 'Purification of Mary (2 Feb)',
    'Then H. Matthie dagh': 'St Matthias (24 Feb)', 'Jungfru Marie Bebodelse Dagh': 'Annunciation (25 March)',
    'Hel. Philippi och Jacobi Dagh': 'SS Philip and James (1 May)',
    'Then Hel. Johannis Döparens Dagh': 'St John the Baptist (24 June)',
    'Then Hel. Petri och Pauli Dagh': 'St Peter and St Paul (29 June)',
    'Jungf. Marie Besökelses Dagh': 'Visitation of Mary (2 July)', 'Then H. Jacobs Dagh': 'St James (25 July)',
    'Then Hel. Bartholomei Dagh': 'St Bartholomew (24 Aug)', 'Then Hel. Matthei Dagh': 'St Matthew (21 Sept)',
    'Then H. Michaelis Dagh': 'St Michael (29 Sept)', 'Then Hel. Simonis och Jude Dagh': 'SS Simon and Jude (28 Oct)',
    'All Helgona Dagh': 'All Saints (1 Nov)', 'Then Förste Bönedagh': 'Rogation days', 'Then andre Bönedagh': 'Rogation days'}
for _n in range(1, 28): DAYMAP[f'{_n} Söndagen efter Trinitatis'] = f'Trinity {_n}'
DAYNOTE = {
    'Näste Söndagen efter Nyåhrs Dagen': "The Gospel is Christ's baptism (Matt 3:13)",
    'Om Christi Förklaring': "Kept on the seventh Sunday after Trinity, whose own Epistle and Gospel (Rom 6:19, Mark 8:1) "
                             'stand just before it without psalms',
    'Then Förste Bönedagh': 'The first of the two prayer days (James 5:16, Luke 11:5)',
    'Then andre Bönedagh': 'The second of the two prayer days (Jer 14:7, Luke 18:1)'}

def psalms():
    """{number or 'Lit': dict of swe1697_psalms.txt's columns}"""
    cols = ['number', 'page', 'opening', 'kind', 'name', 'lang', 'conf', 'gloss', 'note']
    out = {}
    for l in open(os.path.join(HERE, 'swe1697_psalms.txt'), encoding='utf-8'):
        if l.startswith('#') or not l.strip(): continue
        v = l.rstrip('\n').split('|')
        if len(v) != len(cols): raise SystemExit(f'swe1697_psalms.txt: {len(v)} columns in {l!r}')
        p = dict(zip(cols, (x.strip() for x in v)))
        out['Lit' if p['number'] == 'Lit' else int(p['number'])] = p
    return out
PSALMS = psalms()

def _k(s):
    """a Swedish line folded, so that the list's spelling can be compared with the psalm's"""
    s = s.lower()
    for a, b in (('ß', 'ss'), ('w', 'v'), ('ä', 'a'), ('å', 'a'), ('ö', 'o'), ('j', 'i'), ('y', 'i'), ('ck', 'k'),
                 ('dh', 'd'), ('gh', 'g'), ('th', 't')): s = s.replace(a, b)
    return re.sub(r'i+', 'i', re.sub(r'[^a-z]', '', s))
def number_on(page, line):
    """the number of the psalm that stands on this page and opens so"""
    got = [(difflib.SequenceMatcher(None, _k(line), _k(p['opening'])[:len(_k(line))]).ratio(), n)
           for n, p in PSALMS.items() if p['page'] == page]
    best = max(got) if got else (0, None)
    if best[0] < .86: raise SystemExit(f'{line!r}: no psalm on p. {page} opens so ({best})')
    return best[1]

def rows():
    """K.write's ROWS, its ROWNOTE, and {(line, number): naming key}"""
    out, rownote, keys = [], {}, {}
    for l in open(os.path.join(HERE, 'swe1697_draft.txt'), encoding='utf-8'):
        if l.startswith('#') or not l.strip(): continue
        leaf, day, ps = (x.strip() for x in l.rstrip('\n').split('|', 2))
        for e in filter(None, (x.strip() for x in ps.split(' / '))):
            line, page = (x.strip() for x in e.rsplit('=', 1))
            notes, alt = [], re.search(r'\[(.+?)\] ', line)
            if alt:                               # two openings in braces, one above the other
                line = line.replace(alt.group(0), '')
                notes.append(f'The list prints "{alt.group(1)}" below the first words, as the other way to begin')
            n = number_on(page, line) if page else 'Lit'
            p = PSALMS[n]
            if p['note']: notes.append(p['note'])
            if notes: rownote[(day, line)] = '. '.join(notes)
            if page: keys[(line, n)] = f'#{n}'
            out.append((int(leaf) + 1, day, line, page, '', n if page else ''))
    return out, rownote, keys

def titles_in(name):
    """what a committed list calls its hymns"""
    with open(os.path.join(K.REPO, 'hymn_tables', name + '.csv'), encoding='utf-8') as f:
        return {r.get(c) for r in csv.DictReader(f) for c in ('first_line', 'original', 'same_as')}

def tables(keys):
    """K.write's naming tables, keyed '#number'; the Litany by its line"""
    LF, IX, SM, OR, LN, LANG, GL, PR = {}, {}, {}, {}, set(), {}, {}, set()
    for key in sorted(set(keys.values())) + ['Litanien']:
        p = PSALMS['Lit' if key == 'Litanien' else int(key[1:])]
        LANG[key], GL[key] = p['lang'], p['gloss']
        if p['conf'] == 'probable': PR.add(key)
        if p['kind'] == 'lex': LF[key] = p['name']
        elif p['kind'] == 'idx': IX[key] = p['name']
        elif p['kind'] == 'same':
            title, src = p['name'].rsplit(' @ ', 1); SM[key] = (title, K.why([src]))
            if title not in titles_in(src): raise SystemExit(f'{src} has no hymn called {title!r}')
        else:
            LN.add(key)
            if p['kind'] == 'orig' or p['kind'] == 'own': OR[key] = p['name']
            elif p['kind'] != 'none': raise SystemExit(f'what is {p["kind"]!r}?')
    return dict(LEX_FORCE=LF, IDX=IX, SAME=SM, ORIG=OR, LEX_NO=LN, LANG=LANG, GLOSS=GL, PROBABLE=PR)

def main():
    ROWS, ROWNOTE, keys = rows()
    unused = set(PSALMS) - {int(k[1:]) for k in keys.values()} - {'Lit'}
    if unused: raise SystemExit(f'psalms the list does not name: {sorted(unused)}')
    K.write(CSV, ROWS, DAYMAP, DAYNOTE=DAYNOTE, ROWNOTE=ROWNOTE, NUMKEY=keys, **tables(keys))

if __name__ == '__main__':
    if sys.argv[1:] == ['days']:
        by = collections.OrderedDict()
        for pg, day, line, page, rd, n in rows()[0]: by.setdefault(day, []).append(str(n) or 'Litany')
        for d, ns in by.items(): print(DAYMAP[d], '|', d, '|', ', '.join(ns))
    else:
        main()
        K.check(CSV, {'Easter Wednesday', 'Pentecost Wednesday'})
