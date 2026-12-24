"""Write hymn_tables/Riga_1643_Register.csv and Mancelius_1643_Register.csv: the Sunday lists of two hymnals that Gerhard
Schröder printed at Riga in 1643.

- The German hymnal of Riga, "Vollständiges Rigisches Gesangbüchlein" (Göttingen State and University Library, 8 H E RIT I,
  12936 [3], PPN786644508): its "Verzeichniß der Gesänge so auff die Fest vñ Sontägliche Evangelien durchs gantze Jahr sich
  schicken zu singen", images 527-546 (pdf_page). Page n of the hymnal is image n + 22.
- Georg Mancelius's Latvian hymnal, "Lettische Geistliche Lieder vnd Psalmen" (the transcription of the University of Latvia's
  corpus of early written Latvian, senie.korpuss.lv, Manc1643_LGL): its list of the same title, pp. 405B-411B. It names the
  Latvian songs by the German titles that stand over them; manc1643_latvian.txt has their Latvian first lines.

riga1643_draft.txt and manc1643_draft.txt are the lists as printed. One table names the songs of both, by the first words of
the line; the rest go by the lexicon. The full first lines (ORIG) and the notes on authors are from the pages of the Riga hymnal.

  python3 write_1643.py          write both CSVs and run merge_hymnals.check() on them
  python3 write_1643.py names    each first line, its page, what it is called, and how often it stands in the lists"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import collections, csv, os, re, sys, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__))
import regkit as K
K.exclude_from('Riga_1643_Register')

# ---- the songs: the first words of the line, by k() -> (kind, name[, the list that has it], gloss), or the key it shares ----
S = {
    'ach gott mein einig': ('same', "Ach GOtt mein ein'ger Trost und Heyl", 'Riga_1708_Handbook_Songs', 'Ah God, my only comfort and salvation'),
    'ach gott von himmel sich': 'LEX Ach Gott, vom Himmel sieh darein', 'durch adams fall': 'LEX Durch Adams Fall ist ganz verderbt',
    'erbarm dich mein': 'LEX Erbarm dich mein, o Herre Gott',
    'ach gott was hats': ('orig', 'Ach GOtt was hats in allem Stand', 'Ah God, how many there are in every rank (of evil tongues)'),
    'ach gott wem sol': ('orig', 'Ach GOtt wem soll ichs klagen, daß ich so elend bin', 'Ah God, to whom shall I lament it, that I am so wretched'),
    'ach gott wie manches': ('idx', 'ELHB 503', 'Ah God, how much heartache'),
    'ach gott wollst': ('orig', 'Ach GOtt wollst mich erhören', 'Ah God, wouldst thou hear me'),
    'ach herr du allerhoechster': ('same', 'Ach HErr, du allerhöchster GOtt!', 'Ulm_1739_Anweisung', 'Ah Lord, thou most high God'),
    'ach herr mit deiner': ('same', 'Ach HErr/ mit deiner Hülff erschein', 'Riga_1708_Handbook_Songs', 'Ah Lord, appear with thy help'),
    'ach herr wie ist dein': ('orig', 'Ach HErr wie ist dein Zorn so groß', 'Ah Lord, how great is thy wrath'),
    'ach vater unser all': ('orig', 'Ach Vater vnser all, der du ins Himmels Saal', "Ah Father of us all, who (dwellest) in heaven's hall"),
    'ach vater unser der': ('same', 'Ach Vater unser, der du bist im Himmelreich', 'Swedish_1695_Psalms_of_the_Day', 'Ah our Father, who art in the kingdom of heaven'),
    'ach lieben christen trawret': ('same', 'Ach lieben Christen! trauret nicht', 'Wagner_1697_Register', 'Ah dear Christians, do not mourn'),
    'ach wie elend': ('same', 'Ach wie elend ist unsre Zeit', 'Gera_1725_Register', 'Ah, how wretched is our time'),
    'allein auf gott setz': ('same', 'Allein auf Gott setz dein Vertraun', 'Swedish_1695_Psalms_of_the_Day', 'On God alone set thy trust'),
    'allein in gott vertrawen': ('orig', 'Allein in GOtt vertrawen', 'To trust in God alone'),
    'allein zu gott mein': ('orig', 'Allein zu GOtt mein Hoffnung steht', 'In God alone stands my hope'),
    'als christus zu jerusalem': ('orig', 'Alß Christus zu Jerusalem', 'When Christ to Jerusalem (rode in, sitting on an ass)'),
    'auf dich herr ist': ('orig', 'Auff dich HErr ist mein Trawen steiff', 'In thee, Lord, my trust is firm'),
    'aus tiefer noht last': ('same', 'Aus tieffer not last vns zu Gott', 'Frankfurt_Oder_1590_Register', 'Out of deep distress let us (cry) to God'),
    'da christ sein juenger': ('orig', 'Da Christ sein Jünger hett gespeist', 'When Christ had fed his disciples'),
    'da es wol gieng': ('orig', 'Da es wol gieng, mein Hertz vnd Sinn', 'When all went well, my heart and mind'),
    'das new jahr lied': ('lex', 'Helft mir Gotts Güte preisen', 'The New Year song'),
    'dich bitten wir': ('orig', 'Dich bitten wir deine Kinder', 'We thy children pray thee'),
    'dir gott und schoepfer': ('orig', 'Dir GOtt vnd Schöpffer dancken wir', 'Thee, God and Creator, we thank'),
    'einen troester': ('lex', 'Hilf Gott, dass mir gelinge', 'A Comforter he sent'),
    'freut euch all die': ('same', 'Freut euch all, die ihr leide tragt', 'Freylinghausen_1705_Register', 'Rejoice, all you who bear sorrow'),
    'fried gib uns': ('orig', 'Fried gieb vns lieber HErre', 'Give us peace, dear Lord'),
    'frisch auf mein seel': ('same', 'Frisch auf, mein Seel, verzage nicht', 'Fiedler_1880_Sunday_Hymns', 'Take heart, my soul, do not despair'),
    'gott vater sohn heiliger': ('orig', 'GOtt Vater, Sohn vnd heilger Geist, ein GOtt in drey Personen', 'God Father, Son and Holy Ghost, one God in three Persons'),
    'gott ist mein heyl': ('same', 'GOtt ist mein heyl, mein hülff', 'Marburg_1750_Verzeichniss', 'God is my salvation, fortune, help'),
    'getrewer hirt': ('orig', 'Getrewer Hirt HErr JEsu Christ', 'Faithful Shepherd, Lord Jesus Christ'),
    'gloria laus': ('lex', 'Gloria laus et honor', None),
    'haec est dies': ('idx', 'LH 102', 'This is the day which (the Lord) has made'),
    'herr christ thu mir': ('same', 'HErr Christ, thu mir verleihen', 'Marburg_1750_Verzeichniss', 'Lord Christ, grant me'),
    'herr jesu christ ich weiss': ('same', 'Herr Jesu Christ! ich weiß gar wohl', 'Hermannstadt_1770_Seasonal_Hymns', 'Lord Jesus Christ, I know full well'),
    'herr jesu christ wa': ('lex', 'Herr Jesu Christ, wahr Mensch und Gott', None),
    'herr nun lest du': ('lex', 'Herr, nun lässest du deinen Diener', None),
    'herr nu lessestu': ('lex', 'Herr, nun lässest du deinen Diener', None),
    'herzlich thut mich verlangen': ('idx', 'SSB03 450', 'I long heartily'),
    'hilf gott wie gehts so ungleich': ('same', 'Hilf Gott! wie gehts so', 'Noerdlingen_1746_Register', 'Help, God, how unequally it goes'),
    'ich hab mein sach zu gott': ('orig', 'Ich hab mein Sach zu GOtt gestellt', 'I have laid my cause before God'),
    'ich weiss ein ewigs': ('orig', 'Ich weiß ein ewigs Himmelreich', 'I know an eternal kingdom of heaven'),
    'ich weiss mir ein bluemlein': ('idx', 'LPC 40', 'I know a little flower'),
    'ihr lieben christen trawret': ('orig', 'Ihr lieben Christen trawret nicht', 'Ye dear Christians, do not mourn'),
    'jesulein du bist mein': ('same', 'JEsulein, du bist mein', 'Coburg_1763_Register', 'Little Jesus, thou art mine'),
    'keinen hat gott': ('idx', 'KELG 367', 'God has forsaken no one'),
    'koenig christe': ('orig', 'König Christe GOttes des Vaters Wort', "King Christ, God the Father's Word"),
    'kompt her zu mir': ('lex', 'Kommt her zu mir, spricht Gottes Sohn', None),
    'lieb gott fuer allen': ('orig', 'Lieb GOtt für allen Dingen', 'Love God above all things'),
    'litaney': ('lex', 'Die deutsche Litanei', 'Litany'),
    'lobet ihr knechte': ('orig', 'Lobet jhr Knechte den HErren', 'Praise the Lord, ye servants'),
    'lobt gott den herrn aus': ('orig', 'Lobt GOtt den HErrn aus Hertzengrund', 'Praise God the Lord from the bottom of your hearts'),
    'mag es denn': ('orig', 'Mag es denn je nicht anders geseyn', 'If it may not be otherwise'),
    'man spricht wen gott': ('same', 'Man spricht: Wen Gott erfreut', 'Swedish_1695_Psalms_of_the_Day', 'They say: whom God gladdens'),
    'mein feinde als': ('orig', 'Mein Feinde alß ein scharffes Schwerd', 'My enemies, like a sharp sword'),
    'mein gott und herr steh': ('orig', 'Mein GOtt vnd HErr steh du mir bey', 'My God and Lord, stand by me'),
    'mein seel o gott mu': ('idx', 3322, 'My soul, O God, must praise (thee)'),
    'mein seele sol': ('orig', 'Mein Seele sol aus Hertzen Grund', 'My soul shall from the bottom of (my) heart'),
    'mein suend ich beicht': ('orig', 'Mein Sünd ich beicht vnd klage', 'I confess and lament my sin'),
    'o christe morgensterne': ('idx', 'LPC 18', 'O Christ, morning star'),
    'o glaeubig herz': ('orig', 'O gläubig Hertz gebenedey', 'O believing heart, bless'),
    'o mensch wollest': ('same', 'O Mensch wollest bedencken', 'Reval_1673_Register', 'O man, wouldst thou consider'),
    'o welt ich muss': ('idx', 'ELHal 436', 'O world, I must leave thee'),
    'preiss mein seel': ('orig', 'Preiß mein Seel GOtt deinen HErren', 'Praise, my soul, God thy Lord'),
    'preiss meine seel': 'preiss mein seel',
    'puer natus': ('lex', 'Puer natus in Bethlehem', None),
    'sihe wie ganz': ('orig', 'Sihe wie gantz lieblich vnd fein', 'See how altogether lovely and fair'),
    'siehe wie ganz': 'sihe wie ganz',
    'vergib uns lieber': ('orig', 'Vergib vns lieber HErre GOtt', 'Forgive us, dear Lord God'),
    'verzage nicht': ('same', 'Verzage nicht, o frommer Christ', 'Gotha_1767_Verzeichnis', 'Do not despair, O pious Christian'),
    'wacht auf ihr christen': ('same', 'Wacht auf, ihr Christen alle', 'Marburg_1750_Verzeichniss', 'Wake up, all ye Christians'),
    'weer gott nicht': ('lex', 'Wär Gott nicht mit uns diese Zeit', None), 'wer gott nicht': 'weer gott nicht',
    'wend ab deinen zorn': ('idx', 'TL 200', 'Turn away thy wrath'),
    'wer in den schutz': ('same', 'Wer in dem schutz des höchsten ist', 'Dresden_Court_1650-80_Chorales', 'He who is in the shelter of the Most High'),
    'wies gott gefaellt': ('same', "Wie's GOtt gefällt, so gefällt mirs auch", 'Altenburg_1760_Register', 'As God pleases, so (it pleases me)'),
    'wo gott nicht selbst': ('orig', 'Wo GOtt nicht selbst das Hauß auffricht', 'Where God himself does not build up the house'),
    'zu dir allein': ('same', 'Zu dir allein in dieser Noht', 'Riga_1708_Handbook_Songs', 'To thee alone in this distress'),
    'zwey ding': ('same', 'Zwey Ding/O HErr/bitt ich', 'Meiningen_1683_Register', 'Two things, O Lord, I ask')}
PROBABLE = {'gott ist mein heyl', 'hilf gott wie gehts so ungleich'}
LANG = {'gloria laus': 'Latin', 'haec est dies': 'Latin', 'puer natus': 'Latin'}
R = 'the Riga hymnal of 1643, p. '
NOTE = {   # what the Riga hymnal says of a song over its text
    'ach gott mein einig': f'Psalm 3 ({R}315)',
    'ach gott was hats': f'Of evil tongues, faithless hearts and false saints ({R}255)',
    'ach gott wem sol': f'By M. Bartholomäus Rollenhagen ({R}138); p. 276 has another song of this opening, "wo sol ich hoffen hin"',
    'ach gott wollst': f"Wilhelm Fürstenberg's song ({R}204)",
    'ach herr mit deiner': f'Psalm 79 ({R}322)',
    'allein auf gott setz': f'The Golden ABC ({R}209)',
    'als christus zu jerusalem': f'A hymn for Palm Sunday ({R}63)',
    'da christ sein juenger': f'On the washing of the feet ({R}66)',
    'da es wol gieng': f'"Der CXXV. Psalm", by Andreas Knöpken ({R}231)',
    'das new jahr lied': 'The song at p. 20, "Helfft mir Gotts Güte preisen", which the list names on New Year\'s Day',
    'dir gott und schoepfer': f'A hymn for the Visitation ({R}104)',
    'einen troester': 'The list: "Vnd diese zwey letzte Verß", the last two stanzas of "Hilff GOtt daß mirs gelinge", which are on p. 50',
    'freut euch all die': f'By Bartholomäus Ringwaldt ({R}267)',
    'fried gib uns': f'The song of King Frederick I of Denmark ({R}186)',
    'gott vater sohn heiliger': f'How married people are to live ({R}222)',
    'gott ist mein heyl': f'The song or motto of Queen Sophia of Denmark ({R}277): "GOtt ist mein Heyl/ Glück/ Hülff vnd Trost"',
    'haec est dies': f'Under the head "Die Sequentia" for the Annunciation ({R}11)',
    'herr christ thu mir': f'By Jeremias Nicolai ({R}399)',
    'hilf gott wie gehts so ungleich': f'Psalm 73 ({R}259); not Knöpken\'s Psalm 2, "Hilff GOtt wie geht es immer zu" (p. 313)',
    'ich hab mein sach zu gott': f'Not "Ich hab mein Sach GOtt heimgestellt", p. 365 ({R}252)',
    'ihr lieben christen trawret': f'By Paul Oderborn ({R}282)',
    'koenig christe': f'A hymn for Easter Eve, to the tune of "Rex Christe" ({R}68)',
    'lobet ihr knechte': f'Psalm 113, in prose ({R}496)',
    'lobt gott den herrn aus': f'A thanksgiving for those whom God has saved from the plague ({R}352)',
    'mein feinde als': f'A complaint of false tongues, by Johann Freder ({R}254)',
    'mein seele sol': f'Psalm 146, by Johann Freder ({R}176)',
    'preiss mein seel': f'Psalm 146, by Andreas Knöpken ({R}175)',
    'sihe wie ganz': f'Psalm 133, by Andreas Knöpken ({R}199)',
    'wies gott gefaellt': f'Duke John Frederick of Saxony\'s song ({R}250)',
    'wo gott nicht selbst': f'Psalm 127; the hymnal gives it to Luther ({R}195)'}

# ---- the days ----
SUN = {'Advent 1': 'Advent 1', 'Advent 2': 'Advent 2', 'Advent 3': 'Advent 3', 'Advent 4': 'Advent 4'}
EASTER = ['Easter 1 (Quasimodogeniti)', 'Easter 2 (Misericordias Domini)', 'Easter 3 (Jubilate)', 'Easter 4 (Cantate)', 'Easter 5 (Rogate)']
NAMED = [   # (words in the heading, the day), the first that fits
    ('Weihnachten', 'Christmas'), ('Weynachten', 'Christmas'), ('Christag', 'Sunday after Christmas'), ('nach dem Newen', 'Sunday after New Year'),
    ('ewen Jahrs', 'New Year (Circumcision)'), ('Liechtme', 'Purification of Mary (2 Feb)'), ('Septuages', 'Septuagesima'), ('Sexages', 'Sexagesima'),
    ('Esto mihi', 'Quinquagesima (Estomihi)'), ('Invocavit', 'Lent 1 (Invocavit)'), ('Reminiscere', 'Lent 2 (Reminiscere)'), ('Oculi', 'Lent 3 (Oculi)'),
    ('Lætare', 'Lent 4 (Laetare)'), ('Iudica', 'Lent 5 (Judica)'), ('Verkündig', 'Annunciation (25 March)'), ('Palm', 'Palm Sunday'), ('rünen', 'Maundy Thursday'),
    ('Char', 'Good Friday'), ('Ostertage', 'Easter'), ('Montag …', 'Easter Monday'), ('… Dinstag', 'Easter Tuesday'), ('Himmelfahrt', 'Ascension'),
    ('Exaudi', 'Sunday after Ascension (Exaudi)'), ('fingst Mon', 'Pentecost Monday'), ('fingstmon', 'Pentecost Monday'), ('fingst Din', 'Pentecost Tuesday'),
    ('fingstdien', 'Pentecost Tuesday'), ('fingst', 'Pentecost'), ('Trinitatis', 'Trinity Sunday'), ('Johannis', 'St John the Baptist (24 June)'),
    ('eimsuchung', 'Visitation of Mary (2 July)'), ('Michaelis', 'St Michael (29 Sept)'), ('montag vnd dienstag', 'Easter Monday')]
def day(head):
    m = re.match(r'Am (I|\d+)\.? Sonta', head)
    if m:
        n = 1 if m.group(1) == 'I' else int(m.group(1))
        if 'Advent' in head: return f'Advent {n}'
        if 'König' in head: return f'Epiphany {n}'
        if 'Trin' in head: return f'Trinity {n}'
        return EASTER[n - 1]
    if re.search(r'drey König', head, re.I): return 'Epiphany'
    return next(d for w, d in NAMED if w in head)

BOTH = 'Am Montag vnd Dinstag in Ostern gleichsfals/ Item:'
MON, TUE = 'Am Montag … in Ostern gleichsfals/ Item:', 'Am … Dinstag in Ostern gleichsfals/ Item:'
LISTS = {
    'Riga_1643_Register.csv': dict(draft='riga1643_draft.txt',
        cross={'Am 3. Sontag des Advents.': 'Am 1. Sontag des Advents.', 'Am 4. Sontage des Advents.': 'Am 1. Sontag des Advents.',
               MON: 'Am Ostertage.', TUE: 'Am Ostertage.'},
        fix={('Am Sontag Trinitatis.', 'Erhalt vns HErr bey deinem'): (312, 212), ('Am 7. Sontag nach Trinit.', 'Von GOtt wil ich nicht lassen'): (202, 292),
             ('Am 24. Sontag nach Trinit.', 'Keinen hat GOtt verlassen'): (271, 371)},
        note={('Am 2. Sontag des Advents.', 'Es ist gewißlich an der Zeit'): 'The list gives two pages, "405.407"',
              ('Am 3. Sontag nach der heiligen drey König Tag.', 'Allein auff Gott setz dein Vertrawn'): 'Printed "Vetrawn"'}),
    'Mancelius_1643_Register.csv': dict(draft='manc1643_draft.txt',
        cross={'Am 3. Sontag des Advents.': 'Am I. Sontag des Advents.', 'Am 4. Sontag des Advents.': 'Am I. Sontag des Advents.'},
        fix={('Am I. Sontag des Advents.', 'HErr GOtt dich loben wir'): (98, 93)},
        note={('Am 12. Sontag nach Trinitat.', 'Wann wir in höchsten Nöhten seyn'): 'The list gives no page; p. 124 is where it has the song on its other days'})}
EASTER_ALSO = 'One of the songs that the list names on Easter Day; Easter Monday and Tuesday have them "gleichsfals" (likewise)'
ADVENT_ALSO = 'One of the songs that the list names on the 1st Sunday of Advent; on this Sunday it calls for that Sunday\'s songs again'
AGAIN_120 = 'The song begins on p. 121, which the book numbers "120" a second time; the list gives now the one number, now the other'

def k(line):
    """the key of a first line: its letters, with ß as ss, umlauts written out, v and j as u and i, and ck, ff, tz made simple"""
    s = line.lower().replace('ß', 'ss').replace('ä', 'ae').replace('ö', 'oe').replace('ü', 'ue').replace("'", '')
    s = ''.join(c for c in unicodedata.normalize('NFKD', s) if not unicodedata.combining(c))
    s = re.sub(r'\bjhr', 'ihr', re.sub(r'\bv(?=n)', 'u', s))
    s = re.sub(r'\balss\b', 'als', s).replace('hertz', 'herz').replace('gantz', 'ganz').replace('frew', 'freu').replace('ck', 'k').replace('ff', 'f').replace('gieb', 'gib')
    return re.sub(r'\s+', ' ', re.sub(r'[^a-z ]', ' ', s)).strip()
def modern(line):
    """the line spelled as the lexicon spells, for its rules"""
    s = re.sub(r'\s*/\s*', ', ', line).strip(' ,.')
    for a, b in (('frewt', 'freut'), ('Frewd', 'Freud'), ('Heyl', 'Heil'), ('Nöhten', 'Nöten'), ('Noht', 'Not'), ('jhr', 'ihr'), ('jmmer', 'immer'),
                 ('Vnglück', 'Unglück'), ('Vnweisen', 'Unweisen'), ('vnser', 'unser'), ('vns', 'uns'), ('vnd', 'und'), ('GOtt', 'Gott'), ('HErr', 'Herr'),
                 ('JEsu', 'Jesu'), ('Nu ', 'Nun '), ('sih ', 'sieh '), ('sich ', 'sieh ')): s = s.replace(a, b)
    return s
_KEY = {}
def key(line):
    """what a line's naming goes by: a key of S, or the lexicon's title"""
    if line not in _KEY:
        q = k(line); hits = [p for p in S if q.startswith(p)]
        if hits:
            p = max(hits, key=len); _KEY[line] = S[p] if isinstance(S[p], str) else p
        else:
            c = K.lex(modern(line))
            if not c: raise SystemExit(f'no name for {line!r}')
            _KEY[line] = 'LEX ' + c
    return _KEY[line]

def rows(name):
    """[(image, heading, line, page, '')] of a list, its directions as SECTION rows, and the rows' notes"""
    L = LISTS[name]; out, notes, page_of = [], collections.defaultdict(list), {}
    image, head = '', None
    latvian = {key(a): b for a, b in LATVIAN.items()} if name.startswith('Manc') else {}
    def add(h, line, page, *more):
        ky = key(line); f = L['fix'].get((h, line))
        if f:
            assert page == f[1], (h, line, page); page = f[0]
            more += (f'The list prints p. {f[1]}; p. {f[0]} is where it has the song on its other days, and the hymnal\'s alphabetical register',)
        out.append((image if name.startswith('Riga') else '', h, line, page, ''))
        n = [x for x in (latvian and f'In Latvian: "{latvian[ky]}"', *more, L['note'].get((h, line)), NOTE.get(ky)) if x]
        if latvian and ky in ('zu dir allein', 'LEX Mag ich Unglück nicht widerstahn'): n.append(AGAIN_120)
        notes[(h, line)] = '. '.join(n)
        page_of.setdefault(h, []).append((line, page))
    def start(h):
        if h in L['cross']:
            for line, page in page_of[L['cross'][h]]: add(h, line, page, EASTER_ALSO if h in (MON, TUE) else ADVENT_ALSO)
    held = []
    for l in open(os.path.join(HERE, L['draft']), encoding='utf-8'):
        l = l.rstrip('\n')
        if l[0] == '#': continue
        if l[0] == '[': image = l[1:-1]; image = int(image) if image.isdigit() else image; continue
        if l[0] == '@':
            head = l[2:]; heads = [MON, TUE] if head == BOTH else [head]
            for h in heads: start(h)
            continue
        if l[0] == '>':
            for h in heads: out.append((image, h, 'SECTION:' + l[2:], '', ''))
            continue
        line, page = (x.strip() for x in l.rsplit('|', 1))
        page = int(page.split('.')[0]) if page else 124
        if len(heads) == 2: held.append((line, page)); continue
        if held: held_out(held, add); held = []
        add(head, line, page)
    out = sorted(out, key=lambda r: 0) if not L['cross'].get(MON) else order(out)
    return out, {a: b for a, b in notes.items() if b}
