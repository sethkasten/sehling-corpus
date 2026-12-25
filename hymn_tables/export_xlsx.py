# -*- coding: utf-8 -*-
"""Export hymns.db to an Excel workbook for comparing chief-hymn choices by day."""
import sqlite3, re, os, sys, unicodedata, collections
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bridge
import merge_elberfeld, merge_finnish, merge_hymnals, merge_ingemann, merge_ingria, merge_krusemark, merge_latvia
import merge_anglican, merge_lbw
import merge_sbh, merge_slovak, merge_tasbh, merge_te_laudamus, merge_zavorka
import merge_eperjes
import english_titles
from resolve import by_occasion
from editorial import EDITORIAL
import traditions

HERE = os.path.dirname(os.path.abspath(__file__))
DB  = os.path.join(HERE, '..', 'hymns.db')
OUT = os.path.join(HERE, '..', 'hymns.xlsx')

FONT = 'Arial'
HDR_FILL = PatternFill('solid', fgColor='1F3864')
HDR_FONT = Font(name=FONT, size=10, bold=True, color='FFFFFF')
BODY     = Font(name=FONT, size=10)
BOLD     = Font(name=FONT, size=10, bold=True)
TITLE    = Font(name=FONT, size=14, bold=True, color='1F3864')
ALT_FILL = PatternFill('solid', fgColor='F2F5FA')
THIN     = Side(style='thin', color='BFBFBF')

# ---- liturgical ordering ---------------------------------------------------
SEASON = ['Advent','Christmas Eve','Christmas','Sunday after Christmas',"New Year's Eve",'New Year',
          'Sunday after New Year','Epiphany','Baptism','Transfiguration','Septuagesima',
          'Sexagesima','Quinquagesima','Ash Wednesday','Lent','Passiontide','Palm Sunday',
          'Holy Week','Holy Monday','Holy Tuesday','Holy Wednesday','Maundy Thursday','Good Friday',
          'Holy Saturday','Easter Vigil','Easter',
          'Ascension','Sunday after Ascension','Pentecost Vigil','Pentecost','Trinity Sunday','Trinity']
# days placed after another: the last things (the Hermannstadt hymnal's) after Trinity 25-27, and the weekday Passion
# sermons of Lent (the same book's) after their Sunday
AFTER = {'The Last Sundays': ('Trinity 25-27', 1)}
for _sunday in ('Lent 1 (Invocavit)', 'Lent 2 (Reminiscere)', 'Lent 3 (Oculi)', 'Lent 4 (Laetare)', 'Lent 5 (Judica)'):
    _name = _sunday[_sunday.index('(') + 1:-1]
    AFTER[f'Monday of {_name}'] = (_sunday, 1)
    AFTER[f'Thursday of {_name}'] = (_sunday, 2)
def sort_key(occ):
    if occ in AFTER:
        base, k = AFTER[occ]
        b = sort_key(base)
        return b[:3] + (b[3] + '\x7f' + str(k),)
    week = re.fullmatch(r'(.*), (Wednesday|Friday)', occ)       # the weekday sermons (Hof's), after their Sunday or feast
    if week:
        b = sort_key(week[1])
        return b[:3] + (b[3] + '\x7f' + str(1 + (week[2] == 'Friday')),)
    for i, s in enumerate(SEASON):
        if occ == s or occ.startswith(s + ' '):
            m = re.search(r'(\d+)', occ[len(s):])
            return (0, i, int(m.group(1)) if m else 0, occ)
    return (1, 0, 0, occ)            # sanctoral and everything else, alphabetical

def norm(s):
    t = unicodedata.normalize('NFKD', (s or '').lower()).replace('’', "'")
    t = ''.join(c for c in t if not unicodedata.combining(c))
    # Latin, Greek and Cyrillic letters: a Greek or Russian title is not empty
    t = re.sub(r'[^a-z0-9 \u03b1-\u03c9\u0430-\u044f]', ' ', t)
    return re.sub(r'\s+', ' ', t).strip()

# the orders that name a song for every place of the service: the workbook takes the chief hymns alone (chief_hymns.py)
CHIEF_ONLY = {merge_hymnals.HOF, merge_hymnals.ZWEIBRUECKEN, merge_hymnals.HOHENLOHE, merge_hymnals.HEILBRONN, merge_hymnals.NOERDLINGEN_1579}

def load(everything=False):
    """One identity per hymn, so the same hymn cited in German, Latin or English
    -- or merely under a different capitalisation -- collapses to one row. everything: every
    row of hymns.db, those the workbook leaves out too, before chief_hymns.py has marked them."""
    db = sqlite3.connect(DB)
    canon = {}
    for printed, c, src in db.execute('SELECT printed_title, canonical_title, source FROM attestations'):
        canon[(norm(printed), src)] = c
    english = {}          # canonical -> received English title, for display
    for c, com in db.execute('SELECT canonical_title, common_english FROM hymns'):
        if com: english[c] = com
    rows, cache = [], {}
    marks = 'NULL, NULL' if everything else 'chief_hymn, chief_basis'
    for rowid, occ, orig, lit, com, src, chief, basis in db.execute(
            'SELECT id, occasion, original_title, literal_english, common_english, source, '
            f'{marks} FROM hymn_prescriptions'):
        wit = src.split(' (via')[0]
        if everything:
            pass
        elif wit in CHIEF_ONLY and not chief:
            continue
        elif wit == merge_hymnals.JESPERSSON and merge_hymnals._entry(src)['part'] not in JESPERSSON_PARTS:
            continue                        # of the Gradual's whole order, hymns.db's, only these parts
        elif wit == merge_hymnals.BORNEMISZA and merge_hymnals._entry(src)['kind'] not in merge_hymnals.BORNEMISZA_KINDS:
            continue                        # of the postil's songs, only the day's
        elif wit in merge_hymnals.WORKBOOK_PARTS and merge_hymnals._entry(src)['part'] not in merge_hymnals.WORKBOOK_PARTS[wit]:
            continue                        # of the places in the service, only the chief hymn's
        elif wit in merge_anglican.WORKBOOK_USES and not merge_anglican.in_workbooks(src):
            continue                        # of the places in the service, only the morning's before the sermon
        ident = canon.get((norm(orig), src))
        # Te Laudamus, LBW, the SBH's Hymn of the Week and Krusemark name their hymns by number, and the
        # Augustana Service Book and Hymnal's Supplement by the number of the same text in another hymnal:
        # by its row in the Lutheran Hymn Index. A row the lexicon lacks (ident None) is named by
        # the index's title for it (the common_english of TL's, LBW's and the SBH's rows), and is
        # not then taken for a lexicon hymn of a like title. The transcriptions of the Finnish
        # handbooks and the Slovak lists name their hymns in the same way: a hymn they leave
        # unnamed keeps its Finnish or Czech title, and one of the Finnish that the lexicon lacks takes
        # the title that the Swedish hymnal's list has for it. The Elberfeld hymnal's rows are named by the
        # lexicon, else by the index's title for the hymn's row, else by the German first line; the
        # Ingrian calendar's the same way, else by the original's title, else by the Russian first line;
        # the Latvian Proprium's the same way, else by the Latvian first line; Závorka's Rubryka's by the
        # lexicon, else by the original's title, else by the Czech title; Ingemann's hymns, none of
        # which the lexicon has, by their Danish first lines; the nineteenth-century Scandinavian
        # hymnals' as the Latvian Proprium's, else by their own first lines; the Anglican lists' the same way
        by_number, name = False, None
        if not ident and wit in merge_finnish.WITNESSES:
            ident, by_number = merge_finnish.canonical(src), True
            if not ident: name = merge_finnish.name(src)
        elif not ident and wit in merge_slovak.WITNESSES:
            ident, by_number = merge_slovak.canonical(src), True
        elif not ident and wit == merge_elberfeld.WITNESS:
            ident, by_number = merge_elberfeld.canonical(src), True
            if not ident: name = merge_elberfeld.index_title(src)
        elif not ident and wit == merge_ingria.WITNESS:
            ident, by_number = merge_ingria.canonical(src), True
            if not ident: name = merge_ingria.name(src)
        elif not ident and wit == merge_zavorka.WITNESS:
            ident, by_number = merge_zavorka.canonical(src), True
            if not ident: name = merge_zavorka.name(src)
        elif not ident and wit == merge_eperjes.WITNESS:
            ident, by_number = merge_eperjes.canonical(src), True
        elif not ident and wit == merge_tasbh.WITNESS:
            ident, by_number = merge_tasbh.canonical(src), True
        elif not ident and wit == merge_latvia.WITNESS:
            ident, by_number = merge_latvia.canonical(src), True
            if not ident: name = merge_latvia.name(src)
        elif not ident and wit == merge_ingemann.WITNESS:
            ident, by_number = merge_ingemann.canonical(src), True
        elif not ident and wit in merge_hymnals.WITNESSES:
            ident, by_number = merge_hymnals.canonical(src), True
            if not ident: name = merge_hymnals.name(src)
        elif not ident and wit in merge_anglican.WITNESSES:
            ident, by_number = merge_anglican.canonical(src), True
            if not ident: name = merge_anglican.name(src)
        elif not ident and src.startswith(merge_te_laudamus.WITNESS + ' (via'):
            ident, by_number = merge_te_laudamus.canonical(src), True
        elif not ident and src.startswith(merge_lbw.WITNESS + ' (via'):
            ident, by_number = merge_lbw.canonical(src), True
        elif not ident and src.startswith(merge_sbh.WITNESS + ' (via'):
            ident, by_number = merge_sbh.canonical(src), True
        elif not ident and merge_krusemark.COMPILATION in src:
            ident, how = merge_krusemark.canonical(src, orig)
            by_number = how is not None
            if by_number and not ident: name = merge_krusemark.index_title(src)
        if not ident and not by_number:
            key = (orig, com)
            if key not in cache:
                c, _l, _c, _how = bridge.identify(orig, com)
                if not c:                   # an English-only source: its title is English
                    c, _l, _c, _how = bridge.identify(None, orig)
                cache[key] = c
            ident = cache[key]
        if ident:                           # Luther's Easter vs Communion "Jesus Christus, unser Heiland"
            ident = by_occasion(ident, occ, orig)[0]
        if not ident:                       # unresolved: group on the normalised title
            ident = (name or com or orig or '').strip()
            ident = GROUPED.setdefault(norm(ident), ident)
        # fold known variant titles together; a number has named the hymn already
        for cand in ((ident,) if by_number and ident in english else (orig, com, ident)):
            a = ALIAS.get(bridge.keyify(cand or ''))
            if a: ident = a; break
        # the hymn's English title: the lexicon's, else English_Titles.csv's (the index's row for the
        # hymn's original, else Carver's translation on Hymnoglypt); the rest is english_titles.fill's
        rows.append({'id': rowid, 'chief': chief, 'basis': basis, 'occ': occ, 'orig': orig, 'lit': lit, 'com': com, 'src': src,
                     'wit': wit, 'ident': ident,
                     'eng': english.get(ident) or english_titles.titles().get(ident) or ''})
    if everything: return rows
    # else the hymn's own title where it is English, or the first line of an English witness that
    # names it by the original it translates, or the English title a source gives it (a hymn of the
    # lexicon that the lexicon gives none, only the last)
    lexicon_hymns = {c for (c,) in db.execute('SELECT canonical_title FROM hymns')}
    return english_titles.fill(rows, lexicon_hymns)

GROUPED = {}      # normalised title -> first surface form seen, so case/spacing collapse

# the parts of Jesperssøn's Gradual (1573) that the workbook, and Appendix 8.A, take: the Danish Alleluia
# of the country churches and the songs from the pulpit, before the text and after the sermon, with Good
# Friday's Nu bede wi, sung before the priest goes up to read the Passion
JESPERSSON_PARTS = ('Danish Alleluia', 'before the text', 'after the sermon', 'before the Passion')

