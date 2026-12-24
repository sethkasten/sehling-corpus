"""Write hymn_tables/Tallinn_1721_Register.csv: the Sunday list of the Estonian hymnal in the Reval dialect, "Eesti-Ma Kele Koddo-
ning Kirko-Ramat" (Tallinn, 1721; National Library of Estonia, DIGAR nlib-digar:111522 and :100522), "II. Register öppetab, Missuggused
Laulud igga Pühhapäwal ning Pühhide Aial tullewad laulda" (register II teaches which songs are to be sung every Sunday and in the
time of the feasts). pdf_page is the image of nlib-digar:111522 (of :100522 for the leaf that scan lacks, marked "copy 2"). The draft
(tall1721_draft.txt), the book's German register (tall1721_german.txt) and the glosses (tall1721_gloss.txt) stand beside this file.

  python3 write_tall1721.py          write the CSV and run merge_hymnals.check() on it
  python3 write_tall1721.py names    each song, its page, gloss, German original and name"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import sys
import regkit as K, baltkit as B
K.exclude_from('Tallinn_1721_Register')
OWN = {'Seelen Bräutigam, JEsu': ('idx', 'KELG 260'), 'JEsu meines Lebens Leben': ('idx', 'LSB 420'), 'Gott Vater, sende deinen Geist': ('idx', 'KELG 130'),
       "JEsus Christus wahr' Gottes Sohn": ('lex', 'Jesus Christus, wahrer Gottes Sohn'), 'JEsu, meine Freude': ('idx', 'LSB 743'),
       'Lasset uns den HErren preisen': ('same', 'Lasset uns den Herren preisen', 'Hildburghausen_1761_Register'),
       'JEsu, rufe mich von der Welt': ('same', 'Jesu! rufe mich von der Welt', 'Hermannstadt_1770_Seasonal_Hymns'),
       'Kommt her ihr Menschen Kinder': ('same', 'Kommt her, ihr Menschen-Kinder', 'Coburg_1763_Register'),
       'Ach! wie elend ist unser Zeit': ('same', 'Ach wie elend ist unsre Zeit', 'Gera_1725_Register')}
N = B.Namer('tall1721_gloss.txt', 'tall1721_german.txt', OWN, lang='Estonian')
SONG = {   # what is said of a song on every day
    'Tulle nüüd taewast': 'The hymnal gives no German first line: "Ein Advents-Lied von dreyerley Zukunft Christi" (an Advent song of Christ\'s threefold coming), to the tune of "Meilt armas Jummal pöra"',
    'Wotta Issandat': 'Rist\'s Easter hymn: "Now the true Samson is saved from the hand of death"; its refrain is "Risti rahwas römusta" (rejoice, Christian people)',
    'Nüüd risti koggodus': '"Your bridegroom is outside and rides on an ass ... sing Hosanna"'}
FIX = {('XVIII. Pühhapäwal pärrast Kolmaino Jummala Pühha.', 'Need kümme käsko moistkem nüüd'): (102, 'The list prints p. 201; p. 102 is where it has the song on its other days, and p. 201 has "Need wallatummad kiitlewad"'),
       ('Invocavit. Essimessel pühhapäwal Paastus.', 'Jesus römustaja'): (40, 'The list prints p. 405; the song is on p. 40, and the hymnal ends before p. 405')}
HERE_ONLY = {('VI. Pühhapäwal pärrast kolme Kunninga Pühha.', 'Sa aeg on töëst ukse ees'): 'Printed "Sa" for "Se"',
             ('Essimessel Pühhapäwal pärrast Kolmaino Jummala Pühha.', 'Mo armastan oh Jummal sind'): 'Printed "Mo" for "Ma"'}
EASTER = ['Easter 1 (Quasimodogeniti)', 'Easter 2 (Misericordias Domini)', 'Easter 3 (Jubilate)', 'Easter 4 (Cantate)', 'Easter 5 (Rogate)', 'Sunday after Ascension (Exaudi)']
NAMED = {'Joulo Aial. I. Pühhal.': 'Christmas', 'II. Pühhal.': 'Christmas (Second Day, 26 Dec)', 'III. Pühhal.': 'Christmas (Third Day, 27 Dec)',
         'Pühhapäwal pärrast Joulo.': 'Sunday after Christmas', 'Uel Aastal ehk Neäri Pühhal.': 'New Year (Circumcision)', 'Pühhapäwal pärrast Neäri Pühha.': 'Sunday after New Year',
         'Kolme Kunninga Pühhal.': 'Epiphany', 'Maria Puhhastamisse Pühhal ehk Küünla Päwal.': 'Purification of Mary (2 Feb)', 'Maria Kulutamisse Pühhal.': 'Annunciation (25 March)',
         'Surel Neljal Päwal.': 'Maundy Thursday', 'Surel Redil.': 'Good Friday', 'Kristusse üllestousmisse Essimessel Pühhal.': 'Easter', 'Teisel Pühhal.': 'Easter Monday',
         'Kolmandal Pühhal.': 'Easter Tuesday', 'Kristusse Taewaminnemisse Pühhal.': 'Ascension', 'Nellipühhi Essimessel Pühhal.': 'Pentecost', 'Teisel Pühhal. (Nellipühhi)': 'Pentecost Monday',
         'Kolmandal Pühhal. (Nellipühhi)': 'Pentecost Tuesday', 'Kolmaino Jummala Pühhal.': 'Trinity Sunday', 'Ristia Johannese ehk Jani Päwal.': 'St John the Baptist (24 June)',
         'Maria Katsmaminnemisse ehk Heina-Maria Päwal.': 'Visitation of Mary (2 July)', 'Mihkli Päwal.': 'St Michael (29 Sept)'}
LATIN = {'Septuagesima': 'Septuagesima', 'Sexagesima': 'Sexagesima', 'Quinquagesima': 'Quinquagesima (Estomihi)', 'Invocavit': 'Lent 1 (Invocavit)', 'Reminiscere': 'Lent 2 (Reminiscere)',
         'Oculi': 'Lent 3 (Oculi)', 'Lætare': 'Lent 4 (Laetare)', 'Judica': 'Lent 5 (Judica)', 'Palmarum': 'Palm Sunday'}
ROMAN = {r: n for n, r in enumerate('I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII XIX XX XXI XXII XXIII XXIV XXV XXVI XXVII'.split(), 1)}
def day(head):
    if head in NAMED: return NAMED[head]
    w = head.split('.')[0]
    if w in LATIN: return LATIN[w]
    n = 1 if head.startswith('Essimessel') else ROMAN[w]
    if 'Tullemisse' in head: return f'Advent {n}'
    if 'kolme Kunninga' in head: return f'Epiphany {n}'
    if 'Üllestousmist' in head: return EASTER[n - 1]
    assert 'Kolmaino' in head, head
    return f'Trinity {n}'

rows, days, notes, whit, by_day = [], {}, {}, False, {}
for image, head, line, page in B.draft('tall1721_draft.txt'):
    whit = whit or head == 'Nellipühhi Essimessel Pühhal.'
    if whit and head in ('Teisel Pühhal.', 'Kolmandal Pühhal.'): head += ' (Nellipühhi)'
    d = days[head] = day(head)
    if d == 'Trinity 27':     # "see the songs of the 6th Sunday after Epiphany"
        for l, p in by_day['Epiphany 6']:
            rows.append((image, head, l, p, '')); notes[(head, l)] = 'The list sends this Sunday to the 6th after Epiphany, whose songs these are: "' + line[8:] + '" ' + notes[('VI. Pühhapäwal pärrast kolme Kunninga Pühha.', l)]
        continue
    rows.append((image, head, line, page, ''))
    if line.startswith('SECTION:'): continue
    by_day.setdefault(d, []).append((line, page))
    p = FIX.get((head, line), (page,))[0]
    ger = N.name(line, p)
    n = [HERE_ONLY.get((head, line)), next((v for a, v in SONG.items() if line.startswith(a)), None), ger and N.note.format(ger)]
    notes[(head, line)] = '. '.join(x for x in n if x)
if N.unused(): print('glosses not used:', N.unused())
if len(sys.argv) > 1 and sys.argv[1] == 'names': N.show({r[2]: r[3] for r in rows})
else:
    K.write('Tallinn_1721_Register.csv', rows, days, FIX=FIX, ROWNOTE=notes, add_label='The register adds a part of the book: ', **N.t)
    K.check('Tallinn_1721_Register.csv')
