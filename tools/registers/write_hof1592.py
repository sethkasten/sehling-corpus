# -*- coding: utf-8 -*-
"""Write hymn_tables/Hof_1592_Ordo.csv, every song that the church order of Hof (1592; Sehling 11, IV.20) sets for a
day, keyed by its service and its place in it, from hof1592_draft.txt (its head explains the lines and the letters).

part is the key: the service and the place, "Mass, after the Epistle". choice is "or" where the order leaves a choice
between songs, "and" where it has several sung together. Where the order sends back to another day ("as on Christmas"),
that day's songs are written out, and the note says so.

`python3.13 write_hof1592.py` writes the CSV; `python3.13 write_hof1592.py --names` prints each first line's name."""
import collections, csv, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..', 'hymn_tables'))

SERVICE = {'E': 'Vespers on the eve', 'L': 'Latin Vespers after the feast', 'T': 'Matins',
           'H': 'Holy Week evening office', 'M': 'Mass', 'V': 'Vespers', 'W': 'Wednesday sermon', 'F': 'Friday sermon',
           'D': 'weekday service', 'R': 'weekday early service', 'P': 'procession', 'B': 'wedding'}
PLACE = {'in': 'introit', 'ky': 'Kyrie', 'gl': 'in place of the Gloria', 'ep': 'after the Epistle', 'cr': 'in place of the Creed',
         'cd': 'Creed', 'be': 'before the sermon', 'po': 'after the sermon', 'sa': 'in place of the Sanctus and Agnus',
         'co': 'during Communion', 'ce': 'end of the Communion', 'op': 'at the start', 'hy': 'hymn', 'b1': 'before the first lesson',
         'l1': 'after the first lesson', 'l2': 'after the second lesson', 'ea': 'song', 'cl': 'close',
         'ma': 'in place of the Magnificat', 'ba': 'before a baptism', 'bc': 'before the joining of the couple',
         'ac': 'after the joining of the couple', 'wa': 'on the way'}
FESTIVAL = ', festival music'          # the choir's settings in parts (pp. 456-470)

WEEKDAY = {'W': 'Wednesday', 'F': 'Friday'}   # the sermon services of the week, which have days of their own in the list
def on(day, service):
    w = WEEKDAY.get(service.rstrip('*'))
    return f'{day}, {w}' if w and day not in ('Wednesdays and Fridays', 'Holy Wednesday') else day

def key(service, place):
    s = service.rstrip('*')
    return f'{SERVICE[s]}, {PLACE[place]}' + (FESTIVAL if service.endswith('*') else '')

def lines():
    """-> [(day, service, place, first line, choice, note, page)] in the draft's order, the references written out"""
    out, days, page = [], [], ''
    for l in open(os.path.join(HERE, 'hof1592_draft.txt'), encoding='utf-8'):
        l = l.rstrip('\n')
        if not l or l[0] == '#': continue
        if l[0] == '=': days = l[2:].split(' + '); continue
        if l[0] == '@': page = l[2:]; continue
        m = re.match(r'([A-Z]+\*?) ref (.*?)((?: -?(?:%s))*)$' % '|'.join(PLACE), l)
        if m:
            services, frm, only = m.groups(); only = only.split()
            leave = {p[1:] for p in only if p[0] == '-'}; take = {p for p in only if p[0] != '-'}
            for day in days:
                for s in re.findall(r'[A-Z]\*?', services):
                    refs.append((len(out), day, s, frm, take, leave, page)); out.append(refs[-1])
            continue
        head, songs = l.split(': ', 1)
        services, place = head.split(' ')
        opts = [(o.strip(), None if i == 0 else sep) for i, (sep, o) in enumerate(zip([None] + re.findall(r' (//|&&) ', songs), re.split(r' (?://|&&) ', songs)))]
        kinds = {s for _o, s in opts if s}
        for day in days:
            for s in re.findall(r'[A-Z]\*?', services):
                for o, _sep in opts:
                    line, _, note = o.partition(' ~')
                    choice = '' if not kinds else 'or' if kinds == {'//'} else 'and' if kinds == {'&&'} else 'or; and'
                    out.append((day, s, place, line, choice, note, page))
    # the references, taken in order so that one may lead to another; a day further on (Common of Apostles) is read too
    def songs_of(day, s, seen=()):
        got = []
        for r in out:
            if len(r) == 7 and isinstance(r[0], int):
                if r[1] == day and r[2] == s and (day, s) not in seen:
                    got += follow(r, seen + ((day, s),))
            elif r[0] == day and r[1] == s: got.append(r)
        return got
    def follow(r, seen=()):
        _i, day, s, frm, take, leave, pg = r
        got = [x for x in songs_of(frm, s, seen) if (not take or x[2] in take) and x[2] not in leave]
        assert got, (day, s, frm, take)
        return [(day, s, p, line, choice, '. '.join(x for x in (re.split(r'\. As (?:on|at) |^As (?:on|at) ', note)[0], f'As on {frm}') if x), pg)
                for _d, _s, p, line, choice, note, _pg in got]
    done = []
    for r in out:
        done += follow(r) if isinstance(r[0], int) else [r]
    return done