# Variant English titles for one hymn that the German<->English bridge cannot link,
# because the received titles diverge too far ("Bless" vs "Praise thy Maker").
# Deliberately excluded: 'Veni creator Spiritus' vs 'Komm, Heiliger Geist, Herre Gott'
# and 'O Jesus Christ, Thy manger is' vs 'O Jesus Christ, all praise to Thee' --
# those are genuinely different hymns.
_ALIAS_SRC = {
 'Lord Jesus Christ, I call to Thee':        'Ich ruf zu dir, Herr Jesu Christ',
 'If God Were Not Upon Our Side':            'Wo Gott der Herr nicht bei uns hält',
 'My Soul, Now Bless Thy Maker':             'Nun lob, mein Seel, den Herren',
 'My Soul, Now Praise Thy Maker':            'Nun lob, mein Seel, den Herren',
 # Herrnschmidt's "Lobe den Herren, o meine Seele" (TLH 26, LSB 797), not Gramann's "Nun lob,
 # mein Seel": the Hymn of the Day table's title of it, cut short, and Krusemark's
 'Praise the Almighty, My Soul, Adore':      'Praise the Almighty, My Soul, Adore Him',
 'Praise the Almighty, my soul, adore Him!': 'Praise the Almighty, My Soul, Adore Him',
 # the Hymn of the Day table's titles of two hymns the lexicon lacks, which Krusemark's rows
 # take by the index's titles
 'Soul, Adorn Thyself with Gladness':       'Soul, Adorn Yourself with Gladness',
 'One Thing’s Needful, Lord This Treasure': "One Thing's Needful",
 'Our Father, who from heaven above':        'Vater unser im Himmelreich',
 'Our Father, Thou in Heaven Above':         'Vater unser im Himmelreich',
 'Why art thou cast down, my heart?':        'Warum betrübst du dich, mein Herz',
 'Lord, to You I make confession':           'Lord, to Thee I Make Confession',
 'O Lord Our God, Thy Holy Word':            'O Herre Gott, dein göttlich Wort',
 'O Lord God, Thy Divine Word':              'O Herre Gott, dein göttlich Wort',
 'Menschen kind merck eben':                 'Menschenkind, merk eben',
 'Jr lieben Christen frewdt euch nu':        'Ihr lieben Christen, freut euch nun',
 'O Lord, how shall I meet Thee':            'Wie soll ich dich empfangen',
 'We praise You, Jesus, at Your birth':      'Gelobet seist du, Jesu Christ',
 'We Praise Thee, Jesus, at Thy Birth':      'Gelobet seist du, Jesu Christ',
 'Weltlich ehr vnd zeitlich gut':            'Weltlich Ehr und zeitlich Gut',
 'By Adam\'s Fall Is All Forlorn':            'Durch Adams Fall ist ganz verderbt',
 'By Adam\'s fall man\'s frame entire':       'Durch Adams Fall ist ganz verderbt',
 'Te Deum laudamus':                         'Herr Gott, dich loben wir',
 # the Cithara Sanctorum's (1674) hymn for the 1st Sunday after Trinity, cut short in Ruščin's
 # table, which Závorka's Rubryka (1602-06) gives on the same Sunday in full
 'Slušiť na to každý č.':                    'Slušíť na to každý čas',
 # one Czech hymn in two spellings of the Slovak lists (Ruščin's table), which Heczko's Polish
 # hymnal has too: B III-107's longer line, and the Cithara's spelling of it on Trinity 22
 'Odvrať ó Bože hněv svůj':                  'Odvrať ó Bože, hněv',
 'Probuďmež se křestiané':                   'Probuďmež se křesťané',
 # Santeüil's hymn for the Purification, its Latin title cut short in Stretton's list, which the
 # Sarum Hymnal's index of translated hymns gives as "Templi sacratas pande"
 'Templi sacratas':                          'Templi sacratas pande',
 # the title that three modern lists give "O Gott, du frommer Gott" (LSB 696), near in English to "In God, My
 # Faithful God", which is "Auf meinen lieben Gott" (LSB 745)
 'O God, Thou Faithful God':                 'O Gott, du frommer Gott',
 # lines cut short in the registers of Lüneburg, Nördlingen, Meiningen, Freylinghausen and Frankfurt am Main, which
 # other lists give in full; each was read in its hymnal's text
 'Allein auf Gott setz':                     'Allein auf Gott setz dein Vertraun',
 'Wie lieblich sind':                        'Wie lieblich sind dort oben',
 'Wie lieblich sind dort oben':              'Wie lieblich sind dort oben',
 'Wach auff, wach auff du':                  'Wach auf, wach auf, du sichre Welt',
 "Wach auff! wach auff! du sich're Welt":    'Wach auf, wach auf, du sichre Welt',
 'Thu Rechnung, Rechnung':                   'Thu Rechnung, Rechnung will Gott ernstlich',
 'Thu Rechnung/ Rechnung will GOtt ernstlich': 'Thu Rechnung, Rechnung will Gott ernstlich',
 'Hertzl. thut mich erfreuen':               'Hertzlich thut mich erfreuen',
 "Der HErr sprach in sein'm":                'Der HErr sprach in seim höchsten thron',
 'Gudh är wår starckhet och':                'Gudh är wår starckhet och tilflycht',
 # a hymn on the Lord's Prayer whose stanzas open "Ach Vater unser Gott" (Lüneburg 1694, p. 405), not Pollio's, below
 'Ach Vater/unser':                          'Ach Vater, unser Gott',
 'Ach Vater, unser GOtt':                    'Ach Vater, unser Gott',
 # one hymn in the spellings of two lists, or twice in one
 'Ach Vater vnser der du bist im Himelreich': 'Ach Vater unser, der du bist im Himmelreich',
 'Ascendit Christus hodiè Alleluia':         'Ascendit Christus hodie',
 'Ascendit Christus hodie':                  'Ascendit Christus hodie',
 'Resonet in laudibus':                      'Resonet in laudibus',
 'O! menneske, vilt du betænke':             'O Mensch wollest bedencken',
 'Wohl auff/ ô Volck das GOtt erkohrn':      'Wohlauf, o Volk, das Gott erkohren',
 'Wohlauff/ ô Volck/ das GOtt erkohren':     'Wohlauf, o Volk, das Gott erkohren',
}
# keyed through the same normaliser the lookup uses, or nothing would ever match
ALIAS = {bridge.keyify(k): v for k, v in _ALIAS_SRC.items()}

def style_header(ws, ncols, row=1):
    for c in range(1, ncols + 1):
        cell = ws.cell(row=row, column=c)
        cell.fill, cell.font = HDR_FILL, HDR_FONT
        cell.alignment = Alignment(vertical='center', wrap_text=True)
    ws.row_dimensions[row].height = 30
    ws.freeze_panes = ws.cell(row=row + 1, column=2)

