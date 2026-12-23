"""fix_sl1787.py: the Silesian hymnal of 1787 (Breslau, Korn; MDZ bsb10590338), its "Register auf die Sonn- und Fest-Tags-
Evangelien und Episteln" (canvases 1200-1214), from the draft (parse_sl1787.py) to rows: ROWS (canvas, heading, first line |
SECTION: | NOTE:, page, reading[, ('STZ', stanza, song)]). Decisions by draft line (23 Dec 2026)."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from regpaths import WORK, REPO
import os, re, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
D = WORK + '/sl1787'
dr = [l.rstrip('\n').split('\t') for l in open(f'{D}/draft.txt', encoding='utf-8')]

HEADS = {1: 'Am 1. Advent.', 19: 'Am 2. Advent.', 37: 'Am 3. Advent.', 53: 'Am 4. Advent.', 69: 'Am 1. Weyhnachts-Feyertage.',
         80: 'Am 2. Weyhnachts-Feyertage.', 95: 'Am 3. Weyhnachts-Feyertage.', 106: 'Am Sonnt. nach Weyhnachten.',
         120: 'Am Neu-Jahrs-Tage.', 136: 'Am Sonnt. nach dem N. Jahr.', 149: 'Auf das Fest der Erscheinung.',
         162: 'Am 1. Sonnt. nach Epiphan.', 175: 'Am 2. Sonnt. nach Epiphan.', 191: 'Am 3. Sonnt. nach Epiphan.',
         207: 'Am 4. Sonnt. nach Epiphan.', 234: 'Am 6. Sonntage nach Epiphan.', 242: 'Am Sonntage Septuagesimä.',
         260: 'Am Sonntage Sexagesimä.', 289: 'Am Sonntage Invocavit.', 307: 'Am Sonntage Reminiscere.', 331: 'Am Sonntage Oculi.',
         350: 'Am Sonntage Lätare.', 365: 'Am Sonntage Judica.', 382: 'Am Sonntage Palmarum.', 393: 'Am grünen Donnerstage.',
         415: 'Am Oster-Montage.', 425: 'Am Oster-Dienstage.', 433: 'Am Sonntage Quasimodogeniti.',
         445: 'Am Sonntage Miseric. Domini.', 460: 'Am Sonntage Jubilate.', 475: 'Am Sonntage Cantate.',
         500: 'Am Fest der Himmelfahrt.', 511: 'Am Sonntage Exaudi.', 523: 'Am heiligen Pfingst-Feste.', 536: 'Am Pfingst-Montage.',
         546: 'Am Pfingst-Dienstage.', 556: 'Am Feste der heil. Dreyeinigkeit.', 570: 'Am 1. Sonntage nach Trinitatis.',
         587: 'Am II. Sonnt. nach Trinitatis.', 601: 'Am III. Sonnt. nach Trinitatis.', 615: 'Am IV. Sonnt. nach Trinitatis.',
         630: 'Am V. Sonnt. nach Trinitatis.', 644: 'Am VI. Sonnt. nach Trinitatis.', 656: 'Am VII. Sonnt. nach Trinitatis.',
         667: 'Am VIII. Sonnt. nach Trinitatis.', 682: 'Am IX. Sonnt. nach Trinitatis.', 697: 'Am X. Sonntage nach Trinitatis.',
         713: 'Am XI. Sonntage nach Trinitatis.', 724: 'Am XII. Sonnt. nach Trinitatis.', 749: 'Am XIV. Sonnt. nach Trinitatis.',
         764: 'Am XV. Sonnt. nach Trinitatis.', 779: 'Am XVI. Sonnt. nach Trinitatis.', 792: 'Am XVII. Sonnt. nach Trinit.',
         806: 'Am XVIII. Sonntage nach Trinit.', 821: 'Am XIX. Sonnt. nach Trinitatis.', 835: 'Am XX. Sonnt. nach Trinitatis.',
         849: 'Am XXI. Sonnt. nach Trinitatis.', 863: 'Am XXII. Sonnt. nach Trinitatis.', 907: 'Am XXV. Sonnt. nach Trinit.',
         924: 'Am XXVI. Sonnt. nach Trinit.', 943: 'Am Fest-Tage St. Thomä.', 956: 'Am XXVII. Sonnt. nach Trinit.',
         978: 'Am Fest Mariä Reinigung.', 994: 'Am Fest-Tage St. Matthiä.', 1005: 'Am Fest Mariä Verkündigung.',
         1028: 'Am Fest-Tage St. Joh. des Täufers.', 1051: 'Am Fest-Tage Mariä Magdal.', 1085: 'Am Fest-Tage St. Matthäi.',
         1095: 'Am Fest-Tage Michaelis.', 1118: 'Bey Braut-Messen.'}
SKIP = {71, 303, 459, 686, 763, 917, 1130}
# lines the OCR merged: ('HEAD', heading) | ('READ', 'Gospel'|'Epistle') | ('SEC', words) | ('SONG', line, page)
# | ('STZ', stanza, page, stanza no., song)
REPL = {202: [('READ', 'Epistle'), ('SONG', 'Herzallerliebster Gott', 752)], 220: [('READ', 'Epistle'), ('SONG', 'Gott, du frommer Gott', 762)],
        223: [('HEAD', 'Am 5. Sonntage nach Epiphan.'), ('READ', 'Gospel'), ('SEC', 'Die Lieder vom jüngsten Tage 390-402')],
        279: [('HEAD', 'Am Sonntage Quinquagesimä oder Esto mihi.'), ('READ', 'Gospel'), ('SEC', 'Die Paßions-Lieder 257-334')],
        286: [('READ', 'Epistle'), ('SONG', 'Mein Gott und Vater, gib du', 539)], 376: [('READ', 'Epistle'), ('SONG', 'Wo soll ich fliehen hin', 1002)],
        398: [('HEAD', 'Am Char-Freytage.'), ('SEC', 'Die Lieder vom Begräbniß Christi 335-343')],
        403: [('HEAD', 'Am heiligen Oster-Feste.')], 412: [('READ', 'Epistle'), ('SONG', 'Erschienen ist der herrliche Tag', 351)],
        416: [('READ', 'Gospel'), ('SONG', 'Herr, allerhöchster Gott, von', 462)], 423: [('READ', 'Epistle'), ('SONG', 'Herzallerliebster Gott, der', 758)],
        490: [('HEAD', 'Am Sonnt. Rogate oder Vocem Jucunditatis.'), ('READ', 'Gospel'), ('SEC', 'Die Lieder vom Gebeth 692-705')],
        496: [('STZ', 'Amen mit Mund', 730, '6', 'Lobet Gott unsern Herren')],
        521: [('READ', 'Epistle'), ('SONG', 'Allein zu dir, Herr Jesu Christ', 940)], 554: [('READ', 'Epistle'), ('SONG', 'Es woll uns Gott genädig', 745)],
        567: [('READ', 'Epistle'), ('SEC', 'Die Fest-Lieder 374-390')], 610: [('READ', 'Epistle')],
        658: [('SEC', 'Siehe am Sonntage Lätare'), ('SONG', 'Es woll uns Gott genädig', 745)],
        664: [('SEC', 'Die Lieder des vorhergehenden Sonntags'), ('SONG', 'Es ist das Heil uns kommen', 454)],
        728: [('SONG', 'Nun dancket alle Gott', 734)], 735: [('READ', 'Epistle'), ('SONG', 'Wer Gott vertraut, hat wohl', 96)],
        738: [('HEAD', 'Am XIII. Sonnt. nach Trinitatis.'), ('READ', 'Gospel'), ('SEC', 'Von den heil. zehn Geboten und unserm geistlichen Elende 11-26')],
        760: [('READ', 'Epistle'), ('SONG', 'Ich ruf zu dir, Herr Jesu Christ', 855)],
        808: [('SEC', 'Siehe am 13. Sonntage nach Trinitatis'), ('SONG', 'Allein zu dir, Herr Jesu Christ', 940)],
        832: [('READ', 'Epistle'), ('SONG', 'Mein Gott und Vater, gieb', 539)],
        878: [('HEAD', 'Am XXIII. Sonnt. nach Trinit.'), ('READ', 'Gospel'), ('SONG', 'In dich hab ich gehoffet, Herr', 896)],
        892: [('HEAD', 'Am XXIV. Sonntag nach Trinit.'), ('READ', 'Gospel'), ('SEC', 'Sterbe- und Begräbniß-Lieder 569-673')],
        933: [('STZ', 'Denn wird er leibh.', 209, '10', 'Menschen-Kind merck eben')],
        934: [('HEAD', 'Am Fest-Tage St. Andreä.'), ('SEC', 'Die Advent-Lieder 194-218')],
        968: [('STZ', 'Am jüngsten Tag', 375, '12', 'Als vierzig Tag nach Ostern')],
        969: [('HEAD', 'Am Fest-Tage Pauli Bekehr.'), ('SONG', 'Kommt her zu mir, spricht', 536)],
        1020: [('HEAD', 'Am Fest-Tage St. Philippi und Jacobi.'), ('SONG', 'Ach Gott, wie manches Herzel.', 154)],
        1043: [('HEAD', 'Am Fest-Tage St. Petri und Pauli.'), ('SONG', 'Herr Gott dich loben wir', 721)],
        1048: [('HEAD', 'Am Fest-Tage Mariä Heimsuchung.'), ('SONG', 'Meine Seele erhebt den', 731)],
        1058: [('HEAD', 'Am Fest-Tage St. Jacobi.'), ('SONG', 'Kommt her zu mir, spricht', 536)],
        1065: [('HEAD', 'Am Fest-Tage St. Bartholomäi.'), ('SONG', 'Ich ruf zu dir, Herr Jesu Chr.', 855)],
        1075: [('HEAD', 'Am Fest-Tage Johannis Enthauptung.'), ('SONG', 'Ach Gott, wie manches Herzel.', 154)],
        1111: [('HEAD', 'Am Fest-Tage St. Simonis und Judä.'), ('SONG', 'In dich hab ich gehoffet', 896)]}
REPL.update({
    166: [('SONG', 'Dieß sind die heilgen zehn Gebot', 11), ('SONG', 'Gott ist mein Licht, der Herr', 108)],
    187: [('SONG', 'Dieß sind die heilgen zehn Gebot', 11), ('SONG', 'Mein Gott und Vater gieb', 539)],
    218: [('STZ', 'Nun hilf uns', 721, 'part', 'Herr Gott dich loben wir')],
    285: [('STZ', 'In meines', 66, '3', 'Valet will ich dir geben'), ('STZ', 'Darum, o', 25, '13', 'Was willt du armer Erdenkloß')],
    304: [('READ', 'Epistle'), ('SONG', 'Ich bin bey Gott in Gnaden', 463)],
    333: [('SEC', 'Die Lieder am Sonntage Invocavit'), ('SONG', 'Nun freut euch lieben Christen', 480)],
    341: [('STZ', 'O heilger Geist', 87, '4', 'Allein Gott in der Höh sey Ehr')],
    362: [('SONG', 'Dieß sind die heilgen zehn Gebot', 11), ('SONG', 'Nun freut euch lieben Christen', 480)],
    579: [('STZ', 'Gute Nacht', 173, '5', 'Jesu meine Freude, meines')],
    622: [('SONG', 'Dieß sind die heilgen zehn Gebot', 11), ('SONG', 'Herzlich lieb hab ich dich, o', 753)],
    625: [('STZ', 'Gib mir nach', 940, '3', 'Allein zu dir, Herr Jesu Christ')],
    643: [('SONG', 'Hilf mir, mein Gott, hilf, daß', 529), ('SONG', 'Du sagst mir zu, o frommer', 744)],
    647: [('SONG', 'Dieß sind die heilgen zehn Gebot', 11), ('SONG', 'Durch Adams Fall ist ganz', 18)],
    653: [('STZ', 'Behüte mich vor', 529, '4', 'Hilf mir, mein Gott, hilf, daß'), ('READ', 'Epistle'), ('SONG', 'Gott, da ich sonst keinen Rath', 921)],
    718: [('STZ', 'Ich Sünden', 316, '5', 'O theures Blut, o rothe')],
    783: [('SONG', 'Ach Gott wie manches Herzeleid', 154), ('SONG', 'Ach treuer Gott, barmherzigs', 874)],
    855: [('SONG', 'Von Gott will ich nicht lassen', 91), ('SONG', 'Treuer Gott, ich muß dir', 865)],
    1027: [('STZ', 'Meine Wohnung', 382, '5', 'Herr, auf Erden muß ich leiden'), ('STZ', 'Ob mir schon die', 592, '8', 'Freu dich sehr, o meine Seele')],
    1073: [('STZ', 'Der zeitlichen', 121, '11', 'Warum betrübst du dich, mein Herz')],
    1083: [('STZ', 'Darum auf', 943, '3', 'Aus tiefer Noth')]})
REPL.update({798: [('SEC', 'Die allgemeinen Sonn- und Festtags-Lieder'), ('STZ', 'Weg mit', 173, '4', 'Jesu meine Freude, meines')]})
REPL.update({513: [('SEC', 'Lieder vom heil. Geiste 402-426')], 571: [('READ', 'Gospel'), ('SONG', 'Kommt her zu mir, spricht', 536)],
             589: [('SONG', 'Sollt ich meinem Gott nicht', 739)], 650: [('SEC', 'Von der Rechtfertigung 441-495')],
             865: [('SEC', 'Die Buß-Lieder 927-1002')], 1119: [('SEC', 'Vom Vertrauen auf die göttliche Vorsorge 66-129')]})
# sections whose span the OCR broke or misread
SECTXT = {3: 'Die Advents-Lieder, so alle 4 Sonntage zu [singen] 194-218', 21: 'Die Advents-Lieder 194-218',
          70: 'Von Weyhnachten bis Mariä Reinigung werden die Lieder von der Geburt Christi gesungen 218-257',
          92: 'Die Jesus-Lieder insgemein 153-194', 99: 'Die Jesus-Lieder von 153-194',
          113: 'Weil es der letzte Sonntag im Jahre, die Danck- und Lob-Lieder 705-748', 121: 'Die Neu-Jahrs-Lieder 137-158',
          154: 'Die Danck- und Lob-Lieder 705-742', 177: 'Die Lieder vom Vertrauen auf die göttliche Vorsorge 66-129',
          237: 'Die Jesus-Lieder 153-194', 321: 'Wie auch Trost- u. Ermunterungs-Lieder 873-915', 352: 'Die Lieder vom Vertrauen auf die göttliche Vorsorge 66-129',
          395: 'und Abendmahls-Lieder 1003-1037', 525: 'Die Pfingst-Lieder 402-426', 558: 'Die Fest-Lieder 27-42',
          563: 'Nebst den andern Liedern von der heil. Taufe 915-926', 593: '[Ge]beth-Lieder vor die christliche Kirche 426-441',
          603: 'Siehe den Sonnt. Miseric. Domini, und die Buß-Lieder 927-1002', 715: 'Die Buß-Lieder 927-1002',
          766: 'Die Lieder vom Vertrauen auf die göttliche Vorsorge p. 66-129', 781: 'Siehe die Sterbe- und Begräbniß-Lieder 569-673',
          823: 'Die Buß-Lieder 927-1002', 921: 'Die Lieder vom jüngsten Gerichte 390-402', 958: 'Die Lieder vom jüngsten Gerichte 390-402',
          1047: 'und andere Lieder von der christlichen Kirche 426-441', 1052: 'Die Buß-Lieder 927-1002'}
# pages the OCR misread (read on the image; or a digit it lost, as the register of songs and the body give it)
PG = {534: 27, 35: 169, 76: 173, 125: 707, 210: 95, 228: 108, 275: 762, 827: 762, 292: 31, 330: 548, 681: 414, 748: 490, 1008: 721,
      1128: 1150, 258: 165, 270: 757}
REPL[385] = [('SEC', 'und vom heiligen Abendmahl 1003-1037')]
REPL[380] = [('SONG', 'Ein Lämmlein geht und trägt', 276)]
REPL[435] = [('SONG', 'Allein zu dir, Herr Jesu Christ', 940)]
REPL[285] = [('STZ', 'In meines', 661, '3', 'Valet will ich dir geben'), ('STZ', 'Darum, o', 25, '13', 'Was willt du armer Erdenkloß')]
REPL[341] = [('STZ', 'O heilger Geist', 27, '4', 'Allein Gott in der Höh sey Ehr')]
REPL[423] = [('READ', 'Epistle'), ('SONG', 'Herzallerliebster Gott, der', 752)]
# the register's misprints (read on the image; the body gives the song's page): line -> (printed, right, note)
MIS = {421: (153, 154, 'p. 153; the song begins on p. 154, as the register prints it on other days'),
       844: (153, 154, 'p. 153; the song begins on p. 154, as the register prints it on other days'),
       428: (101, 102, 'p. 101; the song begins on p. 102'), 491: (472, 471, 'p. 472; the song begins on p. 471'),
       506: (163, 193, 'p. 163; the song is on p. 193, as the register prints it on other days'),
       654: (260, 290, 'p. 260; the song is on p. 290'),
       728: (734, 735, 'p. 734, where "Nicht so schläfrig, meine Seele" stands; the song is on p. 735'),
       755: (730, 736, 'p. 730; the song is on p. 736, as the register prints it on other days'),
       817: (726, 720, 'p. 726; the song is on p. 720'), 870: (740, 741, 'p. 740; the song begins on p. 741'),
       876: (749, 745, 'p. 749; the song is on p. 745, as the register prints it on other days'),
       915: (908, 902, 'p. 908; the song is on p. 902'), 961: (416, 417, 'p. 416; the song begins on p. 417'),
       963: (689, 688, 'p. 689; the song begins on p. 688'),
       1037: (121, 125, 'p. 121, where "Warum betrübst du dich, mein Herz" stands; the song begins on p. 125'),
       455: (735, 736, 'p. 735; the song begins on p. 736'),
       618: (737, 736, 'p. 737; the song begins on p. 736, as the register prints it on other days')}
JOINPAGE = {92: 93, 154: 155}       # a span whose end the OCR set on a line of its own
WORD = {'Jefu': 'Jesu', 'Jeju': 'Jesu', 'Iefu': 'Jesu', 'Icjum': 'Jesum', 'Jestun': 'Jesum', 'Geel': 'Seel', 'Hersel': 'Herzel.',
        'Herkel': 'Herzel.', 'Herheleid': 'Herzeleid', 'Hergeleid': 'Herzeleid', 'Hers': 'Herz', 'Herse': 'Herze', 'Herk': 'Herz',
        'får': 'für', 'Fit': 'Ist', 'Iit': 'Ist', 'lossen': 'lassen', 'laffen': 'lassen', 'Leß': 'Laß', 'lah': 'laß', 'lak': 'laß',
        'Chriffen': 'Christen', 'Chrifft': 'Christi', 'Chrif': 'Christ', 'Chrift': 'Christ', 'Chriß': 'Christ', 'Bestiehl': 'Befiehl',
        'Befehl': 'Befiehl', 'Gegen': 'Segen', 'Gres': 'Freu', 'lichen': 'lieben', 'Sohir': 'Sohn', 'ost': 'oft', 'tieser': 'tiefer', 'schren': 'schrey',
        'froininer': 'frommer', 'frominer': 'frommer', 'Gort': 'Gott', 'Herballerliebter': 'Herzallerliebster',
        'Herhallerliebter': 'Herzallerliebster', 'Herballerlichster': 'Herzallerliebster', 'Scy': 'Sey', 'sen': 'sey', 'thr': 'ihr',
        'dngkhliches': 'ängstliches', 'dish': 'dich', 'gehoffset': 'gehoffet', 'Weit': 'Welt', 'safe': 'süße', 'sisse': 'süsse',
        'schin': 'schön', 'Seuch': 'Zeuch', 'Uuser': 'Unser', 'Himinelreich': 'Himmelreich', 'Note': 'Noth', 'mandes': 'manches',
        'Igenddig': 'genädig', 'genddig': 'genädig', 'genddia': 'genädig', 'Quarum': 'Warum', 'Dick': 'Dieß', 'Nimis': 'Nimm', 'dud': 'du',
        'Trener': 'Treuer', 'Herklich': 'Herzlich', 'Komint': 'Kommt', 'Ainen': 'Amen', 'D': 'O', 'Here': 'Herr', 'Iefu': 'Jesu',
        'liebtes': 'liebstes', 'Nur': 'Nun', 'nithen': 'nöthen', 'Gelobet': 'Gelobet', 'senst': 'seyst', 'betrubst': 'betrübst',
        'heilgen': 'heilgen', 'Gottess': 'Gottes', 'Dancke': 'Dancke', 'måde': 'müde', 'schiues': 'schönes', 'Weyhnachts': 'Weyhnachts',
        'Herrn': 'Herrn', 'G.': 'G.', 'gans': 'ganz', 'gank': 'ganz', 'gang': 'ganz', 'ift': 'ist', 'isf': 'ist', 'tt': 'ist',
        'Morgens': 'Morgenst.', 'leuchter': 'leuchtet', 'Veter': 'Vater', 'Gott ,': 'Gott,', 'mle': 'mir', 'Mle': 'mir', 'bilf': 'hilf',
        'beiligen': 'heiligen', 'helliger': 'heiliger', 'Lieve': 'Liede', 'Liedo': 'Liede', 'Stede': 'Liede', 'Hornlich': 'Herzlich',
        'Hummels': 'Himmels', 'Domrer': 'Donner', 'innaften': 'jüngsten', 'Ain': 'Am', 'Begedbnik': 'Begräbniß', 'Uuser': 'Unser',
        'unfern': 'unsern', 'unfer': 'unser', 'Schuh': 'Schutz', 'Schus': 'Schutz', 'Geit': 'Geist', 'kirbe': 'stirbt', 'Hochst': 'Höchst',
        'Stunds': 'Stünd', 'Seuch': 'Zeuch', 'lied': 'lieb', 'bos': 'hab', 'dngstliches': 'ängstliches', 'Erdenklos': 'Erdenkloß',
        'Feks': 'Fest', 'Pakions': 'Paßions', 'Buk': 'Buß', 'Suk': 'Buß', 'Buzz': 'Buß', 'Laufe': 'Taufe', 'Geft': 'Fest'}

def clean(t):
    t = t.replace('ſ', 's').replace('ă', 'ä')
    t = re.sub(r"^[\s'•*+(\-,.|=:]+|[\s'•*+$#|,=:]+$", '', t)
    t = re.sub(r'^(und Fest\s*[,.-]?\s*Tage\s*[.,]*\s*)', '', t)
    t = re.sub(r'^(Aus|aus|Hus|Mus)\s+de[nm]\s+(Dem\s+)?(Lie|Vie|Hede|Stede|Lied)\w*\s*[:;,.]?\s*', '', t)
    t = re.sub(r'\s+([,.;:!?])', r'\1', t)
    t = re.sub(r'\s*-\s+', '-', t).replace('-,', ',')
    w = t.split(' ')
    w = [WORD.get(x.rstrip(',.!'), x.rstrip(',.!')) + x[len(x.rstrip(',.!')):] for x in w]
    t = ' '.join(w)
    t = re.sub(r'\b(\w+) \1\b', r'\1', t)
    t = re.sub(r'\b(\w)\1? \1(\w+)', r'\1\2', t) if False else t
    return t.replace(',,', ',').replace(', ,', ',').strip(' ,.')

def page_of(p):
    p = p.replace(' ', '')
    if re.fullmatch(r'r?\d{1,4}', p): return int(p.lstrip('r'))
    return p
ROWLINE = []
FIX = {}
def build():
    rows = []; head = None; rd = ''; c = None
    for n, p in enumerate(dr, 1):
        c = int(p[0])
        if n in SKIP or n in JOINPAGE.values(): continue
        items = REPL.get(n)
        if items is None:
            kind = p[2]
            if n in HEADS: items = [('HEAD', HEADS[n])]
            elif kind == 'READ': items = [('READ', 'Gospel' if re.match(r'^[-.\s]*Ev', p[3]) else 'Epistle')]
            elif kind == 'SEC' or n in SECTXT: items = [('SEC', SECTXT.get(n) or clean(p[3]) + ' ' + p[4])]
            elif kind == 'SONG': items = [('SONG', clean(p[3]), PG.get(n, page_of(p[4])))]
            elif kind == 'STZ': items = [('STZ', clean(p[3]), PG.get(n, page_of(p[4])), p[6], clean(p[5]))]
            else: raise SystemExit(f'line {n}: {p}')
        for it in items:
            if it[0] == 'HEAD': head = it[1]; rd = '' if head == 'Bey Braut-Messen.' else ''; continue
            if it[0] == 'READ': rd = it[1]; continue
            if it[0] == 'SEC': rows.append((c, head, 'SECTION:' + it[1], '', rd)); ROWLINE.append(n); continue
            if n in MIS and it[0] in ('SONG', 'STZ'):
                assert it[2] == MIS[n][0], (n, it, MIS[n]); FIX[(head, it[1])] = (MIS[n][1], 'The register prints ' + MIS[n][2])
            if it[0] == 'SONG': rows.append((c, head, it[1], it[2], rd)); ROWLINE.append(n); continue
            rows.append((c, head, it[1], it[2], rd, ('STZ', it[3], it[4]))); ROWLINE.append(n)
    # a day whose "Evangelium." the OCR lost: its rows before "Epistel." are the Gospel's
    days = collections.defaultdict(list)
    for i, r in enumerate(rows): days[r[1]].append(i)
    for h, idx in days.items():
        if any(rows[i][4] for i in idx):
            for i in idx:
                if rows[i][4]: break
                rows[i] = rows[i][:4] + ('Gospel',) + rows[i][5:]
    return rows

ROWS = build()
if __name__ == '__main__':
    cnt = collections.Counter('SEC' if r[2].startswith('SECTION:') else 'STZ' if len(r) > 5 else 'SONG' for r in ROWS)
    print(len(ROWS), dict(cnt), 'days:', len({r[1] for r in ROWS}), collections.Counter(r[4] for r in ROWS))