refs = []

# what each song is, where the lexicon's patterns do not settle it: (opening, kind, name, English of the line, note).
# lex: a hymn of the lexicon; idx: a row of the Lutheran Hymn Index; same: a hymn as another list names it; own: the
# song's own first line, in one spelling. The order of 1592 prints a line now long, now short.
P = 'probable'
INTROIT = 'A prose introit in German, sung to its plainsong, not a hymn.'
MISERERE = 'Erbarm dich mein, o Herre Gott, denn ich ruf (Introitus)'
SONGS = [
 # the introits
 ('ein kinde?lein ist uns gebor', 'own', 'Ein Kindelein ist uns geboren (Introitus)', 'A little child is born to us', INTROIT + ' Puer natus est nobis.'),
 ('bistu, der da kommen', 'own', 'Bist du, der da kommen soll (Introitus)', 'Art thou he that should come', INTROIT),
 ('erwecke dich, herre?', 'own', 'Erwecke dich, Herre, warum schläfest du (Introitus)', 'Awake, Lord! Why sleepest thou', INTROIT + ' Exsurge, Psalm 44.'),
 ('er hat sich selb[st]*', 'own', 'Er hat sich selbst geniedriget (Introitus)', 'He humbled himself', INTROIT + ' Philippians 2.'),
 ('ich bin auferstanden', 'own', 'Ich bin auferstanden (Introitus)', 'I am risen', INTROIT + ' Resurrexi.'),
 ('ich bin die auferstehung', 'own', 'Ich bin die Auferstehung und das Leben (Introitus)', 'I am the resurrection and the life', INTROIT + ' John 11.'),
 ('ihr menner von galilea', 'own', 'Ihr Männer von Galiläa (Introitus)', 'Ye men of Galilee', INTROIT + ' Viri Galilaei.'),
 ('der ganze weltkreis', 'own', 'Der ganze Weltkreis ist voll des Geistes (Introitus)', 'The whole world is full of the Spirit', INTROIT + ' Spiritus Domini.'),
 ('gebenedeit sei die heilige dreif', 'own', 'Gebenedeit sei die heilige Dreifaltigkeit (Introitus)', 'Blessed be the Holy Trinity', INTROIT + ' Benedicta sit.'),
 ('herre, sei mir ein starker', 'own', 'Herre, sei mir ein starker Fels (Introitus)', 'Lord, be thou my strong rock', INTROIT + ' Esto mihi, Psalm 31.'),
 ('erbarm dich mein, o herre gott; dann ich ruf', 'own', MISERERE, 'Have mercy on me, O Lord God, for I call', INTROIT + ' Miserere mei, Domine, Psalm 86; not the hymn of the same opening.'),
 ('freuet euch allesam[bp]t', 'own', 'Freuet euch allesamt in dem Herren (Introitus)', 'Rejoice ye all in the Lord', INTROIT + ' Gaudeamus omnes in Domino.'),
 ('die anfechtung sind gros', 'own', 'Die Anfechtungen sind groß (Introitus)', 'Great are the trials that the elect suffer', INTROIT),
 ('so du, herre? gott, wilt', 'own', 'So du, Herre Gott, willt den Menschen (Introitus)', 'If thou, Lord God, wilt [mark iniquities against] men', INTROIT + ' Si iniquitates, Psalm 130.'),
 ('ich sende euch wie die', 'own', 'Ich sende euch wie die Schaf (Introitus)', 'I send you forth as sheep', INTROIT + ' Matthew 10.'),
 # stanzas sung by themselves
 ('sei lob und ehr mit hohem', 'lex', 'Es ist das Heil uns kommen her', 'Praise and honour be with high laud', 'The hymn\'s stanza of praise, near its end, which the order says was very often sung without the stanzas before it, with "umb aller guttat willen" for "dieser" (p. 426).'),
 ('geheiliget werd der name', 'lex', 'Vater unser im Himmelreich', 'Hallowed be thy name', 'The hymn\'s second stanza, sung by itself.'),
 ('gib uns heut unser teglich', 'lex', 'Vater unser im Himmelreich', 'Give us today our daily bread', 'The hymn\'s fifth stanza, sung by itself.'),
 ('von allem ubel uns', 'lex', 'Vater unser im Himmelreich', 'From all evil deliver us', 'The hymn\'s eighth stanza, sung by itself.'),
 ('dein eh soltu', 'lex', 'Dies sind die heilgen zehn Gebot', 'Thy marriage thou shalt keep pure', 'The hymn\'s stanza on the Sixth Commandment, sung by itself.'),
 ('gen him+el zu dem vater', 'lex', 'Nun freut euch, lieben Christen gmein', 'To heaven to my Father I go', 'The hymn\'s ninth stanza, sung by itself.'),
 ('beh[uü]t uns heut,? o treuer', 'lex', 'Herr Gott, dich loben wir', 'Keep us today, O faithful God', 'Lines from the end of Luther\'s German Te Deum, sung by themselves.', P),
 ('beatus autor', 'lex', 'A solis ortus cardine', 'The blessed Author of the world', 'The second stanza of A solis ortus cardine, sung by itself.'),
 ('castae parentis', 'lex', 'A solis ortus cardine', 'The chaste mother\'s womb', 'A stanza of A solis ortus cardine, sung by itself.'),
 ('ibant magi', 'lex', 'Hostis Herodes impie', 'The wise men went, following the star they had seen', 'The second stanza of Hostis Herodes impie, sung by itself.'),
 ('qui paracletus', 'lex', 'Veni creator Spiritus', 'Thou who art called the Paraclete', 'The second stanza of Veni creator Spiritus, sung by itself.'),
 ('tu tuo laetos', 'lex', 'Vita sanctorum decus angelorum', 'Thou [makest] thy [people] glad', 'A stanza of Vita sanctorum, sung by itself.'),
 ('gib unser[e]?m f[uü]rsten', 'own', 'Gib unserm Fürsten und aller Obrigkeit', 'Give to our prince and all in authority', 'The prayer for peace and good government that follows Verleih uns Frieden.'),
 # hymns of the lexicon under openings that its patterns miss
 ('herodes hostis', 'lex', 'Hostis Herodes impie', 'Herod, thou wicked foe', ''),
 ('jesu,? nostra redemtio', 'lex', 'Iesu nostra redemptio', 'Jesus, our redemption', ''),
 ('corde natus', 'lex', 'Corde natus ex parentis', 'Born of the Father\'s heart', ''),
 ('vexilla regis', 'lex', 'Vexilla regis prodeunt', 'The King\'s banners go forth', ''),
 ('rex christe', 'lex', 'Rex Christe factor omnium', 'King Christ, maker of all', ''),
 ('ad c[ao]?e?nam agni', 'lex', 'Ad coenam agni providi', 'To the supper of the Lamb', ''),
 ('veni,? sancte', 'lex', 'Veni sancte Spiritus', 'Come, Holy Spirit', ''),
 ('da pacem', 'lex', 'Gib Fried zu unser Zeit', 'Give peace, O Lord, in our days', 'The Latin antiphon that the German hymn renders.'),
 ('vivo ego', 'lex', 'So wahr ich leb, spricht Gott der Herr', 'As I live, says the Lord', 'In Latin; the order pairs it with So war ich leb (p. 427).', P),
 ('der tag ist so freud', 'lex', 'Der Tag, der ist so freudenreich', 'The day is so rich in joy', ''),
 ('ach gott vom him', 'lex', 'Ach Gott, vom Himmel sieh darein', 'O God, look down from heaven', ''),
 ('christ unser herr zum', 'lex', 'Christ, unser Herr, zum Jordan kam', 'To Jordan came the Christ, our Lord', ''),
 ('es wird schir der', 'lex', 'Es wird schier der letzte Tag herkommen', 'The last day will soon be coming', ''),
 ('was f[uü]rchstu', 'lex', 'Was fürchtst du, Feind Herodes, sehr', 'Why dost thou fear so much, foe Herod', ''),
 ('esa[ij]a dem', 'lex', 'Jesaja, dem Propheten, das geschah', 'To Isaiah the prophet it befell', ''),
 ('vom adam her', 'lex', 'Von Adam her so lange Zeit', 'From Adam on, so long a time', ''),
 ('herr wer wird wohn', 'lex', 'Herr, wer wird wohnen in deiner Hütte', 'Lord, who shall dwell in thy tabernacle', ''),
 ('herre?, nun lestu', 'lex', 'Herr, nun lässest du deinen Diener', 'Lord, now lettest thou thy servant depart in peace', ''),
 ('die litanei', 'lex', 'Die deutsche Litanei', 'The litany', ''),
 ('herr gott, begnade', 'lex', 'O Herre Gott, begnade mich', 'Lord God, be gracious to me', '', P),
 ('grates nun[c]?', 'lex', 'Grates nunc omnes', 'Now let us all give thanks', ''),
 # songs of the index
 ('adsunt festa', 'idx', 'LH 64', 'The festal days of jubilee are here', ''),
 ('aufer immensam', 'idx', 'TL 200', 'Take away, O God, thy boundless wrath', ''),
 ('christe,? du lamb', 'idx', 'TLH 147', 'O Christ, thou Lamb of God', ''),
 ('christe, sanctorum decus', 'idx', 'LH 80', 'O Christ, glory of the holy angels', ''),
 ('christ ist die warheit', 'idx', 'KELG 399', 'Christ is the truth and the life', ''),
 ('dies est laet', 'idx', 'LH 108', 'It is a day of gladness', 'The Latin of Der Tag, der ist so freudenreich.'),
 ('fit porta', 'idx', 'LH 57', 'The gate of Christ is opened', ''),
 ('gott vater, der du deine', 'idx', 'LPC 69', 'God the Father, who [lettest] thy sun [shine]', ''),
 ('in natali', 'idx', 'LH 111', 'On the birthday of the Lord', 'Liber Hymnorum gives this title to both Latin songs of this opening.', P),
 ('parvulus nobis', 'idx', 'LH 110', 'A little one is born to us', ''),
 ('pauli diem', 'idx', 'LH 55', 'Paul\'s day, Paul\'s faith', ''),
 ('quod chorus', 'idx', 'LH 56', 'What the venerable choir of prophets once', ''),
 ('resonet in', 'idx', 'LH 112', 'Let it resound with praises', ''),
 ('stabat mater', 'idx', 'ELH 294', 'The sorrowful mother stood', 'Two rows of the index translate it; the title is ELH\'s.'),
 ('surrexit christus dom', 'idx', 'LH 117', 'Christ the Lord is risen', '', P),
 ('urbs beata', 'idx', 'LH 54', 'Blessed city Jerusalem', ''),
 ('ut queant', 'idx', 'LH 61', 'That thy servants may', ''),
 ('wir danken dir, o treuer', 'idx', 'TLH 321', 'We thank thee, O faithful God', ''),
 ('wir danken dir, o frommer', 'idx', 'TLH 321', 'We thank thee, O good God', 'The order prints "frommer" here for the "treuer" of its other places.', P),
 # songs that another list has
 ('als christus gen', 'same', 'Alß Christus zu Jerusalem', 'When Christ to Jerusalem [rode in] on an [ass]', 'Named as the Riga hymnal (1643) names it.', P),
 ('als der g[uü]tige', 'same', 'Als der gütige Gott', 'When the gracious God would fulfil [his word]', 'Named as Vopelius (1682) names it.'),
 ('dicimus grates', 'same', 'Dicimus grates tibi summe rerum', 'We give thee thanks, supreme [Maker] of things', 'Named as Vopelius (1682) names it.'),
 ('exultet coelum', 'orig', 'Exultet coelum laudibus', 'Let heaven exult with praises', ''),
 ('geborn ist uns der heil', 'same', 'GEborn ist vns der heilige Christ', 'Born to us is the holy Christ', 'Nikolaus Herman\'s; named as his Sontags Evangelia (1561) names it.'),
 ('h[oö]rt,? ihr lieben kind', 'same', 'HOrt, jr liebsten Kinderlein', 'Hear, ye dear little children', 'Nikolaus Herman\'s; named as his Sontags Evangelia (1561) names it.', P),
 ('heut singt die', 'same', 'HEut singt die liebe Christenheit', 'Today dear Christendom sings', 'Nikolaus Herman\'s; named as his Sontags Evangelia (1561) names it.'),
 ('herr, gib, das mesig', 'same', 'HErr gib, daß mäßig fasten wir', 'Lord, grant that we fast in moderation', 'Named as the Riga Latvian hymnal (1764) names it.'),
 ('k[oö]nig christ[ei]', 'same', 'König Christe GOttes des Vaters Wort', 'King Christ, God the Father\'s Word', 'Named as the Riga hymnal (1643) names it.'),
 ('nunc angelorum', 'same', 'Nunc Angelorum gloria', 'Now the glory of the angels', 'Named as Vopelius (1682) names it.'),
 ('nunc dimittis', 'same', 'Nunc dimittis servum tuum Domine', 'Now, Lord, thou lettest thy servant depart', 'Named as Vopelius (1682) names it.'),
 ('o vater aller fr', 'same', 'O Vater aller Frommen', 'O Father of all the godly', 'Named as the Riga handbook (1708) names it.'),
 ('spiritus sancti gl', 'same', 'Spiritus Sancti gratia', 'The grace of the Holy Spirit', 'Sehling prints "gloria". Named as Vopelius (1682) names it.'),
 ('surrexit christus hod', 'same', 'Surrexit Christus hodiè Alleluia', 'Christ is risen today', 'Named as Vopelius (1682) names it.'),
 # the canticles in prose, from Luther's and Bapst's hymnals
 ('ich r[iu]+e?f zu dem herren in', 'own', 'Ich rief zu dem Herren in meiner Not', 'I cried to the Lord in my distress', 'Canticle in prose, Jonah 2.'),
 ('herr,? ich hab dein ger', 'own', 'Herr, ich hab dein Gerücht gehöret', 'Lord, I have heard the report of thee', 'Canticle in prose, Habakkuk 3.'),
 ('ich sprach', 'own', 'Ich sprach: Nun muss ich zur Höllen Pforten fahren', 'I said: Now must I go to the gates of hell', 'Canticle in prose, Isaiah 38.'),
 ('ich freue mich in dem', 'own', 'Ich freue mich in dem Herren', 'I rejoice in the Lord', 'Canticle in prose, Isaiah 61.'),
 ('ich will dem herren singen', 'own', 'Ich will dem Herren singen', 'I will sing to the Lord', 'Canticle in prose, Exodus 15.'),
 ('ich will der gut', 'own', 'Ich will der Güte des Herren gedenken', 'I will remember the Lord\'s goodness', 'Canticle in prose, Isaiah 63.'),
 ('lobet den herren, das', 'own', 'Lobet den Herren, dass Israel wieder frei ist worden', 'Praise the Lord that Israel is free again', 'Canticle in prose, Judges 5.'),
 ('mein herz ist fr[oö]', 'own', 'Mein Herz ist fröhlich in dem Herren', 'My heart rejoices in the Lord', 'Canticle in prose, 1 Samuel 2.'),
 ('merket auf', 'own', 'Merket auf, ihr Himmel', 'Give ear, ye heavens', 'Canticle in prose, Deuteronomy 32.'),
 ('wir haben ein feste', 'same', 'Wir haben eine veste stadt', 'We have a strong city', 'Isaiah 26. Named as the Braunschweig hymnal (1754) names its song of this opening.', P),
 # the order's own songs
 ('vater unser, der du', 'own', 'Vater unser, der du bist in dem Himmel', 'Our Father, thou who art in heaven', 'The short Our Father of Valentin Gruser of Hof, pastor of Münchberg (p. 427), not Luther\'s hymn.'),
 ('ach wir armen', 'own', 'Ach wir armen Menschen, was haben wir getan', 'Ah, we poor people, what have we done', ''),
 ('als vierzig', 'own', 'Als vierzig Tag erschienen', 'When forty days had come', ''),
 ('als zehen', 'own', 'Als zehen Tag erschienen', 'When ten days had come after Christ\'s [ascension]', ''),
 ('christe,? einiger', 'own', 'Christe, einiger Trost und du höchste Zuversicht', 'O Christ, only comfort and highest confidence', ''),
 ('christo gott', 'own', 'Christo Gott dem Herrn singen wir', 'To Christ, God the Lord, we sing', ''),
 ('christus das leben', 'own', 'Christus das Leben den Seinen tut geben', 'Christ gives life to his own', ''),
 ('christus, der uns mit', 'own', 'Christus, der uns mit seinem Blut', 'Christ, who with his blood', ''),
 ('da christus zu', 'own', 'Da Christus zu Jerusalem auf Ostern', 'When Christ was at Jerusalem for the Passover', ''),
 ('dem lemblein', 'own', 'Dem Lämmlein, das zur Osterzeit', 'To the little Lamb that at Eastertide', ''),
 ('der engelschar', 'own', 'Der Engelschar sang hell', 'The angel host sang clearly', ''),
 ('domine rex', 'own', 'Domine rex, Deus Abraham', 'Lord King, God of Abraham', ''),
 ('ecce dominus', 'own', 'Ecce Dominus veniet', 'Behold, the Lord will come', ''),
 ('ewig got+e?s wort', 'own', 'Ewig Gottes Wort tut bleiben', 'God\'s word abides for ever', ''),
 ('glori und ehr', 'own', 'Glori und Ehr sei dir, sanftmütiger', 'Glory and honour be to thee, gentle [King]', ''),
 ('herr, es sind', 'own', 'Herr, es sind Heiden in dein Erb', 'Lord, the heathen are come into thine inheritance', 'Psalm 79.'),
 ('herr gott?, dein', 'own', 'Herr Gott, dein Namen rufen wir', 'Lord God, thy name we call upon', ''),
 ('herre gott, wir', 'own', 'Herre Gott, wir loben dich', 'Lord God, we praise thee', ''),
 ('in frid bin', 'own', 'In Fried bin ich dahin gefahren', 'In peace I have departed', ''),
 ('in meinem elend', 'own', 'In meinem Elend war dies mein Trost', 'In my misery this was my comfort', ''),
 ('kom,? du herz', 'own', 'Komm, du herzlicher Tröster, Gott Heiliger Geist', 'Come, thou heartfelt Comforter, God Holy Ghost', ''),
 ('laus deo', 'own', 'Laus Deo fonti bonorum', 'Praise be to God, the fount of good things', ''),
 ('lobet gott, o', 'own', 'Lobet Gott, o lieben Christen', 'Praise God, O dear Christians', ''),
 ('mit frid und freud in', 'own', 'Mit Fried und Freud in guter Ruh', 'With peace and joy, in good rest', ''),
 ('o allerheiligste', 'own', 'O allerheiligste Dreifaltigkeit', 'O most holy Trinity', ''),
 ('o gott, vater unsers', 'own', 'O Gott, Vater unsers Heilands Christi', 'O God, Father of our Saviour Christ', ''),
 ('o herr gott, gie?b', 'own', 'O Herr Gott, gib uns deinen Fried', 'O Lord God, give us thy peace', ''),
 ('o vater,? allm', 'own', 'O Vater, allmächtiger Gott', 'O Father, almighty God', 'A Kyrie in German, of Christmas.'),
 ('wir christen opfern', 'own', 'Wir Christen opfern allesamt', 'We Christians all offer', ''),
]
WITNESS = 'Sehling 11, IV.20 (Hof, Ordo ecclesiasticus, 1592), pp. 407-477'
COLS = ['seq', 'day_printed', 'day', 'reading', 'part', 'choice', 'number', 'page', 'pdf_page', 'first_line', 'literal_english',
        'original', 'original_language', 'confidence', 'lexicon', 'index_ref', 'index_title', 'same_as', 'note']
