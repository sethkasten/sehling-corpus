# -*- coding: utf-8 -*-
"""Fold into hymns.db the hymns that hymnals and tables of the Church of England and the churches in
communion with it give for the Sundays and holy days, as transcribed in the CSVs of LISTS. They are
Anglican, not Lutheran: traditions.py flags them so, and appendix_8a.py does not count them. Run it after
merge_hymnals.py.

Each row gives the hymn as the book gives it: the day as printed, the use the table gives it where it
gives one (before the Gospel, at the offertory, ...), its number or page, its first line and author, the
day's label, and the hymn it is or translates where the lexicon or the Lutheran Hymn Index has it. A hymn
is named by the lexicon (a translation of one of its German or Latin hymns), else by the index's title
for its row (index_ref, a hymnal number on it), else by its original's title, else by the spelling of its
first line in another of the lists (named_as, where the lists print one text in several ways), else by its own
first line. An English hymn that is in the index is its row's hymn ('certain' when the first lines agree word
for word, 'probable' when they differ only in a word or two).
"""
import csv, os, re, sqlite3, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import index_rows, index_titles, lexicon, traditions
from resolve import resolve
from merge_sources import provenance

# (witness, CSV, how its rows were read, days new to the database)
LISTS = [
    ('Heber, Hymns for the Weekly Church Service (1827)', 'Heber_1827_Weekly_Hymns.csv',
     'its hymns for the Sundays and holy days', set()),
    ('Wordsworth, The Holy Year (1864)', 'Wordsworth_1864_Holy_Year.csv', 'its calendar of hymns',
     {'St Mark (25 April)', 'St Barnabas (11 June)', 'St Luke (18 Oct)'}),
    ('Quebec, Psalms and Hymns (1834)', 'Quebec_1834_Psalms_and_Hymns.csv', 'the hymns of its general index', set()),
    ('New Mitre Hymnal (1875)', 'New_Mitre_Hymnal_1875.csv', 'its arrangement of hymns for every Sunday', set()),
    ('Common Praise (1893)', 'Common_Praise_1893_Sunday_Hymns.csv', 'its hymns appropriate for particular Sundays', set()),
    ('English Hymnal (1906)', 'English_Hymnal_1906_Gospel_Hymns.csv', 'its hymns before the Gospel', set()),
    ('Layman, A Selection of Psalms and Hymns (1829)', 'Layman_1829_Morning_Hymns.csv',
     'its morning hymn of each Sunday and holy day', set()),
    ('Stretton, Church Hymns (1850)', 'Stretton_1850_Church_Hymns.csv',
     'its hymns for the Sundays and holy days',
     {'Holy Monday', 'Holy Tuesday', 'Holy Wednesday', 'St Mark (25 April)', 'St Barnabas (11 June)',
      'St Luke (18 Oct)'}),
    ('Douglas, Notes on the New Hymnal (1921-22)', 'Douglas_1921_22_Sequence_Hymns.csv',
     'his Sequence hymns for the Sundays and holy days',
     {'St Mark (25 April)', 'St Barnabas (11 June)', 'St Luke (18 Oct)'}),
    ('Lowrie, A Yearly Table of Hymns (1917)', 'Lowrie_1917_Yearly_Table_of_Hymns.csv',
     'its hymns for the church year, the morning hymn before the sermon',
     set()),
    ('Ken, Hymns for all the Festivals of the Year (1721)', 'Ken_1721_Festival_Hymns.csv',
     'his hymns for the Sundays and holy days',
     {'Holy Monday', 'Holy Tuesday', 'Holy Wednesday', 'St Mark (25 April)', 'St Barnabas (11 June)', 'St Luke (18 Oct)'}),
    ('Wither, The Hymnes and Songs of the Church (1623)', 'Wither_1623_Hymnes_and_Songs.csv',
     'its songs for the holy days',
     {'St Mark (25 April)', 'St Barnabas (11 June)', 'St Luke (18 Oct)', 'St George (23 April)', 'Ember weeks'}),
    ('Woodd, Select Psalms and Hymns, according to the Sundays and Holidays (1821)', 'Woodd_1821_Sunday_Hymns.csv',
     'its hymns for the Sundays and holy days',
     {'Holy Monday', 'Holy Tuesday', 'Holy Wednesday', 'St Mark (25 April)', 'St Barnabas (11 June)', 'St Luke (18 Oct)'}),
    ('The Hymnal 1940 (Episcopal Church)', 'Hymnal_1940_Sequence_Hymns.csv', 'its Liturgical Index, the Sequence hymns',
     {'Ember weeks', 'St Mark (25 April)', 'St Barnabas (11 June)', 'St Luke (18 Oct)'}),
    ('Book of Common Praise (1938)', 'Book_of_Common_Praise_1938_Sequence_Hymns.csv',
     'its table of hymns for the Sundays and holy days, the Sequence hymns', {'Ember weeks', 'Remembrance Day (11 Nov)'}),
    ('Songs of Praise (1931)', 'Songs_of_Praise_1931_Gospel_Hymns.csv',
     'its hymns arranged for Sundays, the Gospel hymn (G)', set()),
    ('Sarum Hymnal (1868)', 'Sarum_Hymnal_1868_Third_Collect_Hymns.csv', 'its Kalendar, the hymns after the third collect',
     {'Holy Monday', 'Holy Tuesday', 'Holy Wednesday', 'St Mark (25 April)', 'St Barnabas (11 June)', 'St Luke (18 Oct)'}),
    ("The Parish-Clerk's Guide (1709)", 'Parish_Clerks_Guide_1709_Feasts_and_Fasts.csv',
     'its psalms suited to the feasts and fasts',
     {'Restoration of Charles II (29 May)', 'Gunpowder Plot (5 Nov)', 'King Charles the Martyr (30 Jan)',
      'Fire of London (2 Sept)'}),
    ('Smart, Hymns for the Fasts and Festivals (1765)', 'Smart_1765_Fasts_and_Festivals.csv',
     'his hymns for the fasts and festivals',
     {'Restoration of Charles II (29 May)', 'Gunpowder Plot (5 Nov)', 'King Charles the Martyr (30 Jan)',
      'Accession of George III (25 Oct)', 'St Mark (25 April)', 'St Barnabas (11 June)', 'St Luke (18 Oct)'}),
    ('Romaine, An Essay on Psalmody (1775)', 'Romaine_1775_Psalms.csv', 'his psalms for every Sunday', set()),
    ('Drummond and Miller, Select Portions of the New Version (1798)', 'Drummond_Miller_1798_Morning_Psalms.csv',
     'its morning psalms',
     {'Restoration of Charles II (29 May)', 'Gunpowder Plot (5 Nov)', 'King Charles the Martyr (30 Jan)'}),
    ('Woodd, An Arrangement of Select Psalms and Hymns (1800)', 'Woodd_1800_Sunday_Hymns.csv',
     'its psalms and hymns for the Sundays and holy days', set()),
    ('Horne, A Manual of Parochial Psalmody (1829)', 'Horne_1829_Psalms_and_Hymns.csv',
     'its arrangement of psalms and hymns, by their places in the service', set()),
    ('Rorison, Hymns Adapted to the Church Services (1860)', 'Rorison_1860_Church_Services.csv',
     'its table of use throughout the year, by the places in the service', {"Saints' days (common)"}),
    ('Cotterill, A Selection of Psalms and Hymns (1829)', 'Cotterill_1829_Psalms_and_Hymns.csv',
     'its index of psalms and hymns by the Sundays',
     set()),
    ('Alford, Psalms and Hymns (1844)', 'Alford_1844_Psalms_and_Hymns.csv',
     'its table of contents, by the Sundays and holy days',
     {'St Mark (25 April)', 'St Barnabas (11 June)', 'St Luke (18 Oct)'}),
    ('Woodford, Hymns, arranged for the Sundays and Holy-days (1855)', 'Woodford_1855_Hymns.csv',
     'its table of hymns for the Sundays and holy days, morning and evening',
     {'Holy Monday', 'Holy Tuesday', 'Holy Wednesday', 'St Mark (25 April)', 'St Barnabas (11 June)', 'St Luke (18 Oct)', 'Ember weeks'}),
    ('A Church Hymn Book, by three clergymen (1855)', 'Church_Hymn_Book_1855.csv',
     'its hymns proper for Sundays and holy days',
     {'Holy Monday', 'Holy Tuesday', 'Holy Wednesday', 'Ember weeks'}),
    ('Darling, Hymns for the Church of England (1860)', 'Darling_1860_Hymns.csv',
     'its table of hymns for the Sundays and holy days',
     {'Holy Monday', 'Holy Tuesday', 'Holy Wednesday', 'St Mark (25 April)', 'St Barnabas (11 June)', 'St Luke (18 Oct)', 'Ember weeks'}),
    ('Carlyle, A Manual of Psalmody (1861)', 'Manual_of_Psalmody_1861.csv',
     'its calendar index, by the services of the day',
     {'Holy Monday', 'Holy Tuesday', 'Holy Wednesday', 'St Mark (25 April)', 'St Barnabas (11 June)', 'St Luke (18 Oct)', 'Ember weeks'}),
    ('A Church Hymn Book, Toronto (1863)', 'Toronto_1863_Church_Hymn_Book.csv',
     'its table of hymns for the Sundays and holy days, morning and evening',
     set()),
    ('Mercer, The Church Psalter and Hymn Book (1864)', 'Mercer_1864_Church_Psalter.csv',
     'its hymns proper for Sundays and holy days, morning and evening',
     set()),
    ('Green, A Book of Church Hymns (1865)', 'Green_1865_Church_Hymns.csv',
     'its hymns under their Sundays and holy days',
     {'Holy Monday', 'Holy Tuesday', 'Holy Wednesday', 'Ascension Eve', 'St Mark (25 April)', 'St Barnabas (11 June)', 'St Luke (18 Oct)', 'Ember weeks'}),
    ('Alford, The Year of Praise (1867)', 'Alford_1867_Year_of_Praise.csv',
     'its hymns under their Sundays and holy days',
     {'Holy Monday', 'Holy Tuesday', 'Holy Wednesday', 'St Mark (25 April)', 'St Barnabas (11 June)', 'St Luke (18 Oct)'}),
    ('The Hymnal Companion to the Book of Common Prayer (1877)', 'Hymnal_Companion_1877.csv',
     'its tables of hymns for the Sundays and holy days',
     {'Holy Monday', 'Holy Tuesday', 'Holy Wednesday', 'St Mark (25 April)', 'St Barnabas (11 June)', 'St Luke (18 Oct)', 'Ember weeks'}),
    ('Westminster Abbey Hymn-Book (1883)', 'Westminster_Abbey_Hymn_Book_1883.csv',
     'its hymns under their Sundays and holy days',
     {'Holy Monday', 'Holy Tuesday', 'Holy Wednesday', 'St Mark (25 April)', 'St Barnabas (11 June)', 'St Luke (18 Oct)', "Saints' days (common)", 'Ember weeks'}),
    ('Book of Common Praise (1908)', 'Book_of_Common_Praise_1908.csv',
     'its hymns for Sundays and holy days', set()),
    ('Living Church Annual, Table of Hymns (1914)', 'Living_Church_Annual_1914.csv',
     'its table of hymns for the church year, morning and evening', {'St Barnabas (11 June)'}),
    ('The 1662 Book of Common Prayer: International Edition (2021)', 'BCP_1662_International_Index.csv',
     'its liturgical index of hymns, the Epistles and Gospels', set()),
]
# of the lists that name several places in the service, the uses that the workbooks take (export_xlsx.load);
# hymns.db has them all
SERMON = 'Morning, before the sermon'
MORNING = ('Morning, first hymn', 'Morning, second hymn', 'Morning, third hymn')
WORKBOOK_USES = {
    'Horne, A Manual of Parochial Psalmody (1829)': (SERMON,),
    'Rorison, Hymns Adapted to the Church Services (1860)': (SERMON,),
    'Romaine, An Essay on Psalmody (1775)': ('Morning, first psalm', 'Morning, second psalm'),
    'Woodford, Hymns, arranged for the Sundays and Holy-days (1855)': MORNING + ('',),        # '': its hymn for Ember Week
    'Darling, Hymns for the Church of England (1860)': ('First hymn',),
    'Carlyle, A Manual of Psalmody (1861)': MORNING + ('',),                                  # '': its holy days' hymns
    'A Church Hymn Book, Toronto (1863)': MORNING,
    'Mercer, The Church Psalter and Hymn Book (1864)': MORNING,
    'Green, A Book of Church Hymns (1865)': ('Morning', ''),            # Advent's three are marked morning, any time, evening
    'Alford, The Year of Praise (1867)': ('First hymn, the Introit', ''),               # '': the days with one hymn
    'Book of Common Praise (1908)': ('',),                              # not those for solos or anthems of small choirs
    'Living Church Annual, Table of Hymns (1914)': MORNING + ('Morning, fourth hymn',),
}
WITNESSES = {w for w, _c, _v, _n in LISTS}
NAMED = ('certain', 'probable')

