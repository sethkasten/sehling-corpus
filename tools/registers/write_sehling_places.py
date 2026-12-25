# -*- coding: utf-8 -*-
"""Write the lists of four song orders of Sehling's edition from sehling_places_draft.txt, every song keyed by its place
in the service: Pfalz-Zweibrücken 1565, Hohenlohe 1596, Heilbronn 1543 and the Latin Vespers of Nördlingen 1579.

A song is named by the lexicon, else by the Lutheran Hymn Index's row, else by another list's spelling (same_as), else by
its own fuller first line. The first build read these orders by machine, and set Zweibrücken's songs for the feasts under
the last afternoon of its three weeks, several of the Latin hymns under a wrong day, and Hohenlohe's songs at the start and
after the sermon together, without the hymn after the lesson. Of Hohenlohe's order the songs on the twelve articles, the
Catechism, the Vespers, weddings and burials, which are for no day, and the psalms of Lobwasser it offers besides are left.

    python3.13 tools/registers/write_sehling_places.py [--names]
"""
import collections, csv, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); TABLES = os.path.join(HERE, '..', '..', 'hymn_tables')
sys.path[:0] = [HERE, TABLES]
import index_rows, index_titles, lexicon, regkit
OUT = {'Zweibruecken': 'Zweibruecken_1565_Kirchengesaenge.csv', 'Heilbronn': 'Heilbronn_1543_Kirchengesang.csv',
       'Noerdlingen': 'Noerdlingen_1579_Vespers.csv', 'Hohenlohe': 'Hohenlohe_1596_Gesangsordnung.csv'}
COLS = ['seq', 'day_printed', 'day', 'reading', 'part', 'choice', 'number', 'page', 'pdf_page', 'first_line', 'literal_english',
        'original', 'original_language', 'confidence', 'lexicon', 'index_ref', 'index_title', 'same_as', 'note']