def held_out(held, add):
    for h in (MON, TUE):
        for line, page in held: add(h, line, page)
def order(out):
    """Easter Monday's rows whole before Easter Tuesday's"""
    i = min(n for n, r in enumerate(out) if r[1] in (MON, TUE)); both = [r for r in out if r[1] in (MON, TUE)]; rest = [r for r in out if r[1] not in (MON, TUE)]
    return rest[:i] + [r for r in both if r[1] == MON] + [r for r in both if r[1] == TUE] + rest[i:]

with open(os.path.join(HERE, 'manc1643_latvian.txt'), encoding='utf-8') as _f:
    LATVIAN = dict((x.strip() for x in l.split('|', 1)) for l in _f if l.strip() and l[0] != '#')

def titles(name):
    """every title that a list's CSV gives a hymn"""
    with open(os.path.join(K.REPO, 'hymn_tables', name + '.csv'), encoding='utf-8') as f:
        return {r.get(c) for r in csv.DictReader(f) for c in ('first_line', 'same_as', 'original', 'index_title') if r.get(c)}
def tables(ROWS):
    """K.write's naming tables, by key"""
    t = dict(LEX_FORCE={}, IDX={}, SAME={}, ORIG={}, LEX_NO=set(), GLOSS={}, PROBABLE=PROBABLE, PAGEKEY={}, LANG=LANG)
    for _i, _h, line, page, _r in ROWS:
        if line.startswith('SECTION:'): continue
        ky = key(line); t['PAGEKEY'][(line, page)] = ky
        if ky.startswith('LEX '): t['LEX_FORCE'][ky] = ky[4:]; continue
        kind, val, *src, gloss = S[ky]
        if kind == 'lex': t['LEX_FORCE'][ky] = val
        else:
            t['LEX_NO'].add(ky)
            if kind == 'idx': t['IDX'][ky] = val
            elif kind == 'orig': t['ORIG'][ky] = val
            else:
                if val not in titles(src[0]): raise SystemExit(f'{val!r} is no title of {src[0]}')
                t['SAME'][ky] = (val, K.why([src[0]]))
        if gloss: t['GLOSS'][ky] = gloss
    return t

if __name__ == '__main__':
    used = set()
    for name in LISTS:
        ROWS, ROWNOTE = rows(name)
        daymap = {h: day(h) for _i, h, *_ in ROWS}
        used |= {key(r[2]) for r in ROWS if not r[2].startswith('SECTION:')}
        if sys.argv[1:] == ['names']:
            for h, d in daymap.items(): print(d, '|', h)
            c = collections.Counter((key(r[2]), r[2], r[3]) for r in ROWS if not r[2].startswith('SECTION:'))
            for (ky, line, page), n in sorted(c.items()): print(n, '|', line, '|', page, '|', ky, '' if ky.startswith('LEX ') else S[ky][:2])
            continue
        K.write(name, ROWS, daymap, ROWNOTE=ROWNOTE, add_label='The list says: ', DAYNOTE={h: f'The list heads the two days "{BOTH}"' for h in (MON, TUE)},
                **tables(ROWS))
        K.check(name)
    unused = {p for p, v in S.items() if not isinstance(v, str)} - used
    if unused: raise SystemExit(f'no line of the lists goes by {sorted(unused)}')
