# -*- coding: utf-8 -*-
"""English titles for the hymns of hymns.xlsx that have none from the lexicon (English_Titles.csv),
and the rules by which the workbook gives every hymn the English title it can.

A hymn's English title in the workbook is, in this order:
1. the lexicon's common_english (the Lutheran Hymn Index's title, else Matthew Carver's, lexicon.py);
2. this table's title for the hymn, as the workbook names it ("Hymn (comparable)"):
   - the title of its row in the Lutheran Hymn Index, named by a hymnal number on the row
     (index_ref, as in index_titles.py), where the index records the hymn's German, Danish or Latin
     original, or the Synod's Norwegian hymnal gives its text; where the number is one of *Liber
     Hymnorum* ('LH 108'), the title of that book's translation of the Latin, since the index
     puts some Latin songs on the row of their German version;
   - else the first line of Matthew Carver's translation on his blog Hymnoglypt
     (matthaeusglyptes.blogspot.com; url), in title case, from a survey of all its posts in
     December 2026. A row whose hymn is a hymn of the lexicon gives the lexicon its title instead
     (lexicon.CARVER), so that it reaches hymns.db and the book as the other Carver titles do;
   - else the first line of an English translation that another book names (source), mostly those
     that John Julian's Dictionary of Hymnology (1907) lists under the hymn's first line, the one
     in common use before the others, and else those of the database Tunes and Texts (John Hutchins,
     tunesandtexts.github.io);
3. the hymn's own title, where it is English: the title of a row of the index that an English hymnal
   prints, or the title an English-language witness gives it;
4. where an English-language witness names the hymn by its original (an Anglican hymnal's Latin
   hymn), the English first line that witness prints, in title case;
5. else the English title a source gives the hymn (the common_english of its rows: the Liliencron
   concordance's, a compilation's). A hymn of the lexicon that the lexicon gives no title takes only
   this, not rules 3 and 4.
A hymn with none of these keeps no English title: the literal gloss is in All prescriptions.

Hymn_Matches.csv names the hymns that are another hymn of the workbook in another language or
spelling (hymn, same_as): a Danish, Swedish, Polish, Latvian or other version of a German, Latin or
English hymn, a second spelling of one line, or a second English translation of one hymn. export_xlsx.load() gives such a row the other hymn's
name, and with it its English title; hymn_links.py writes both into hymns.db.

The tables give only certain and probable identifications: "certain", the same first line and the
same text; "probable", the same first line where another hymn of it could be meant, or a reworked
form of the text (each says which in its note).

    py hymn_tables/english_titles.py        check the table and count it
"""
import csv, os, re, sqlite3, collections
import index_titles, traditions

HERE = os.path.dirname(os.path.abspath(__file__))
CSV = os.path.join(HERE, 'English_Titles.csv')
MATCHES = os.path.join(HERE, 'Hymn_Matches.csv')
HOST = 'https://matthaeusglyptes.blogspot.com/'
NAMED = ('certain', 'probable')

# the Lutheran witnesses that name their hymns in English (the Anglican lists all do)
ENGLISH_LUTHERAN = {
 'Augustana Service Book and Hymnal, Supplement (2022)', 'Church Book (1868)', 'Common Service Book (1918)',
 'ELH chief hymns (Bethany Lutheran College)', 'Eckardt, The Lutheran Propers', 'Gehrke',
 'Handbook to The Lutheran Hymnal (1942)', 'Henkel, Church Hymn Book (1838)', 'Hymn of the Week (SBH, 1965)', 'Judisch', 'Krusemark, Even Year', 'Krusemark, Every Year',
 'Krusemark, Odd Year', 'Krusemark, Year A', 'Krusemark, Year B', 'Krusemark, Year C',
 'LCMS Synod selections (2016-17)', 'LCMS hymn suggestions (2024-25)', 'LSB Hymnal Committee', 'Lutheran Book of Worship (1978)',
 'Lutheran Service Book (2006)', 'Lutheran Worship (1982)', 'MC (private scheme)',
 'Ohio Synod Evangelical Lutheran Hymnal (1908)', 'Redeemer',
 'Reuning', 'SD (private scheme)', 'SELK hymnal', 'Stuckwisch (sword-in-hat list)',
 'Te Laudamus (2024)', 'The Lutheran Hymnary (1913)', 'Zion'}

def english_witness(witness):
    return traditions.tradition(witness) != 'Lutheran' or witness in ENGLISH_LUTHERAN

def entries():
    with open(CSV, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))

def _lh_title(number):
    """Liber Hymnorum's title for its translation number ('108'), in title case"""
    db = sqlite3.connect(index_titles.DB)
    row = db.execute("SELECT first_line FROM hymnary_index WHERE hymnal = 'LH' AND number = ?",
                     (number,)).fetchone()
    if not row:
        raise SystemExit(f'english_titles: LH {number} is not in the index')
    return index_titles.titlecase(row[0]).replace('’', "'")

def index_title(ref):
    """the English title that index_ref gives: Liber Hymnorum's for an LH number, else the row's"""
    code, number = ref.split(' ', 1)
    if code == 'LH':                        # the index may put the number on more than one row
        return _lh_title(number)
    return index_titles.title_of_row(index_titles.row(ref))

def check(es=None):
    es = entries() if es is None else es
    seen = set()
    for e in es:
        where = f"english_titles: {e['hymn']!r}"
        if not e['hymn'] or not e['english_title']:
            raise SystemExit(f'{where}: a row needs the hymn and its English title')
        if e['hymn'] in seen:
            raise SystemExit(f'{where}: the hymn is listed twice')
        seen.add(e['hymn'])
        if e['confidence'] not in NAMED:
            raise SystemExit(f'{where}: an identification that is not certain or probable')
        if sum(bool(e[k]) for k in ('index_ref', 'url', 'source')) != 1:
            raise SystemExit(f'{where}: give one of the index row, the Hymnoglypt post and the other source')
        if e['index_ref'] and e['english_title'] != index_title(e['index_ref']):
            raise SystemExit(f"{where}: {e['index_ref']} gives {index_title(e['index_ref'])!r}")
        if e['url'] and not (e['url'].startswith(HOST) and e['url'].endswith('.html')):
            raise SystemExit(f'{where}: not a post of Hymnoglypt')
    return es