LATIN = re.compile(r'(?:a solis|ad c|adsunt|aufer|beatus|castae|christe, (?:qui|sanct)|conditor|corde|da pacem|dicimus|dies (?:abs|est)|domine|ecce|exultet'
                   r'|festum|fit |gloria|grates|herodes|ibant|in (?:natali)|jesu,? nostra|laus|nunc|o lux|parvulus|pauli|puer|qui |quod|resonet|rex'
                   r'|spiritus|stabat|surrexit|tu tuo|urbs|ut queant|veni|vexilla|vita|vivo)', re.I)

def _latin(t): return re.sub('[^a-z]', '', t.lower().replace('v', 'u').replace('j', 'i').replace('mpt', 'mt'))

def named(t, day, place):
    """(kind, name, English, note, confidence) of the printed line t"""
    import regkit
    low = re.sub(r'\s+', ' ', re.sub('[,:]', '', t.lower()))
    for e in SONGS:
        if re.match(re.sub(',[?]?', '', e[0]), low) or e[2] == MISERERE and place == 'in' and low.startswith('erbarm dich mein'):
            _p, kind, name, en, note = e[:5]
            return kind, name, en, note, e[5] if len(e) > 5 else 'certain'
    import lexicon
    c = next((c for c in lexicon.LATIN_EN if len(low) > 8 and _latin(c)[:16].startswith(_latin(t)[:16])), None) or regkit.lex(t)
    if not c: raise SystemExit(f'no name for {t!r}')
    if c == 'Jesus Christus, unser Heiland' and place not in ('co', 'sa', 'ce'): c = 'Jesus Christus, unser Heiland, der den Tod überwand'
    return 'lex', c, regkit.LEXLIT.get(c) or lexicon.LATIN_EN[c][0], '', 'certain'

