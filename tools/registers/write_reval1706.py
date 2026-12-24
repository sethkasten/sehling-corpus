"""Write hymn_tables/Reval_1706_Register.csv: the Sunday list of the "Vollständiges Revalisches Gesang-Buch" (1706; Göttingen State and
University Library, PPN660949512), "Das II. Register/ So einem frommen Kinde GOttes insonderheit vor- oder nach Erklärung der Episteln und
Evangelien/ zu weiterm nachsinnen derselben zu schönen Meditationibus und erwündschten Seelen-Vergnügungen gute Anleitung giebet" (images
1227-1236). pdf_page is the image of the scan.

The list names a song by its first words and its page, or only by the number that it bears in the book; runs of numbers ("No. 635. biß 699")
are whole parts of the book, which give no rows and stand in the notes. reval1706_draft.txt is the list as printed; reval1706_register.txt has
the first lines: by page, from the book's alphabetical register, and by number, from the song pages. number is filled where the list prints it.

  python3 write_reval1706.py          write the CSV and run merge_hymnals.check() on it
  python3 write_reval1706.py names    each song, its page, gloss and name"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import collections, difflib, os, re, sys
import regkit as K, baltkit as B
K.exclude_from('Reval_1706_Register')
HEADS = {'5. Weinacht-Fest.': 'Christmas', 'Weinacht-Fest II.': 'Christmas (Second Day, 26 Dec)', 'Weinacht-Fest III.': 'Christmas (Third Day, 27 Dec)', 'Sont. nach dem Christag.': 'Sunday after Christmas',
         'Neu Jahr.': 'New Year (Circumcision)', 'Sonnt. nach dem Neuen Jahr.': 'Sunday after New Year', 'Heil. 3. König Tag.': 'Epiphany', 'Sont. Septuages.': 'Septuagesima', 'Sont. Sexages.': 'Sexagesima',
         'Sont. Esto mihi.': 'Quinquagesima (Estomihi)', 'Sont. Invocavit.': 'Lent 1 (Invocavit)', 'Reminiscere.': 'Lent 2 (Reminiscere)', 'Oculi.': 'Lent 3 (Oculi)', 'Lætare.': 'Lent 4 (Laetare)', 'Judica.': 'Lent 5 (Judica)',
         'Palm Sonntag': 'Palm Sunday', 'Grün-Donnerstag.': 'Maundy Thursday', 'Char-Freytag.': 'Good Friday', 'Heil. Oster-Fest.': 'Easter', '1. Sontag nach Ostern.': 'Easter 1 (Quasimodogeniti)',
         '2. Sont. nach Ostern.': 'Easter 2 (Misericordias Domini)', '3. Sont. nach Ostern.': 'Easter 3 (Jubilate)', '4. Sont. nach Ostern.': 'Easter 4 (Cantate)', '5. Sont. nach Ostern.': 'Easter 5 (Rogate)',
         'Himmelfahrt Christi': 'Ascension', '6. Sont. nach Ostern': 'Sunday after Ascension (Exaudi)', 'Heil. Pfingst-Fest.': 'Pentecost', 'II. Festtage': 'Pentecost Monday', 'III. Fest.': 'Pentecost Tuesday',
         'Heyl. Dreyeinigkeit.': 'Trinity Sunday', '25=26=27. Trinit.': 'Trinity 25-27', 'Maria Reinigung.': 'Purification of Mary (2 Feb)', 'Johannis des Täuffers': 'St John the Baptist (24 June)',
         'Maria Heimsuchung.': 'Visitation of Mary (2 July)', 'Michaeli.': 'St Michael (29 Sept)'}
def day(h):
    if h in HEADS: return HEADS[h]
    m = re.match(r'(?:Domin\. )?(\d+)\. (Adv|Trin|Sonn?t\. (?:nach )?Epiphan)', h)
    return {'A': 'Advent', 'T': 'Trinity', 'S': 'Epiphany'}[m.group(2)[0]] + ' ' + m.group(1)
# a page or a number the list misprints: (day, reading, as printed) -> (right, why)
SUBJ = 'as in the book\'s subject register'
PAGE = {('Maundy Thursday', 'Gospel', 322): (332, ''), ('Easter 1 (Quasimodogeniti)', 'Epistle', 657): (957, ''), ('Sunday after New Year', 'Gospel', 649): (694, ''), ('Trinity 13', 'Epistle', 797): (794, '')}
NUMBER = {('Christmas (Third Day, 27 Dec)', 'Gospel', 713): (913, 'as in the subject register, on patience: "750. 799. 905. 906. 913"'),
          ('Septuagesima', 'Epistle', 446): (146, 'the song it names beside the other two on Trinity 18; the subject register has 146 on steadfastness'),
          ('Lent 1 (Invocavit)', 'Gospel', 993): (953, 'as in the subject register, on comfort against Satan: "344. 952. 953. 956"'),
          ('Easter 3 (Jubilate)', 'Gospel', 190): (590, 'as on Trinity 10 and in the subject register, on the cross: "580. 590. 804"'),
          ('Pentecost Tuesday', 'Gospel', 809): (889, 'as on Epiphany 1 and in the subject register: "822. 889. 943"'),
          ('Trinity 4', 'Epistle', 956): (957, 'as on Easter 3 and in the subject register, on comfort in the cross: "932. 957. 946"'),
          ('Trinity 6', 'Gospel', 731): (721, 'as on Septuagesima and Estomihi: "695. biß No. 715. 721"'),
          ('Trinity 8', 'Epistle', 910): (310, 'as in the subject register, on Christian living: "293. 296. 302. 310. 312. 732"'),
          ('Trinity 22', 'Epistle', 441): (841, 'as in the subject register, on longing for heaven: "318. 746. 841. 927"'),
          ('Trinity 23', 'Epistle', 441): (841, 'as in the subject register, on longing for heaven: "318. 746. 841. 927"'),
          ('Trinity 23', 'Epistle', 316): (318, 'as in the subject register, on longing for heaven: "184. 300. 318. 746"')}
RUNS = {('Christmas (Third Day, 27 Dec)', 'Gospel'): (240, 257), ('Trinity 24', 'Gospel'): (1075, 1104)}     # printed as two numbers; elsewhere the ends of a part
PARTS = {108: 'penitential songs', 240: 'songs of Christmas', 247: 'songs of Christmas', 258: 'songs of New Year', 265: 'songs of New Year', 320: 'songs of Epiphany', 327: 'songs of the Purification', 332: 'songs of the Passion',
         438: 'songs of Easter', 478: 'songs of the Ascension', 498: 'songs of Pentecost', 525: 'songs of the Trinity', 549: 'songs of the Visitation', 554: 'songs of Michaelmas', 565: 'songs of the Ten Commandments', 571: 'songs of the Ten Commandments',
         580: 'songs of prayer', 591: 'songs of baptism', 597: 'songs before confession', 635: "songs of God's Word and the Church", 679: "songs of God's Word and the Church", 695: 'songs of justification', 701: 'songs of justification',
         728: 'songs of joy', 780: 'songs of Christian life', 958: 'songs of praise and thanks', 1075: 'songs of death', 1105: 'songs of the Last Day', 1109: 'songs of the Last Day'}
# what this list calls a song, before what the earlier lists would call it
OWN = {'Meinen JEsum laß ich nicht denn er': ('orig', 'Meinen Jesum laß ich nicht, denn er ist allein mein leben'), 'Was wilt du mensch dir viel': ('orig', 'Was wilt du, mensch, dir viel gedancken davon machen'),
       'Ach sey mir gnädig HErr mein GOtt': ('orig', 'Ach sey mir gnädig, HErr mein GOtt, nach deiner güt'), 'Mein Gott ich habe mir gar fest': ('same', 'Mein GOtt, ich habe mir', 'Lauban_1795_Vierte_Register'),
       'Mein Gott ich dancke dir von hertzen': ('orig', 'Mein Gott, ich dancke dir von hertzen'), 'HErr du wollest lehren/mich': ('orig', 'HErr, du wollest lehren mich'),
       'Kyrie oder Litanei': ('lex', 'Die deutsche Litanei'), 'Bin ich allein/ ein frembdling': ('same', 'Bin ich allein ein Fremdling', 'Courland_1796_Register'),
       'Wo GOtt nicht selbst das hauß': ('same', 'Wo GOtt nicht selbst das Hauß auffricht', 'Riga_1643_Register'), 'Wo GOtt nicht selber baut das hauß': ('same', 'Wo Gott nicht selber', 'Lueneburg_1694_Register'),
       'Selig ja selig der willig erträgt': ('same', 'Selig, ja selig wer willig erträget', 'Marburg_1750_Verzeichniss'), 'Ach stirbt denn so mein allerliebst.': ('same', 'Ach stirbt denn so mein', 'Leipzig_1767_Zweytes_Register'),
       'JEsu meiner seelen wonne': ('same', 'JEsu, meiner Seelen Wonne', 'Coburg_1763_Register'), 'Wer wohl auff ist und gesund': ('same', 'Wer wohl auf ist und gesund', 'Ulm_1739_Anweisung'),
       'Wol dem der ohne wandel': ('same', 'Wohl dem, der ohne Wandel', 'Altenburg_1760_Register'), 'Wol dem menschen der nicht wandelt': ('idx', 'ELH 457'), 'Ach GOtt wenn ich bey mir betracht': ('idx', 4139),
       'Meinen treuen JEsum liebet': ('orig', 'Meinen treuen Jesum liebet mein hertz'), 'Fliesset ihr thränende augen mit': ('orig', 'Fliesset ihr thränende augen mit hauffen'), 'Wir sagen dir o JEsu': ('orig', 'Wir sagen dir, o JEsu, danck'),
       'Das ist mir hertzlich lieb': ('orig', 'Das ist mir hertzlich lieb, daß ich für GOtt darff treten'), 'GOtt du hast mich gesetzet': ('orig', 'GOtt, du hast mich gesetzet in diesen meinen stand'),
       'O seele zwinge dich und laß': ('orig', 'O seele, zwinge dich und laß den Höchsten sorgen'), 'Laß nicht so starck o HErr den eyfer': ('orig', 'Laß nicht so starck, o HErr, den eyfer brennen'),
       'HErr hilff mir denn ich werde sehr': ('orig', 'HErr, hilff mir, denn ich werde sehr von meinem feind gedrenget'), 'Mein Gott/ mein licht mein schutz': ('orig', 'Mein GOtt, mein licht, mein schutz, mein trost'),
       'Was wilt du seele dich': ('orig', 'Was wilt du, seele, dich denn stets um das betrüben'), 'Ach GOtt/ ach GOtt ach hast du mein': ('orig', 'Ach GOtt, ach GOtt, ach hast du mein vergessen'),
       'Wo find ich hülff und rath': ('orig', 'Wo find ich hülff und rath, o hertzeleid'), 'GOtt du stiffter aller wonne': ('orig', 'GOtt, du stiffter aller wonne')}
GLOSS = {'Mein Gott ich dancke dir von hertzen': 'My God, I thank thee from the heart', 'HErr du wollest lehren/mich': 'Lord, wouldst thou teach me', 'Den HErrn will ich itzt singen': 'To the Lord will I now sing',
         'Fliesset ihr thränen fliesset und': 'Flow, you tears, flow and stream', 'Ach sey mir gnädig HErr mein GOtt': 'Ah, be gracious to me, Lord my God', 'Ach fürwahr er der HErr Christ': 'Ah, truly he, the Lord Christ', 'Ach HErr wie schrecklich ist dein grimm': 'Ah Lord, how terrible is thy wrath',
         'Ach wer hengt hier so toden blaß': 'Ah, who hangs here so deathly pale', 'Auff meine seel entreisse dich': 'Up, my soul, tear thyself away', 'Blinder mensch thu weg die decke': 'Blind man, put away the veil',
         'Fliesset ihr thränende augen mit': 'Flow, you weeping eyes, in streams', 'Merck auff mein hertz hör fleißig': 'Give heed, my heart, listen well', 'Gelobet seyst du GOtt/ du retter in': 'Blessed be thou, God, thou deliverer in [need]',
         'Wir sagen dir o JEsu': 'We give thee thanks, O Jesus', 'Ach sieh wie ich in diesem nu': 'Ah, see how I in this moment', 'Ach der seelen tieffe noth': "Ah, the soul's deep need", 'Was kan ich dir für dancken': 'What thanks can I [render] thee',
         'Bleib hier ach bleib doch hier': 'Stay here, ah, do stay here', 'Christo hat mein leben sich': 'My life has [given] itself to Christ', 'Das ist mir hertzlich lieb': 'This is dear to my heart, that I may come before God',
         'JEsum hab ich mir erwehlet': 'Jesus have I chosen for myself', 'Ach last uns GOtt doch einig leben': 'Ah, let us live for God alone', 'Bedenck doch alle tage': 'Consider every day', 'GOtt gieb mir zu erkennen': 'God, grant me to know',
         'GOtt du hast mich gesetzet': 'God, thou hast set me in this my calling', 'GOtt lob die woch heb ich itzt an': 'God be praised, I now begin the week', 'Hab danck o frommer GOtt': 'Thanks be to thee, O good God',
         'Mein frommer Gott nun wil ich': 'My good God, now I will', 'Sey fromm gerecht und treu': 'Be godly, righteous and true', 'Was trotzest du tyrann': 'Why dost thou boast, tyrant', 'Wo ich nur geh und wo ich sieh': 'Wherever I go and wherever I look',
         'JEsu du mein schatz auff erden': 'Jesus, my treasure on earth', 'Ach GOtt/ ach GOtt ach hast du mein': 'Ah God, ah God, ah, hast thou forgotten me', 'Ach HErr mit grossen schmertzen': 'Ah Lord, with great pains',
         'HErr hilff mir denn ich werde sehr': 'Lord, help me, for my foe presses me hard', 'Mein Gott/ mein licht mein schutz': 'My God, my light, my shield, my comfort', 'Was wilt du seele dich': 'Why, soul, wilt thou always grieve over this',
         'Wil es mein GOtt so geht mirs': 'If my God wills it, it goes [well] with me', 'Wilt du von deinen plagen': 'Wouldst thou from thy troubles [be free]', 'O seele zwinge dich und laß': 'O soul, master thyself and let the Most High care',
         'Süsser Heyland JEsu Christ': 'Sweet Saviour, Jesus Christ', 'Sey getrost der HErr weiß rath': 'Be of good cheer, the Lord knows what to do', 'Trau deinem lieben GOtt verzage': 'Trust thy dear God, [do not] despair',
         'Weicht von hertzen o ihr schmertzen': 'Depart from the heart, O you sorrows', 'Was offt die menschen dencken': 'What people often think', 'Auff dancke mein gemüthe': 'Up, give thanks, my soul', 'GOtt du stiffter aller wonne': 'God, thou giver of all joy',
         'Wie selig ist ein frommer Christ': 'How blessed is a godly Christian', 'Last uns zugleich itzt lob dem HErren geben': 'Let us now together give praise to the Lord', 'Ich steck in einer tieffen grufft': 'I am sunk in a deep pit',
         'Laß nicht so starck o HErr den eyfer': 'Let not thy zeal, O Lord, burn so hotly', 'Wo find ich hülff und rath': 'Where do I find help and counsel', 'O liebes kind o süsses kind': 'O dear child, O sweet child',
         'Du schenckest mir dich selbst': 'Thou givest me thyself', 'Bleib JEsu liebster JEsu bleib': 'Stay, Jesus, dearest Jesus, stay', 'JEsu meine lust und wonne': 'Jesus, my delight and joy', 'JEsus ist gar ein süsser Nahm': 'Jesus is a most sweet name',
         'Liebster JEsu hertzliche wonne': "Dearest Jesus, heart's joy", 'Meinen treuen JEsum liebet': 'My heart loves my faithful Jesus', 'O JEsu liebster schatz': 'O Jesus, dearest treasure', 'So komm o liebster komm o held': 'So come, O dearest, come, O hero',
         'Wie ein hirsch zur dürren zeit': 'As a hart in the time of drought', 'Wol mir JEsus meine freude': 'Well for me! Jesus, my joy', 'Was wilt du mensch dir viel': 'Why wilt thou, man, take so much thought about it',
         'Meinen JEsum laß ich nicht denn er': 'I will not let my Jesus go, for he alone is my life', 'Ich will des HErren preiß und ehr': "I will [sing] the Lord's praise and honour", 'Ach GOtt wenn ich bey mir betracht': 'Ah God, when I consider with myself',
         'Bin ich allein/ ein frembdling': 'Am I alone a stranger', 'Wol dem menschen der nicht wandelt': 'Blessed is the man who does not walk', 'Selig ja selig der willig erträgt': 'Blessed, yea blessed, who willingly bears',
         'Ach stirbt denn so mein allerliebst.': 'Ah, does my dearest [life] then die so', 'JEsu meiner seelen wonne': "Jesus, my soul's delight", 'Wer wohl auff ist und gesund': 'Whoever is hale and healthy', 'Wol dem der ohne wandel': 'Blessed is he who without blemish [lives]',
         'Mein Gott ich habe mir gar fest': 'My God, I have firmly resolved', 'Wo GOtt nicht selbst das hauß': 'Where God himself does not build up the house', 'Wo GOtt nicht selber baut das hauß': 'Where God himself does not build the house'}
WORDS = {('Trinity 6', 'Ach der seelen tieffe noth'): 'Printed "Aus der seelen tiefe noth"', ('Epiphany 3', 'Sey nicht stoltz o liebe seele'): 'Printed "Sey nicht stoltz o Christen-seel"'}

by_page, by_number = collections.defaultdict(list), {}
for l in B.lines('reval1706_register.txt'):
    a, p = (x.strip() for x in l.rsplit('|', 1)); m = re.match(r'(\d+) = (.+)', a)
    if m: by_number[int(m.group(1))] = (m.group(2), int(p))
    else: by_page[int(p)].append(a)
def first_line(words, page):
    """the register's fuller line of a song the list names by its first words and page"""
    q = B.k(re.sub(r'[/-]', ' ', words)); w = q.split()
    def like(a):
        x = B.k(re.sub(r'[/-]', ' ', a)).split()
        return sum(any(difflib.SequenceMatcher(None, u, v).ratio() > 0.6 for v in x[:len(w) + 2]) for u in w) / len(w) + difflib.SequenceMatcher(None, q, ' '.join(x)[:len(q)]).ratio()
    return max(by_page[page], key=like)

