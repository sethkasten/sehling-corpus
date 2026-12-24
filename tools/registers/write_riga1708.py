"""Write hymn_tables/Riga_1708_Handbook_Songs.csv: the Hand-Buch of the Swedish realm's church service in German (Riga:
Georg Matthias Nöller, 1708; Göttingen State and University Library, DD2002 A 412, PPN882065254). Its chapter IV, on the
service of Sundays and holy days, prints after the Epistle (pp. 44-57) the "Psalmen und Lobgesänge ... an denen Sonn-
Fest- Heiligen- und grossen Beth-Tagen zu singen", each by its first line alone. pdf_page is the image of the scan
(image n = page n - 28).

riga1708_draft.txt is the list as printed. The songs are named by the lexicon, the Lutheran Hymn Index or the lists
loaded before; a song in none of them keeps its own first line, and its confidence is blank.

  python3 write_riga1708.py         write the CSV and run merge_hymnals.check() on it
  python3 write_riga1708.py names   each first line, what it is called, and how often it stands in the list"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import collections, csv, os, re, sys, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__))
import regkit as K
K.exclude_from('Riga_1708_Handbook_Songs')
CSV = 'Riga_1708_Handbook_Songs.csv'

ROMAN = {1: 'I', 2: 'II', 3: 'III', 4: 'IV', 5: 'V', 6: 'VI', 7: 'VII', 8: 'VIII', 9: 'IX', 10: 'X', 11: 'XI', 12: 'XII',
         13: 'XIII', 14: 'XIV', 15: 'XV', 16: 'XVI', 17: 'XVII', 18: 'XVIII', 19: 'XIX', 20: 'XX', 21: 'XXI', 22: 'XXII',
         23: 'XXIII', 24: 'XXIV', 25: 'XXV', 26: 'XXVI', 27: 'XXVII'}
DAYMAP = {
    'Dom. I. Advent.': 'Advent 1', 'II. Advent.': 'Advent 2', 'III. Advent.': 'Advent 3', 'IV. Advent.': 'Advent 4',
    'Auff Weynachten.': 'Christmas', 'Am Neuen-Jahrs-Tage.': 'New Year (Circumcision)',
    'Von der Tauffe Christi.': 'Baptism of Christ (Octave of Epiphany)', 'Am Tage der H. 3. Könige.': 'Epiphany',
    'VI. post Epiphan. besiehe Dom. XXVII. Trin.': 'Epiphany 6', 'Septuages.': 'Septuagesima', 'Sexagesimæ.': 'Sexagesima',
    'Esto mihi.': 'Quinquagesima (Estomihi)', 'Invocavit.': 'Lent 1 (Invocavit)', 'Reminiscere.': 'Lent 2 (Reminiscere)',
    'Oculi.': 'Lent 3 (Oculi)', 'Lætare.': 'Lent 4 (Laetare)', 'Judica.': 'Lent 5 (Judica)', 'Palmarum.': 'Palm Sunday',
    'In der Marter-Woche.': 'Holy Week', 'Auff Ostern.': 'Easter', 'Qvasimod.': 'Easter 1 (Quasimodogeniti)',
    'Misericord. Domini.': 'Easter 2 (Misericordias Domini)', 'Jubilate.': 'Easter 3 (Jubilate)',
    'Cantate.': 'Easter 4 (Cantate)', 'Rogate.': 'Easter 5 (Rogate)', 'Himmelfahrt CHristi.': 'Ascension',
    'Exaudi.': 'Sunday after Ascension (Exaudi)', 'Auff Pfingsten.': 'Pentecost', 'Trinit.': 'Trinity Sunday',
    'VI. post Trin.': 'Trinity 6', 'VII. post Trin. Christi Verklärung.': 'Transfiguration',
    'Auff alle Apostel- und der Heiligen Tage.': 'Common of Apostles', 'S. Andreæ.': 'St Andrew (30 Nov)',
    'S. Thom.': 'St Thomas (21 Dec)', 'Convers. Pauli.': 'Conversion of St Paul (25 Jan)',
    'Purif.': 'Purification of Mary (2 Feb)', 'S. Matthiæ.': 'St Matthias (24 Feb)', 'Annunc.': 'Annunciation (25 March)',
    'Phil. Jac.': 'SS Philip and James (1 May)', 'Joh. Bapt.': 'St John the Baptist (24 June)',
    'Pet. Paul.': 'St Peter and St Paul (29 June)', 'Visitat.': 'Visitation of Mary (2 July)',
    'S. Jacob.': 'St James (25 July)', 'S. Barthol.': 'St Bartholomew (24 Aug)', 'S. Matthæi.': 'St Matthew (21 Sept)',
    'S. Michaëlis.': 'St Michael (29 Sept)', 'S. Judæ.': 'SS Simon and Jude (28 Oct)', 'Omn. Sanctor.': 'All Saints (1 Nov)',
    'An Beth-Tagen.': 'Rogation days',
    'An denen allgemeinen Danck- Fast- und Beth-Tagen': 'Days of public thanksgiving, fasting and prayer'}
for _n in range(1, 6): DAYMAP[f'{ROMAN[_n]}. post Epiphan.'] = f'Epiphany {_n}'
for _n in ROMAN: DAYMAP[f'{ROMAN[_n]}. post Trinit.'] = f'Trinity {_n}'
DAYNOTE = {
    'VI. post Epiphan. besiehe Dom. XXVII. Trin.': 'The list sends this Sunday to the 27th after Trinity, whose songs these '
        'are: "Eben diese Lieder werden gesungen am VI. Epiphan. wenn dieser Sonntag einfält"',
    'Von der Tauffe Christi.': "Between New Year and Epiphany, where the Swedish hymnal of 1695 has the Gospel of Christ's "
        'baptism on the Sunday after New Year',
    'VII. post Trin. Christi Verklärung.': 'Kept on the seventh Sunday after Trinity',
    'An denen allgemeinen Danck- Fast- und Beth-Tagen': 'The songs that agree with the texts are sung, "als diese '
        'nachfolgende oder andere"'}

# ---- the songs, keyed by k() of their first lines ----
LEX = {   # songs the lexicon's rules would miss or take for another
    'jesus christus unser heyland der von uns den zorn': 'Jesus Christus, unser Heiland',
    'komm heil geist erfuell die herzen': 'Komm, Heiliger Geist, erfüll die Herzen deiner Gläubigen',
    'wir danken dir herr jesu christ dass du gen': 'Wir danken dir, Herr Jesu Christ',
    'herr der du erforschest mich': 'Herr Gott, der du erforschest mich', 'ach wir armen suender': 'O wir armen Sünder',
    'komm gott schoepfer heil geist': 'Komm, Gott Schöpfer, Heiliger Geist', 'die litaney': 'Die deutsche Litanei'}
IDX = {
    'auf auf ihr reichsgenossen': 'TLH 69', 'o jesu suess wer dein gedenkt': 'KELG 258', 'befiehl du deine wege': 'LSB 754',
    'christus ist erstanden von des todes banden': 'KELG 100', 'o du allersueste freude': 'ELH 20',
    'o ewigkeit du donner wort': 'ELHal 461', 'kommt last euch den herren lehren': 'KELG 277',
    'wohl dem menschen der nicht wandelt': 'ELH 457', 'herr der du vormahls hast dein land': 'WELS12 543',
    'wend ab deinem zorn lieber gott': 'TL 200', 'o vater der barmherzigkeit': 'WELS12 363',
    'o vater der barmherzigkeit ich falle': 'WELS12 363'}
SAME = {  # key: (what another list calls it, that list's CSV)
    'wacht auf ihr christen alle': ('Wacht auf, ihr Christen alle', 'Marburg_1750_Verzeichniss'),
    'jesus ist der schoenste nahm': ("Jesus ist der schönste Nam'", 'Elberfeld_1898_Liedertafel'),
    'der herr sprach in seinm hoechsten thron': ('Der HErr sprach in seim höchsten thron', 'Marburg_1750_Verzeichniss'),
    'nun ist es zeit zu singen hell': ('Nun ist es Zeit, zu singen hell', 'Vopelius_1682_Kirchen_Ordnung'),
    'zu dir von herzens grunde': ('Zu dir von Hertzen-Grunde', 'Striegau_1749_Register'),
    'wer in dem schutz des hoechsten ist': ('Wer in dem schutz des höchsten ist', 'Dresden_Court_1650-80_Chorales'),
    'wer in dem schutz des hoechsten': ('Wer in dem schutz des höchsten ist', 'Dresden_Court_1650-80_Chorales'),
    'o mensch wollest bedenken': ('O Mensch wollest bedencken', 'Reval_1673_Register'),
    'gott ist mein hirt ich darf nicht mangel leiden':
        ('GOtt ist mein hirt, ich darf nicht mangel leiden', 'Braunschweig_1754_Register'),
    'brunnqvell aller gueter': ('Brunnquell aller Güter', 'Cruger_1662_Register'),
    'sey lob ehr preiss und herrlichkeit': ('Sey Lob/Ehr/Preiß und Herrligkeit', 'Reval_1673_Register'),
    'herr nicht schike deine rache': ('HErr, nicht schicke deine rache', 'Marburg_1750_Verzeichniss'),
    'herr straf mich nicht in deinem zorn': ('Herr, straf mich nicht in deinem Zorn', 'Swedish_1695_Psalms_of_the_Day'),
    'herzlich thut mich erfreuen': ('Hertzlich thut mich erfreuen', 'Schweinfurt_1717_Register'),
    'o vater aller frommen': ('O Vater aller Frommen', 'Meiningen_1683_Register'),
    'man spricht wen gott erfreut': ('Man spricht: Wen Gott erfreut', 'Swedish_1695_Psalms_of_the_Day'),
    'ach gott wem soll ichs klagen':
        ('O Gudh hwem skal jagh klaga then sorg och eländ jagh drager', 'Swedish_1695_Psalms_of_the_Day'),
    'o herr gott der du deiner schaar': ('Gott Vater, der du deiner Schaar', 'Hermannstadt_1770_Seasonal_Hymns'),
    'wie lieblich sind dort oben': ('Wie lieblich sind', 'Lueneburg_1694_Register'),
    'thu rechnung rechnung will gott ernstlich': ('Thu Rechnung, Rechnung', 'Frankfurt_1748_Register'),
    'wach auf wach auf du sichre welt': ('Wach auff, wach auff du', 'Freylinghausen_1705_Register')}
ORIG = {'ruehm du wehrte christenheit': 'Resonet in laudibus'}
LANG = {'ruehm du wehrte christenheit': 'Latin'}
# lines that the lexicon's likeness of titles would take for another hymn: the first another paraphrase than Luther's,
# which the list names beside it; the second not "Wir danken dir"
NOT_LEX = {'vater unser im himmels thron', 'wir sagen dir herr jesu christ'}
PROBABLE = {'o herr gott der du deiner schaar', 'o vater der barmherzigkeit', 'herr straf mich nicht in deinem zorn', 'ruehm du wehrte christenheit',
            'herr der du erforschest mich', 'ach gott wem soll ichs klagen'}
NOTE = {
    'o vater der barmherzigkeit': "The prayer days' songs give the same opening a word further, \"ich falle\"",
    'herr straf mich nicht in deinem zorn': 'More than one song on Psalm 6 opens so; on the 24th Sunday after Trinity it stands '
        'where the Swedish hymnal of 1695 has its no. 27, from the German of this opening',
    'ruehm du wehrte christenheit': 'The German song that Högmarck (1736) names beside "All then ganska Christenhet", no. 129 '
        'of the Swedish hymnal of 1695, both drawn from the Latin',
    'herr der du erforschest mich': 'Psalm 139; without the "Gott" of the hymn\'s opening',
    'ach gott wem soll ichs klagen': "The German of King Erik XIV's Swedish song, no. 249 of the Swedish hymnal of 1695, by "
        'Franciscus Rhodus (Högmarck, 1736)',
    'o herr gott der du deiner schaar': "Bartholomaeus Ringwaldt's prayer for the crops (1582), which begins \"GOtt Vater\"",
    'gott vater aller guetigkeit': 'Högmarck (1736) sets a German song of this opening beside no. 188 of the Swedish hymnal '
        'of 1695, "O Fader wår, barmhertig och godh", but calls them much unlike in sense'}
GLOSS = {
    'auf auf ihr reichsgenossen': 'Arise, arise, ye fellow citizens (of the kingdom)',
    'der grosse tag des herren': 'The great day of the Lord', 'wacht auf ihr christen alle': 'Wake up, all ye Christians',
    'jesus ist der schoenste nahm': 'Jesus is the fairest name',
    'der herr sprach in seinm hoechsten thron': 'The Lord spoke on his highest throne',
    'o jesu suess wer dein gedenkt': 'O sweet Jesus, he who thinks of thee',
    'wir sagen dir herr jesu christ': 'We say to thee, Lord Jesus Christ',
    'ruehm du wehrte christenheit': 'Rejoice, thou worthy Christendom',
    'nun ist es zeit zu singen hell': 'Now is the time to sing out clear',
    'man spricht wen gott erfreut': 'They say: whom God gladdens',
    'wohl auf o volk das gott erkohrn': 'Up now, O people whom God has chosen',
    'wohlauf o volk das gott erkohren': 'Up now, O people whom God has chosen',
    'wolt ihr euch nun o ihr frommen christen': 'Would ye now, O ye good Christians',
    'befiehl du deine wege': 'Commit thy ways', 'zu dir von herzens grunde': 'To thee from the bottom of my heart',
    'wer in dem schutz des hoechsten ist': 'He who is in the shelter of the Most High',
    'wer in dem schutz des hoechsten': 'He who (is) in the shelter of the Most High',
    'o vater der barmherzigkeit': 'O Father of mercy', 'o vater der barmherzigkeit ich falle': 'O Father of mercy, I fall',
    'o mensch wollest bedenken': 'O man, wouldst thou consider',
    'gott ist mein hirt ich darf nicht mangel leiden': 'God is my shepherd, I need suffer no want',
    'ach gott mein einger trost und heyl': 'Ah God, my only comfort and salvation',
    'merk auf o mensch was ich dir sag': 'Mark, O man, what I tell thee',
    'herr gott wie stek ich doch in noht': 'Lord God, how deep in need I am',
    'christus ist erstanden von des todes banden': 'Christ is risen from the bonds of death',
    'zu dieser osterlichen zeit': 'At this Easter time', 'o herr dich thun wir rufen an': 'O Lord, on thee we call',
    'vater unser im himmels thron': "Our Father on heaven's throne", 'o du allersueste freude': 'O thou sweetest joy',
    'brunnqvell aller gueter': 'Fountain of all good things', 'gott vater aller guetigkeit': 'God, Father of all kindness',
    'sey lob ehr preiss und herrlichkeit': 'Be praise, honour, glory and majesty',
    'o ewigkeit du donner wort': 'O eternity, thou word of thunder',
    'weg traurigkeit weich ungedult': 'Away, sadness; yield, impatience',
    'kommt last euch den herren lehren': 'Come, let the Lord teach you',
    'ach gott wem soll ichs klagen': 'Ah God, to whom shall I lament it',
    'wie lieblich sind dort oben': 'How lovely are, there above',
    'thu rechnung rechnung will gott ernstlich': 'Give account; an account will God in earnest (have)',
    'last uns zugleich jetzt lob dem herren geben': 'Let us now together give praise to the Lord',
    'wohl dem menschen der nicht wandelt': 'Blessed is the man who does not walk',
    'heb hoch des herren herrligkeit': "Lift high the Lord's glory",
    'gott der du aus lauter gnaden': 'God, who out of sheer grace',
    'der herr o koenig steh dir bey': 'The Lord stand by thee, O king',
    'gott unser heyl beschirme du': 'God our salvation, do thou shield',
    'herr nicht schike deine rache': 'Lord, do not send thy vengeance',
    'herr straf mich nicht in deinem zorn': 'Lord, punish me not in thy wrath',
    'wach auf wach auf du sichre welt': 'Wake up, wake up, thou heedless world',
    'bekehre du mich herr': 'Convert thou me, Lord', 'herzlich thut mich erfreuen': 'It heartily gladdens me',
    'o herr gott der du deiner schaar': 'O Lord God, who (hast promised) thy flock',
    'o vater aller frommen': 'O Father of all the godly',
    'herr der du vormahls hast dein land': 'Lord, who formerly hast (looked upon) thy land',
    'ach herr mit deiner huelf erschein': 'Ah Lord, appear with thy help',
    'wend ab deinem zorn lieber gott': 'Turn away thy wrath, dear God',
    'zu dir allein in dieser noht': 'To thee alone in this distress',
    'herr der du erforschest mich': 'Lord, who searchest me',
    'wir danken dir herr jesu christ dass du gen': 'We thank thee, Lord Jesus Christ, that thou to (heaven art gone)'}

def k(line):
    """the key of a first line: its letters, with ß as ss, umlauts written out, and tz, ck and ff made simple"""
    s = line.lower().replace('ß', 'ss').replace('ä', 'ae').replace('ö', 'oe').replace('ü', 'ue').replace("'", '')
    s = ''.join(c for c in unicodedata.normalize('NFKD', s) if not unicodedata.combining(c))
    s = re.sub(r'[^a-z ]', ' ', s.replace('hertz', 'herz').replace('ck', 'k').replace('ff', 'f'))
    return re.sub(r'\s+', ' ', s).strip()

def rows():
    out, rownote = [], {}
    for l in open(os.path.join(HERE, 'riga1708_draft.txt'), encoding='utf-8'):
        if l.startswith('#') or not l.strip(): continue
        image, day, *songs = (x.strip() for x in l.rstrip('\n').split('|'))
        for s in songs:
            notes = []
            if s.endswith('(Buß-Lied.)'):
                s = s[:-len('(Buß-Lied.)')].rstrip(' .'); notes.append('The list adds "(Buß-Lied.)", a song of repentance')
            if k(s) in NOTE: notes.append(NOTE[k(s)])
            if (day, k(s)) == ('Judica.', 'von gott will ich nicht lassen'): notes.append('Printed "nicht nicht"')
            if notes: rownote[(day, s)] = '. '.join(notes)
            out.append((int(image), day, s, '', ''))
    return out, rownote

def titles(name):
    """every title that a list's CSV gives a hymn"""
    with open(os.path.join(K.REPO, 'hymn_tables', name + '.csv'), encoding='utf-8') as f:
        return {r.get(c) for r in csv.DictReader(f) for c in ('first_line', 'same_as', 'original', 'index_title') if r.get(c)}

