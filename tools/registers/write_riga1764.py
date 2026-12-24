"""Write hymn_tables/Riga_1764_Register.csv: the Sunday list of the Latvian hymnal of Riga, "Latwiska Dseesmu Grahmata" (Riga:
Froelich, 1764; National Library of Latvia, gramatas.lndb.lv 1284834, images 776-830), "Register über die Gesänge, so sich in
diesem Gesangbuche auf alle Sonn- und Feyertags-Evangelien, so wohl zu Hause, als in der Kirchen, durchs gantze Jahr zu singen
schicken". The list stands twice, page against page: the German first lines of the songs on the left, the Latvian on the right.
riga1764_draft.txt is the German side. pdf_page is the image of the scan. Pages that disagreed were settled by the book's German
register (images 735-752) and by the song pages (image = page + 2), which print each song's German first line over it.

  python3 write_riga1764.py          write the CSV and run merge_hymnals.check() on it
  python3 write_riga1764.py names    each song, its pages, gloss and name"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import collections, sys
import regkit as K, baltkit as B
K.exclude_from('Riga_1764_Register')
CF = 'C. F. is Christoph Fürecker'
# first words of the German line -> (kind, value[, list]), a literal English
OWN = {
    'Aus tieffer Noth, last uns': (('same', 'Aus tieffer not last vns zu Gott', 'Vopelius_1682_Kirchen_Ordnung'), 'Out of deep distress let us [call] to God'),
    'Wir dancken dir, o': (('orig', 'Wir dancken dir, o gütiger GOtt'), 'We thank thee, O gracious God'),
    'Ich dancke dir GOtt': (('orig', 'Ich dancke dir, GOtt lieber HErr'), 'I thank thee, God, dear Lord'),
    'JEsus Christus unser HErr und': (('orig', 'JEsus Christus unser HErr und Heyland'), 'Jesus Christ, our Lord and Saviour'),
    'Gelobet sey Israels': (('idx', 'CW93 275'), 'Praised be the God of Israel'),
    'GOtt ist mein Hirt': (('same', 'GOtt ist mein hirt, ich darf nicht mangel leiden', 'Braunschweig_1754_Register'), 'God is my shepherd, I need suffer no want'),
    'Ach GOtt wem': (('same', 'Ach GOtt wem soll ichs klagen, daß ich so elend bin', 'Riga_1643_Register'), 'Ah God, to whom shall I lament it'),
    'Eebarm dich': (('lex', 'Erbarm dich mein, o Herre Gott'), None),
    'Litaney': (('lex', 'Die deutsche Litanei'), None),
    'Christo dem wahren': (('lex', 'Victimae paschali laudes'), 'To Christ, the true Paschal Lamb'),
    'Uhrsprung': (('same', 'Ursprung wahrer Freuden', None), 'Fountain of true joys'),
    'Der Glaube macht': (('idx', 'WELS12 406'), 'Faith alone makes righteous'),
    'Du Lebens-Brod': (('idx', 'LSB 625'), 'Thou bread of life, Lord Jesus Christ'),
    'Ich hab mich GOtt': (('idx', 'WELS12 624'), 'I have surrendered myself to God'),
    'HErr JEsu Christ mein Trost': (('idx', 'KELG 238'), 'Lord Jesus Christ, my comfort and light'),
    'HErr JEsu Christ meins': (('idx', 'TLH 148'), "Lord Jesus Christ, my life's light"),
    'O JEsu Christ, meins': (('idx', 'TLH 148'), "O Jesus Christ, my life's light"),
    'JEsu meines Lebens': (('idx', 'LSB 420'), 'Jesus, life of my life'),
    'HErr JEsu Christ dich': (('idx', 'LSB 902'), 'Lord Jesus Christ, [turn] to us'),
    'Wie wohl hast': (('idx', None), 'How well hast thou refreshed [me]'),
    'Hie habt ihr': (('same', 'Hier habt ihr, frommen Christen', 'Lauban_1795_Vierte_Register'), 'Here have ye, godly Christians'),
    'HErr deine Rechte': (('same', 'HErr, deine Rechte und Gebot', 'Coburg_1763_Register'), 'Lord, thy statutes and commandment'),
    'HErr wie lange willt du doch': (('same', 'HErr / wie lange wilt du doch', 'Cruger_1662_Register'), 'Lord, how long wilt thou yet'),
    'HErr wie lange': (('same', 'Herr, wie lange willt du mein vergessen', 'Courland_1796_Register'), 'Lord, how long wilt thou forget me'),
    'HErr, wie lange': (('same', 'Herr, wie lange willt du mein vergessen', 'Courland_1796_Register'), 'Lord, how long wilt thou forget me'),
    'Ich hab in GOttes': (('same', 'Ich hab in Gottes hertz und sinn', 'Freylinghausen_1705_Register'), 'I have [given over] to God\'s heart and mind'),
    'Sey Lob, Ehr': (('same', 'Sey Lob/Ehr/Preiß und Herrligkeit', 'Reval_1673_Register'), 'Be praise, honour, glory and majesty'),
    'Alle Welt was': (('same', 'Alle Welt, was freucht und lebet', 'Cruger_1662_Register'), 'All the world, whatever creeps and moves'),
    'HErr ich denck an': (('same', 'HErr, ich denck an jene Zeit', 'Striegau_1749_Register'), 'Lord, I think of that time'),
    'GOtt sey gelobt mit': (('same', 'Gott sey gelobt mit Freuden', 'Freylinghausen_1705_Register'), 'God be praised with joy'),
    'O Ewigkeit, o Ewigkeit': (('same', 'O Ewigkeit! O Ewigkeit', 'Nuernberg_1713_Anweisung'), 'O eternity, O eternity, how long art thou'),
    'Ach Vater unser GOtt': (('orig', 'Ach Vater unser GOtt, der du'), 'Ah Father, our God, who'),
    'Liebster JEsu Trost': (('same', 'Liebster Jesu, Trost der', None), 'Dearest Jesus, comfort of hearts'),
    'Ich hab offt bey': (('same', 'Ich hab offt bey mir selbst', None), 'I have often thought within myself'),
    'Wer wohl auf': (('same', 'Wer wohl auf ist und gesund', 'Ulm_1739_Anweisung'), 'Whoever is hale and healthy'),
    'Allein auf GOtt': (('same', 'Allein auf Gott setz dein Vertraun', None), 'On God alone set thy trust'),
    'Was Lobes': (('same', "Was Lobes sol'n wir dir", None), 'What praise shall we [sing] to thee'),
    # the songs the Courland hymnal of 1796 also has
    'Ach GOtt mein': (('same', "Ach Gott! mein' Seel thut herzlich zu dir schreyen", 'Courland_1796_Register'), 'Ah God, my soul from the heart cries to thee'),
    'Ach hätt die': (('same', "Ach hätt' die Welt ein End", 'Courland_1796_Register'), 'Ah, had the world an end'),
    'Ach stirbt': (('same', 'Ach! stirbt denn so mein allerliebstes Leben', 'Courland_1796_Register'), 'Ah, dies then so my dearest [life]'),
    'Bin ich allein': (('same', 'Bin ich allein ein Fremdling', 'Courland_1796_Register'), 'Am I alone a stranger'),
    'Des Höchsten Kind': (('same', 'Des Höchsten Kind trug wahrlich', 'Courland_1796_Register'), 'The Child of the Highest truly bore'),
    'Diß ist der Tag der': (('same', 'Dies ist ein Tag der Ehren', 'Courland_1796_Register'), 'This is the day of honour'),
    'Ehr und Danck': (('same', 'Ehr und Dank sey dir gesungen', 'Courland_1796_Register'), 'Honour and thanks be sung to thee'),
    'Freut euch GOttes': (('same', 'Freut euch, Gottes Kinder', 'Courland_1796_Register'), 'Rejoice, children of God'),
    'Ich will meinem': (('same', 'Ich will meinem Gotte klagen', 'Courland_1796_Register'), 'I will complain to my God'),
    'Ihr Kinder kommet': (('same', 'Ihr Kinder! kommet her zu mir', 'Courland_1796_Register'), 'Ye children, come here to me'),
    'JEsu Glantz': (('same', 'Jesu, Glanz der Ewigkeit', 'Courland_1796_Register'), 'Jesus, brightness of eternity'),
    'Komm o heilger': (('same', 'Komm, Gott heilger Geist! mit Wonn', 'Courland_1796_Register'), 'Come, O Holy Ghost, with joy'),
    'Komm, o heiliger': (('same', 'Komm, Gott heilger Geist! mit Wonn', 'Courland_1796_Register'), 'Come, O Holy Ghost, with joy'),
    'Mein GOtt ich lob': (('same', 'Mein Gott, ich lob und preise dich', 'Courland_1796_Register'), 'My God, I laud and praise thee'),
    'Mein Hertz und Seel': (('same', 'Mein Herz und Seel den Herren hoch', 'Courland_1796_Register'), 'My heart and soul highly exalts the Lord'),
    'Mein Schöpffer': (('same', 'Mein Schöpfer Gott mein Heil', 'Courland_1796_Register'), 'My Creator, God, my salvation'),
    'Mir bricht': (('same', 'Mir bricht für Bangigkeit der Schweiß', 'Courland_1796_Register'), 'Sweat breaks from me for fear'),
    'Soll ich denn': (('same', 'Soll ich denn, Jesu, mein Leben in Trauren', 'Courland_1796_Register'), 'Shall I then, Jesus, [spend] my life in mourning'),
    'Was willt du': (('same', 'Was willt du, armes Leben', 'Courland_1796_Register'), 'What wilt thou, poor life'),
    'Was wilt du': (('same', 'Was willt du, armes Leben', 'Courland_1796_Register'), 'What wilt thou, poor life'),
    # new here
    'Als Christus zu': (('same', 'Alß Christus zu Jerusalem', None), 'When Christ to Jerusalem [came]'),
    'Freude, Freude': (('orig', 'Freude, Freude, grosse Freude'), 'Joy, joy, great joy'),
    'Frohlockt mit': (('orig', 'Frohlockt mit Freud ihr Völcker all'), 'Exult with joy, all ye peoples'),
    'GOtt dir sey': (('orig', 'GOtt! dir sey Danck gegeben'), 'God, to thee be thanks given'),
    'GOtt sey gedanckt': (('orig', 'GOtt sey gedanckt in Ewigkeit'), 'God be thanked in eternity'),
    'Gelobet sey GOtt': (('orig', 'Gelobet sey GOtt unser GOtt'), 'Praised be God our God'),
    'Grundgütigster': (('orig', 'Grundgütigster Liebhaber'), 'Most gracious lover'),
    'HErr Christ man': (('orig', 'HErr Christ, man danckt dir insgemein'), 'Lord Christ, men thank thee together'),
    'HErr gib daß': (('orig', 'HErr gib, daß mäßig fasten wir'), 'Lord, grant that we fast in moderation'),
    'Komm himmlisches': (('orig', 'Komm himmlisch Licht Heiliger Geist'), 'Come, heavenly light, Holy Ghost'),
    'O Honig': (('orig', 'O Honig-süsse Speiß, o mehr als Honig-süsse'), 'O honey-sweet food'),
    'Weil unser Trost': (('orig', 'Weil unser Trost der HErre Christ'), 'Since our comfort, the Lord Christ'),
    'Wo soll ich hin': (('orig', 'Wo soll ich hin, ich weiß vor Angst'), 'Where shall I go, I know not for fear'),
}
# the list heads these songs only by their subject; the Latvian first line is the one on the page against it
HEADED = {'Noch ein Palm-Sonntags-Lied': ("Slaw' un Gohds lai irr tew Lehnprahtigs", 'Glory and honour be to thee, gracious one', ('lex', 'Gloria laus et honor')),
          'Noch ein ander Hymnus': ('Kehninsch Kristus, DEewa Tehwa', "King Christ, God the Father's [Word]", ('same', 'König Christe GOttes des Vaters Wort', 'Riga_1643_Register')),
          'Ein Erinnerungs-Lied. C. F.': ('Kursch Zilwehzinsch gribb leelitees', 'Whichever man would boast', ('own', 'Kursch zilwezinsch gribb leelitees')),
          'Catechismus-Lied. C. F.': ('Atsihsti bihdams tawu DEewu', 'Know with fear thy God', ('own', "Atsihsti bihdams tawu Deew'")),
          'Ein Lied zum Anfang des Gottesdienstes C. F.': ('Ak DEews manns DEews, tu DEews', 'O God, my God, thou God', ('own', 'Ak DEews! manns DEews! Tu DEews tik leels')),
          'Vom unordentlichen Fressen und Sauffen': ('Tew suhdsam, wissu waldigs DEews', 'To thee we complain, almighty God', ('own', 'Tew suhdsam, wissu waldigs Deews')),
          'Ein Lied zu der Heil. Dreyeinigkeit. C. F.': ('DEews mihlajs Tehws', 'God, dear Father', ('own', 'Deews, mihļais Tehws, mans radditais')),
          'Buß-Lied. C. F.': ('KUngs JEsus Krist, ne warru mist', 'Lord Jesus Christ, I cannot rest', ('own', 'Kungs Jesus Krist, ne warru mist'))}
ALIAS = {'Erinnerungs-Lied. C. F.': 'Ein Erinnerungs-Lied. C. F.', 'Catechismus-Lied': 'Catechismus-Lied. C. F.', 'Lied beym Gottesdiensts Anfang': 'Ein Lied zum Anfang des Gottesdienstes C. F.',
         'Lied vom unordentl. Fressen und Sauffen': 'Vom unordentlichen Fressen und Sauffen', 'Ein Lied zu den Dreyeinigen GOtt': 'Ein Lied zu der Heil. Dreyeinigkeit. C. F.'}
# misprinted pages: the printed page -> the right one, by the German register and the song pages
PAGES = {('Wo GOtt der HErr nicht bey uns', '288'): '488', ('Erbarm dich mein, o HErre GOtt', '269.387'): '269.287', ('Erbarm dich mein, o HErre GOtt', '269.87'): '269.287',
         ('HErr Christ thu mir verleihen', '506'): '596', ('Hertzlich lieb hab ich dich', '368.369'): '568.569', ('Mitten wir im Leben sind', '389'): '589', ('Ach hätt die Welt ein Ende', '365'): '371',
         ('Ach lieben Christen seyd getrost', '375'): '575', ('Ach wie elend ist unser Zeit', '345.576'): '545.576', ('Allein auf GOtt setz dein Vertraun', '366'): '372.409',
         ('JEsu hast du mein vergessen', '426'): '436', ('Die Zeit ist nunmehr nah', '399'): '599', ('Hört auf mit Trauren und Klagen', '587'): '585'}
DAYS = {'Am 1. Advent.': 'Advent 1', '2. Advent.': 'Advent 2', '3. Advent.': 'Advent 3', '4. Advent.': 'Advent 4', '1. Heil. Christ-Tag.': 'Christmas', '2. Heil. Christ-Tag.': 'Christmas (Second Day, 26 Dec)',
        '3. Heil. Christ-Tag.': 'Christmas (Third Day, 27 Dec)', 'Sonnt. nach dem Christ-Tag.': 'Sunday after Christmas', 'Neu-Jahr.': 'New Year (Circumcision)', 'Sonntag nach Neu-Jahr.': 'Sunday after New Year',
        'H. 3. König.': 'Epiphany', '4. Sonnt. nach Heil. 3. König.': 'Epiphany 4', 'Lichtmessen.': 'Purification of Mary (2 Feb)', 'Septuagesima.': 'Septuagesima', 'Sexagesima.': 'Sexagesima',
        'Qvinqvagesima.': 'Quinquagesima (Estomihi)', 'Invocavit.': 'Lent 1 (Invocavit)', 'Reminiscere.': 'Lent 2 (Reminiscere)', 'Oculi.': 'Lent 3 (Oculi)', 'Lätare.': 'Lent 4 (Laetare)', 'Judica.': 'Lent 5 (Judica)',
        'Mariä Verkündigung.': 'Annunciation (25 March)', 'Palm-Sonntag.': 'Palm Sunday', 'Grünen-Donnerstage.': 'Maundy Thursday', 'Stillen Freytage.': 'Good Friday', 'Ostern.': 'Easter',
        '2. Heil. Oster Tage.': 'Easter Monday', '3. Heil. Oster-Tage.': 'Easter Tuesday', 'Qvasimodogeniti.': 'Easter 1 (Quasimodogeniti)', 'Misericordias.': 'Easter 2 (Misericordias Domini)', 'Jubilate.': 'Easter 3 (Jubilate)',
        'Cantate.': 'Easter 4 (Cantate)', 'Rogate.': 'Easter 5 (Rogate)', 'Himmelfahrt.': 'Ascension', 'Exaudi.': 'Sunday after Ascension (Exaudi)', '1. Heil. Pfingsten.': 'Pentecost', '2. H. Pfingsten.': 'Pentecost Monday',
        '3. H. Pfingstngsten.': 'Pentecost Tuesday', 'Trinitatis.': 'Trinity Sunday', 'Johannis-Fest.': 'St John the Baptist (24 June)', 'Mariä Heimsuchung.': 'Visitation of Mary (2 July)', 'Michaelis.': 'St Michael (29 Sept)'}
DAYS.update({f'{n}. Sonnt. nach H. 3. König.': f'Epiphany {n}' for n in (1, 2, 3, 5, 6)}); DAYS.update({f'{n}. Trinitatis{d}': f'Trinity {n}' for n in range(2, 28) for d in ('.', '')}); DAYS['1. Nach Trinitatis.'] = 'Trinity 1'
def draft():
    image = head = None
    for l in B.lines('riga1764_draft.txt'):
        if l[0] == '[': image = int(l[1:-1])
        elif l[0] == '@': head = l[2:]
        elif l[0] == '>': yield image, head, 'SECTION:' + l[2:], ''
        else: a, b = l.rsplit('|', 1); yield image, head, a.strip(), b.strip()
T = dict(LEX_FORCE={}, IDX={}, SAME={}, ORIG={}, LEX_NO=set(), GLOSS={}, LANG={}); kinds, pages_of, used = {}, collections.defaultdict(set), set()
def name(line, decided=None, gloss=None):
    if decided is None:
        hits = [q for q in OWN if line.startswith(q)]
        if hits: q = max(hits, key=len); used.add(q); decided, gloss = OWN[q]
    kv = K.decide(line); gloss = gloss or kv[2]
    if decided is None: decided = kv[:2]
    kind, v = decided[0], decided[1]
    if kind == 'idx' and v is None: v = 3844                    # Wie wohl hast du gelabet
    if kind == 'own' and v: kind = 'orig'; T['LANG'][line] = 'Latvian'
    if kind == 'own': raise SystemExit(f'no name for {line!r}')
    kinds[line] = (kind, v if not isinstance(v, tuple) else v[0])
    if gloss: T['GLOSS'][line] = gloss
    elif kind != 'lex': raise SystemExit(f'no gloss for {line!r}')
    if kind == 'lex': T['LEX_FORCE'][line] = v
    elif kind == 'idx': T['IDX'][line] = v
    elif kind == 'same': T['SAME'][line] = v if isinstance(v, tuple) else (v, K.same_note(v) or K.why([decided[2] or '']) or '')
    else: T['ORIG'][line] = v
rows, fix, notes, first, dup = [], {}, {}, {}, 0
for image, head, line, page in draft():
    if line.startswith('SECTION:'): rows.append((image, head, line, '', '')); continue
    n = []
    right = PAGES.get((line, page))
    if line in ALIAS or line in HEADED:
        printed = line; line, gloss, kv = HEADED[ALIAS.get(line, line)]
        n.append(f'The German page heads it "{printed}"' + (f'; {CF}' if 'C. F.' in printed else '') + '. The first line is from the Latvian page' + ('; the hymnal prints no German first line over the song' if kv[0] == 'own' else ''))
        if line not in kinds: name(line, kv, gloss)
    elif line not in kinds: name(line)
    p = (right or page).split('.'); pages_of[line].add(right or page)
    if right: n.append(f'The list prints p. {page.replace(".", " and ")}; ' + (f'the song is on p. {right}' if len(p) == 1 else f'its two versions are on pp. {p[0]} and {p[1]}'))
    elif len(p) > 1: n.append(f'Two versions, pp. {p[0]} and {p[1]}' if len(p) == 2 else f'Three versions, pp. {p[0]}, {p[1]} and {p[2]}')
    key = (head, str(kinds[line][1]))
    if key in first:
        same = first[key][1] == page; dup += 1; k0 = (head, first[key][0])
        notes[k0] = '. '.join(x for x in (notes.get(k0), 'The list prints the hymn twice on this day' if same else f'The list also names "{line}" (p. {page.replace(".", " and ")}), another version of the hymn') if x); continue
    first[key] = (line, page)
    if n: notes[(head, line)] = '. '.join(n)

    rows.append((image, head, line, int(p[0]), ''))
print('twice on one day:', dup, '; OWN not used:', [q for q in OWN if q not in used])
if len(sys.argv) > 1 and sys.argv[1] == 'names':
    for l, (kd, v) in sorted(kinds.items()): print(l, '|', ' / '.join(sorted(pages_of[l])), '|', T['GLOSS'].get(l), '|', kd, v)
else:
    K.write('Riga_1764_Register.csv', rows, DAYS, ROWNOTE=notes, add_label='The list adds: ', **T)
    K.check('Riga_1764_Register.csv')
