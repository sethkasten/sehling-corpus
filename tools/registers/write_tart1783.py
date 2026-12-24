"""Write hymn_tables/Tartu_1783_Register.csv: the Sunday list of the Estonian hymnal in the Tartu (Dorpat) dialect, "Tarto-Ma Kele
Laulu-Ramat" (1783; National Library of Estonia, DIGAR nlib-digar:102325), "Register ehk Juhhataja. temma näütap neid Laulu, kumma
eggaütte Pühha päiwä ni Ewangeliummi kui Epistli päle sündiwa" (register or guide: it shows the songs that suit each holy day, on the
Gospel as well as on the Epistle), pp. 311-324. pdf_page is the image of the scan. The draft (tart1783_draft.txt), the book's German
register (tart1783_german.txt) and the glosses (tart1783_gloss.txt) stand beside this file. The scan lacks the register's last leaf (from
"Was" on): the glosses give those songs' German lines, as printed over the songs. Pages that disagreed were settled by the song pages.

  python3 write_tart1783.py          write the CSV and run merge_hymnals.check() on it
  python3 write_tart1783.py names    each song, its page, gloss, German original and name"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import sys
import regkit as K, baltkit as B
K.exclude_from('Tartu_1783_Register')
OWN = {'Freu dich du Christi Braut': ('same', 'Freue dich du Christenheit', 'Tallinn_1721_Register'), 'Auf, auf mein Herz mit Fr.': ('idx', 'LSB 467'), 'Seelen Bräutigam': ('idx', 'KELG 260'),
       'Jesu rufe mich': ('same', 'Jesu! rufe mich von der Welt', 'Hermannstadt_1770_Seasonal_Hymns'), 'Ach Gott mich drückt ein sch.': ('same', 'Ach GOtt mich drükt ein schwerer Stein', 'Laurenti_1700_Evangelia_Melodica'),
       'Sey Lob, Preist, Ehr': ('same', 'Sey Lob/Ehr/Preiß und Herrligkeit', 'Reval_1673_Register'), 'Das sind die heilgen z.': ('lex', 'Dies sind die heilgen zehn Gebot'),
       'Gottlob ein Schritt zur S': ('orig', 'Gottlob ein Schritt zur Ewigkeit'), 'Guter Hirt wilt du nicht': ('idx', 'TLHy 403'), 'Wenn einer alle Ding verstünd': ('same', 'Wenn einer alle Ding', 'Frankfurt_1748_Register'),
       'Wie ist die Welt so Feindschaft voll': ('same', 'Wie ist die Welt so Feindtschafft voll', 'Laurenti_1700_Evangelia_Melodica'), 'Was giebst du denn, o meine Seele': ('idx', 'TLH 404'),
       'Wie wohl ist mir o Freund der Seelen': ('idx', 'TLH 362'), 'O Jesu mein Bräutigam w.': ('orig', 'O Jesu mein Bräutgam, wie ist mir so wohl'), 'Das Jesulein soll doch m.': ('same', 'Das JEsulein soll doch mein Trost', 'Schweinfurt_1717_Register'),
       'Wunderbahrer König': ('idx', 'TLH 41'), 'Lasset uns den Herren preis': ('same', 'Lasset uns den Herren preisen und vermehren', 'Hildburghausen_1761_Register'),     # by its text: "ye seed of Abraham", not Rist's hymns
       'Lobe den Herrn o meine S.': ('idx', 'LSB 797'), 'Lobe den Herrn, den M.': ('idx', 'LSB 790'), 'Jesu, meine Liebe': ('same', 'JEsu, meine Liebe, die ich', 'Dresden_1726_Register'),
       'Gott den ich als Liebe kenne': ('orig', 'Gott, den ich als Liebe kenne'), 'Komm Sterblicher betracht': ('same', 'Komm, Sterblicher! betrachte', 'Hermannstadt_1770_Seasonal_Hymns'),
       'Kommt her ihr Mensch.': ('same', 'Kommt her, ihr Menschen-Kinder', 'Coburg_1763_Register'), 'Den Vater dort oben, w.': ('orig', 'Den Vater dort oben, wollen wir'),
       'Wie schön leuchtet der Morgenstern vom Firmament': ('orig', 'Wie schön leuchtet der Morgenstern, vom Firmament')}
N = B.Namer('tart1783_gloss.txt', 'tart1783_german.txt', OWN, lang='Estonian')
SONG = {   # what is said of a song on every day; first the songs without a German first line: what the hymnal prints over them
    'Tulle jo Taiwast': 'The hymnal gives no German first line: "Von dreyerley Zukunft Christi" (of Christ\'s threefold coming). The Tallinn hymnal of 1721 has it as "Tulle nüüd taewast, armas Jesus, jälle"',
    'Oh Issa, Poig': 'No. 78 of the hymnal; it gives no German first line',
    'Kuis ni julge': 'No. 130 of the hymnal, on repentance; it gives no German first line, only the tune "Issand, kurja olle tennu"',
    'Mo ihho om': 'No. 230 of the hymnal, "Ütte pattustkäändja Többitse Laul" (song of a sick person who turns from sin); it gives no German first line',
    'Nüüd Risti-Koggodus': 'The same song as in the Tallinn hymnal of 1721: "The bridegroom is outside now and rides on an ass ... sing Hosanna"'}
BEATITUDES = 'No. 123 of the hymnal, on the Beatitudes, "Üts töine Laul sest sammast Asjast" (another song on the same matter, after "Kommt laßt euch den Herren lehren"); it gives no German first line'
FIX = {('Tulle Jesu hawu', 222): 202, ('Minno Waim', 156): 155, ('Mo häddast', 234): 134, ('Oh! heida armo', 130): 136, ('Pühha Waim, sa', 99): 69,
       ('Oh määrne waiw', 150): 250, ('Ma jätta sinno', 143): 243}     # song and printed page: the page where it stands
WORDS = {'Knis ni julge': 'Printed "Knis" for "Kuis"', 'Se erräwärap': 'Printed "Se" for "Ke"', 'Mo Jeses': 'Printed "Jeses" for "Jesus"', 'Kis kallis': 'Printed "Kis" for "Kik"', 'Kus ma so': 'Printed "Kus" for "Kuis"',
         'Kuis om mo armas': 'Printed "Kuis" for "Kus"', 'Mo armasa Jummala': 'Printed "armasa" for "armsa"', 'Mo Jesus, kallimb w. 10.': 'From stanza 10 (of p. 53)', 'Üts wonakenne w. 5.': 'From stanza 5'}
ROMAN = {r: n for n, r in enumerate('I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII XIX XX XXI XXII XXIII XXIV XXV XXVI XXVII'.split(), 1)}
EASTER = ['Easter 1 (Quasimodogeniti)', 'Easter 2 (Misericordias Domini)', 'Easter 3 (Jubilate)', 'Easter 4 (Cantate)', 'Easter 5 (Rogate)', 'Sunday after Ascension (Exaudi)']
LENT = ['Lent 1 (Invocavit)', 'Lent 2 (Reminiscere)', 'Lent 3 (Oculi)', 'Lent 4 (Laetare)', 'Lent 5 (Judica)']
NAMED = {'1. Talw. Püh': 'Christmas', '2. Talw. Püh.': 'Christmas (Second Day, 26 Dec)', '3. Talw. P.': 'Christmas (Third Day, 27 Dec)', 'Pühhap perrast Talwisse Pühha': 'Sunday after Christmas',
         'Wastsel Ajastajal.': 'New Year (Circumcision)', 'P. perrast Wastsest ajast.': 'Sunday after New Year', 'Kolme Kunninga Päiwal': 'Epiphany',
         'VII. P. enne Kristusse Üllestössemisse Pühha': 'Septuagesima', 'VIII. P. enne Krist. Üllestös. P.': 'Sexagesima', 'Paasto Pühha päiwal': 'Quinquagesima (Estomihi)',
         'Urbe Päiwal.': 'Palm Sunday', 'Surel Neljapäiwal': 'Maundy Thursday', 'Surel Nedel': 'Holy Week', 'I. Kristusse Üllestössemisse Pühh.': 'Easter', 'II. Pühh.': 'Easter Monday', 'III. Pühh.': 'Easter Tuesday',
         'Kristusse Taiwa minnem. Päiwal': 'Ascension', 'VI. P. per. Krist. Ullestös.': EASTER[5], 'I. Suwwisse Pühhal': 'Pentecost', 'II. Suwwisse Pühhal': 'Pentecost Monday', 'III. Suwwisse Päiwal': 'Pentecost Tuesday',
         'Kolmainousse Pühhal.': 'Trinity Sunday', 'Küünle Päiwal.': 'Purification of Mary (2 Feb)', 'Maria Kulutam. Päiwal.': 'Annunciation (25 March)', 'Jani Päiwal.': 'St John the Baptist (24 June)',
         'Maria Koddo otsm Päiwal.': 'Visitation of Mary (2 July)', 'Mihkli Päiwal.': 'St Michael (29 Sept)'}
def day(head):
    if head in NAMED: return NAMED[head]
    w = head.replace('.', ' ').split()[0]; n = int(w) if w.isdigit() else ROMAN[w]
    if 'Kr. Tul' in head: return f'Advent {n}'
    if 'Paastun' in head: return LENT[n - 1]
    if 'Ullest' in head or 'Ülles' in head: return EASTER[n - 1]
    if 'Kun' in head: return f'Epiphany {n}'
    assert 'Kolm' in head, head
    return f'Trinity {n}'

def in_register(ger, page):
    """does the German register, as far as the scan has it, name the song on this page?"""
    return page not in (221, 269) and any(B.k(x)[:7] == B.k(ger)[:7] for x in N.reg.get(page, []))
draft = B.draft('tart1783_draft.txt', readings=True); days, notes, fix, page_of, rows = {}, {}, {}, {}, []
SAME = {(h, rd) for _, h, line, _, rd in draft if line.startswith('SECTION:Nesamma')}     # "the same songs" on the Epistle as on the Gospel
both = {h for h, rd in SAME}
for image, head, line, page, rd in draft:
    days[head] = day(head)
    if head in both:
        if line.startswith('SECTION:Nesamma'): continue
        rd = 'Gospel and Epistle'
    if line.startswith('SECTION:'): rows.append((image, head, line, page, rd)); continue
    right = next((v for (a, p), v in FIX.items() if p == page and B.k(line).startswith(B.k(a))), None)
    if right: fix[(head, line)] = (right, f'The list prints p. {page}; the song is on p. {right}')
    if page == 121: N.g.append((B.k(line), 'Come, Christian people, hear this blessing', '=Tulge risti innimisse, kuulge seddä önnistust'))
    ger = N.name(line, right or page); page_of[line] = right or page
    if page == 121: N.g.pop()
    n = [next((v for a, v in WORDS.items() if line.startswith(a)), None), BEATITUDES if page == 121 else next((v for a, v in SONG.items() if B.k(line.replace('Knis', 'Kuis')).startswith(B.k(a))), None),
         ger and (N.note if in_register(ger, right or page) else 'German, as printed over the song: "{}"').format(ger), head in both and 'On the Epistle the list says "Nesamma Laulu" (the same songs)']
    notes[(head, line)] = '. '.join(x for x in n if x)
    rows.append((image, head, line, page, rd))
if N.unused(): print('glosses not used:', N.unused())
if len(sys.argv) > 1 and sys.argv[1] == 'names': N.show(page_of)
else:
    rows = B.once(rows, notes, N)
    K.write('Tartu_1783_Register.csv', rows, days, FIX=fix, ROWNOTE=notes, add_label='The register adds a part of the book: ', **N.t)
    K.check('Tartu_1783_Register.csv')
