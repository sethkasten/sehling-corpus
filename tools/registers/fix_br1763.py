"""fix_br1763.py: Brieg 1763's "Das andere Register auf die Sonn- und Festtage" (MDZ bsb11288554, canvases 728-740), from
the draft (parse_br1763.py, draft.txt) to rows: ROWS (canvas, heading, first line | SECTION: | NOTE:, page, reading),
FIX, ROWNOTE, STZ (the stanza rows' songs). The register cites the book's pages (page p is canvas p + 20). Every page
was checked against the first register (canvases 717-727) and the body; where they disagree, on the register's image.
Decisions by draft line (23 Dec 2026). One list a day, with no reading; the stanzas ("v. N.") stand at each day's end."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from regpaths import WORK, REPO
import os, re, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from br_heads import HEADS
D = WORK + '/br1763'
dr = [l.rstrip('\n').split('\t') for l in open(f'{D}/draft.txt', encoding='utf-8')]

# running heads ("Das andere Register"), catchwords, the halves of the title "Auf die Gedächtnistage der Apostel und andere
# Feste" (879, 921), and figures the OCR set on a line of their own (taken into REPL on the line before)
SKIP = {4, 83, 168, 254, 255, 299, 340, 341, 379, 427, 428, 511, 512, 595, 596, 636, 640, 679, 681, 684, 685, 728, 770, 771,
        790, 831, 834, 837, 843, 859, 860, 879, 921, 942, 943, 1027, 1028, 1131}
# the parts of the book a day's list names ("Die Advents-Lieder insgemein 46"): notes, not rows
SEC = {3: 'Die Advents-Lieder insgemein 46', 17: 'Von der auferstehung 622', 44: 'Die Weyhnachts-Lieder 60',
       63: 'JEsus-Lieder 196', 71: 'Lob- und Dank-Lieder 409', 74: 'Die Neu-Jahrs-Lieder 81', 75: 'JEsus-Lieder 169',
       98: 'Lob- und Dank-Lieder 409', 151: 'Von der Christl. Kirche 229', 159: 'Von der Christl. Kirche 229',
       170: 'Paßions-Lieder 90', 171: 'Von der Rechtfertigung 293', 190: 'Creutz-Lieder 513',
       191: 'Von der Geduld u. Gelass. 532', 214: 'Von der Schöpfung und ꝛc. 10', 215: 'Tisch-Lieder 491',
       226: 'JEsus-Lieder 196', 234: 'Paßions-Lieder 90', 246: 'Communion-Lieder 311', 271: 'Oster-Lieder insgemein 140',
       329: 'Creutz-Lieder 513', 330: 'Von der Geduld u. Gelass. 532', 355: 'Beth-Lieder 382',
       368: 'Himmelfahrtslieder insg. 160', 397: 'Pfingstlieder insgemein 198', 438: 'Von GOtt u. der heil. Dreyein. 1',
       439: 'Von der heiligen Tauffe 248', 454: 'Von der Ewigkeit 631', 474: 'Von der Christl. Kirche 229',
       475: 'Vom Worte GOttes 236', 490: 'Buß-Lieder insgemein 253', 539: 'Von der Rechtfertigung 293',
       552: 'Von der Schöpfung und ꝛc. 10', 568: 'Von der Christl. Kirche 229', 569: 'Vom Worte GOttes 236',
       618: 'Buß-Lieder 255', 619: 'Von der Rechtfertigung 293', 687: 'Von der Schöpfung und ꝛc. 10', 703: 'Vom Tode 565',
       750: 'Buß-Lieder 255', 785: 'Creutz-Lieder 513', 786: 'Von der Geduld u. Gelass. 532', 802: 'Buß-Lieder 256',
       816: 'Von der Christl. Kirche 229', 829: 'Vom Tode 565', 849: 'Von der Auferst. und ꝛc. 622',
       867: 'Von der Auferst. und ꝛc. 622', 868: 'Von der Ewigk. Himmel ꝛc. 631', 906: 'Von der Auferst. und ꝛc. 622',
       907: 'Von der Ewigk. Himmel ꝛc. 631', 967: 'Lob- und Dank-Lieder 409', 1010: 'Von der Christl. Kirche 229',
       1011: 'Vom Worte GOttes 236', 1022: 'Lob- und Dank-Lieder 409', 1034: 'Buß-Lieder 255', 1085: 'Buß-Lieder 255',
       1095: 'Michaelis-Lieder 215', 1122: 'Von der Schöpfung u. Erhalt. 10'}
# lines the OCR merged, split or misread: what the register prints (read on the image)
REPL = {9: [('SONG', 'Adam hat im paradies', 60)], 30: [('SONG', 'Von GOtt will ich nicht', 33)],
        85: [('SONG', 'In dich hab ich gehoffet', 399)], 105: [('SONG', 'Mensch, wilt du leben', 248)],
        113: [('SONG', 'Wer nur den lieben', 561)], 116: [('STZ', "Die hoffnung wart't", 298, 11)],
        124: [('STZ', 'Er wird euch reichlich', 422, 7)], 160: [('SONG', 'GOtt der Vater wohn', 5)],
        165: [('STZ', 'Was dir gereicht zu', 437, 6)], 181: [('SONG', 'GOtt der Vater wohn', 5)],
        201: [('STZ', "Die hoffnung wart't", 298, 11)], 248: [('SONG', 'Folget mir, rufft uns', 364)],
        249: [('SONG', 'Hilf GOtt, daß mirs', 105)], 287: [('STZ', 'JEsu, du edler', 533, 13)],
        322: [('SONG', 'Von GOtt will ich nicht', 33)], 332: [('SONG', 'Auf meinen lieben GOtt', 11)],
        343: [('SONG', 'Meine seele, laß es gehen', 650)], 356: [('SONG', 'Litaney', 384)],
        362: [('SONG', 'Wenn ich in angst und', 36)], 408: [('STZ', 'O H. G. du werthe cron', '', 9)],
        451: [('STZ', 'Ach ich bin lebendig', 202, 2)], 452: [('STZ', 'Nun, HErr, mein', 211, 6)],
        466: [('SONG', 'Von GOtt will ich nicht', 33)], 472: [('STZ', 'Laß dein engel mit', 577, 9)],
        503: [('STZ', 'O wie hast du meine', 429, 5)], 524: [('SONG', 'Befiehl du deine wege', 11)],
        526: [('SONG', 'Wer nur den lieben', 561)], 635: [('SONG', 'O daß ich tausend', 425)],
        644: [('STZ', 'Lobt ihn mit herz', 33, 5)], 656: [('SONG', 'HErr Christ, der einge', 51)],
        676: [('SONG', 'Aus tieffer noth schrey', 259)], 678: [('SONG', 'Laß mich dein seyn', 401)],
        680: [('SONG', 'Schaffet, schaffet', 350)], 682: [('STZ', 'Nimm an dis dankopff.', 492, 4)],
        683: [('STZ', 'Ich rief dem HErrn', 426, 4)], 747: [('STZ', 'Dir ist alles übergeben', 165, 4)],
        763: [('STZ', 'Mein sünd mich', 615, 2)], 764: [('STZ', 'Was mein herze', 202, 4)],
        772: [('SONG', 'Auf! seele, JEsus', 360)], 789: [('SONG', 'Wer GOtt vertraut', 37)],
        808: [('SONG', 'Es ist das heil uns', 297)], 809: [('SONG', 'Hilf mir, mein GOtt', 344)],
        813: [('SONG', 'Nun hilf uns, HErr, den', 416)], 826: [('STZ', 'Mache zu schanden', 523, 2)],
        830: [('SONG', 'Wie bist du, seele', 562)], 833: [('SONG', 'Was mein GOtt will', 559)],
        836: [('SONG', "Ich hab's verdient", 543)], 840: [('SONG', 'Von GOtt will ich nicht', 33)],
        841: [('SONG', 'JEsus Christus unser', 153)], 842: [('SONG', 'JEsu, kraft der blöden', 224)],
        861: [('SONG', 'Halt an, mein herz', 342)], 884: [('SONG', 'JEsu meine freude', 179)],
        900: [('STZ', 'Nun ergreiff ich', 194, 10)], 919: [('STZ', 'Wach auf, o mensch', 635, 13)],
        928: [('SONG', 'Auf meinen lieben GOtt', 11)], 929: [('SONG', 'Von GOtt will ich nicht', 33)],
        933: [('STZ', "Ihr aber werd't nach", 370, 15)], 934: [('STZ', 'Amen mit mund und', 421, 6)],
        980: [('STZ', 'HErr, entzünde mein', 429, 2)], 994: [('STZ', 'Meine wohnung', 166, 5)],
        1004: [('SONG', 'Allein GOtt in der höh', 1)], 1050: [('SONG', 'Was GOtt thut, das ist w.', 558)],
        1056: [('SONG', 'Warum betrübst du dich', 33)], 1060: [('SONG', 'Ich ruff zu dir, HErr JEsu C.', 395)],
        1064: [('SONG', 'Von GOtt will ich nicht', 33)],
        1070: [('STZ', 'Der zeitlichen ehr will', 34, 11), ('STZ', 'Ihr aber werdt nach', 376, 15)],
        1118: [('SONG', 'Von GOtt will ich nicht', 33)], 1123: [('SONG', 'GOtt der Vater wohn uns bey', 5)],
        1130: [('SONG', 'Nichts ist schöner und', 510)]}
# the HEAD of Trinity 2 stands on 473; the OCR took "Am" into the stanza on the line before it
REPL[472] = [('STZ', 'Laß dein engel mit', 577, 9)]
# pages the OCR misread (read on the image; or a digit it lost, as the first register and the body give it)
PG = {31: 58, 120: 550, 121: 559, 133: 531, 149: 51, 194: 187, 198: 419, 210: 532, 219: 538, 230: 399, 284: 632, 337: 532,
      344: 559, 349: 423, 351: 204, 360: 184, 393: 546, 447: 51, 461: 601, 570: 628, 603: 525, 638: 421, 653: 532,
      677: 395, 698: 394, 735: 282, 761: 620, 774: 628, 944: 588, 947: 361, 997: 421, 1012: 532}
# the register's misprints (read on the image): line -> (printed, right, note)
MIS = {35: (259, 249, 'p. 259, where "Aus tieffer noth schrey ich zu dir" begins; the song is on p. 249'),
       138: (231, 232, 'p. 231; the song is on p. 232, as the register prints it on other days'),
       183: (390, 399, 'p. 390; the song is on p. 399, as the register prints it on other days'),
       239: (153, 133, 'p. 153; the song is on p. 133'), 264: (153, 133, 'p. 153; the song is on p. 133'),
       273: (134, 143, 'p. 134; the song is on p. 143'),
       346: (426, 427, 'p. 426, where "Sey lob und ehr dem höchsten gut" begins; the song is on p. 427, as the register prints it on other days'),
       40: (360, 380, 'p. 360; the stanza is on p. 380'), 100: (224, 424, 'p. 224; the stanza is on p. 424'),
       377: (297, 197, 'p. 297; the stanza is on p. 197'), 487: (297, 197, 'p. 297; the stanza is on p. 197'),
       394: (547, 533, "p. 547, the page of the next line's stanza; this stanza is on p. 533"),
       423: (376, 375, 'p. 376; the stanza begins at the foot of p. 375'),
       492: (263, 262, 'p. 263, where the song ends; it begins on p. 262, as the register prints it on Quasimodogeniti'),
       506: (145, 245, 'p. 145; the song is on p. 245'),
       516: (224, 424, 'p. 224, where "JEsu, kraft der blöden herzen" stands; the song is on p. 424'),
       531: (32, 33, 'p. 32; the song is on p. 33, as the register prints it on other days'),
       580: (360, 350, 'p. 360, where "Auf! seele, JEsus, GOttes lamm" stands; the song is on p. 350'),
       606: (526, 524, 'p. 526; the song is on p. 524, as the register prints it on other days'),
       705: (598, 568, 'p. 598; the song is on p. 568'), 874: (631, 633, 'p. 631; the song is on p. 633'),
       884: (179, 176, 'p. 179, the page of "JEsu, meiner seelen wonne"; its first line, the day\'s Gospel (Peter and Andrew '
                       'left their nets and followed him) and the fifteen other days on which the register cites it give '
                       '"JEsu, meine freude" on p. 176'),
       931: (591, 561, 'p. 591; the song is on p. 561'), 932: (597, 297, 'p. 597; the stanza is on p. 297'),
       974: (174, 172, 'p. 174, the page of "JEsu, JEsu, du mein hirt"; its first line is that of "JEsu, du mein liebstes leben" on p. 172'),
       976: (423, 54, 'p. 423, the page of "Nun lob, mein seel, den HErren"; its first line is that of the Magnificat, '
                      '"Meine seele erhebt den HErren", on p. 54, which the register cites for the Visitation'),
       1038: (302, 297, 'p. 302; the song is on p. 297, as the register prints it on other days'),
       1069: (347, 447, 'p. 347; the stanza is on p. 447, as the register prints it on the 4th Sunday in Advent'),
       1090: (407, 307, 'p. 407; the song is on p. 307')}
MIS_B = {1070: (376, 370, 'p. 376; the stanza is on p. 370, as the register prints it on the Conversion of St Paul')}
for n in (137, 227, 822, 851, 1054):          # "Ach GOtt vom himmel" begins at the foot of p. 229
    MIS[n] = (230, 229, 'p. 230; the song begins at the foot of p. 229, as the register prints it on other days')
# stanza numbers the register misprints: line -> (right, printed)
VMIS = {187: (7, 4), 899: (11, 1), 682: (3, 4), 503: (6, 5), 1007: (3, 5), 1104: (3, 5)}
# what the OCR made of the words
WORD = {'feel': 'seel', 'feele': 'seele', 'feelen': 'seelen', 'fo': 'so', 'Ift': 'Ist', 'ift': 'ist', 'fich': 'sich',
        'Mun': 'Nun', 'Nau': 'Nun', 'Nan': 'Nun', 'Bater': 'Vater', 'Gater': 'Vater', 'unfern': 'unsern', 'unfre': 'unsre',
        'Chriffl': 'Christl', 'Chriſtl': 'Christl', 'heit': 'heil', 'beil': 'heil', 'berz': 'herz', 'bab': 'hab',
        'ebr': 'ehr', 'ebe': 'ehr', 'Sep': 'Sey', 'getren': 'getreu', 'fey': 'sey', 'feyst': 'seyst', 'lieden': 'lieben',
        'liebett': 'lieben', 'Balet': 'Valet', 'Jefum': 'JEsum', 'JEfum': 'JEsum', 'Jefu': 'JEsu', 'JEfu': 'JEsu',
        'JEfus': 'JEsus', 'Jeju': 'JEsu', 'JEjus': 'JEsus', 'IEsu': 'JEsu', 'JEsit': 'JEsu', 'JEsy': 'JEsu', 'Jef': 'JEs',
        'JEf': 'JEs', 'FEf': 'JEs', 'Jesum': 'JEsum', 'Jesus': 'JEsus', 'GOtr': 'GOtt', 'GOet': 'GOtt', 'GDit': 'GOtt',
        'GDrt': 'GOtt', 'Ott': 'GOtt', 'leve': 'lebe', 'scorey': 'schrey', 'storey': 'schrey', 'schren': 'schrey',
        'lobest': 'loben', 'seeke': 'seele', 'Golt': 'Solt', 'Colt': 'Solt', 'wohk': 'wohl', 'Lap': 'Laß', 'Taß': 'Laß',
        'kem': 'kein', 'kap': 'laß', 'Künstig': 'Künftig', 'Erldser': 'Erlöser', 'Unvergnugte': 'Unvergnügte', 'Db': 'Ob',
        'wondert': 'wandert', 'sden': 'säen', 'Heitger': 'Heilger', 'kebr': 'kehr', 'usthen': 'nöthen', 'had': 'hab',
        'Cbriste': 'Christe', 'wathter': 'wächter', 'Drunt': 'Drum', 'fagt': 'sagt', 'tob': 'lob', 'scoon': 'schön',
        'allerfußte': 'allersüßte', 'seepter': 'scepter', 'Beuch': 'Zeuch', 'Bench': 'Zeuch', 'ench': 'euch',
        'Befieht': 'Befiehl', 'Befichl': 'Befiehl', 'bimmelr': 'himmelr', 'himmele': 'himmelr', 'Eileucht': 'Erleucht',
        'fagst': 'sagst', 'Judich': 'In dich', 'Indich': 'In dich', 'menichen': 'menschen', 'grosfer': 'grosser',
        'groffer': 'grosser', 'ung': 'uns', 'uus': 'uns', 'oyne': 'ohne', 'Micht': 'Nicht', 'reichſte': 'reichste',
        'Chriffen': 'Christen', 'neth': 'noth', 'lets': 'stets', 'segue': 'segne', 'vefte': 'veste', 'angstliches': 'ängstliches',
        'first': 'fürst', 'finu': 'sinn', 'fpricht': 'spricht', 'finge': 'singe', 'bloden': 'blöden', 'bleiv': 'bleib',
        'HEir': 'HErr', 'Komit': 'Kommt', 'erlsfer': 'erlöser', 'zeble': 'zehle', 'tropflein': 'tröpflein',
        'tropslein': 'tröpflein', 'Kontm': 'Komm', 'Left': 'Laßt', 'erbebt': 'erhebt', 'srel': 'seel', 'fitlle': 'stille',
        'fust': 'lust', 'Alein': 'Allein', 'Cin': 'Ein', 'schuk': 'schutz', 'varmh': 'barmh', 'wohu': 'wohn',
        'drepeinig': 'dreyeinig', 'frolich': 'fröhlich', 'Frolich': 'Fröhlich', 'hochsten': 'höchsten', 'zench': 'zeuch',
        'Vår': 'Wär', 'Wår': 'Wär', 'fünden': 'sünden', 'fünder': 'sünder', 'sånd': 'sünd', 'sånden': 'sünden',
        'schonste': 'schönste', 'schones': 'schönes', 'gebohrn': 'gebohrn', 'dubeystand': 'du beystand', 'geboffet': 'gehoffet',
        'Gelobet': 'Gelobet', 'Sount': 'Sonnt', 'D': 'O', 'gemüther': 'gemüther', 'twenschen': 'menschenk.', 'skern': 'stern',
        'Ah': 'Ach', 'Uch': 'Ach', 'Dit': 'GOtt', 'Det': 'GOtt', 'Git': 'Ist', 'hatGOtt': 'hat GOtt', 'WerGOtt': 'Wer GOtt',
        'DurchAdams': 'Durch Adams', 'KommHeiliger': 'Komm Heiliger', 'IstEphraim': 'Ist Ephraim', 'Eswoll': 'Es woll',
        'wolluns': 'woll uns', 'Gottnicht': 'GOtt nicht', 'Nunbob': 'Nun lob', 'Hilfmir': 'Hilf mir', 'duwilt': 'du wilt',
        'Dewigkeit': 'O ewigkeit', 'Dewige': 'O ewige', 'Dstarker': 'O starker', 'Odu': 'O du', 'Wohkdenn': 'Wohl denn',
        'angstund': 'angst und', 'Sqwahr': 'So wahr', 'freudeniw': 'freudenw', 'bräutg': 'bräutg.', 'gelasf': 'gelass.',
        'heyden': 'heyden', 'Golgatha': 'Golgatha', 'schage': 'schätze', 'üder': 'über', 'Schaß': 'Schatz',
        'Osterlammel': 'Osterlämmel', 'wafferslüssenBabyl': 'wasserflüssen Babyl.', 'blåden': 'blöden', 'Mitten': 'Mitten',
        'feelen': 'seelen', 'feet': 'seel', 'feyd': 'seyd', 'leven': 'leben', 'meinGOtt': 'mein GOtt', 'GOtt': 'GOtt'}

WORD.update({'ber': 'her', 'dey': 'bey', 'lod': 'lob', 'dest': 'den', 'Vär': 'Wär', 'foll': 'soll', 'beilgen': 'heilgen',
             'find': 'sind', 'bläden': 'blöden', 'bat': 'hat', 'stundlein': 'stündlein', 'sund': 'sünd', 'wachter': 'wächter',
             'schopfer': 'schöpfer', 'ange': 'angst', 'klage': 'klagt', 'forge': 'sorge', 'JEfu': 'JEsu', 'Jch': 'Ich',
             'Gott': 'GOtt', 'lieve': 'liebe', 'fieb': 'sieh', 'Herre': 'HErren'})
# whole lines the OCR garbled
TXT = {22: 'Schaffet, schaffet, menschenk.', 26: 'Ach GOtt, wie manches', 41: 'Hilf, daß ich rede stets',
       56: 'O wie selig seyd ihr doch', 94: 'O JEsu Christe, wahres', 95: 'O könig aller ehren', 115: 'Wie bist du, seele',
       139: 'GOtt ist mein licht', 156: 'Es sind ja GOtt sehr', 173: 'HErr JEsu C., ich schrey', 205: 'Ich ruff zu dir, HErr J. C.',
       229: "HErr J. C. wahr'r", 236: "O JEsu Christ, mein's", 238: 'O du liebe meiner liebe', 242: 'Wer ists? ach seele',
       303: 'Schatz über alle schätze', 319: 'Christe, du beystand', 347: 'Heilger Geist, kehr bey', 352: 'Er begehret mein aus',
       353: 'JEsu, der du hin', 398: 'O JEsu Christ, mein', 402: 'O JEsu, JEsu, GOttes', 433: 'O du allersüßte freude',
       462: 'O mensch, gedenk ans', 470: 'O ewigkeit, du donnerw.', 509: 'O ewige barmherzigkeit', 550: 'All unsre schuld',
       567: None, 602: 'Ach GOtt, thu dich erb.', 603: 'O grosser GOtt von', 605: 'An wasserflüssen Babyl.',
       610: 'Ach GOtt vom himmel', 642: 'Ach was sind wir ohne', 699: 'Nicht nach welt, nach', 710: 'Ach GOtt, wie manches',
       745: 'Ein veste burg ist', 747: 'Dir ist alles übergeben', 751: 'Ich ruff zu dir, H. J. C.', 805: 'O ewigkeit, du donnerw.',
       806: 'O ewige barmherzigkeit', 845: 'Er kennt die rechten', 852: 'O starker GOtt ins', 855: 'Du, o schönes weltgeb.',
       863: 'O grosser GOtt von', 876: 'O ewigkeit, du donnerw.', 877: 'O ewigkeit, du freudenw.', 888: 'Ach bleib bey uns, H. J. C.',
       887: 'HErr GOtt, dich loben', 890: 'Ach zeuch, mein', 970: 'HErr GOtt, dich loben', 1029: 'Meine seel ist stille',
       1041: 'O angst und leid! O', 1043: 'So wahr ich lebe', 1060: None, 1091: 'Ein arzt ist uns', 1109: 'Ach GOtt, wie manches',
       1115: 'Ach treuer GOtt, barmh.', 1129: 'GOtt dreyeinig in dem'}
TXT = {k: v for k, v in TXT.items() if v}
TXT.update({258: 'O traurigkeit! o', 259: 'Welt, sieh hier dein', 969: 'O wunder groß', 777: 'Was für ein herrlich',
            957: 'Was wilt du dich', 555: 'Lobe den HErren', 638: 'Lobet GOtt unsern', 198: 'JEsu, meine liebe',
            570: 'GOtt hat das evangel.', 774: 'GOtt hat das evangel.', 301: 'HErr JEsu Christ, du', 727: 'Ein veste burg ist unser',
            659: 'Erbarm dich mein, o', 761: 'Zu dir, du fürst des lebens', 141: 'Komm, H. Geist, HErre', 572: 'Komm Heiliger Geist, H.',
            389: 'Wie bist du, seele', 127: 'Aus tieffer noth schrey', 529: 'Keinen hat GOtt verl.', 112: 'Sorge, Vater, sorge'})
REPL[176] = [('STZ', 'In meines herzens', 613, 3)]
TXT.update({76: 'Auf! du arme seele', 8: 'JEsu, du mein liebstes', 781: 'O grosser GOtt von', 804: 'O grosser GOtt von', 899: 'Laß mich durch deine', 889: 'Wer seine seel zu find.', 232: 'O du wunder der', 629: 'Ich sünden-knecht', 187: 'Die sünd hat uns', 582: 'Es ist ein schändl.', 339: 'Amen mit mund und', 615: 'O weh demselben', 142: 'Ich bitt, o HErr', 932: 'Ich bitt, o HErr', 32: 'Ich bitt, o HErr, aus'})


def clean(t):
    t = t.replace('ſ', 's').replace('å', 'ä').replace('ů', 'ü')
    t = re.sub(r"^[\s'•*+(\-,.|]+|[\s'•*+$#|,]+$", '', t)
    t = re.sub(r'\s+([,.;:!?])', r'\1', t)
    t = re.sub(r'\s*-\s*', '-', t).replace('-,', ',')
    w = t.split(' ')
    w = [WORD.get(x.rstrip(',.!'), x.rstrip(',.!')) + x[len(x.rstrip(',.!')):] for x in w]
    t = ' '.join(w)
    t = re.sub(r'\b(\w+) \1\b', r'\1', t)
    t = re.sub(r'\bH\.? ?[IJ]\.? ?C\b\.?', 'H. J. C.', t).replace('H. J.C', 'H. J. C').replace('H.J.C', 'H. J. C')
    return t.replace(',,', ',').strip(' ,')

def build():
    rows, fix, vnotes = [], {}, {}
    head = None; last_kind = {}
    for n, p in enumerate(dr, 1):
        c = int(p[0])
        if n in SKIP or (p[2] == 'SKIP' and n not in HEADS): continue
        if n in HEADS:
            head = HEADS[n]; continue
        if n in SEC:
            rows.append((c, head, 'SECTION:' + SEC[n], '', '')); continue
        items = REPL.get(n)
        if items is None:
            kind, text, num, stz = p[2], p[3], p[4], p[5]
            assert kind in ('SONG', 'STZ'), (n, kind, text)
            items = [('STZ', text, num, stz) if kind == 'STZ' else ('SONG', text, num)]
            if n in TXT: items = [(items[0][0], TXT[n]) + items[0][2:]]
            else: items = [(items[0][0], clean(text)) + items[0][2:]]
        for k, it in enumerate(items):
            kind, text, num = it[0], it[1], it[2]
            num = PG.get(n, num if num == '' else int(num))
            mis = MIS_B.get(n) if k == 1 else MIS.get(n)
            if mis:
                assert num == mis[0], (n, num, mis)
                fix[(head, text)] = (mis[1], 'The register prints ' + mis[2])
            if kind == 'STZ':
                v = int(it[3])
                rows.append((c, head, text, num, '', ('STZ', v, VMIS.get(n))))
            else:
                rows.append((c, head, text, num, ''))
    return rows, fix

ROWS, FIX = build()
if __name__ == '__main__':
    cnt = collections.Counter('SEC' if r[2].startswith('SECTION:') else 'STZ' if len(r) > 5 else 'SONG' for r in ROWS)
    print(len(ROWS), dict(cnt), 'misprints:', len(FIX), 'days:', len({r[1] for r in ROWS}))
