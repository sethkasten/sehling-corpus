"""Write hymn_tables/Courland_1796_Register.csv: the Sunday list of the Latvian hymnal of Courland, "Kursemmes jauna un pilniga
Dseesmu-Grahmata" (5th ed., Mitau, 1796; National Library of Latvia, gramatas.lndb.lv 1286629), "Sawads dseesmu-rahditais ko
swehtkôs ir swehdeenâs, pa wissu gads-kahrtu mahjâs, kà Deewa-nammâ, klahjahs dseedaht" (a separate song register, what is fitting
to sing on the feasts and Sundays through the whole year, at home and in God's house), pp. 663-672. pdf_page is the image of the scan.
The draft (cour1796_draft.txt), the book's German register (cour1796_german.txt) and the glosses (cour1796_gloss.txt) stand beside
this file. Pages that disagreed were settled by the book's Latvian register (pp. 644-662) and by the pages themselves, which print
each song's German first line over it.

  python3 write_cour1796.py          write the CSV and run merge_hymnals.check() on it
  python3 write_cour1796.py names    each song, its page, gloss, German original and name"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import sys
import regkit as K, baltkit as B
K.exclude_from('Courland_1796_Register')
FULL = {   # the register cuts its lines; the whole German line, as printed over the song
    'Komm Gott heilger Geist mit': 'Komm, Gott heilger Geist! mit Wonn', 'Mein Herz und Seel den Herr.': 'Mein Herz und Seel den Herren hoch',
    'Ehr und Dank sey dir ges.': 'Ehr und Dank sey dir gesungen', 'Ihr Kinder, kommet her zu m.': 'Ihr Kinder! kommet her zu mir', 'Mein Gott, ich lob und preise': 'Mein Gott, ich lob und preise dich',
    'Des Höchsten Kind trug': 'Des Höchsten Kind trug wahrlich',
    'Mein Schöpfer, Gott mein H.': 'Mein Schöpfer Gott mein Heil', 'Ich hab oft bey mir selbst g.': 'Ich hab offt bey mir selbst',
    'Was Lobes solln wir dir': "Was Lobes sol'n wir dir", 'Wer wohl auf ist und g.': 'Wer wohl auf ist und gesund', "Ach hätt' die Welt ein End": "Ach hätt' die Welt ein End", 'Allein auf Gott setz dein': 'Allein auf Gott setz dein Vertraun',
    'Soll ich denn, Jesu, mein L.': 'Soll ich denn, Jesu, mein Leben in Trauren', 'Du siehest Mensch wie fort': 'Du siehest, Mensch, wie fort und fort', 'O Ewigkeit, o Ewigkeit, wie': 'O Ewigkeit! o Ewigkeit! wie lang bist',
    'Mir bricht für Bangigkeit': 'Mir bricht für Bangigkeit der Schweiß', 'Fließt ihr Thränen fließt u.': 'Fließt ihr Thränen, fließt und schießet', 'Gott herrschet und hält bey': 'Gott herrschet und hält bey uns Haus',
    'Wie wird mir dann, ach dann': 'Wie wird mir dann, ach dann mir seyn', 'Auferstehn, ja auferstehn wirst': 'Auferstehn, ja auferstehn wirst du', "Ach Gott, mein' Seel thut": "Ach Gott! mein' Seel thut herzlich zu dir schreyen",
    'Herr, wie lange willt du mein': 'Herr, wie lange willt du mein vergessen'}
OWN = {'Ach stirbt denn so mein allerl.': ('same', 'Ach stirbt denn so mein', 'Leipzig_1767_Zweytes_Register'), 'Ach Vater, unser Gott': ('orig', 'Ach Vater unser GOtt, der du'), 'Aus tiefer Noth laßt uns zu': ('same', 'Aus tieffer not last vns zu Gott', 'Vopelius_1682_Kirchen_Ordnung'), 'Jesu, meines Lebens Leben': ('idx', 'LSB 420'),
       "Herr Jesu Christ, mein's Leb.": ('idx', 'TLH 148'), 'Hört auf zu weinen und': ('idx', 'ELH 480'), 'Herr Jesu Christ, mein Trost': ('idx', 'KELG 238'), 'Der Glaube macht allein ger.': ('idx', 'WELS12 406'),
       'Du Lebens Brod, Herr Jesu': ('idx', 'LSB 625'), 'Ich hab mich Gott ergeben': ('idx', 'WELS12 624'), 'Litaney': ('lex', 'Die deutsche Litanei'),
       'Ach Gott, wem soll ichs klag.': ('same', 'Ach GOtt wem soll ichs klagen, daß ich so elend bin', 'Riga_1643_Register'),
       'Gott heilger Geist, hilf uns': ('idx', 'LSB 693'), 'Jesu, du hast mein vergessen': ('same', 'JEsu, hast du mein vergessen', 'Coburg_1763_Register'), 'Sey Lob, Preis, Ehr': ('same', 'Sey Lob/Ehr/Preiß und Herrligkeit', 'Reval_1673_Register'),
       'Gott ist mein Glück': ('same', 'GOtt ist mein heyl, mein hülff', 'Marburg_1750_Verzeichniss'), 'Kommt ihr traurigen G.': ('same', 'Kommt, ihr traurigen Gemühter', 'Cruger_1662_Register'),
       'Komm Sterblicher, betrachte': ('same', 'Komm, Sterblicher! betrachte', 'Hermannstadt_1770_Seasonal_Hymns'), 'Schweige, mein Gemüth, nicht': ('same', 'Schweige mein Gemüth', 'Noerdlingen_1746_Register'),
       'Herr, ich denk an jene Zeit': ('same', 'HErr, ich denck an jene Zeit', 'Striegau_1749_Register'),
       'Also hat Gott die W.': ('orig', 'Also hat Gott die Welt geliebt (tune: Freu dich sehr, o meine Seele)')}     # a song on John 3 in the metre of that tune: not Gerhardt's "... das merke, wer es höret"
for cut, full in FULL.items():
    kv = K.decide(full); OWN[cut] = ('orig', full) if kv[0] == 'own' else kv
N = B.Namer('cour1796_gloss.txt', 'cour1796_german.txt', OWN, lang='Latvian')
NO_GERMAN = 'The hymnal prints no German first line over it, as it does over its translations'
FIX = {('Nu tohpi lihgsma dseed', 240): 238, ('Us tewi ween Kungs', 271): 229, ('Kungs Jesus, kas tew eedohma', 71): 61, ('Kungs, tawa schehlastiba', 552): 582,
       ('Es daschu brihdi dohmajis', 280): 288, ('Buhs man tad bail', 352): 332, ('Lai spihd tahs', 11): 463, ('Nemm no mums tawas dusm', 367): 363,
       ('Kam tad wairak buhs', 289): 299, ('Pee mannim nahzeet Kristus', 181): 314, ('Zilwekeem', 553): 453, ('Deews paturr muhs', 383): 382, ('Deews, paturr muhs', 383): 382}     # song and printed page: the page where it stands
SAYS = {383: 'The list and the hymnal\'s Latvian register print p. 383; the song is on p. 382',
        181: 'The list prints p. 181, where "Pee mannim nahzeet tikkuschi" ("Ihr Kinder, kommet her zu mir") stands; "Pee mannim nahzeet Kristus" is on p. 314'}
WORDS = {'Deews wuhsu pils': 'Printed "wuhsu" for "muhsu"', 'Ak Kungs taws wahdrs': 'Printed "wahdrs" for "wahrds"', 'Es esmu tahs Deews': 'Printed "tahs" for "taws"',
         'Neds': 'The song begins "Reds" (see)', 'Kungs Deews tew wissi': 'In the hymnal: "Kungs Deews, mehs wissi pateizam"'}
def fixed(line, page):
    return next((v for (a, p), v in FIX.items() if p == page and B.k(line).startswith(B.k(a))), None)
ORD = {'pirmâ': 1, 'ohtrâ': 2, 'treschâ': 3, 'zettortâ': 4, 'zettort.': 4, 'peektâ': 5, 'sestâ': 6}
EASTER = ['Easter 1 (Quasimodogeniti)', 'Easter 2 (Misericordias Domini)', 'Easter 3 (Jubilate)', 'Easter 4 (Cantate)', 'Easter 5 (Rogate)', 'Sunday after Ascension (Exaudi)']
LENT = {'Dewitâ': 'Septuagesima', 'Astotâ': 'Sexagesima', 'Septitâ': 'Quinquagesima (Estomihi)', 'Sestâ': 'Lent 1 (Invocavit)', 'Peektâ': 'Lent 2 (Reminiscere)',
        'Zettortâ': 'Lent 3 (Oculi)', 'Treschâ': 'Lent 4 (Laetare)', 'Ohtrâ': 'Lent 5 (Judica)'}     # "on the ninth Sunday before Easter", and so on
NAMED = {'Swehdeenâ pehz seemas-swehtk.': 'Sunday after Christmas', 'Seemas swehtk. atsweht. deenâ.': 'New Year (Circumcision)', 'Swehd. pehz seemas-swehtku atswehtes.': 'Sunday after New Year',
         'To Triju kungu deenâ.': 'Epiphany', 'Mahrias schkihstischanas jeb swezzu deena 70': 'Purification of Mary (2 Feb)', 'Mahrias pasluddinasch. deen.': 'Annunciation (25 March)',
         'Puhpuļu swehdeenâ.': 'Palm Sunday', 'Leelâ zettor-deenâ.': 'Maundy Thursday', 'Leelâ peekt-deenâ.': 'Good Friday', 'Leelâ-krustâ-deenâ.': 'Ascension',
         'Wassaras swehtkôs.': 'Pentecost', 'Ohtrôs wassaras-swehtkôs.': 'Pentecost Monday', 'Treschôs wassaras-swehtkôs.': 'Pentecost Tuesday', 'Wassaras swehtku atswehtê.': 'Trinity Sunday',
         'Jahna- (ta Kristitaja) deenâ. l. 160-162.': 'St John the Baptist (24 June)', 'Mahrias peemekleschan. deenâ.': 'Visitation of Mary (2 July)', 'Mikkeļa deenâ. l. 164-169': 'St Michael (29 Sept)'}
def day(head):
    if head in NAMED: return NAMED[head]
    w = head.split()[0]
    if 'atwents' in head: return f'Advent {ORD[w.lower()]}'
    if 'seemas-sweh' in head or 'seemâs-sweh' in head: return ['Christmas', 'Christmas (Second Day, 26 Dec)', 'Christmas (Third Day, 27 Dec)'][ORD[w.lower()] - 1]
    if 'preeksch' in head: return LENT[w]
    if 'kungu' in head: return f'Epiphany {ORD[w.lower()]}'
    if 'Trinitatis' in head: return f'Trinity {int(w[:-1])}'
    if 'pehz leeldeen' in head: return EASTER[int(w[:-1]) - 1]
    assert 'swehtkôs' in head, head
    return ['Easter', 'Easter Monday', 'Easter Tuesday'][ORD[w.lower()] - 1]

rows, days, notes, fix, page_of = [], {}, {}, {}, {}
for image, head, line, page in B.draft('cour1796_draft.txt'):
    d = days[head] = day(head)
    if head.endswith(' 70'): head = head[:-3] + '.'; days[head] = d
    rows.append((image, head, line, page, ''))
    if line.startswith('SECTION:'): continue
    right = fixed(line, page)
    if right: fix[(head, line)] = (right, SAYS.get(page) or f'The list prints p. {page}; the song is on p. {right}')
    ger = N.name(line, right or page); page_of[line] = right or page
    n = [next((v for a, v in WORDS.items() if line.startswith(a)), None), N.note.format(ger) if ger else NO_GERMAN]
    notes[(head, line)] = '. '.join(x for x in n if x)
if N.unused(): print('glosses not used:', N.unused())
if len(sys.argv) > 1 and sys.argv[1] == 'names': N.show(page_of)
else:
    rows = B.once(rows, notes, N)
    K.write('Courland_1796_Register.csv', rows, days, FIX=fix, ROWNOTE=notes, add_label='The register adds a part of the book: ', **N.t)
    K.check('Courland_1796_Register.csv')