def entries(path):
    return list(csv.DictReader(open(os.path.join(HERE, path), encoding='utf-8')))

def source(witness, via, e):
    use = f'{e["use"]}, ' if e.get('use') else ''
    if e.get('issue'):          # a weekly's column: the hymn's number in the hymnal, the issue and its PDF page
        no = f'no. {e["number"]}, ' if e['number'] else ''
        return f'{witness} (via {via}; item {e["seq"]}, {use}{no}{e["issue"]}, PDF p. {e["pdf_page"]})'
    if e.get('image'):          # a table read from page images (Google Books), not a PDF: the book's page and the image
        return f'{witness} (via {via}; item {e["seq"]}, {use}no. {e["number"]}, p. {e["page"]}, {e["image"]})'
    if re.fullmatch(r'[IVXLC]*|[^A-Z].*', e['number']):          # Alford numbers his hymns of 1844 in Roman figures
        where = f'no. {e["number"]}' if e['number'] else f'p. {e["page"]}'
    else:                       # a psalm and its verses ("Ps. 51, v. 1"), not a hymn's number
        where = e['number'] + (f', p. {e["page"]}' if e['page'] else '')
    return f'{witness} (via {via}; item {e["seq"]}, {use}{where}, PDF p. {e["pdf_page"]})'