_TITLES = _MATCHES = None
def titles():
    """hymn -> English title, from the table"""
    global _TITLES
    if _TITLES is None:
        _TITLES = {e['hymn']: e['english_title'] for e in check()}
    return _TITLES

def matches():
    """hymn -> the hymn of the workbook that it is in another language or spelling"""
    global _MATCHES
    if _MATCHES is None:
        with open(MATCHES, encoding='utf-8', newline='') as f:
            rows = list(csv.DictReader(f))
        _MATCHES = {e['hymn']: e['same_as'] for e in rows}
        for e in rows:
            where = f"english_titles: Hymn_Matches.csv {e['hymn']!r}"
            if not e['hymn'] or not e['same_as'] or e['confidence'] not in NAMED:
                raise SystemExit(f'{where}: a row needs the hymn, the hymn it is, and certain or probable')
            if e['same_as'] in _MATCHES:
                raise SystemExit(f'{where}: the hymn it is, is itself matched to another')
            if e['hymn'] in titles():
                raise SystemExit(f'{where}: English_Titles.csv names the hymn too')
        if len(_MATCHES) != len(rows):
            raise SystemExit('english_titles: Hymn_Matches.csv lists a hymn twice')
    return _MATCHES

def hymnoglypt():
    """hymn -> the title of Carver's translation on Hymnoglypt (for lexicon.CARVER)"""
    return {e['hymn']: e['english_title'] for e in check() if e['url']}

def _norm(s):
    return re.sub(r'[^\w]+', ' ', (s or '').casefold().replace('’', "'")).strip()

def from_first_line(line):
    """an English first line as a title: title case, without its closing punctuation"""
    t = re.sub(r'[\s,;:.!?—–-]+$', '', line.replace('’', "'").strip())
    t = index_titles.titlecase(t)
    return re.sub(r'([!?] )(\w)', lambda m: m.group(1) + m.group(2).upper(), t)

_ROWS = None
def _index_titles():
    """normalised titles of the index rows: (those that an English hymnal prints, those that only the
    German KELG, ELGBS and WELS'12, the Norwegian SSB'70 and SSB'03 or the Latin CL21 print)"""
    global _ROWS
    if _ROWS is None:
        db = sqlite3.connect(index_titles.DB)
        other = {'KELG', 'ELGBS', 'WELS12', 'SSB70', 'SSB03', 'CL21', 'master', 'alternate'}
        srcs = collections.defaultdict(set)
        for hid, src in db.execute('SELECT hymn_id, source FROM hymn_titles'):
            srcs[hid].add(src)
        # a row titled with an English translation found outside the index's hymnals (Other English
        # Title: kelg_english.csv's, other_english.csv's), as most of Carver's from Hymnoglypt are
        for (hid,) in db.execute('SELECT id FROM hymns WHERE other_english_title IS NOT NULL'):
            srcs[hid].add('other_english')
        en, not_en = set(), set()
        for hid, s in srcs.items():
            (en if s - other else not_en).add(_norm(index_titles.title_of_row(hid)))
        _ROWS = (en, not_en - en)
    return _ROWS

def fill(rows, lexicon_hymns=()):
    """give each row of export_xlsx.load() without an English title (eng) the hymn's English title
    by rules 3 and 4 above, else the English title (common_english) a row of the hymn gives it.
    A hymn of the lexicon without a title of its own takes only that last: rules 3 and 4 would give it
    an English compilation's rendering of its German first line, which is not a received title
    (HYMN_GUIDE.md)"""
    own, first, given = set(), collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter)
    english_rows, other_rows = _index_titles()
    for r in rows:
        # the English title a row gives the hymn (common_english), unless it is the German or Danish
        # title of an index row that no English hymnal prints
        if r['com'] and _norm(r['com']) != _norm(r['ident']) and _norm(r['com']) not in other_rows:
            given[r['ident']][r['com']] += 1
        if not english_witness(r['wit']):
            continue
        if _norm(r['ident']) in (_norm(r['orig']), _norm(r['com'])):
            own.add(r['ident'])                 # the witness's own English title
        elif r['orig']:
            first[r['ident']][r['orig']] += 1   # it names the hymn by the original it translates
    eng = {}
    for r in rows:
        i = r['ident']
        if r['eng'] or not i:
            continue
        if i not in eng:
            if i in lexicon_hymns:
                eng[i] = given[i].most_common(1)[0][0] if given.get(i) else ''
            elif i in own or _norm(i) in english_rows:
                eng[i] = i
            elif first.get(i):
                eng[i] = from_first_line(first[i].most_common(1)[0][0])
            elif given.get(i):
                eng[i] = given[i].most_common(1)[0][0]
            else:
                eng[i] = ''
        r['eng'] = eng[i]
    return rows

if __name__ == '__main__':
    es = check()
    n = collections.Counter('index' if e['index_ref'] else 'Hymnoglypt' if e['url'] else 'other' for e in es)
    c = collections.Counter(e['confidence'] for e in es)
    print(f"{len(es)} hymns: {n['index']} from the index, {n['Hymnoglypt']} from Hymnoglypt, {n['other']} from "
          f"other books; {c['certain']} certain, {c['probable']} probable")
    print(f'{len(matches())} hymns that are another hymn in another language or spelling')