EASTER, COMMUNION = 'Jesus Christus, unser Heiland, der den Tod überwand', 'Jesus Christus, unser Heiland'
# pattern of the printed line (without , :), kind (lex, idx, same, own), name, English, note, certainty
SONGS = [
 (r'nun freud?t? euch', 'lex', 'Nun freut euch, lieben Christen gmein'), (r'k?h?om hailli|kom heilliger|komm heyliger', 'lex', 'Komm, Heiliger Geist, Herre Gott'),
 (r'ich glaub (an|in) gott', 'lex', 'Ich glaub an Gott'), (r'wir glauben', 'lex', 'Wir glauben all an einen Gott'),
 (r'nun bitten wir', 'lex', 'Nun bitten wir den Heiligen Geist'), (r'herr wie lann?g wilt', 'lex', 'Herr, wie lang willst du vergessen mein'),
 (r'ch?ristum unn?sern', 'lex', 'Christum, unsern Heiland'), (r'mensch wiltu', 'lex', 'Mensch, willst du leben seliglich'),
 (r'o herr wer wir[td]', 'lex', 'O Herr, wer wird sein Wohnung han'), (r'der herr ist mein', 'lex', 'Der Herr ist mein getreuer Hirt'),
 (r'ein veste burg', 'lex', 'Ein feste Burg ist unser Gott'), (r'herre? nun lessestu', 'lex', 'Herr, nun lässest du deinen Diener'),
 (r'erbarm dich mein', 'lex', 'Erbarm dich mein, o Herre Gott'), (r'hilf herre gott', 'own', 'Hilf, Herre Gott, dem deinen Knecht', 'Help, Lord God, thy servant'),
 (r'herr gott dich loben', 'lex', 'Herr Gott, dich loben wir'), (r'i[mn] friden dein', 'lex', 'Im Frieden dein'),
 (r'wo gott der herr nit', 'lex', 'Wo Gott der Herr nicht bei uns hält'), (r'mitten wir', 'lex', 'Mitten wir im Leben sind'),
 (r'erhalt unn?s', 'lex', 'Erhalt uns, Herr, bei deinem Wort'), (r'da israel', 'lex', 'Da Israel aus Ägypten zog'),
 (r'christ der du bist', 'lex', 'Christe, der du bist Tag und Licht', '', 'Read as the evening hymn, not *Christe, du bist der helle Tag*; the order cuts the line short.', 'probable'),
 (r'mein seel erhebt', 'lex', 'Mein Seel erhebt den Herren'), (r'gib fridt', 'lex', 'Gib Fried zu unser Zeit'), (r'es seind doch', 'lex', 'Es sind doch selig alle, die'),
 (r'o herre gott begnade', 'lex', 'O Herre Gott, begnade mich'), (r'wer gott nit', 'lex', 'Wär Gott nicht mit uns diese Zeit'),
 (r'dan[nck]*h? sagen', 'lex', 'Danksagen wir alle Gott'), (r'es spricht', 'lex', 'Es spricht der Unweisen Mund wohl'),
 (r'di[sß] seind', 'lex', 'Dies sind die heilgen zehn Gebot'), (r'nun welche hie', 'lex', 'Nun welche hie ihr Hoffnung gar'),
 (r'es w[oö]ll', 'lex', 'Es wolle Gott uns gnädig sein'), (r'mit frid', 'lex', 'Mit Fried und Freud ich fahr dahin'),
 (r'au(ß|s) (difer|tieff?er|tifer)', 'lex', 'Aus tiefer Not schrei ich zu dir'), (r'an wasser', 'lex', 'An Wasserflüssen Babylon'),
 (r'ich ruf zu dir', 'lex', 'Ich ruf zu dir, Herr Jesu Christ'), (r'herr ch?rist der einig', 'lex', 'Herr Christ, der einig Gotts Sohn'),
 (r'gelob[e]?t sei?e?y? der herr', 'lex', 'Gelobet sei der Herr, der Gott Israel'), (r'herr gott der du erforschest', 'lex', 'Herr Gott, der du erforschest mich'),
 (r'ach gott von himel', 'lex', 'Ach Gott, vom Himmel sieh darein'), (r'durch adams', 'lex', 'Durch Adams Fall ist ganz verderbt'),
 (r'vatter unn?ser', 'lex', 'Vater unser im Himmelreich'), (r'der thorr?icht', 'lex', 'Der Törichte spricht'),
 (r'ach gott wie lann?g', 'lex', 'Ach Gott, wie lang vergissest mein'), (r'es ist das h[ae][iy]l', 'lex', 'Es ist das Heil uns kommen her'),
 (r'der du bist drey', 'lex', 'Der du bist drei in Einigkeit'), (r'isaia', 'lex', 'Jesaja, dem Propheten, das geschah'),
 (r'got sey', 'lex', 'Gott sei gelobet und gebenedeiet'), (r'jesus christus unnser heylanndt der fur', 'lex', COMMUNION, '', 'Printed "der fur uns": the Communion hymn, *der von uns den Gottes Zorn wandt*.'), (r'jesus cristus unser heilannd der', 'lex', COMMUNION),
 (r'jh?esus ch?ristus', 'lex', EASTER), (r'o lam[b]? gottes', 'lex', 'O Lamm Gottes, unschuldig'), (r'christ unn?ser herr', 'lex', 'Christ, unser Herr, zum Jordan kam'),
 (r'woll dem der', 'lex', 'Wohl dem, der in Gottes Furcht steht'), (r'wo gott zum hau', 'lex', 'Wo Gott zum Haus nicht gibt sein Gunst'),
 (r'wo das hau[sß] ni[tc]', 'own', 'Wo das Haus nicht bauet der Herr', 'Where the Lord builds not the house', 'On Psalm 127, another hymn than *Wo Gott zum Haus*, which the order names beside it for weddings.'),
 (r'nun last uns', 'lex', 'Nun lasst uns den Leib begraben'), (r'christ lag', 'lex', 'Christ lag in Todesbanden'), (r'christ ist erst', 'lex', 'Christ ist erstanden'),
 (r'also hail|also heil', 'lex', 'Also heilig ist der Tag'), (r'ich dannckh', 'lex', 'Ich danke dem Herrn von ganzem Herzen'),
 (r'auf disen tag', 'lex', 'Auf diesen Tag so denken wir'), (r'christ fur gen|christ fur gehn', 'lex', 'Christ fuhr gen Himmel'), (r'gott?,? der vatter', 'lex', 'Gott der Vater wohn uns bei'),
 (r'nun khom', 'lex', 'Nun komm, der Heiden Heiland'), (r'christum wir sollen', 'lex', 'Christum wir sollen loben schon'), (r'gelobet seistu', 'lex', 'Gelobet seist du, Jesu Christ'),
 (r'der tag', 'lex', 'Der Tag, der ist so freudenreich'), (r'ein kindelin|das kindelin', 'lex', 'Ein Kindelein so löbelich'), (r'von himel kham', 'lex', 'Vom Himmel kam der Engel Schar'),
 (r'von himel hoch', 'lex', 'Vom Himmel hoch da komm ich her'), (r'puer natus', 'lex', 'Puer natus in Bethlehem'), (r'in dulci', 'lex', 'In dulci jubilo'),
 (r'dies est l', 'lex', 'Der Tag, der ist so freudenreich', 'It is a day of gladness', 'Heilbronn sings its Latin, or both.'),
 (r'quare fremuerunt', 'own', 'Quare fremuerunt gentes', 'Why do the heathen rage', 'Psalm 2, a psalm, not a hymn: "Quare fremuerunt - Warum toben".'),
 (r'quod chorus', 'idx', 'LH 56', 'What the venerable choir of prophets once'), (r'sit porta', 'idx', 'LH 57', 'The gate of Christ is opened', 'Printed "Sit porta", for *Fit porta Christi pervia*.'),
 (r'rex gloriose', 'own', 'Rex gloriose martyrum', 'O glorious King of the martyrs'), (r'summi triumphum', 'own', 'Summi triumphum regis', 'The triumph of the highest King', 'The sequence of the Ascension.'),
 (r'clare sanctorum', 'own', 'Clare sanctorum senatus apostolorum', 'Bright senate of the holy apostles', 'The sequence of the apostles\' days.'),
 (r'es woll uns', 'lex', 'Es wolle Gott uns gnädig sein'), (r'ad c', 'lex', 'Ad coenam agni providi'), (r'christe qui lux', 'lex', 'Christe qui lux es et dies'),
 (r'pange lingua', 'lex', 'Pange lingua gloriosi'), (r'crux fidelis', 'lex', 'Crux fidelis'), (r'rex christe', 'lex', 'Rex Christe factor omnium'),
 (r'veni sancte', 'lex', 'Veni sancte Spiritus'),
 (r'ein kind gebor', 'lex', 'Ein Kind geborn zu Bethlehem'), (r'ein kindelein', 'lex', 'Ein Kindelein so löbelich'), (r'vom himel kam', 'lex', 'Vom Himmel kam der Engel Schar'),
 (r'o mensch bewein', 'lex', 'O Mensch, bewein dein Sünde groß'), (r'wir danken dir', 'lex', 'Wir danken dir, lieber Herre'),
 (r'jesus ist ein s', 'lex', 'Jesus ist ein süßer Nam'), (r'nun ihr v', 'own', 'Nun ihr Völker all (Ps. 47, Lobwasser)', 'Now all ye peoples'),
 (r'gebenedeit sey', 'lex', 'Gelobet sei der Herr, der Gott Israel'), (r'nun komm der', 'lex', 'Nun komm, der Heiden Heiland'),
 (r'ir lieben christen', 'lex', 'Ihr lieben Christen, freut euch nun'), (r'o gott du h', 'idx', 'LPC 36', 'O God, thou highest refuge of grace'),
 (r'danksagen', 'lex', 'Danksagen wir alle Gott'),
]
LATIN = re.compile(r'(veni|a solis|dies|te deum|quare|hostis|corde|audi|christe qui|christe, qui|vexilla|rex|crux|victimae|ad c|vita|festum|summi|o lux|quod|sit|clare|pange|grates|gloria|conditor|puer|in dulci)', re.I)