def main():
    rows = load()
    idents = {r['ident'] for r in rows}
    stale = sorted(h for h in english_titles.titles() if h not in idents)
    if stale:                       # the table must name hymns as the workbook names them
        raise SystemExit(f'export_xlsx: English_Titles.csv names hymns the workbook lacks: {stale}')
    occasions = sorted({r['occ'] for r in rows}, key=sort_key)
    witnesses = sorted({r['wit'] for r in rows})
    by_trad = collections.Counter(traditions.tradition(w) for w in witnesses)
    others = ''.join(f', {n} of them {t}' for t, n in sorted(by_trad.items()) if t != 'Lutheran')
    others = f' ({others[2:]})' if others else ''
    wb = Workbook()

    # ---------------- Read me ----------------
    ws = wb.active; ws.title = 'Read me'
    notes = [
        ('Sehling Corpus — chief hymn (Hauptlied) prescriptions', TITLE),
        ('', BODY),
        (f'{len(rows):,} prescriptions · {len(occasions)} occasions · {len(witnesses)} witnesses{others}', BOLD),
        ('Generated from hymns.db. Rebuild with hymn_tables/export_xlsx.py.', BODY),
        ('Counts are computed at export time, not by live formulas — re-run the exporter after changing the database.', BODY),
        ('', BODY),
        ('Sheets', BOLD),
        ('Compare by day — every hymn proposed for each day, with how many witnesses back it, and how many of them give it as '
         'the chief hymn. Start here.', BODY),
        ('Matrix — one row per day, one column per witness.', BODY),
        ('All prescriptions — the full table, one row per prescription (of Jesperssøn\'s Gradual, the two parts its '
         'entry below names, of Bornemisza\'s postil, the day\'s own songs, and of ten Anglican lists, the morning\'s '
         'psalms or hymns or the first hymn of the day, as their entry says), with autofilter.', BODY),
        ('Witnesses — who each witness is, which document they were read from, its church tradition, and how many chief hymns '
         'it has.', BODY),
        ('', BODY),
        ('Chief hymns', BOLD),
        ('All prescriptions, column Chief hymn, says whether a row gives the day its chief hymn, and the column Why by which of '
         'four rules. A: the list says so itself, by the place in the service (after the Epistle, the gradual, the sequence) or '
         'by name (the hymn of the day or of the week). B: the list gives most occasions one hymn (the median or the mode of its '
         'hymns to an occasion is 1, or their mean is under 1.5), so that all of them are chief hymns, unless a row is keyed '
         'for another place. C: the hymn is the only one that the list gives the occasion. D: the songs of the '
         'Wednesday and Friday sermon in the orders of Hof, Pfalz-Zweibrücken and Hohenlohe. Hof\'s have days of their own '
         '("Trinity 4, Wednesday"). A row that is not a chief hymn is one of several for its occasion, or is keyed for another '
         'place. hymn_tables/chief_hymns.py applies the rules.', BODY),
        ('', BODY),
        ('Two layers of evidence — do not flatten them', BOLD),
        ('Sehling rows are 16th-c. churches ORDERING what shall be sung.', BODY),
        ('Of five Sehling orders that key each song by its place in the service, this workbook takes the chief hymns alone: Hof '
         '1592 (after the Epistle, and the Wednesday and Friday sermon), Pfalz-Zweibrücken 1565 (the same), Hohenlohe 1596 '
         '(between the lesson and the sermon, and the Friday sermon), Nördlingen 1579 (its psalms after the Epistle, not its '
         'Latin Vespers) and Heilbronn 1543, which has none and so is not among the witnesses here. hymns.db has every row.', BODY),
        ('Hymnal and compilation rows are books RECORDING what was sung, sometimes a century later.', BODY),
        ('', BODY),
        ('Not every witness is Lutheran', BOLD),
        ('A few lists of the Church of England and the churches in communion with it, and of the Moravian Church, '
         'are loaded for comparison. They are flagged: the Witnesses sheet gives each witness\'s tradition, and '
         'Compare by day and the Matrix put [Anglican] or [Moravian] after the name. Count them apart from the '
         'Lutheran witnesses; Appendix 8.A of the book does not count them.', BODY),
        ('', BODY),
        ('Things that will bite you', BOLD),
        ('Counting is by WITNESS, not by document. Selnecker is attested by three compilations and counted once.', BODY),
        ('Grouped days exist: some sources give one entry for "Advent 3 & 4" or "Lent 1-3". These are separate rows from the single days.', BODY),
        ('The same hymn can appear under variant English titles ("Bless" vs "Praise thy Maker") and will not always group.', BODY),
        ('Krusemark: only his Hymn-of-the-Day entries are here, not his distribution or closing hymns. A hymn is '
         'identified by the number he gives it (LSB, TLH, WH) in the Lutheran Hymn Index.', BODY),
        ('Hymn of the Week (SBH, 1965): the Service Book and Hymnal\'s hymn of the week, one to each Sunday and festival, '
         'from the index of hymns on the sleeve of the American Lutheran Church\'s records "a Time for Singing", read in '
         'the order of the records (sides 1-6). A hymn is identified by its SBH number in the Lutheran Hymn Index.', BODY),
        ('Lutheran Book of Worship (1978): the starred hymns of its Hymns for the Church Year, its de tempore series, '
         'one witness. Its days, of the three-year lectionary, are placed on this sheet\'s days by their place in the '
         'church year (2 Easter = Quasimodogeniti, 2 Pentecost = Trinity 1, Christ the King = Trinity 27); the source '
         'gives LBW\'s day and the lectionary years (A, B, C) a hymn is starred for. A hymn is identified by its LBW '
         'number in the Lutheran Hymn Index.', BODY),
        ('Te Laudamus (2024): the chief hymns of its table, one witness. Its rows give TL\'s own titles; a hymn is '
         'identified by its TL number in the Lutheran Hymn Index.', BODY),
        ('Thompson: the chief hymns of four lists he transcribes in his dissertation (Antwerp 1567, Annaberg 1579, Eler 1588, '
         'Magdeburg 1632) are four witnesses. Krusemark\'s Thompson column, which tallies these lists with others, is not '
         'loaded, so they are not counted twice.', BODY),
        ('Finnish handbooks (1614, 1629, 1669, 1694): the gradual hymns of four Finnish church handbooks, sung between '
         'the Epistle and the Gospel, four witnesses. Their rows give the Finnish titles as printed, with a literal English '
         'gloss; a hymn is named by the German, Latin, Swedish or Danish hymn it translates where the transcription judges '
         'the identity certain or probable, and otherwise by its Finnish title. The Transfiguration takes the 7th Sunday after '
         'Trinity. They are old witnesses, but Appendix 8.A of the book, a table of the German orders and hymnals, '
         'does not count them.', BODY),
        ('Slovak lists (1674, c. 1674-1720): the hymns for the Sundays after Trinity of the register of the Cithara '
         'Sanctorum (Levoča, 1674) and of the manuscript hymnal B III-107, from Peter Ruščin\'s table of 2023, two '
         'witnesses. Their rows give the Czech titles as printed, with a literal English gloss, and name a hymn as the '
         'Finnish rows do. Appendix 8.A does not count them either.', BODY),
        ('Elberfeld hymnal (1898): the Liedertafel of the Gesangbuch für die Evangelisch-Lutherische Kirche (Elberfeld, '
         '1898), three hymn numbers against the Epistle and three against the Gospel of each of 77 Sundays and festivals, '
         'one witness. Its rows give the first lines as the book\'s register prints them, cut short, with a literal English '
         'gloss; a hymn is named by the lexicon, else by its row in the Lutheran Hymn Index (so that it is one hymn with '
         'the American lists\' rows of it), else by its first line. It is a modern witness, which Appendix 8.A does not '
         'count.', BODY),
        ('Church of Ingria calendar (2025-26): the hymns of the day of the liturgical calendar of the Russian Lutheran '
         'Church (Church of Ingria) for 2026, one witness: of each Sunday\'s and feast\'s line of hymn numbers, the third, '
         'sung between the Epistle and the Gospel, with its alternatives. Its rows give the Russian first lines of the '
         'church\'s hymnal, with a literal English gloss; a hymn is named by the lexicon, else by the index\'s row for its '
         'original, else by the original\'s title, else by its Russian first line. A modern witness.', BODY),
        ('Závorka, Písně chval božských (1602-06): the hymns of the High Mass that the Rubryka, the order for the year '
         'of Tobiáš Závorka Lipenský\'s Czech hymnal (Prague, 1602-06), gives for the Sundays and feasts, one witness: '
         'the sequence or the hymn in its place, the hymn after the Gospel and the hymn after the sermon, with their '
         'alternatives. Its rows give the Czech incipits in modern spelling, with a literal English gloss; a hymn is named '
         'by the lexicon, else by the Latin original\'s title where the book heads it with the Latin and the text is its '
         'translation, else by its Czech title. An old witness, which Appendix 8.A does not count, as it does not the '
         'Finnish and Slovak lists.', BODY),
        ('Eperjes Gradual (1635): the songs ("Cantiones") that the gradual of the Hungarian Lutheran congregation of '
         'Eperjes (Prešov), finished by its cantor Dániel Banszki on 9 October 1635, names at the end of the liturgy of '
         'each Sunday and feast, read in Ilona Ferenczi\'s edition (Musicalia Danubiana 9, Budapest, 1988): 48 days from '
         'Advent to the 25th Sunday after Trinity, one witness, with the songs written out in its feast chapters (on Advent, '
         'Christmas season, Passiontide, Easter season, Ascension and Pentecost). Its rows give the incipits as the edition prints them, '
         'the editor\'s completions in square brackets, with the song\'s title and a literal English gloss; a hymn is named '
         'by the lexicon where its original is certain or probable (Vom Himmel hoch, Ein feste Burg, Christ lag in Todesbanden; '
         'Vater unser im Himmelreich and Erbarm dich mein, as Bornemisza\'s hymnal of 1582 gives the songs of their first lines), '
         'else by its Hungarian title. '
         'An old witness, which Appendix 8.A does not count, as it does not the Finnish, Slovak and Czech lists.', BODY),
        ('Bornemisza, Prédikációk (1584): the songs that Péter Bornemisza\'s Hungarian postil, "Prédikációk egész '
         'esztendő által minden vasárnapra rendeltetett evangéliomból" (Detrekő, 1584), names in the section "Ezkorra '
         'való éneklésről" (of the singing for this time) of its first sermon for each Sunday and feast, Advent to the '
         '27th Sunday after Trinity, one witness. This workbook takes the day\'s own songs (293 rows on 69 days); hymns.db '
         'has besides the Creed songs, the song before the sermon ("Jer, mi kérjük a Szentlelket") and the register of '
         'songs for four kinds of trouble that the section of Epiphany 4 is. Its rows give the first words in modern '
         'spelling, completed from Bornemisza\'s hymnal of 1582 or the Eperjes Gradual, with a literal English gloss; a '
         'song is named by the German or Latin hymn where the hymnal\'s text of it shows that it is one (Vater unser im '
         'Himmelreich, Christ lag in Todesbanden, Erbarm dich mein, Conditor alme siderum, Veni sancte Spiritus, Ein feste '
         'Burg, Puer natus, Iam lucis orto sidere, Christus surrexit), else, where the Eperjes Gradual has the song, by '
         'the Gradual\'s title, so that the two group, else by its own first line. An old witness, which Appendix 8.A does '
         'not count, as it does not the Eperjes Gradual.', BODY),
        ('Augustana Service Book and Hymnal, Supplement (2022): the chief hymns of the Supplement of the hymnal of the '
         'Evangelical Lutheran Diocese of North America (ELDoNA), one witness, as a review of it lists them (A Fort Made of '
         'Books, Tacky Hymns 103, 2023): one hymn for each Sunday and feast of the one-year series, and for some saints\' '
         'days. Its rows give the first lines as the review gives them; a hymn is identified by the number of the same '
         'text in another hymnal (TLH 95) in the Lutheran Hymn Index, or, where the index lacks it, by the lexicon. A '
         'modern witness.', BODY),
        ('Latvian Lutheran Proprium (2006): the Sunday hymn ("Dziesma", sung before the Gospel) that the book of propers '
         'of the Lutheran churches of Latvia and of the Latvians abroad (Riga, 2006) gives on 28 days from Advent 1 to '
         'Trinity Sunday, one witness. Its rows give the Latvian first lines, with a literal English gloss; a hymn is named '
         'by the lexicon, else by the index\'s row for its original, where the first line shows the original certainly or '
         'probably, else by its Latvian first line. A modern witness.', BODY),
        ('Ingemann, Høimesse-Psalmer (1825): B. S. Ingemann\'s cycle of hymns for the High Mass of each Sunday and holy '
         'day of the Danish church year, 73 hymns, one witness. They are his own, none a translation, and each is named '
         'by its Danish first line, with a literal English gloss. A modern witness.', BODY),
        ('Icelandic hymnal (1886): the hymns on the Gospels (and Epistles) of the holy days that the Icelandic hymnal of '
         '1886 (Sálmabók til kirkju- og heimasöngs, sixth printing, 1899) lists in its table "Tilvísun til sálma", two or '
         'three for each day, one witness. Psalmebog for Kirke og Hjem (1905): the hymns that the Danish hymnal names for '
         'each Sunday and holy day under each of the two series of Gospels, one witness. Landstad, Kirkesalmebog (1903): '
         'the hymns that Landstad\'s hymnal (1869-70; the Minneapolis printing of 1903) prints for each Sunday and holy day '
         'under "Til Høimesse", one witness; what the scan of that printing lacks is read in the Bergen printing of 1899, '
         'the same book number for number. Heczko, Kancjonał (1914): the five hymns for the Gospel and five for the '
         'Epistle of each Sunday and holy day that the Polish Lutheran hymnal of Cieszyn (1865; the sixteenth edition, '
         '[1914?]) chooses in its table "Wybór pieśni", one witness. Their rows give the first lines, '
         'with a literal English gloss; a hymn is named by the lexicon, else by the index\'s row for its original, else by '
         'the original\'s title, where the text shows it certainly or probably, else by its own first line. Heczko\'s '
         'hymns from the Czech are named by the Czech first line as the Slovak lists or Závorka\'s Rubryka print it, '
         'where those lists have them, so that they group. Modern witnesses.', BODY),
        ('Guldberg, Psalme-Bog (1778): the hymns that the Danish hymnal of 1778 puts under the feasts and seasons in its '
         'second register, "Register over de Materier", from Advent to the Trinity, by first line and by the page of the '
         'book, one witness, on the season or feast. The book has no list for the Sundays. Its rows give the first lines '
         'with a literal English gloss, named as the other hymnals\' are. An old witness, which Appendix 8.A does not '
         'count, as it does not the other old lists in other languages than German.', BODY),
        ('Vopelius, Neu Leipziger Gesangbuch (1682): the hymns that the "Kirchen-Ordnung" at the head of the first register '
         'of the Leipzig hymnal of 1682 gives for each Sunday and feast of the Leipzig churches, Advent to the 27th Sunday '
         'after Trinity, with the feasts of Mary, St John the Baptist, St Michael and the Apostles, by first line and the page '
         'of the book, one witness; a list for two Sundays, or for Easter Day and the four Sundays after it, on each day, and '
         'its lists for Christmastide, Lent and the weeks after the Purification on the season. Each hymn is named by the '
         'lexicon, else by the Lutheran Hymn Index\'s row, else by another old list\'s spelling of it, else by its own first '
         'line. An old German witness, which Appendix 8.A counts.', BODY),
        ('Olearius, Evangelischer Lieder-Schatz (1705-07): the hymn on the Gospel of each Sunday and feast that Johann '
         'Christoph Olearius, deacon at Arnstadt, heads each section of his book (Jena, four volumes, 1705-07) with and '
         'treats at length, with a sermon outline, one to a day, one witness: Advent to the 27th Sunday after Trinity, with '
         'the second and third days of Christmas, Easter and Pentecost, New Year, Epiphany, the feasts of Mary, St John the '
         'Baptist, St Michael and the apostles, 75 hymns, by first line, volume and the page of the book. Each is named by '
         'the lexicon, else by the Lutheran Hymn Index\'s row, else by another list\'s spelling of it, else by its own first '
         'line. An old German witness, a scheme like Carpzov\'s, which Appendix 8.A counts.', BODY),
        ('Betrachtungen der Evangelien in Liedern (Wernigerode, 1755): the song on the Gospel of each Sunday and feast in '
         'the "Betrachtungen der Sonn- und Festtäglichen Evangelien in Liedern" (Wernigerode: Waisenhaus, 1755), which the '
         'Halle library\'s catalogue gives to Count Heinrich Ernst zu Stolberg-Wernigerode, one witness: Advent to the 27th '
         'Sunday after Trinity, with the feasts and saints\' days, one song to a day (two or three where a heading gives '
         'two or three Gospels, and a second on the second and third days of Christmas, kept as St Stephen\'s and St '
         'John\'s), 99 songs, by number, first line and the page of the book, with a literal English gloss; the CSV adds '
         'the Gospel and the tune each heading names. The songs were written for the book, and each is named by its own '
         'first line. An old German witness, but of new songs, which Appendix 8.A does not count.', BODY),
        ('Sartorius, Sonn- und Fest-Tägliche Andachten (1747): the hymns that the church music of Johann Sartorius, cantor '
         'at Hermannstadt in Transylvania, sings on each Sunday and feast (Hermannstadt, 1747), one witness: Advent to the '
         '27th Sunday after Trinity, with the apostles\' days, the feasts of Mary, St John the Baptist, St Michael and the '
         'second and third days of Christmas, Easter and Pentecost. Each piece sets Bible sayings and stanzas of the '
         'church\'s hymns; a row is one hymn on one day, by the first line of the first stanza sung and the page of the '
         'book, with the stanzas and the voices that sing them in the note: 128 rows on 80 days (Easter Day and the '
         'Visitation sing no hymn). Each hymn is named by the lexicon, else by the Lutheran Hymn Index\'s row, else by '
         'another list\'s spelling of it, else by its own first line. An old German witness, like Bach\'s usage at '
         'Leipzig, which Appendix 8.A counts.', BODY),
        ('Laurenti, Evangelia melodica (1700): the songs that Laurentius Laurenti, director of music at the cathedral of '
         'Bremen, wrote on the Gospel of each Sunday and feast (Bremen, 1700), one witness: Advent to the 27th Sunday '
         'after Trinity, with the feasts, two songs to a day (four on Christmas Day, one on Maundy Thursday and Good '
         'Friday), 148 songs on 74 days, and on Thanksgiving, which the book does not name, the song of thanks that '
         'closes it, by first line and the page of the book, with a literal English gloss. The songs '
         'were written for the book; those that later hymnals took up are named by the Lutheran Hymn Index\'s row or by '
         'the Elberfeld hymnal\'s spelling, the rest by their own first lines. An old German witness, but of new songs, '
         'which Appendix 8.A does not count.', BODY),
        ('Hermannstadt hymnal (1770): "Das vollständig vermehrte Herrmannstädtische Gesang-Buch" (Hermannstadt: Schardi, '
         '1770), arranged by the articles of faith, one witness in two parts. Its hymns under the headings of the feasts and '
         'seasons, as seasonal groups: Advent, Christmas season, New Year (with the hymns for the new year), Epiphany, '
         'Passiontide (with the Passion after Matthew and the chorales sung within it), Easter season, Ascension, Pentecost, '
         'Trinity Sunday (with the creeds), St Michael for the angels, Thanksgiving for the prayers for rain, sunshine and '
         'the harvest, and The Last Sundays for the last things; 207 rows. And its order of hymns for the Passion sermons of '
         'Lent, on the Monday and Thursday after each Sunday, Invocavit to Judica, and on Holy Monday, Maundy Thursday and '
         'Good Friday; 16 rows, three of them an alternative. By first line and the page of the book, with a literal '
         'English gloss; named by the lexicon, else by the Lutheran Hymn Index\'s row, else by another list\'s spelling, else '
         'by its own first line. An old German witness, which Appendix 8.A counts only for Maundy Thursday and Good Friday.',
         BODY),
        ('Ulm hymnal (1739): the "Ulmisches Kirchen-Gesang-Buch" (Ulm: Daniel Bartholomäi, 1739), its "Anweisung der '
         'Gesänge" on the Sunday and feast Gospels, "in church or at home": for each day the section of the book its list '
         'opens with (in the note), then two hymns, three on two days, one witness; by first line and the page of the book, '
         'with a literal English gloss; named by the lexicon, else by the Lutheran Hymn Index\'s row, else by another '
         'list\'s spelling, else by its own first line. An old German witness, which Appendix 8.A does not count.', BODY),
        ('Marburg hymnal (1750): the "Vollständiges Marburger Gesangbuch" (Marburg, 1750), its "Verzeichniß derer Psalmen '
         'und Gesänge, welche bey denen Sonn- und Festtags Evangelien und Episteln durchs gantze Jahr können gesungen '
         'werden": for each Sunday and feast two to nine hymns for the Gospel and one to four "Bey der Epistel" (at the '
         'Epistle); for Christmas, Maundy Thursday, Good Friday, Easter, Ascension, Pentecost and the saints\' days one '
         'list of two to four; beside the section of the book that some feasts open with (in the note); 417 rows, one '
         'witness; by first line and the page of the book, with a literal English '
         'gloss; named by the lexicon, else by the Lutheran Hymn Index\'s row, else by another list\'s spelling, else by its '
         'own first line. An old German witness, loaded after Appendix 8.A was frozen, which it does not count.', BODY),
        ('Gotha hymnal (1767): the "Geistliches neuvermehrtes Gothaisches Gesang-Buch" (Gotha, 1767), its "Verzeichnis, wie '
         'die Gesänge, so mit den gewöhnlichen Fest- und Sonntags-Evangelien und Episteln übereinstimmen, können gesungen '
         'werden": for each Sunday and feast the hymns the old Gotha hymnal gave it, the "Jesuslieder" that suit it and the '
         'day\'s song of the book\'s new appendix, most of them Erdmann Neumeister\'s, one to eleven a day; beside the section '
         'of the book that some days open with (in the note); 549 rows, one witness; by first line and the page of the book, '
         'with a literal English gloss; named by the lexicon, else by the Lutheran Hymn Index\'s row, else by another '
         'list\'s spelling or the book\'s index of first lines, else by its own first line. An old German witness, loaded '
         'after Appendix 8.A was frozen, which it does not count.', BODY),
        ('Leipzig hymnal (1767): "Das privilegirte Vollständige und vermehrte Leipziger Gesangbuch" (Leipzig, 1767), '
         'Vopelius\'s hymnal revised by Carl Gottlob Hofmann, its "Zweytes Register, auf die Sonntage gerichtet": for each '
         'Sunday and feast one to five hymns, named by their first words, cut short; Christmas, New Year, Epiphany, Maundy '
         'Thursday, Easter, Pentecost and the Reformation festival have only a section of the book, and so no row; beside '
         'the section of the book that some days open or end with (in the note); 247 rows, one witness; by first line and '
         'the page of the book, with a literal English gloss; named by the lexicon, else by the Lutheran Hymn Index\'s row, '
         'else by another list\'s spelling, else by its own first line. An old German witness, loaded after Appendix 8.A '
         'was frozen, which it does not count.', BODY),
        ('Mitau hymnal (1771): the "Mitauisches Gesangbuch", its Sunday songs "Auf die Evangelien und Episteln" (nos. '
         '144-296): for each Sunday and feast one to four songs on the Gospel and none to four on the Epistle, most of them '
         'new, each to an older hymn\'s tune; Maundy Thursday, St John the Baptist and the Visitation have only a section of '
         'the book, and so no row; 153 rows, one witness; by number, first line, tune and the page of the book, with a literal '
         'English gloss; named by the lexicon, else by the Lutheran Hymn Index\'s row, else by another list\'s spelling (the '
         'Gotha hymnal\'s appendix songs, which it sets on the same days), else by its own first line; an older hymn in an '
         'altered text is named as that hymn. An old German witness, loaded after Appendix 8.A was frozen, which it does not '
         'count.', BODY),
        ('Lauban hymnal (1795): the "Neues Laubanisches Gesang-Buch", its fourth register, "auf die Evangelia und Episteln '
         'an denen Sonn- und Festtagen": for each Sunday and feast the book\'s hymns on the Gospel (three to twelve) and on '
         'the Epistle (two to ten), and the hymns of the morning and vesper services of Maundy Thursday and Good Friday; '
         '981 rows, one witness; by number and first line, cut short as the register prints it, with a literal English '
         'gloss; named by the lexicon, else by the Lutheran Hymn Index\'s row, else by another list\'s spelling, else by '
         'the fullest of the register\'s forms of its first line, else by its own first line. An old German witness, '
         'loaded after Appendix 8.A was frozen, which it does not count.', BODY),
        ('Frankfurt an der Oder hymnal (1590): Andreas Eichorn\'s edition of "Geistliche Lieder D. M. Luth. Vnd anderer '
         'frommen Christen, nach ordnung der jarzeit", its "Register der Gesenge, so man auff die Sontage vnd Festage singen '
         'mag": for each Sunday and feast one to ten hymns, some days sharing a heading (this database\'s combined days); 185 '
         'rows, one witness; by first line and the book\'s leaf; named by the lexicon, else by the Lutheran Hymn Index\'s '
         'row, else by another list\'s spelling, else by its own first line. An old German witness, loaded after Appendix '
         '8.A was frozen, which it does not count.', BODY),
        ('Herman, Die Sontags Evangelia (1561): Nikolaus Herman\'s songs on the Gospels of the Sundays and feasts, "In '
         'Gesenge gefasset für Christliche Hausueter vnd jre Kinder" (Wittenberg, 1561), in Rudolf Wolkan\'s reprint (1895): '
         'one song on each Sunday\'s Gospel, Advent to the 27th Sunday after Trinity, songs for the feasts of Christ and of '
         'the saints, and more for Christmas, Easter, the Ascension and Pentecost; 94 rows, one witness; by Wolkan\'s '
         'number and the first line, with a literal English gloss; named by the lexicon, else by another list\'s '
         'spelling, else by its own first line (by its first two lines where the book has the first line twice). An old '
         'German witness, but a book of songs for the home, loaded after Appendix 8.A was frozen, which it does not '
         'count.', BODY),
        ('Ringwaldt, Die Evangelia (1582): Bartholomaeus Ringwaldt\'s songs on the Gospels, "Die Euangelia Auff alle Sontag '
         'vnd Fest / durchs gantze Jar" (Frankfurt an der Oder: Johan Eichorn, 1582): his own song on the Gospel of each '
         'Sunday, Advent to the 26th Sunday after Trinity, and of the feasts and saints\' days, with a prayer after it, and '
         'more songs for Christmas, the Supper, the Passion, Easter, the Ascension and weddings; 200 rows in hymns.db, one '
         'witness, of which this workbook takes the 91 Gospel songs, the 24 other songs and the three prayers that later '
         'books have as hymns; by first line, tune and the page of the scan, with a literal English gloss; named by its own '
         'first line (by its first two lines where another song begins like it), the three later hymns by the Lutheran Hymn '
         'Index\'s row or another list\'s spelling. An old German witness, but one poet\'s book of new songs, loaded after '
         'Appendix 8.A was frozen, which it does not count.', BODY),
        ('Dresden court chapel (c. 1650-80): the chorale after the Epistle, the de tempore hymn of the Saxon order, in '
         'the morning service at the Dresden court chapel, year by year, from the orders of worship in the court diaries '
         'of Elector Johann Georg II, as Mary E. Frandsen compiles them (JSCM Instrumenta 5): for each Sunday and feast '
         'the chorales sung there and the years that sang them; 141 rows on 79 days, one witness (its CSV keeps the '
         'chorales of the day\'s other places, the introit and before and after the sermon, which are not loaded); by '
         'Frandsen\'s incipit, with the years and the stanza; named by the lexicon, else by the Lutheran Hymn Index\'s '
         'row, else by another list\'s spelling. An old German witness, a record of what one chapel sang rather than a '
         'book\'s list, loaded after Appendix 8.A was frozen, which it does not count.', BODY),
        ('Marburg hymnal (1702): the "Marburger Gesangbüchlein", its "Register und Verzeichnus / was für Psalmen und '
         'Gesänge auf die Fest- und Sonntage / auch sonsten mögen gesungen werden": for each Sunday and feast one to five '
         'songs, with the songs its rubrics set on the great feasts after the Epistle and after the sermon, after the '
         'Passion sermons and at the prayer-day sermons; 144 rows on 58 days, one witness; by first line and the book\'s '
         'page, with a literal English gloss; named by the lexicon, else by the Lutheran Hymn Index\'s row, else by '
         'another list\'s spelling, else by a fuller form of its first line, else by its own first line. An old German '
         'witness, loaded after Appendix 8.A was frozen, which it does not count.', BODY),
        ('Strassburg hymnal (1616): the Strassburg "Kirchen-Gesangbuch" (Paul Ledertz, 1616), its "Register der '
         'Kirchengesäng / Psalmen vnd Geistlichen Liedern / so durchs gantze Jahr auff die Sontags vnd hohe Fests '
         'Evangelia / ohn gefehr gesungen werden mögen": for each Sunday and feast one to nine songs, some days sharing '
         'a heading (this database\'s combined days), its cross-references to the Christmas, Easter and Ascension songs '
         'expanded; 179 rows on 53 days, one witness; by first line and the book\'s page, with a literal English gloss; '
         'named by the lexicon, else by the Lutheran Hymn Index\'s row, else by another list\'s spelling, else by its own '
         'first line. An old German witness, loaded after Appendix 8.A was frozen, which it does not count.', BODY),
        ('Meiningen hymnal (1683): the "Geistliches neu-vermehrtes Gesang-Buch" (Meiningen: Niclaus Hassert, 1683), its '
         '"Register / Uber die Psalmen und Kirchen-Gesänge / welche mit den Evangelischen und Epistolischen Texten durch '
         'das gantze Jahr überein kommen": for each Sunday and feast the hymns on the Gospel and on the Epistle (the '
         'reading), a named stanza a row of its hymn, its references to another day\'s list expanded; 859 rows on 84 '
         'days, one witness; by first line and the book\'s page, the register\'s misprints corrected, with a literal '
         'English gloss; named by the lexicon, else by the Lutheran Hymn Index\'s row, else by another list\'s spelling, '
         'else by a fuller form of its first line, else by its own first line. An old German witness, loaded after '
         'Appendix 8.A was frozen, which it does not count.', BODY),
        ('Lüneburg hymnal (1694): the "Lüneburgisches GEsang-Buch" (Lüneburg: Johann Stern, 1694), the first of its '
         'registers, "Auff die Sonn- und Fest-Tage": for each Sunday and feast two to twenty hymns, some Sundays sharing a '
         'heading (this database\'s combined days); 540 rows on 61 days, one witness; by first line and the book\'s page, '
         'with a literal English gloss; named by the lexicon, else by the Lutheran Hymn Index\'s row, else by another '
         'list\'s spelling, else by the fuller form of its first line that the register gives for the same page, else by '
         'its own first line. An old German witness, loaded after Appendix 8.A was frozen, which it does not count.',
         BODY),
        ('Reval hymnal (1673): the "Neu Eestnisches Gesangbuch" (Reval: Adolph Simon, 1673), its "Son- und Fest-Tags '
         'Register": for the seasons of Advent and Lent, Easter, each Sunday and feast, the feasts of Mary, St Michael '
         'and the apostles\' days, the book\'s Estonian hymns, most by the first lines of their German originals, '
         'thirteen by their own Estonian ones (the book\'s German register naming the originals of most of these); the '
         'lower half of its first page is lost; 338 rows on 55 days, one witness; by first line and the book\'s page, '
         'with a literal English gloss; named by the lexicon, else by the Lutheran Hymn Index\'s row, else by another '
         'list\'s spelling, else by the original the German register gives, else by its own first line. An old witness, '
         'loaded after Appendix 8.A was frozen, which it does not count.', BODY),
        ('Crüger, Erneuertes Gesangbüchlein (1662): Johann Crüger\'s "Erneuertes Gesangbüchlein" (Frankfurt am Main: '
         'Christoph Wust, 1662), its "Fest- und Sonntags-Register der Gesänge / so mit den Fest- und Sonntäglichen '
         'Evangelien überein kommen": for each Sunday and feast one to six hymns (a day that only refers to a part of '
         'the book has none); 232 rows on 59 days, one witness; by first line and the book\'s page, with a literal '
         'English gloss; named by the lexicon, else by the Lutheran Hymn Index\'s row, else by another list\'s spelling, '
         'else by a fuller form of its first line, else by its own first line. An old German witness, loaded after '
         'Appendix 8.A was frozen, which it does not count.', BODY),
        ('Wagner hymnal (Leipzig, 1697): the third volume of "Andächtiger Seelen geistliches Brand- und Gantz-Opfer" (Leipzig: Andreas '
         'Zeidler, 1697), the set Bach used, its "Evangelien- und Epistel-Lieder": a new song on the Gospel of each '
         'Sunday and feast and, for most days, one on the Epistle or the Vesper lesson; 166 rows on 85 days, one '
         'witness; by first line and the book\'s page, with a literal English gloss; each song named by its own first '
         'line. An old German witness, loaded after Appendix 8.A was frozen, which it does not count.', BODY),
        ('Kingo, Den forordnede Kirke-Psalme-Bog (1699): Thomas Kingo\'s hymnal ordered for Denmark and Norway (1699), in the reprint of 1833 after the '
         'edition of 1778: for each Sunday and feast the hymn of the Høymesse sung at once after the Epistle, with '
         'its alternatives (the book also names the pulpit verse, the closing hymn and the Aftensang\'s hymns, which '
         'are in the CSV but not loaded); 92 rows on 76 days, one witness; by first line and the book\'s page, with a '
         'literal English gloss; named by the lexicon when it translates a hymn of it, else by the Lutheran Hymn '
         'Index\'s row, else by its own first line. An old witness, loaded after Appendix 8.A was frozen, which it '
         'does not count.', BODY),
        ('Dresden hymnal (1726): "Das Privilegirte Ordentliche und Vermehrte Dreßdnische Gesang-Buch" (Dresden and '
         'Leipzig, 1726), its second register, "Welches die Lieder anzeiget, die an ieden Sonn- und Fest-Tagen können '
         'gesungen werden": two to five songs for each Sunday and feast, with Holy Saturday, the Reformation feast, the '
         'council election and weddings (a day that only refers to a part of the book has none); 246 rows on 75 days, '
         'one witness; by first line and the book\'s page, with a literal English gloss; songs that one line names '
         'together by their pages are each a row, named from the book\'s first register; named by the lexicon, else by '
         'the Lutheran Hymn Index\'s row, else by another list\'s spelling, else by a fuller form of its first line, else '
         'by its own first line. An old German witness, loaded after Appendix 8.A was frozen, which it does not count.', BODY),
        ('Nürnberg hymnal (1713): "Singender Mund eines glaubigen Christen, Das ist: Vollständiges Gesang-Buch" '
         '(Nürnberg: Endter, 1713), its "Anweisung" of the songs on the Gospels to be sung before and after the sermon, '
         '"in der Kirch als zu Haus": two or three for each Sunday and feast, with the apostles\' days (a day that only '
         'refers to a part of the book has none); 216 rows on 76 days, one witness; by first line and the book\'s page, '
         'with a literal English gloss; named as the Dresden hymnal\'s songs are. An old German witness, loaded after '
         'Appendix 8.A was frozen, which it does not count.', BODY),
        ('Altdorf hymnal (1752): "Altdorffische neu-eingerichtete Lieder-Tafel oder vollständiges Gesang-Buch" (Altdorf: '
         'Meyer, 1752), its "Register / über die Sonn- und Fest-Tage des gantzen Jahrs": two or three songs for each '
         'Sunday and for three apostles\' days (the great feasts and the other saints\' days only refer to parts of the '
         'book); 145 rows on 54 days, one witness; by first line and the book\'s page, with a literal English gloss; '
         'named as the Dresden hymnal\'s songs are. An old German witness, loaded after Appendix 8.A was frozen, which '
         'it does not count.', BODY),
        ('Weißenfels hymnal (1750): "Weißenfelsisches Gesang-Buch" (Weißenfels: Richter, 1750), its registers of the '
         'songs on the Gospels of the Sundays and feasts and for the apostles\' days: three to five songs for each day, '
         'after the parts of the book it names, with the feast of the Baptism of Christ (kept at the early service of the '
         'Sunday after New Year) and the early service of Palm Sunday, on the Lord\'s Supper; 340 rows on 85 days, one '
         'witness; by first line and the book\'s column, with a literal English gloss; named as the Dresden hymnal\'s '
         'songs are. An old German witness, loaded after Appendix 8.A was frozen, which it does not count.', BODY),
        ('Greiz hymnal (1766): "Geistreiches Greizisches vermehrtes Gesang-Buch" (Greiz: Sieghart, 1766), its second '
         'register, "derer Lieder, so mit denen Sonn- und Festtags-Evangelien überein stimmen": one to six songs for each '
         'Sunday and feast (a day that only refers to parts of the book has none; Palm Sunday takes the songs of Advent 1 '
         'and Quinquagesima, to which it refers); 214 rows on 64 days, one witness; by first line and the book\'s page, '
         'with a literal English gloss; named as the Dresden hymnal\'s songs are. An old German witness, loaded after '
         'Appendix 8.A was frozen, which it does not count.', BODY),
        ('Gera hymnal (1725): "Geist-reiches neu-vermehrtes Gerauisches Gesang-Buch" (Gera: Winter, 1725; Johann '
         'Avenarius), its register of the songs "welche sich auf die Sonn- und Fest-Tags-Evangelia und Episteln '
         'schicken": one to four songs for each Sunday and feast, with the apostles\' days and the church dedication (a '
         'day that only refers to parts of the book has none); 156 rows on 75 days, one witness; by first line and the '
         'book\'s page, with a literal English gloss; named as the Dresden hymnal\'s songs are. An old German witness, '
         'loaded after Appendix 8.A was frozen, which it does not count.', BODY),
        ('Nördlingen hymnal (1746): "Nördlingisches Gesang-Buch: oder: Singendes Haus- und Kirchen-Paradieß" '
         '([Nördlingen]: Weysenhaus, 1746; first compiled by Daniel Haack), its register of the songs "so mit den Sonn- '
         'Fest- und Feyrtäglichen Evangelien und Episteln übereinkommen": about seven songs on the Gospel and seven on the'
         ' Epistle of each Sunday, Advent to the 26th after Trinity, and a list on the Gospel of each feast and apostles\''
         ' day; 910 rows on 77 days, one witness; by first line, reading and the book\'s page, with a literal English '
         'gloss; named as the Dresden hymnal\'s songs are. An old German witness, loaded after Appendix 8.A was frozen, '
         'which it does not count.', BODY),
        ('Hildburghausen hymnal (1761): "Hildburghäusisches Gesang-Buch" (Hildburghausen: Hanisch, 1761; edited by '
         'Siegmund Basch), its registers of the hymns that agree with the Gospels and Epistles of the Sundays and feasts, '
         'and of the feasts and apostles\' days: about ten hymns on the Gospel and on the Epistle of each Sunday, Advent '
         'to the 27th after Trinity (on most feast days the Gospel alone), with the church dedication, the Reformation '
         'feast and the harvest festival; 1,664 rows on 88 days, one witness; by first words, reading and the book\'s hymn'
         ' number, with a literal English gloss; named as the Dresden hymnal\'s songs are. An old German witness, loaded '
         'after Appendix 8.A was frozen, which it does not count.', BODY),
        ('Schweinfurt hymnal (1717): "Seelen-erquickendes Harpffen-Spiel: das ist: Schweinfurthisches neu-aufgelegtes '
         'Gesangbuch" (Schweinfurt: Morich, 1717), its second register, on the Sundays and feasts: a few songs on the '
         'Epistle and more on the Gospel of each Sunday and feast, Advent to the 27th Sunday after Trinity, with the '
         'apostles\' days and the church dedication, after the parts of the book it names; 628 rows on 79 days, one '
         'witness; by first line, reading and the book\'s page, with a literal English gloss; named as the Dresden '
         'hymnal\'s songs are. An old German witness, loaded after Appendix 8.A was frozen, which it does not count.', BODY),
        ('Frankfurt am Main hymnal (1748): "Franckfurtisches Kirchen-Gesang-Buch von 500 alten und neuen bewährten '
         'geistlichen Gesängen" (Frankfurt am Main: Möller and others, 1748), its register of the songs that suit the '
         'Gospels of the Sundays and feasts: six songs for each day (the great feasts refer only to parts of the book and '
         'have none); 335 rows on 56 days, one witness; by first line and the book\'s number and page, with a literal '
         'English gloss; named as the Dresden hymnal\'s songs are. An old German witness, loaded after Appendix 8.A was '
         'frozen, which it does not count.', BODY),
        ('Schleusingen hymnal (1768): "Geistliche Herzens-Music oder vermehrtes Schleusingisches Gesang-Buch" '
         '(Schleusingen: Müller, 1768), its register of the Sundays and feasts: one to six songs and single stanzas on the'
         ' Gospel and on the Epistle of each Sunday and feast, Advent to the 24th Sunday after Trinity, with the '
         'apostles\' and Marian days, after the parts of the book it names (a stanza is named as its hymn); 354 rows on 76'
         ' days, one witness; by first line, reading and the book\'s page, with a literal English gloss; named as the '
         'Dresden hymnal\'s songs are. An old German witness, loaded after Appendix 8.A was frozen, which it does not '
         'count.', BODY),
        ('Striegau hymnal (1749): "Herzens-Music oder Schlesisches Gesang-Buch" (Striegau, 1749), its register of the '
         'songs that may fitly be sung on the Sundays and feasts: one list of one to 22 songs for each day, not divided by'
         ' Gospel and Epistle, Advent to the 27th Sunday after Trinity, with the feasts and apostles\' days; 646 rows on '
         '83 days, one witness; by first line and the book\'s page, with a literal English gloss; named as the Dresden '
         'hymnal\'s songs are. An old German witness, loaded after Appendix 8.A was frozen, which it does not count.', BODY),
        ('Nürnberg hymnal (1778): "Nürnbergisches allgemeines Gesang-Buch zum öffentlichen und Privat-Gottesdienst in der '
         'Stadt und auf dem Lande" (Nürnberg: Endter, 1778; the reprint of 1784 has the same register), its register of '
         'the songs that agree with the chief teachings of the Gospels and Epistles of the Sundays and feasts: two to nine'
         ' songs on the Gospel and three to five on the Epistle of each Sunday and feast, Advent to the 27th Sunday after '
         'Trinity, with the apostles\' and Marian days; 526 rows on 79 days, one witness; by first line, reading and the '
         'book\'s page, with a literal English gloss; named as the Dresden hymnal\'s songs are. An old German witness, '
         'loaded after Appendix 8.A was frozen, which it does not count.', BODY),
        ('Freylinghausen hymnal (1705): "Geist-reiches Gesang-Buch, Den Kern Alter und Neuer Lieder ... in sich '
         'haltend" (Halle: Waysenhaus, 1705; compiled by Johann Anastasius Freylinghausen), its second register, of '
         'the songs that agree with the Gospels and Epistles of the Sundays and feasts: about seven songs on the '
         'Gospel and seven on the Epistle of each Sunday and feast, Advent to the 27th Sunday after Trinity, with '
         'the apostles\' and Marian days and the church dedication (a day that refers to another\'s list has its '
         'songs); 1,098 rows on 86 days, one witness; by first line, reading and the book\'s page, with a literal '
         'English gloss; named as the Dresden hymnal\'s songs are. An old German witness, loaded after Appendix 8.A '
         'was frozen, which it does not count.', BODY),
        ('Coburg hymnal (1763): "Coburgisches Gesang-Buch" (Coburg: Findeisen, 1763), its register of the songs and '
         'psalms that agree with the Gospels and Epistles of the Sundays and feasts: about seven songs on the Gospel'
         ' and five on the Epistle of each Sunday and feast, Advent to the 27th Sunday after Trinity, with the '
         'apostles\' and Marian days, their first lines cut short and read at their pages in the book, and the songs '
         'sung in the pulpit on 13 feasts; 918 rows on 85 days, one witness; by first line, reading and the book\'s '
         'page, with a literal English gloss; named as the Dresden hymnal\'s songs are. An old German witness, loaded'
         ' after Appendix 8.A was frozen, which it does not count.', BODY),
        ('Altenburg hymnal (1760): "Geistliches Neu-vermehrtes Altenburgisches Gesang- und Gebet-Buch" (Altenburg: '
         'Richter, 1760), its register of the songs on the Epistles and Gospels of the Sundays and feasts: about six'
         ' songs on the Epistle and eight on the Gospel of each Sunday and feast, Advent to the 27th Sunday after '
         'Trinity, with the Marian days, Michaelmas, the Reformation feast, one list for the apostles\' days, the '
         'church dedication and weddings, and single stanzas at the end of the day, named as their hymns; 1,158 rows'
         ' on 78 days, one witness; by first line, reading and the book\'s column, with a literal English gloss; '
         'named as the Dresden hymnal\'s songs are. An old German witness, loaded after Appendix 8.A was frozen, '
         'which it does not count.', BODY),
        ('Braunschweig hymnal (1754): "Vollständiges Braunschweigisches Gesang-Buch" (Braunschweig: Meyer, 1754), '
         'its second register, of the songs on the Gospels of the Sundays and feasts: one to ten songs on the Gospel'
         ' of each Sunday and feast, Advent to the 27th Sunday after Trinity, with the Marian days, St John the '
         'Baptist and Michaelmas, and a song for the harvest thanksgiving; 393 rows on 71 days, one witness; by '
         'first line, reading and the book\'s page, with a literal English gloss; named as the Dresden hymnal\'s songs'
         ' are. An old German witness, loaded after Appendix 8.A was frozen, which it does not count.', BODY),
        ('Brieg hymnal (1763): "Briegisches neu-auserlesen Evangelisches Gesang-Buch" (Brieg: Tramp, 1763), its '
         'second register, on the Sundays and feasts: one list of five to 18 songs for each Sunday and feast, Advent'
         ' to the 27th Sunday after Trinity, with the apostles\' and Marian days and weddings, not divided by Gospel '
         'and Epistle, with single stanzas at the end of the day, named as their hymns; 936 rows on 87 days, one '
         'witness; by first line and the book\'s page, with a literal English gloss; named as the Dresden hymnal\'s '
         'songs are. An old German witness, loaded after Appendix 8.A was frozen, which it does not count.', BODY),
        ('Silesian hymnal (1787): "Allgemeines und Vollständiges Evangelisches Gesang-Buch für die Königl. Preuß. '
         'Schlesis. Lande" (Breslau: Korn, 1787), its register of the songs on the Gospels and Epistles of the '
         'Sundays and feasts: songs and single stanzas (named as their hymns), about eight on the Gospel and three '
         'on the Epistle of each Sunday and feast, Advent to the 27th Sunday after Trinity, with the apostles\' and '
         'Marian days (most of them one list) and weddings; 879 rows on 87 days, one witness; by first line, reading'
         ' and the book\'s page, with a literal English gloss; named as the Dresden hymnal\'s songs are. An old German'
         ' witness, loaded after Appendix 8.A was frozen, which it does not count.', BODY),
        ('Cithara Sanctorum (Leipzig, 1737): Juraj Tranovský\'s Czech hymnal, the edition of Leipzig, 1737, its first'
         ' register, of the psalms, prayers and songs for the Gospels and Epistles of the Sundays and feasts: about '
         'four songs on the Gospel and three on the Epistle of each Sunday and feast of the whole year, Advent to '
         'the 27th Sunday after Trinity, with the apostles\' and Marian days and other saints\' days; 601 rows on 89 '
         'days, one witness; by first line (in Czech), reading and the hymnal\'s song number, with a literal English '
         'gloss; a song is named by the German or Latin song it translates, as the hymnal\'s register of its German '
         'songs gives it, else as the Levoča Cithara of 1674 names the same first line, else by its own first line. '
         'An old witness in Czech, loaded after Appendix 8.A was frozen, which it does not count.', BODY),
        ('Swedish hymnal (1695): "Then Swenska Psalm-Boken" of 1695, in the edition with the tunes printed at '
         'Stockholm in 1697, the psalms that its book of Epistles and Gospels sets between the two readings of each '
         'Sunday, feast and prayer day: two to four a day, commonly three, Advent to the 27th Sunday after Trinity, '
         'with the second to fourth days of the great feasts, the apostles\' and Marian days and the two prayer '
         'days; 256 rows on 87 days, one witness; by first line (in Swedish), psalm number and page, with a literal '
         'English gloss; a psalm is named by the German, Latin or Danish song it translates, as Högmarck\'s '
         '"Psalmopoeographia" (1736) and the texts tell it, else by its own first line. An old witness in Swedish, '
         'loaded after Appendix 8.A was frozen, which it does not count.', BODY),
        ('Riga church handbook (1708): "Hand-Buch, Worinnen verfasset ist, welcher gestalt Der Gottes-Dienst ... in '
         'unseren Schwedischen Versammlungen gehalten und verrichtet werden soll" (Riga: Nöller, 1708), the Swedish '
         'church\'s handbook in German for Livonia, its "Psalmen und Lobgesänge" to be sung after the Epistle, "or '
         'others": three to a Sunday or holy day, seven to ten to Christmas, Easter and Pentecost, sixteen for the '
         'general days of thanksgiving, fasting and prayer, Advent to the 27th Sunday after Trinity; 266 rows on 80 '
         'days, one witness; by first line and page, with a literal English gloss; named as the Dresden hymnal\'s songs are. '
         'An old German witness, loaded after Appendix 8.A was frozen, which it does not count.', BODY),
        ('Riga hymnal (1643): the "Vollständiges Rigisches Gesangbüchlein" (Riga: Gerhard Schröder, 1643), the city\'s German '
         'hymnal, its list of the songs that suit the Gospels of the feasts and Sundays: one to twelve to a day, beside the '
         'parts of the book that the day sings, Advent to the 27th Sunday after Trinity; 433 rows on 68 days, one witness; '
         'by first line and page, with a literal English gloss; named as the Dresden hymnal\'s songs are. An old German '
         'witness, loaded after Appendix 8.A was frozen, which it does not count.', BODY),
        ('Mancelius\'s Latvian hymnal (1643): "Lettische Geistliche Lieder vnd Psalmen" (Riga: Gerhard Schröder, 1643), by '
         'Georg Mancelius, court preacher of Courland: a shorter form of the Riga hymnal\'s list, one to eight songs to a '
         'day; 216 rows on 58 days, one witness; by the German title that stands over the Latvian song, and page, with a '
         'literal English gloss. An old witness for songs in Latvian, loaded after Appendix 8.A was frozen, which it does '
         'not count.', BODY),
        ('Reval hymnal (1706): the "Vollständiges Revalisches Gesang-Buch", the German hymnal of Reval (Tallinn), its second '
         'register, of songs on the Epistle and the Gospel: one to nineteen to a day, mostly eight or fewer, beside the parts '
         'of the book that the day calls for, Advent to the last Sundays after Trinity; 401 rows on 68 days, one witness; by '
         'first line, and page or number, with a literal English gloss; named as the Dresden hymnal\'s songs are. An old German '
         'witness, loaded after Appendix 8.A was frozen, which it does not count.', BODY),
        ('Tallinn hymnal (1721): "Eesti-Ma Kele Koddo- ning Kirko-Ramat" (Tallinn, 1721), the Estonian hymnal, its second '
         'register, of the songs for every Sunday and feast: one to seven to a day, commonly four or five, Advent to the 27th '
         'Sunday after Trinity; 318 rows on 71 days, one witness; by the Estonian first line and page, with a literal English '
         'gloss; a song is named by its German original, as the hymnal prints it over the song. An old witness for songs in '
         'Estonian, loaded after Appendix 8.A was frozen, which it does not count.', BODY),
        ('Riga hymnal (1764): "Latwiska Dseesmu Grahmata" (Riga: Frölich, 1764), the Latvian hymnal of Livonia, its register of '
         'the songs on the Gospels of the Sundays and feasts, in German and in Latvian: five to fifteen to a day, commonly eight '
         'to twelve, Advent to the 27th Sunday after Trinity; 742 rows on 74 days, one witness; by the German first line and '
         'page, with a literal English gloss. An old witness for songs in Latvian, loaded after Appendix 8.A was frozen, which '
         'it does not count.', BODY),
        ('Tartu hymnal (1783): "Tarto-Ma Kele Laulu-Ramat" (1783), the hymnal in the Estonian of Tartu (Dorpat), its register of '
         'the songs on the Gospel and on the Epistle of each holy day: one to seventeen to a day, commonly nine to thirteen, '
         'Advent to the 27th Sunday after Trinity; 808 rows on 74 days, one witness; by the Estonian first line and page, with a '
         'literal English gloss; a song is named by its German original. An old witness for songs in Estonian, loaded after '
         'Appendix 8.A was frozen, which it does not count.', BODY),
        ('Courland hymnal (1796): "Kursemmes jauna un pilniga Dseesmu-Grahmata" (Mitau: Steffenhagen, 1796), the Latvian hymnal '
         'of Courland, its register of the songs for the feasts and Sundays, at home and in church: three to fifteen to a day, '
         'Advent to the 27th Sunday after Trinity; 695 rows on 74 days, one witness; by the Latvian '
         'first line and page, with a literal English gloss; a song is named by its German original. An old witness for songs in '
         'Latvian, loaded after Appendix 8.A was frozen, which it does not count.', BODY),
        ('Guðbrandur, Vísnabók (1612): the psalm on the Gospel of each Sunday and feast, Advent to the 27th Sunday after '
         'Trinity, that the first part of Guðbrandur Þorláksson\'s book of spiritual verse (Hólar, 1612) gives, "Sunnudaga '
         'Guðspjöll í psálma snúin árið um kring", one to each day, one witness. Its rows give the first lines, with a '
         'literal English gloss and the tune the heading names; the psalms are Icelandic, and each is named by its own '
         'first line. An old witness, which Appendix 8.A does not count, as it does not the other old '
         'lists in other languages than German.', BODY),
        ('Graduale (Hólar, 1594), Graduale (Hólar, 1607), Graduale (Skálholt, 1691): the Icelandic Graduale, the Mass '
         'book with its chants and hymns that Guðbrandur Þorláksson issued at Hólar in 1594, its second edition (1607) and '
         'its sixth (Skálholt, 1691), three witnesses. For each Sunday and feast, the hymn the Mass in Icelandic sings for '
         'the Alleluia and its sequence, with the part in the source ("Alleluia hymn", "Sequence"), and the sequence of the '
         'Latin Mass where the book prints one ("Sequence (Latin Mass)"): the Alleluia hymn changes with the season, and '
         'the book\'s rules carry a season\'s hymns to its Sundays. Their rows give the Icelandic first lines, with a literal '
         'English gloss; a hymn is named by the lexicon, else by the Latin it translates, else by its own first line. Old '
         'witnesses, which Appendix 8.A does not count.', BODY),
        ('Riga church order (1592): the seventh edition (Riga, 1592) of Johann Briesmann\'s order of 1530 for Riga, with '
         'the Low German hymnal that grew with it until 1567, one witness: the songs its hymnal prints for Christmas '
         '("Gesenge vp Wynachten"), on the season, by first line and leaf; and, from its register, the hymns of the '
         'leaves this copy lacks (fols. 114-121) whose season is plain, Magnum nomen Domini on the Christmas season, '
         'Christ ist erstanden, Christ lag in Todesbanden and Jesus Christus "vp Ostern" on the Easter season, and Christ '
         'fuhr gen Himmel on the Ascension. The sequences of its Mass are its proper, not chief hymns, and are not '
         'loaded. From the order of 1530 that it reprints, on leaves this copy lacks, as Sehling prints it (5, p. 16): '
         'the German hymns its Mass names after the Alleluia, Fröhlich wolln wir Halleluja singen on the ordinary '
         'Sundays (as an example), Danksagen wir alle Gott at Christmas, Christ lag in Todesbanden at Easter and Komm, '
         'Gott Schöpfer at Pentecost. Each is named by the lexicon, else by its own first line. An old German witness, '
         'which Appendix 8.A counts.', BODY),
        ('Fiedler, Kancyonał (1880): the hymns that the Polish Lutheran hymnal of Prussian Silesia, in Robert '
         'Fiedler\'s revision (Brzeg, 1880; his preface of 1859), names by first line in its third register, "Rejestr '
         'Pieśni na Niedziele i Święta", for the Gospel and the Epistle of each Sunday and feast, by the page of the book, '
         'one witness; Easter Tuesday\'s "the same" on that day as Easter Monday\'s. Its references to sections and '
         'pages, and its hymns for ordinations, harvests, war and peace and the beginning and end of the service, are '
         'not loaded. Its rows give the first lines as the book\'s first register prints them, with a literal English '
         'gloss; a hymn is named by the lexicon, else by the index\'s row, by the German original that the book\'s '
         'register of hymns from the German gives, else as Heczko\'s Kancjonał names the same hymn, else by that German, '
         'else by its own first line. A modern witness.', BODY),
        ('Jesperssøn, Graduale (1573): of the Danish hymns that Niels Jesperssøn\'s Gradual for the Danish church '
         '(Copenhagen, 1573; facsimile of 1935) gives each Sunday and feast in its order of the Mass, this workbook takes '
         'two parts, one witness: the Danish Alleluia of the country churches (Epiphany 4 to Maundy Thursday, the '
         'Purification and the Visitation) and the songs from the pulpit, before the text and after the sermon (the '
         'Christmas songs until Candlemas, the Easter song until Exaudi, Pentecost, Good Friday and St Michael), with Good '
         'Friday\'s Nu bede wi before the Passion. hymns.db '
         'has the whole order, the Danish introit, the sequence, the offertory and the song after the blessing besides, '
         'on each day the book keeps a season\'s order. Its rows give the first lines with a literal English gloss, named '
         'by the lexicon, else by their own first lines. An old witness, which Appendix 8.A does not count, as it does '
         'not the other old lists in other languages than German.', BODY),
        ('The Lutheran Hymnary (1913): the hymns that the English hymnal of the Norwegian Lutheran synods in America '
         'prints under each Sunday and holy day of its section "The Church Year", one witness; its general hymns for '
         'Lent and Passion Week are on the season, Lent. Each is named by its own row of the Lutheran Hymn Index. A modern '
         'witness.', BODY),
        ('Church Book (1868): the General Council\'s "Church Book, for the Use of Evangelical Lutheran Congregations", in '
         'a printing of 1900 (copyright 1891): its "Table of Hymns for Sundays, Festivals, and other Occasions", several '
         'hymns to each day, ten to fifty, and no chief hymn among them, one witness. Its one list for Ash Wednesday and '
         'Lent is on "Ash Wednesday & Lent"; its Harvest Festival, Mission Services and Corner-stone Laying are days of '
         'their own. Each hymn is named by its row of the Lutheran Hymn Index, by its CBUELC number, the additional hymns of '
         'the enlarged book (589-650) included. A modern witness.', BODY),
        ('Henkel, Gesang-Buch (1812), Henkel, Church Hymn Book (1838), Psalmebog til Kirke- og Huus-Andagt (1855), '
         'Löhe, Episteln und Evangelien (1861), Ohio Synod hymnal (1870), Altenhausen (c. 1870), Kern, Siona (1885): '
         'seven Lutheran lists of the nineteenth century, seven witnesses: Paul Henkel\'s hymns on the Sunday Gospels '
         'in his German hymnal (New Market, Virginia) and on the Gospels and Epistles in his English one; the Danish '
         'hymnal\'s one psalm for the High Mass of each Sunday and feast; Löhe\'s hymns for the Epistle and the Gospel, '
         'drawn from old lists; the Ohio Synod\'s three hymns for each Epistle and each Gospel; the chief hymns of the '
         'village of Altenhausen, near Magdeburg; and the chief hymns that F. Kern of Altdorf proposed for the Gospel '
         'and the Epistle (hymns.db has the opening and closing hymns of the last two besides). By first line and '
         'number or page, with a literal English gloss; named by the lexicon, else by the index\'s row, else by another'
         ' list\'s spelling, else by the first line. Modern witnesses, loaded after Appendix 8.A was frozen, which it '
         'does not count.', BODY),
        ('Norwegian Synod Psalmebog (1870): the hymnal of the Synod for the Norwegian Evangelical Lutheran Church in '
         'America (read in the printing of Decorah, 1890), its register of the hymns for the Sundays and feasts, with '
         'weddings, burials, missions and other occasions; 439 rows on 77 days in hymns.db, one witness, of which this'
         ' workbook takes the 245 for the High Mass and the 72 on days without a service named, not the 122 for '
         'evensong; by number and first line (in Dano-Norwegian), with a literal English gloss; named by the lexicon, '
         'else by the index\'s row, else by another list\'s spelling. A modern witness, loaded after Appendix 8.A was '
         'frozen, which it does not count.', BODY),
        ('Reuß hymnal (1897), Görlitz hymnal (1807), Magdeburg hymnal (1817), Lüneburg hymnal (1800): four German '
         'hymnals of the nineteenth century, the last three older books reprinted, four witnesses, with many hymns for'
         ' the Gospel and many for the Epistle of each Sunday and feast: Reuß, elder line (20th edition, Greiz, 1897),'
         ' hymns and single stanzas (named as their hymns), 1,502 rows on 78 days; Görlitz (1807), 528 rows on 74 '
         'days; Magdeburg (Faber, 1817), 1,074 rows on 74 days; Lüneburg (12th edition, 1800), 1,518 rows on 72 days, '
         'first the hymns named with their openings, then others by number alone. By first line, reading and number '
         '(Magdeburg by page), with a literal English gloss; named by the lexicon, else by the index\'s row, else by '
         'another list\'s spelling, else by the first line. Loaded after Appendix 8.A was frozen, which does not count '
         'them.', BODY),
        ('Swedish Psalmbok (1819): Wallin\'s hymnal, "Svenska Psalm-Boken af år 1819", in an American printing '
         '(Chicago: Engberg-Holmberg, copyright 1884), its list of psalms suited to the High Mass texts of the church '
         'year: for each Sunday and feast the psalms for the old Gospel and for the lessons of two series of new '
         'texts, by number in ascending order, so that none is first; 4,367 rows on 70 days in hymns.db, one witness, '
         'of which this workbook takes the 1,729 for the old Gospel (Palm Sunday\'s old text is 1 Cor. 11), the lesson '
         'for which the other lists choose; by number and first line (in Swedish), with a literal English gloss; named'
         ' by the lexicon, else by the index\'s row, else by another list\'s spelling, else by the first line. A modern '
         'witness, loaded after Appendix 8.A was frozen, which it does not count.', BODY),
        ('Ohio Synod Evangelical Lutheran Hymnal (1908), Common Service Book (1918): two American hymnals in English, two '
         'witnesses, by number, first line and the index\'s row, each of which has every hymn. The Ohio Synod\'s gives five hymns '
         'for the Epistle and five for the Gospel of 58 days (581 rows; the number 593 on Trinity 12 is past the end of the '
         'book and is read as 493, the hymn on the healing of the deaf man). The Common Service Book\'s Table IX gives many '
         'hymns, and ranges of the book, to each of 68 Sundays and festivals (1,579 rows, the ranges hymn by hymn), in '
         'groups whose meaning it does not explain. Modern witnesses, which Appendix 8.A does not count.', BODY),
        ('Swedish Gospel book (1921), Swedish handbook proposal (1938): two Swedish witnesses. The Gospel book, "Evangelier '
         'och epistlar", read in the hymnal\'s printing of 1932, sets a hymn after each text of the High Mass, the old Gospel '
         'and two series of new texts: 273 rows on 74 days in hymns.db, of which this workbook takes the 103 for the old '
         'Gospel. The handbook committee\'s proposal (SOU 1938:2) gives each of 74 days an entrance hymn and a gradual hymn: '
         '149 rows in hymns.db, of which this workbook takes the 74 graduals. By number and first line (in Swedish), with a '
         'literal English gloss; named by the lexicon, else by the index\'s row, else by another list\'s spelling, else by '
         'the first line. Modern witnesses, which Appendix 8.A does not count.', BODY),
        ('ELH chief hymns (Bethany Lutheran College), Lutheran Service Book (2006), LCMS hymn suggestions (2024-25): three '
         'American lists of today, three witnesses, whose hymns are named by the index\'s rows. The Suggested Chief Hymns '
         'for the Evangelical Lutheran Hymnary, 70 rows on 66 days. The Hymn of the Day list of LCMS Worship for Lutheran '
         'Service Book: 226 rows on 148 days in hymns.db, of which this workbook takes the 128 for the one-year lectionary; '
         'it stands in place of the forty hymns that the Hymn of the Day table gives that book, and has them all. LCMS '
         'Worship\'s suggestions for the one-year lectionary of 2024-25: 400 rows on 68 days in hymns.db, by their places in '
         'the service, of which this workbook takes the 71 hymns of the day. Modern witnesses, which Appendix 8.A does not '
         'count.', BODY),
        ('EKD hymns of the week (2018): the two hymns of the week that the "Ordnung gottesdienstlicher Texte und Lieder" of '
         'the Evangelical Church in Germany (Lutheran, Reformed and United) gives each Sunday and holy day, one witness, '
         'read in the official gazette of the VELKD: 214 rows on 105 days, by number in the Evangelisches Gesangbuch, or '
         'in one of three newer song books, and first line, with a literal English gloss; named by the lexicon, else by the index\'s row, else '
         'by the original\'s title or the first line. A modern witness, which Appendix 8.A does not count.', BODY),
        ('Finnish Evankeliumikirja (2021): the hymns of the day ("Pv", päivän virsi) that the Gospel book of the '
         'Evangelical Lutheran Church of Finland recommends for each Sunday and holy day, two to five, by number in the '
         'hymnal of 1986, one witness. Its rows give the Finnish first lines, with a literal English gloss; a hymn is '
         'named by the lexicon, else by the index\'s row for its original, else by the original\'s title, as the '
         'church\'s own account of each hymn (virsikirja.fi) gives the original, else by its Finnish first line. A '
         'modern witness.', BODY),
        ('Anglican lists, for comparison (flagged [Anglican]): Heber\'s Hymns for the weekly church service of the '
         'year (1827), his hymns for each Sunday and holy day; the morning hymn of each Sunday and holy day of A '
         'Selection of Psalms and Hymns, by a Layman (1829); the hymn of each Sunday and festival of the Quebec Selection '
         'of Psalms and Hymns (1834); the hymns of each Sunday and holy day of Stretton\'s Church Hymns (1850); the '
         'hymns of the calendar of Wordsworth\'s The Holy Year (1864); the four or '
         'more hymns of each Sunday of the New Mitre Hymnal (1875); the seven hymns that Common Praise (twelfth edition, 1893) finds '
         'appropriate for each Sunday; the English Hymnal (1906), the first hymn of the Holy Communion of each day, sung before the '
         'Gospel; the songs of George Wither\'s "Hymnes and Songs of the Church" (1623) for the feasts and saints\' days, '
         'Rogation week, St George\'s day and the Ember weeks, one to each (two at Christmas), its song for every Sunday '
         'and those for other occasions left out; '
         'the poems of Thomas Ken\'s "Hymns for all the Festivals of the Year" (1721), one to each Sunday and holy day, '
         'as the edition of 1868 ("Bishop Ken\'s Christian Year") prints them, devotional verse rather than hymns for singing; '
         'the hymns that Basil Woodd\'s "Select Psalms and Hymns, according to the Sundays, Holidays, &c." (the second part of '
         'his New Metrical Version of the Psalms, 1821; first printed 1794) gives each Sunday and holy day, one to six, '
         'without the psalms of his metrical psalter that it names for the day; '
         'the morning hymn before the sermon in Walter Lowrie\'s "Yearly Table of Hymns" in The Living Church Annual '
         'for 1917, by number in the Episcopal Hymnal of 1892; the Sequence hymns, sung between the Epistle and the Gospel, '
         'of the "Notes on the New Hymnal" that Winfred Douglas wrote for The Living Church (1921-22), by number in the '
         'Episcopal Hymnal of 1916; and the Sequence hymn of each Sunday and holy day in the Liturgical Index of The Hymnal '
         '1940 of the Episcopal Church, by number, with Hymnary.org\'s first line; and the Sequence hymn that the table of the '
         'Canadian Book of Common Praise (1938) gives each Sunday and holy day, by number, with a second number in a cell too; '
         'and the hymn that Songs of Praise (enlarged edition, 1931) marks (G), for the Gospel, under the Communion of each '
         'Sunday, the great days marking none; and the hymn or hymns that the Kalendar of the Sarum Hymnal (1868) gives '
         'each Sunday and holy day "After Third Collect", at Morning Prayer, those its preface calls "more especially '
         'suited to the teaching of the Epistle and Gospel", by number, with Hymnary.org\'s first line; '
         'the psalms of the Old Version that "The Parish-Clerk\'s Guide" (1709) finds suited to the great feasts and fasts and '
         'the state days, one to nine to each; Christopher Smart\'s thirty-five "Hymns and Spiritual Songs for the Fasts and '
         'Festivals of the Church of England" (1765), one to a day (two on 1 January), poems like Ken\'s; the two morning '
         'psalms of each Sunday and chief holy day in William Romaine\'s "Essay on Psalmody" (1775), the Old Version altered '
         '(the afternoon psalm, and his notes on the psalms, are in hymns.db); the two morning psalms of each Sunday in '
         'Drummond and Miller\'s "Select Portions of the New Version of Psalms" (tenth edition, 1798; first 1790), with the one '
         'psalm of each of five holy days and state days; the psalms and hymns of the "Arrangement" of Basil Woodd\'s edition of '
         '1800, one to four to a day, chosen anew in his edition of 1821, which is a witness of its own: the two agree on a '
         'day\'s hymn only eight times; the psalm or hymn before the morning sermon in Thomas Hartwell Horne\'s "Manual of '
         'Parochial Psalmody" (1829), and in the "Table of Approximate Use" of George Rorison\'s "Hymns adapted to the Church '
         'Services" (second edition, 1860), whose other places in the service, morning and evening, are in hymns.db only; '
         'the psalms and hymns that the index of Thomas Cotterill\'s "Selection of Psalms and Hymns" (1829) finds '
         'applicable to each Sunday\'s lessons, collect, Epistle or Gospel, one to nine, by page (of two pieces that begin '
         'on a page, the one that suits the day, or both); the one or two psalms and hymns of each Sunday and holy day in '
         'Henry Alford\'s "Psalms and Hymns" (1844), and the first of the four hymns, meant for the Introit, in his "Year '
         'of Praise" (1867), with the one hymn of the lesser days; the two morning hymns of James Russell Woodford\'s '
         '"Hymns, arranged for the Sundays and Holy-days" (1855); the four hymns proper to each Sunday, one or two on '
         'other days, of "A Church Hymn Book" by three clergymen (1855); the first of the four or so hymns of each day in '
         'Thomas Darling\'s "Hymns for the Church of England" (1860), which he calls the most appropriate where only one is'
         ' wanted; the two morning hymns of B. P. Carlyle\'s "Manual of Psalmody" (second edition, 1861), and all that it '
         'gives the holy days; the morning hymns of the "Church Hymn Book" of the dioceses of Toronto and Ontario (third '
         'edition, 1863) and of William Mercer\'s "Church Psalter and Hymn Book" (1864), with their alternatives; the hymns'
         ' that W. E. Green\'s "Book of Church Hymns" (1865) prints under each day, mostly three; the eight hymns that the '
         'Hymnal Companion to the Book of Common Prayer (1877) suggests for each Sunday, and four or so for the holy days;'
         ' and the hymns that the Westminster Abbey Hymn-Book (1883) prints under each day, those of the Sundays after '
         'Trinity left out because the book does not divide them by Sunday; the eight to ten hymns for each Sunday of the '
         'Canadian Book of Common Praise of 1908; the four morning hymns of each Sunday and holy day in the Living Church '
         'Annual\'s table for 1914; and the hymns for the Epistle and the Gospel, from Advent to the fifth Sunday in Lent, of '
         'the liturgical index of hymns to the 1662 Prayer Book, International Edition (2021). The other hymns of Woodford, '
         'Darling, Carlyle, Toronto, Mercer, Green, Alford, the Book of Common Praise of 1908 and the Living Church Annual, '
         'with their places in the service, are in hymns.db only. A '
         'psalm is named by the first line sung, so that two portions of one psalm, or its Old Version and its New, are two hymns. '
         'Their rows give the English first lines; a hymn is named by the lexicon where it translates one of its '
         'hymns, else by the Lutheran Hymn Index\'s title for its row, else by its original\'s title, else by its own '
         'first line (one spelling, where the lists print it in several). Appendix 8.A does not count them.', BODY),
        ('Compare by day, column Editorial: "Assigned" marks the hymn the editor assigns to a day the old witnesses leave open '
         '(Easter Monday, Pentecost Monday), or divided until Vopelius\'s list was counted (Quinquagesima, where Appendix 8.A '
         'now shows the witnesses\' hymn, the same one). It is not a witness and is not counted.', BODY),
        ('', BODY),
        ('English titles', BOLD),
        ('Compare by day and All prescriptions give each hymn the English title that is known for it: the title of its '
         'row in the Lutheran Hymn Index, matched by the original the index records; else the title of Matthew Carver\'s '
         'translation on his blog Hymnoglypt (matthaeusglyptes.blogspot.com), the first line of the translation; else '
         'the hymn\'s own title where it is English, or the first line that an English hymnal prints for a hymn it names '
         'by the Latin or other original. hymn_tables/English_Titles.csv lists the index rows and the posts. A blank '
         'means that no English version of the hymn is known; the literal English of each first line is in All '
         'prescriptions.', BODY),
        ('', BODY),
        ('See HYMN_GUIDE.md in the repository for the full account.', BODY),
    ]
    for i, (text, font) in enumerate(notes, start=1):
        c = ws.cell(row=i, column=1, value=text); c.font = font
    ws.column_dimensions['A'].width = 118

    # ---------------- All prescriptions ----------------
    ws = wb.create_sheet('All prescriptions')
    heads = ['Occasion','Original title','Literal English','Common English title','Source','Witness','Hymn (comparable)',
             'English title','Chief hymn','Why']
    ws.append(heads)
    ordered = sorted(rows, key=lambda r: (sort_key(r['occ']), r['wit'], r['ident']))
    for r in ordered:
        ws.append([r['occ'], r['orig'], r['lit'], r['com'], r['src'], r['wit'], r['ident'], r['eng'],
                   'yes' if r['chief'] else 'no', r['basis']])
    style_header(ws, len(heads))
    for w, col in zip([30, 42, 40, 40, 62, 34, 40, 40, 12, 50], 'ABCDEFGHIJ'):
        ws.column_dimensions[col].width = w
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row, max_col=len(heads)):
        for c in row: c.font = BODY; c.alignment = Alignment(vertical='top', wrap_text=False)
    ws.auto_filter.ref = f'A1:{get_column_letter(len(heads))}{ws.max_row}'

    # ---------------- Compare by day ----------------
    last_data = len(rows) + 1          # last row of 'All prescriptions'
    ws = wb.create_sheet('Compare by day', 1)
    heads = ['Occasion','Hymn','English title','Witnesses','As chief hymn','Who','Editorial']
    ws.append(heads)
    by = collections.defaultdict(lambda: collections.defaultdict(set))
    edit = {(o, h) for o, h, _n in EDITORIAL}
    for o, h, _n in EDITORIAL:      # an assigned hymn is listed even without a witness
        by[o][h]
    eng, chiefs = {}, collections.defaultdict(set)
    for r in rows:
        by[r['occ']][r['ident']].add(r['wit'])
        if r['chief']: chiefs[(r['occ'], r['ident'])].add(r['wit'])
        if r['eng']: eng.setdefault(r['ident'], r['eng'])
    band, rownum = False, 2
    for occ in occasions:
        items = sorted(by[occ].items(), key=lambda kv: (-len(kv[1]), kv[0]))
        band = not band
        for ident, wits in items:
            ws.cell(row=rownum, column=1, value=occ)
            ws.cell(row=rownum, column=2, value=ident)
            ws.cell(row=rownum, column=3, value=eng.get(ident, ''))
            # computed at export rather than as a formula: this runtime's LibreOffice
            # cannot load xlsx, so formulas could not be recalculated, and openpyxl
            # writes them with no cached value -- they would read as blank everywhere
            # except Excel itself.
            ws.cell(row=rownum, column=4, value=len(wits))
            ws.cell(row=rownum, column=5, value=len(chiefs[(occ, ident)]))
            ws.cell(row=rownum, column=6, value='; '.join(traditions.label(w) for w in sorted(wits)))
            if (occ, ident) in edit:
                ws.cell(row=rownum, column=7, value='Assigned')
            for col in range(1, 8):
                cell = ws.cell(row=rownum, column=col)
                cell.font = BOLD if (col <= 2 and (len(wits) >= 3 or (occ, ident) in edit)) else BODY
                cell.alignment = Alignment(vertical='top', wrap_text=(col == 6))
                cell.border = Border(bottom=THIN)
                if band: cell.fill = ALT_FILL
            rownum += 1
    style_header(ws, len(heads))
    ws.freeze_panes = 'C2'          # keep occasion and hymn in view while reading Who
    for w, col in zip([30, 40, 38, 11, 11, 78, 12], 'ABCDEFG'):
        ws.column_dimensions[col].width = w
    ws.auto_filter.ref = f'A1:G{ws.max_row}'

    # ---------------- Matrix ----------------
    ws = wb.create_sheet('Matrix', 2)
    ws.append(['Occasion', 'Witnesses'] + [traditions.label(w) for w in witnesses])
    cells = collections.defaultdict(list)
    for r in rows:
        if r['ident'] not in cells[(r['occ'], r['wit'])]:
            cells[(r['occ'], r['wit'])].append(r['ident'])
    for i, occ in enumerate(occasions, start=2):
        ws.cell(row=i, column=1, value=occ).font = BOLD
        n_wit = sum(1 for w in witnesses if cells.get((occ, w)))
        ws.cell(row=i, column=2, value=n_wit).font = BODY
        for j, w in enumerate(witnesses, start=3):
            v = cells.get((occ, w))
            if v:
                c = ws.cell(row=i, column=j, value='\n'.join(v))
                c.font = BODY
                c.alignment = Alignment(vertical='top', wrap_text=True)
    style_header(ws, 2 + len(witnesses))
    ws.freeze_panes = 'C2'          # keep the occasion and its count in view
    ws.column_dimensions['A'].width = 30
    ws.column_dimensions['B'].width = 11
    for j in range(3, 3 + len(witnesses)):
        ws.column_dimensions[get_column_letter(j)].width = 34

    # ---------------- Witnesses ----------------
    ws = wb.create_sheet('Witnesses', 4)
    heads = ['Witness','Prescriptions','Read from (compilation)','Layer','Tradition','Chief hymns']
    ws.append(heads)
    meta = {}
    for r in rows:
        via = r['src'].split(' (via ')[1].rstrip(')') if ' (via ' in r['src'] else '(direct)'
        meta.setdefault(r['wit'], set()).add(via)
    for i, w in enumerate(sorted(meta), start=2):
        layer = 'Sehling church order' if w.startswith('Sehling') else 'Hymnal / compilation'
        ws.cell(row=i, column=1, value=w).font = BODY
        ws.cell(row=i, column=2, value=sum(1 for r in rows if r['wit'] == w)).font = BODY
        ws.cell(row=i, column=3, value=' | '.join(sorted(meta[w]))).font = BODY
        ws.cell(row=i, column=4, value=layer).font = BODY
        ws.cell(row=i, column=5, value=traditions.tradition(w)).font = BODY
        ws.cell(row=i, column=6, value=sum(1 for r in rows if r['wit'] == w and r['chief'])).font = BODY
        ws.cell(row=i, column=3).alignment = Alignment(wrap_text=True, vertical='top')
    style_header(ws, len(heads))
    for w_, col in zip([46, 14, 72, 22, 12, 12], 'ABCDEF'):
        ws.column_dimensions[col].width = w_
    ws.auto_filter.ref = f'A1:E{ws.max_row}'

    wb.save(OUT)
    print('wrote', OUT)
    print(f'  Compare by day: {len(rows)} prescriptions grouped into hymn/day pairs')
    print(f'  Matrix: {len(occasions)} occasions x {len(witnesses)} witnesses')

if __name__ == '__main__':
    main()