def cap(s): return s[:1].upper() + s[1:]

def write():
    import index_titles, index_rows, lexicon
    out, used = [], set()
    for day, s, place, line, choice, note, page in lines():
        kind, name, en, about, conf = named(line, day, place)
        used.add(name)
        r = dict.fromkeys(COLS, '')
        r.update(day_printed=day, day=on(day, s), part=key(s, place) + (', in case of need' if note.startswith('in case of need') else ''), choice=choice, page=page.replace('p. ', ''), first_line=cap(line),
                 literal_english=en, original_language='Latin' if LATIN.match(line) else 'German', confidence=conf)
        if kind == 'lex': r['lexicon'] = name
        elif kind == 'idx':
            hid = index_titles.row(name); r['lexicon'] = index_rows.hymn(hid)[0] or ''
            r.update(index_ref=name, index_title=index_titles.title_of_row(hid))
        elif kind == 'same': r['same_as'] = name
        else: r['original'] = name
        many = {'or': 'One of several songs that the order gives for this place.', 'and': 'Sung together with another song in this place.',
                'or; and': 'One of several songs that the order gives for this place, some of them sung together.'}.get(choice, '')
        n = '; '.join(x for x in [note] if x)
        r['note'] = ' '.join(x for x in [cap(n) + ('' if n[-1:] in '.!?' else '.') if n else '', many, about] if x)
        out.append(r)
    unused = [e[0] for e in SONGS if e[2] not in used]
    if unused: print('never matched:', unused)
    seen, keep = {}, []
    for r in out:                       # one song twice in one place on one day; the Latin and the German of one are two
        k = (r['day'], r['part'], r['original_language'], r['literal_english'], r['lexicon'] or r['index_title'] or r['same_as'] or r['original'])
        if k in seen: seen[k].append(r); continue
        seen[k] = [r]; keep.append(r)
    for k, rr in seen.items():
        if len(rr) > 1: print('twice:', k, [(x['first_line'], x['page'], x['note'][:60]) for x in rr])
    for i, r in enumerate(keep, 1): r['seq'] = i
    with open(os.path.join(HERE, '..', '..', 'hymn_tables', 'Hof_1592_Ordo.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, COLS, lineterminator='\n'); w.writeheader(); w.writerows(keep)
    names = {r['lexicon'] or r['index_title'] or r['same_as'] or r['original'] for r in keep}
    print(len(keep), 'rows,', len({r['day'] for r in keep}), 'days,', len(names), 'songs')
    print(collections.Counter('lexicon' if r['lexicon'] else 'index' if r['index_ref'] else 'other list' if r['same_as'] else 'own' for r in keep))
    return keep

if __name__ == '__main__':
    if '--names' in sys.argv:
        got = collections.Counter((named(r[3], r[0], r[2])[1], r[3]) for r in lines())
        for (n, t), c in sorted(got.items()): print(f'{n} <- {t} {c}')
    else: write()