def _flat(t): return re.sub('[^a-z]', '', t.lower().replace('v', 'u').replace('j', 'i').replace('ae', 'e').replace('oe', 'e'))

def named(t):
    low = re.sub(r'\s+', ' ', re.sub('[,:]', '', t.lower()))
    for e in SONGS:
        if re.match(e[0].replace(',?', ''), low):
            return (*e[1:], *('', '', 'certain')[len(e) - 3:])
    c = next((c for c in lexicon.LATIN_EN if _flat(c).startswith(_flat(t)[:14])), None)
    if not c: raise SystemExit(f'no name for {t!r}')
    return 'lex', c, '', '', 'certain'

def rows():
    order = days = page = None; about = ''
    text = open(os.path.join(HERE, 'sehling_places_draft.txt'), encoding='utf-8').read()
    for l in text[text.index('\n# Zweibruecken\n') + 1:].splitlines():
        if l.startswith('# '): order = l[2:].strip(); continue
        if l.startswith('= '): days, about = [d.strip() for d in l[2:].split(' + ')], ''; continue
        if l.startswith('@ '): page = l[2:].strip(); continue
        if l.startswith('! '): about = l[2:].strip(); continue
        part, songs = l.split(': ', 1)
        alternatives = songs.split(' // ')
        for d in days:
            for a in alternatives:
                for x in a.split(' ; '):
                    line, _, note = x.partition(' ~')
                    yield order, d, part, 'or' if len(alternatives) > 1 else '', page, line.strip(), note.strip(), about