READ = B.READING
def read():
    """[(image, day heading, reading, 'song' | 'run' | 'words', ...)] of the draft"""
    image = head = rd = ''
    with open(os.path.join(B.HERE, 'reval1706_draft.txt'), encoding='utf-8') as f: L = [l.strip() for l in f if l.strip()][5:]
    for l in L:
        if l[0] == '[': image = int(l[1:-1])
        elif l[0] == '@': head, rd = l[2:], ''
        elif l in READ: rd = READ[l]
        elif l[0] == '>': yield image, head, rd, 'words', l[2:]
        elif l[0] == '#':
            for n in l[2:].split(): yield image, head, rd, 'number', int(n)
        else:
            a, b = l.rsplit('|', 1); yield image, head, rd, 'song', (a.strip(), int(b) if b.strip() else 0)
NOPAGE = {'Ach GOtt thu dich erbarmen': 1119, 'Wacht auff rufft uns': 1124, 'O traurigkeit o hertzeleyd ist das ec.': 422}
days, parts, songs = {}, collections.defaultdict(list), {}     # songs[(head, reading)]: {line: [image, page, number, notes]}
order, LISTED = [], {}
for image, head, rd, kind, v in read():
    d = days[head] = day(head); S = songs.setdefault((head, rd), {}); note = ''
    if (head, rd) not in order: order.append((head, rd))
    if kind == 'words': parts[(head, rd)].append(v); continue
    if kind == 'number':
        run = RUNS.get((d, rd))
        if run and v in run:
            if v == run[0]: parts[(head, rd)].append(f'No. {run[0]}. {run[1]}')
            continue
        n = v
        if (d, rd, v) in NUMBER: n, why = NUMBER[(d, rd, v)]; note = f'The list prints No. {v}, "{by_number[v][0]}"' if v in by_number else f'The list prints No. {v}'; note += f'; read as {n}, {why}'
        line, page = by_number[n]
    else:
        words, page = v; n = ''
        if not page: page = NOPAGE[words]; note = 'The list gives no page' if 'Ach GOtt' not in words else ''
        if (d, rd, page) in PAGE: right, why = PAGE[(d, rd, page)]; note = f'The list prints p. {page}; the song is on p. {right}'; page = right
        line = first_line(words, page); LISTED.setdefault((words, page), line)
        note = '. '.join(x for x in (WORDS.get((d, line)), note) if x)
    if line in S:
        S[line][2] = S[line][2] or n
        if note: S[line][3].append(note)
    else: S[line] = [image, page, n, [note] if note else []]