def tables(ROWS):
    """K.write's naming tables, by key; a line in none of the tables above goes by the lexicon"""
    LF, SM, GL, LN, PAGEKEY = {}, {}, dict(GLOSS), set(), {}
    for _i, _d, line, _p, _r in ROWS:
        key = k(line); PAGEKEY[(line, '')] = key
        if key in LEX: LF[key] = LEX[key]
        elif key in IDX or key in ORIG: LN.add(key)
        elif key in SAME:
            title, src = SAME[key]
            if title not in titles(src): raise SystemExit(f'{title!r} is no title of {src}')
            SM[key] = (title, K.why([src])); LN.add(key)
        else:
            c = None if key in NOT_LEX else K.lex(line)
            if c: LF[key] = c
            else: LN.add(key)
    for key in LF:                      # the lexicon's English for a lexicon hymn, but for a line cut short or longer
        if key not in LEX: GL.pop(key, None)
    unused = (set(LEX) | set(IDX) | set(SAME) | set(ORIG) | set(GLOSS)) - set(PAGEKEY.values())
    if unused: raise SystemExit(f'no line of the list goes by {sorted(unused)}')
    return dict(LEX_FORCE=LF, IDX=IDX, SAME=SM, ORIG=ORIG, LEX_NO=LN, GLOSS=GL, PROBABLE=PROBABLE, PAGEKEY=PAGEKEY, LANG=LANG)

if __name__ == '__main__':
    ROWS, ROWNOTE = rows()
    if sys.argv[1:] == ['names']:
        t = tables(ROWS); c = collections.Counter(k(r[2]) for r in ROWS)
        for key, n in sorted(c.items()):
            print(n, '|', key, '|', t['LEX_FORCE'].get(key) or t['IDX'].get(key) or t['SAME'].get(key) or t['ORIG'].get(key) or '-')
    else:
        K.write(CSV, ROWS, DAYMAP, DAYNOTE=DAYNOTE, ROWNOTE=ROWNOTE, **tables(ROWS))
        K.check(CSV)