def main():
    names = lexicon.LATIN_EN, {e[0] for e in lexicon.L}
    out, used = collections.defaultdict(list), set()
    for order, day, part, choice, page, line, note, about in rows():
        kind, name, en, why, conf = named(line); used.add(name)
        r = dict.fromkeys(COLS, '')
        r.update(day_printed=day, day=day, part=part, choice=choice, page=page, first_line=line[:1].upper() + line[1:], original_language='Latin' if LATIN.match(line) else 'German', confidence=conf)
        if kind == 'lex':
            if name not in names[0] and name not in names[1]: raise SystemExit(f'{name!r} is not in the lexicon')
            r['lexicon'] = name; en = en or regkit.LEXLIT.get(name) or lexicon.LATIN_EN.get(name, ('',))[0]
        elif kind == 'idx':
            hid = index_titles.row(name); r.update(lexicon=index_rows.hymn(hid)[0] or '', index_ref=name, index_title=index_titles.title_of_row(hid))
        elif kind == 'same': r['same_as'] = name
        else: r['original'] = name
        if not en: raise SystemExit(f'no English for {name!r}')
        r['literal_english'] = en
        n = '. '.join(x[:1].upper() + x[1:] for x in (note.rstrip('.'), about.rstrip('.')) if x)
        r['note'] = ' '.join(x for x in (n + '.' if n else '', 'One of several songs that the order gives for this place.' if choice else '', why) if x)
        out[order].append(r)
    unused = [e[2] for e in SONGS if e[2] not in used]
    if unused: print('never used:', unused)
    for order, rr in out.items():
        for i, r in enumerate(rr, 1): r['seq'] = i
        with open(os.path.join(TABLES, OUT[order]), 'w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, COLS, lineterminator='\n'); w.writeheader(); w.writerows(rr)
        print(order, len(rr), 'rows,', len({r['day'] for r in rr}), 'days')
        if '--names' in sys.argv:
            by = collections.defaultdict(set)
            for r in rr: by[r['lexicon'] or r['index_title'] or r['same_as'] or r['original']].add(r['first_line'])
            for k in sorted(by): print('  ', k, '<-', ' | '.join(sorted(by[k])))

if __name__ == '__main__': main()