_BY_SOURCE = {}
def _entry(src):
    if not _BY_SOURCE:
        for w, path, via, _n in LISTS:
            for e in entries(path):
                _BY_SOURCE[source(w, via, e)] = e
    return _BY_SOURCE[src]

def canonical(src):
    """the lexicon's hymn of a row whose source is one of these lists', or None: export_xlsx.py then
    names it by name(src), else by its first line"""
    e = _entry(src)
    return e['lexicon'] if e['lexicon'] and e['confidence'] in NAMED else None

def name(src):
    """the index's title for the hymn's row, else the original's title, else the first line as another list
    spells it, or None"""
    e = _entry(src)
    if e['index_title']:
        return e['index_title']
    if e['original'] and e['confidence'] in NAMED:
        return e['original']
    return e.get('named_as') or None

def in_workbooks(src):
    """whether export_xlsx.py takes the row: of a list with several places in the service, only some"""
    uses = WORKBOOK_USES.get(src.split(' (via')[0])
    return uses is None or _entry(src)['use'] in uses

def check(witness, es, known, new_days):
    if traditions.tradition(witness) != 'Anglican':
        raise SystemExit(f'merge_anglican: {witness} is not flagged Anglican in traditions.py')
    names = {e[0] for e in lexicon.L} | set(lexicon.LATIN_EN)
    seen = set()
    for e in es:
        where = f'merge_anglican: {witness}, item {e["seq"]}'
        if e['seq'] in seen:
            raise SystemExit(f'{where}: the item number is not unique')
        seen.add(e['seq'])
        if e['day'] not in known and e['day'] not in new_days:
            raise SystemExit(f'{where}: no such day {e["day"]!r}')
        if not e['first_line']:
            raise SystemExit(f'{where}: no first line')
        if e['lexicon'] and e['lexicon'] not in names:
            raise SystemExit(f'{where}: {e["lexicon"]!r} is not in the lexicon')
        if (e['lexicon'] or e['index_ref'] or e['original']) and e['confidence'] not in NAMED:
            raise SystemExit(f'{where}: an identification that is not certain or probable names the hymn')
        if e['index_ref']:
            hid = index_titles.row(e['index_ref'])
            if e['index_title'] != index_titles.title_of_row(hid):
                raise SystemExit(f'{where}: the row of {e["index_ref"]} is not "{e["index_title"]}"')
            led = index_rows.hymn(hid)[0]
            if (led or '') != e['lexicon']:
                raise SystemExit(f'{where}: the row of {e["index_ref"]} is {led!r} in the lexicon')