# Advent 4: "Sieh den 3. Advent"
adv3, adv4 = ('3. Adv.', 'Gospel'), ('4. Adv.', 'Gospel')
for line, (image, page, n, notes) in songs[adv3].items(): songs[adv4][line] = [1227, page, n, ['The list says only "Sieh den 3. Advent": these are the songs it names there on the Gospel']]
parts.pop(adv4)

def said(words):
    m = re.search(r'(\d+)\D+(\d+)$', words.rstrip('.')); a = int(m.group(1)) if m else None
    if words.startswith('Ach GOtt thu'): a = 1105
    return f'"{words.rstrip(".")}"' + (f' ({PARTS[a]})' if a in PARTS else '')
DAYNOTE = {}
for head in days:
    bits = [(f'on the {rd} ' if rd in ('Gospel', 'Epistle') else '') + ', '.join(said(w) for w in parts[(h, rd)]) for h, rd in order if h == head and parts.get((h, rd))]
    if bits: DAYNOTE[head] = 'Parts of the hymnal the list names for the day: ' + '; '.join(bits)
rows, rownote, t = [], {}, dict(LEX_FORCE={}, IDX={}, SAME={}, ORIG={})
kinds, KNOWN = {}, {}
for head, rd in order:
    for line, (image, page, n, notes) in songs[(head, rd)].items():
        if line not in KNOWN: KNOWN[line] = OWN.get(line) or K.decide(line)
        kind, v, *rest = KNOWN[line]
        kinds[line] = (page, kind, v, rest)
        if kind == 'lex': t['LEX_FORCE'][line] = v
        elif kind == 'idx': t['IDX'][line] = v
        elif kind == 'same': t['SAME'][line] = v if isinstance(v, tuple) else (v, K.same_note(v) or K.why([rest[0]]))
        elif kind == 'orig': t['ORIG'][line] = v
        if kind != 'lex' and line not in GLOSS and rest and rest[0] and line not in OWN: GLOSS[line] = rest[0]
        if kind != 'lex' and line not in GLOSS: print('no gloss:', line, page, kind, v)
        if notes:
            assert rownote.get((head, line)) in (None, '. '.join(notes)), (head, line); rownote[(head, line)] = '. '.join(notes)
            if any(line in songs[(h, r)] and r != rd for h, r in order if h == head): print('note stands on both readings:', head, line)
        rows.append((image, head, line, page, rd, n))
if len(sys.argv) > 1 and sys.argv[1] == 'names':
    for (words, page), line in LISTED.items(): print('as listed:', words, '|', page, '|', line)
    for line, (page, kind, v, rest) in sorted(kinds.items(), key=lambda x: x[1][0]): print(page, '|', line, '|', GLOSS.get(line, ''), '|', kind, v)
else:
    print([k for k in GLOSS if k not in kinds] and 'glosses not used:', [k for k in GLOSS if k not in kinds])
    K.write('Reval_1706_Register.csv', rows, days, GLOSS={k: v for k, v in GLOSS.items() if k not in t['LEX_FORCE']}, DAYNOTE=DAYNOTE, ROWNOTE=rownote, **t)
    K.check('Reval_1706_Register.csv')