def rows(known):
    out, loaded = [], []
    for w, path, via, new_days in LISTS:
        es = entries(path)
        check(w, es, known, new_days)
        out += [(e['day'], e['first_line'], e['first_line'], e['index_title'] or None, source(w, via, e))
                for e in es]
        loaded += [(w, e) for e in es]
    return out, loaded

def main():
    db = sqlite3.connect(os.path.join(HERE, '..', 'hymns.db'))
    c = db.cursor()
    for w in WITNESSES:
        if c.execute('SELECT 1 FROM hymn_prescriptions WHERE source LIKE ?', (w + ' (via%',)).fetchone():
            raise SystemExit('merge_anglican: hymns.db has these rows already; rebuild it first '
                             '(build_hymn_db.py and the merges before this one)')
    known = {o for (o,) in c.execute('SELECT DISTINCT occasion FROM hymn_prescriptions')}
    rs, loaded = rows(known)
    c.executemany('INSERT INTO hymn_prescriptions (occasion,original_title,literal_english,'
                  'common_english,source) VALUES (?,?,?,?,?)', rs)
    # what a book itself says of a day's psalm (Romaine's notes), by the row's source
    c.execute('CREATE TABLE IF NOT EXISTS comments (source TEXT PRIMARY KEY, comment TEXT NOT NULL)')
    c.executemany('INSERT INTO comments VALUES (?,?)',
                  [(r[4], e['comment']) for r, (_w, e) in zip(rs, loaded) if e.get('comment')])
    have = {t for (t,) in c.execute('SELECT canonical_title FROM hymns')}
    new = sorted({e['lexicon'] for _w, e in loaded if e['lexicon'] and e['confidence'] in NAMED} - have)
    for t in new:
        canon, lit, com, _alt, ok = resolve(t)
        assert ok and canon == t, t
        c.execute('INSERT INTO hymns VALUES (?,?,?,?)',
                  (t, lit, com, 'Latin' if t in lexicon.LATIN_EN else 'German'))
    c.executemany('INSERT INTO translation_candidates VALUES (?,?,?,?,?)', provenance(new))
    db.commit()
    for w, _path, _via, _n in LISTS:
        mine = [(r, e) for r, (ww, e) in zip(rs, loaded) if ww == w]
        named = [e for _r, e in mine if e['confidence'] in NAMED]
        print(f'{w:<44}: {len(mine)} on {len({r[0] for r, _e in mine})} occasions')
        print(f'  named by the lexicon  : {sum(1 for e in named if e["lexicon"])}')
        print(f'  by the index          : {sum(1 for e in named if e["index_ref"] and not e["lexicon"])}')
        print(f'  by the original       : {sum(1 for e in named if e["original"] and not e["index_ref"] and not e["lexicon"])}')
    print(f'  days new to the db    : {sorted({r[0] for r in rs} - known)}')
    print(f'  hymns new to the db   : {len(new)}  {new}')
    print(f'  total rows now        : {c.execute("SELECT COUNT(*) FROM hymn_prescriptions").fetchone()[0]}')
    db.close()

if __name__ == '__main__':
    main()
