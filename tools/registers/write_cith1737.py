"""Write hymn_tables/Cithara_1737_Register.csv: the Cithara Sanctorum (Leipzig, 1737; Francke Foundations, VD18
10750436-001, section 1233605), its first register ("I. Regstřjk ... podle Ewangelium, Epištoly ..."): for each Sunday
and feast, and for each of its readings (Gospel, Epistle), the psalms (Ž.), the sung prayers by topic (M.) and the songs
(P.). The songs are the rows: the first line as the register prints it (Brethren orthography; long-s pairs written š) and
the song's number. The psalms, the prayers and the register's other words are notes ("The register adds: ..."). A song
the register names only by its number takes its first line from the hymnal itself (cith1737_draft.txt, B rows), or from
the register's own line for that number elsewhere.

Naming goes by the song's number, not by its printed line. The hymnal's register of German originals
(cith1737_german.txt) gives the German (or Latin) song a number translates: it is named by the lexicon, or as the
committed lists name that line (regkit.decide). Else the Levoča Cithara of 1674 in Ruščin's list, where it prints the same
Czech first line. Else the song is a Czech original, named by its fullest first line (original, Czech). Misprinted
numbers are corrected, with a note; the body pages that settle them are named in the notes. pdf_page is the page's place
in the Francke Foundations' scan of the whole book (its METS order: the register's image p-000 is page 1535).

  python3 write_cith1737.py           write the CSV and run merge_hymnals.check() on it
  python3 write_cith1737.py names     how each number is named
  python3 write_cith1737.py missing   the numbers that still lack a literal English gloss"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from regpaths import WORK, REPO
import os, re, sys, csv, collections, difflib, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import regkit as K
K.exclude_from('Cithara_1737_Register'); K.LOOSE = True
CSV = 'Cithara_1737_Register.csv'
DRAFT = os.path.join(HERE, 'cith1737_draft.txt')
GERMAN = os.path.join(HERE, 'cith1737_german.txt')
SCAN0 = 1535

DAYMAP = {
    'Neď. 1. Adwentnj.': 'Advent 1', 'Neď. 2. Adwentnj.': 'Advent 2', 'Neď. 3. Adwentnj.': 'Advent 3',
    'Neď. 4. Adwentnj.': 'Advent 4', 'Den narozenj Krysta P.': 'Christmas', 'Den S. Štěpána.': 'St Stephen (26 Dec)',
    'Den S. Jána.': 'St John the Evangelist (27 Dec)', 'Na Mláďatka.': 'Holy Innocents (28 Dec)',
    'Neď. po Narozenj.': 'Sunday after Christmas', 'Na Nowé Léto.': 'New Year (Circumcision)',
    'Neď. po nowém létě.': 'Sunday after New Year', 'Zgewenj Krysta P. Maudrcům,': 'Epiphany',
    'Neď. 1. po zgew. Kryst.': 'Epiphany 1', 'Neď. po Zgew. Kryst.': 'Epiphany 2', 'Neď. 3. po Zgew. Kr.': 'Epiphany 3',
    'Den Očišťowánj P. Maryge.': 'Purification of Mary (2 Feb)', 'Neď. 4. po Zgew. Kryst.': 'Epiphany 4',
    'Neď. 5. po Zgew. Kr.': 'Epiphany 5', 'Neď. 6. po Zgew. Kr.': 'Epiphany 6',
    'Neď. dewjtnjk, Septuag.': 'Septuagesima', 'Neď. po dewjtnjku, Sexages.': 'Sexagesima',
    'Neď. Mašopustnj Quinquages.': 'Quinquagesima (Estomihi)', 'Neď. 1. Postnj Invocavit.': 'Lent 1 (Invocavit)',
    'Neď. 2. Postnj Reminiscere.': 'Lent 2 (Reminiscere)', 'Neď. 3. Postnj Oculi.': 'Lent 3 (Oculi)',
    'Neď. 4. Postnj, neb družebná Laetare.': 'Lent 4 (Laetare)', 'Neď. Smrtná Judica.': 'Lent 5 (Judica)',
    'Den Zwěstow. P. Mar.': 'Annunciation (25 March)', 'Neď. Kwětná Palmarum.': 'Palm Sunday',
    'Zelený Čtwrtek.': 'Maundy Thursday', 'Weliký Pátek.': 'Good Friday', 'Tichá Sobota': 'Holy Saturday',
    'Den Wzkřjšenj P. Krysta.': 'Easter', 'Pondělj Welikonočnj.': 'Easter Monday', 'Auterý welikonočnj.': 'Easter Tuesday',
    'Neď. prowodnj Quasimodog.': 'Easter 1 (Quasimodogeniti)', 'Neď. 2. po welik. Misericord.': 'Easter 2 (Misericordias Domini)',
    'Neď. 3. po welik. Jubilate.': 'Easter 3 (Jubilate)', 'Neď. 4. po welik. Cantate.': 'Easter 4 (Cantate)',
    'Neď. 5. po welik. Rogate.': 'Easter 5 (Rogate)', 'Na den Wstaupenj Krysta P.': 'Ascension',
    'Neď. po wstaupenj Kr. P. Exaudi.': 'Sunday after Ascension (Exaudi)', 'Na den Seslánj Ducha s.': 'Pentecost',
    'W Pondělj Swatodušnj.': 'Pentecost Monday', 'W Auterý Swatodušnj.': 'Pentecost Tuesday',
    'Na den S. Trogice.': 'Trinity Sunday', 'Den S. Jana Křtitele.': 'St John the Baptist (24 June)',
    'Den Nawštjwenj P. Marye.': 'Visitation of Mary (2 July)', 'Den Marj Magdal.': 'St Mary Magdalene (22 July)',
    'Den S. Michala.': 'St Michael (29 Sept)', 'Na den S. Ondřege.': 'St Andrew (30 Nov)',
    'Na den S. Tomáše.': 'St Thomas (21 Dec)', 'Na den obrácenj S. Pawla.': 'Conversion of St Paul (25 Jan)',
    'Na den S. Matěge.': 'St Matthias (24 Feb)', 'Na den S. Filipa Jakuba.': 'SS Philip and James (1 May)',
    'Na den S. Petra a Pawla.': 'St Peter and St Paul (29 June)', 'Na den S. Jakuba.': 'St James (25 July)',
    'Na den S. Wawřince.': 'St Lawrence (10 Aug)', 'Na den S. Bartoloměge.': 'St Bartholomew (24 Aug)',
    'Na den S. Matauše.': 'St Matthew (21 Sept)', 'Na den S. Lukáše.': 'St Luke (18 Oct)',
    'Na den Šimona a Judy.': 'SS Simon and Jude (28 Oct)', 'Na den wšech swatých.': 'All Saints (1 Nov)'}
for _n in range(1, 28): DAYMAP[f'Neď. {_n}. po S. Trogicy.'] = f'Trinity {_n}'
DAYNOTE = {'Neď. po Zgew. Kryst.': 'The register prints this heading without its number; it stands between the first '
                                   'and the third Sundays after Epiphany'}

# ---- the draft --------------------------------------------------------------------------------------------------------
def parse():
    """(songs, sections, body): songs are (scan page, day, kind S or N, line or label, reading, [numbers]); sections are
    K.write's SECTION rows; body is {number: (first line, page)} for the songs read in the hymnal itself"""
    songs, sections, body = [], [], {}
    day, rd, img = None, '', None
    for raw in open(DRAFT, encoding='utf-8'):
        line = raw.rstrip('\n')
        if not line.strip() or line.startswith('#'): continue
        if line.startswith('@'): img = int(line[1:]); continue
        code, _, rest = line.partition(' ')
        rest = rest.strip()
        if code == 'D': day, rd = rest, ''; continue
        if code in ('G', 'E'): rd = 'Gospel' if code == 'G' else 'Epistle'; continue
        if code in ('1', '2', 'T', 'X'): sections.append((SCAN0 + img, day, 'SECTION:' + rest, '', rd)); continue
        if code == 'B':
            n, fl, pg = [x.strip() for x in rest.split('|')]; body[int(n)] = (fl, int(pg)); continue
        if code in ('S', 'N'):
            fl, nums = [x.strip() for x in rest.rsplit('|', 1)]
            songs.append((SCAN0 + img, day, code, fl, rd, [int(x) for x in re.findall(r'\d+', nums)])); continue
        raise SystemExit(f'cith1737_draft.txt: what is {line!r}?')
    return songs, sections, body
SONGS, SECTIONS, BODY = parse()
# first lines read in the hymnal for songs the register names by a shortened line, for naming them
SEEN = {299: ('Poprosmež Ducha swatého, Utěšitele wěrného', 257), 309: ('Stwořiteli Duchu swatý, Bože rowně podstatný', 264),
        653: ('Bože můg, můg wěrný Bože', 578), 708: ('Otče náš genž w nebi bydljš', 630),
        756: ('Wšak gsy ty Gežjši má radost', 680), 920: ('Tě Boha chwáljme, Pána swého ctjme', 828)}

def german():
    """{number: the German (or Latin) first line the hymnal's register of German originals gives}; a repeat sign (:,:)
    is written out"""
    gk, nxt = {}, None
    for raw in open(GERMAN, encoding='utf-8'):
        line = raw.rstrip('\n')
        if line.startswith('# printed 1667'): nxt = 1767; continue
        if not line.strip() or line.startswith(('#', '@')): continue
        num, t = line.split('\t'); t = t.strip()
        if ':,:' in t:
            a, b = (x.strip() for x in t.split(':,:', 1)); t = f'{a}, {a}' + (f', {b}' if b else '')
        if nxt: gk[nxt] = t; nxt = None; continue
        if re.fullmatch(r'\d+', num): gk.setdefault(int(num), t)
    return gk
GK = german()

# ---- misprints: (line, number as printed) -> (the right number, why) --------------------------------------------------
def _gk(n): return f'"{GK[n]}" in the hymnal\'s register of German originals'
MISPRINT = {}
for fl, bad, good, why in [
        ('Poruč Bohu twé cesty', 335, 392, None), ('Přiď ach přiď Duchu žiwota', 392, 302, None),
        ('Byl bys wšecky wěcy wěděl', 938, 932, None), ('Ach nastogtež což', 429, 529, None),
        ('Bůh Otec buďiž s námi', 332, 323, None),
        ('Bože wěrný Bože', 656, 654, 'the hymnal\'s no. 654 begins "Bože wěrný Bože, w darjch hognost prameni" (p. 579)'),
        ('Skrz Adamů pád přetěžký', 595, 525, 'no. 595 is "Skrz pád Adamů a zlé", "Durch Adams fall und" in the hymnal\'s '
                                              'register of German originals'),
        ('Žel se mne bjdného', 649, 694, None), ('Co gsy včinil Gežjši', 153, 152, None),
        ('Giž nastáwá ten čas prawě', 30, 36, 'no. 30 is "Wesele zpjwegme, Boha" (Gottes Sohn ist kommen)'),
        ('Ach Bože pohleď z wysosti', 1665, 1165, 'the register prints no. 1165 for this line elsewhere'),
        ('Radůgte se o Křestiané', 838, 638, None), ('Gežu můg ženichu, gak', 779, 778, None),
        ('Gáť w Boha milého', 1048, 1028, None),
        ('Slyšmež z úst Pána', 1046, 1076, 'the register prints no. 1076 for this line elsewhere'),
        ('Dobrá noc marné radosti', 771, 770, 'the hymnal\'s no. 770 begins "Dobrá noc, marné radosti" (p. 694); no. 771 is '
                                               '"Dobrá noc marnosti" (p. 695)'),
        ('Dobrá noc marnosti', 770, 771, 'the hymnal\'s no. 771 begins "Dobrá noc marnosti" (p. 695); no. 770 is "Dobrá noc, '
                                         'marné radosti" (p. 694)'),
        ('Wšak sy ty Gežjši má', 156, 756, 'the hymnal\'s no. 756 begins "Wšak gsy ty Gežjši má radost" (p. 680)'),
        ('Stwořiteli Duchu s.', 239, 280, '239 is the page on which no. 280, "Stwořiteli Duchu swatý" (Komm, Gott Schöpfer), '
                                          'begins')]:
    MISPRINT[(fl, bad)] = (good, f'The register prints no. {bad}; the song that begins so is no. {good} (' +
                           (why or _gk(good)) + ')')
# rows whose printed number is kept but is not the song's: named by their own first line
UNKNOWN_NO = {
    ('Zpjwegmež na čest našeho', 232): 'The register prints no. 232, which is "Krystus Pán gat byl od smrti" (Christ lag in '
        'Todesbanden); the number of the song that begins so is not known, and it is named by its first line',
    ('Bohu milému Otcy', 1121): 'The register prints no. 1121, which is "Pokog, ach pokog od Otce wěčného" (Friede, ach '
        'Friede); the number of the song that begins so is not known, and it is named by its first line'}
# a word on every row of a number
NUMNOTE = {
    280: 'Two songs begin "Stwořiteli Duchu swatý": no. 280 (Komm, Gott Schöpfer) and no. 309, "Stwořiteli Duchu swatý, Bože '
         'rowně podstatný" (p. 264), a Czech song',
    309: 'Two songs begin "Stwořiteli Duchu swatý": no. 309, "Stwořiteli Duchu swatý, Bože rowně podstatný" (p. 264), a Czech '
         'song, and no. 280 (Komm, Gott Schöpfer)',
    708: 'Two songs begin so: no. 708, "Otče náš genž w nebi bydljš" (p. 630), a Czech song, and no. 709 (Vater unser im '
         'Himmelreich)',
    709: 'Two songs begin so: no. 709 (Vater unser im Himmelreich) and no. 708, "Otče náš genž w nebi bydljš" (p. 630), a '
         'Czech song',
    1172: 'Two songs begin so: no. 1172 (Wär Gott nicht mit uns diese Zeit) and no. 1209 (Wo Gott der Herr nicht bei uns '
          'hält), as the hymnal\'s register of German originals gives them',
    1209: 'Two songs begin so: no. 1209 (Wo Gott der Herr nicht bei uns hält) and no. 1172 (Wär Gott nicht mit uns diese '
          'Zeit), as the hymnal\'s register of German originals gives them',
    906: 'The hymnal\'s register of German originals gives "Nun lob mein seel den" as no. 905, but the hymnal\'s no. 906 (p. '
         '818) is the song that begins so; no. 905 is "Nuž Bohu děkugme wšickni"'}

# ---- Ruščin's list: the Levoča Cithara of 1674 (modern spelling) ------------------------------------------------------
LEVOCA = 'Cithara Sanctorum (Levoča, 1674) names it so'
def _strip(s): return ''.join(c for c in unicodedata.normalize('NFD', s) if not unicodedata.combining(c))
def fold_old(s):
    """a line in the Brethren orthography, folded for comparing with a modern one"""
    s = s.lower().replace('au', 'ou').replace('w', 'v').replace('j', 'i').replace('g', 'j')
    return re.sub(r'[^a-z]', '', _strip(s).replace('y', 'i'))
def fold_new(s): return re.sub(r'[^a-z]', '', _strip(s.lower()).replace('y', 'i'))
RUSCIN = [r for r in csv.DictReader(open(os.path.join(REPO, 'hymn_tables', 'Ruscin_Slovak_Trinity_Songs.csv'), encoding='utf-8'))
          if r['source'] == 'Cithara Sanctorum 1674']
def ruscin(line):
    """Ruščin's row for the same Czech first line, or None"""
    q = fold_old(line)
    best = None
    for r in RUSCIN:
        t = fold_new(r['title']); m = min(len(t), len(q))
        if m < 10: continue
        ratio = difflib.SequenceMatcher(None, q[:m], t[:m]).ratio()
        if ratio >= 0.85 and (best is None or ratio > best[0]): best = (ratio, r)
    return best[1] if best else None

# ---- each row's number, and each number's printed forms -------------------------------------------------------------
def right_no(fl, n): return MISPRINT[(fl, n)][0] if (fl, n) in MISPRINT else n
FORMS = collections.defaultdict(collections.Counter)      # number -> the register's forms of its first line
for _pg, _day, _kind, _fl, _rd, _nums in SONGS:
    if _kind == 'S' and (_fl, _nums[0]) not in UNKNOWN_NO: FORMS[right_no(_fl, _nums[0])][_fl] += 1
def fullest(n):
    if n in BODY: return BODY[n][0]
    if n in SEEN: return SEEN[n][0]
    c = FORMS[n]
    return max(c, key=lambda t: (len(re.sub(r'\.$', '', t)), c[t]))

# ---- naming each number ---------------------------------------------------------------------------------------------
# where the register of German originals is cut short, or the committed lists are misled by it
NUM_FORCE = {
    79: ('idx', 'LSB 897'), 406: ('idx', 'ELHal 283'),
    400: ('orig', 'Jesus Christus, Gottes Lamm'), 595: ('orig', 'Durch Adams Fall und'), 1236: ('orig', 'Triumph, Triumph, des'),
    906: ('lex', 'Nun lob, mein Seel, den Herren'),
    # not "Hilf Gott, wie geht das immer zu" (Magdeburg 1817, p. 236, prints the song in full)
    529: ('same', ('Hilff GOtt, wie gehts doch jetzo zu', 'Freylinghausen hymnal (1705) names it so')),
    309: ('own', None), 708: ('own', None)}
NUM_LEXNO = {656}             # "Du bist ja, Jesu, meine Freude" is not "Jesu, meine Freude"
# the German first lines, as the register of German originals cuts them, in the spelling of the other lists
EXPAND = {24: 'Frolock, du Tochter Zion', 110: "Wer will's wehren", 399: 'Jerusalem, wenn willst du',
          757: 'O Durchbrecher aller Bande', 767: 'Verliebtes Lustspiel', 770: 'Gute Nacht, ihr eitle Freuden',
          845: 'O Vaterherz, o Liebesbrunst', 846: "Bautez qu'ici bas on", 876: 'Jesu, Jehovah, ich such und',
          927: 'Singt dem Herrn', 969: 'Er führt hinein, er muß', 1000: 'Armseligs Hüttlein mein', 1056: 'O was sind wir in dir',
          1485: 'Lobet den Herrn, lobet den Herrn'}
LANG_OF = {846: 'French'}
LATIN = {n for n, g in GK.items() if re.match(r'(Veni|Te Deum|Jesu Salvator|Amor meus|Salve mundi|Vita sanctorum|Victima|'
                                               r'Venite|Fons bonitatis)', g)}
def decide_no(n):
    """(kind, value, language) for song number n"""
    lang = LANG_OF.get(n, 'Latin' if n in LATIN else 'German')
    if n in NUM_FORCE:
        k, v = NUM_FORCE[n]
        return (k, v, 'Czech') if k == 'own' else (k, v, lang)
    if n in GK:
        g = GK[n]; d = K.decide(g, LEX_NO={g} if n in NUM_LEXNO else set())
        if d[0] == 'own': return ('orig', EXPAND.get(n, g), lang)
        if d[0] == 'lex' and d[1] in K.lexicon.LATIN_EN: lang = 'Latin'
        return (d[0], d[1], lang)
    r = ruscin(fullest(n))
    if r:
        if r['lexicon'] and r['confidence'] in ('certain', 'probable'):
            return ('lex', r['lexicon'], 'Latin' if r['lexicon'] in K.lexicon.LATIN_EN else 'German')
        if r['original'] and not r['original'].startswith('a '):
            d = K.decide(r['original'])
            return (d[0], d[1], 'German') if d[0] != 'own' else ('orig', r['original'], 'German')
        return ('same', (r['title'], LEVOCA), 'Czech')
    return ('own', None, 'Czech')
DECIDED = {}
def number_of(n):
    if n not in DECIDED: DECIDED[n] = decide_no(n)
    return DECIDED[n]

# ---- the rows ---------------------------------------------------------------------------------------------------------
def rows():
    """K.write's ROWS (the sections, then the songs in the register's order), its ROWNOTE, and each row's naming key:
    {(printed line, number in the row): '#number', or the line itself where the row is named by its line}"""
    out, rownote, keys = list(SECTIONS), collections.defaultdict(list), {}
    for pg, day, kind, fl, rd, nums in SONGS:
        if kind == 'S': got = [(fl, nums[0], 'line')] + [(fullest(x), x, 'added') for x in nums[1:]]
        else: got = [(fullest(nums[0]), nums[0], 'label')]
        for line, printed, how in got:
            n = right_no(line, printed) if how == 'line' else printed
            notes = rownote[(day, line)]
            assert not notes, f'{day}: two rows print {line!r}'
            if how == 'label':
                src = (f'its first line is the hymnal\'s (p. {BODY[n][1]})' if n in BODY else
                       'its first line is as the register prints it for that number elsewhere')
                notes.append('The register names this song only by its number' +
                             (f', under "{fl.rstrip(".")}"' if fl else '') + f'; {src}')
            if how == 'added':
                notes.append(f'The register adds no. {printed} to the line "{fl}", naming it only by its number; its first '
                             f'line is the hymnal\'s (p. {SEEN[n][1]})')
            if (line, printed) in MISPRINT: notes.append(MISPRINT[(line, printed)][1])
            if (line, printed) in UNKNOWN_NO:
                notes.append(UNKNOWN_NO[(line, printed)]); keys[(line, printed)] = line
            else:
                keys[(line, n)] = f'#{n}'
                if n in NUMNOTE: notes.append(NUMNOTE[n])
            if not notes: notes.append('')
            out.append((pg, day, line, '', rd, n))
    return out, {k: '. '.join(x for x in v if x) for k, v in rownote.items() if any(v)}, keys

def tables(keys, gloss):
    """K.write's naming tables, keyed by each row's naming key"""
    LF, IX, SM, OR, LN, LANG, GL = {}, {}, {}, {}, set(), {}, {}
    for (line, n), key in keys.items():
        if key == line:                               # named by its own line
            LN.add(key); LANG[key] = 'Czech'; GL[key] = gloss.get(line); continue
        k, v, lang = number_of(n)
        LANG[key] = lang; GL[key] = gloss.get(n)
        if k == 'lex': LF[key] = v
        elif k == 'idx': IX[key] = v
        elif k == 'same': SM[key] = v
        elif k == 'orig': OR[key] = v
        else: OR[key] = fullest(n); LN.add(key)
    return LF, IX, SM, OR, LN, LANG, GL

def main():
    import cith1737_gloss as G
    ROWS, ROWNOTE, keys = rows()
    LF, IX, SM, OR, LN, LANG, GL = tables(keys, G.GLOSS)
    miss = sorted({k for k, g in GL.items() if not g})
    if miss: raise SystemExit(f'no gloss for {miss}')
    K.write(CSV, ROWS, DAYMAP, LEX_FORCE=LF, LEX_NO=LN, IDX=IX, SAME=SM, ORIG=OR, GLOSS=GL, DAYNOTE=DAYNOTE,
            ROWNOTE=ROWNOTE, NUMKEY=keys, LANG=LANG)
    K.check(CSV)

if __name__ == '__main__':
    arg = sys.argv[1] if len(sys.argv) > 1 else ''
    if arg in ('names', 'missing'):
        ROWS, ROWNOTE, keys = rows()
        nums = sorted({n for (line, n), key in keys.items() if key != line})
        if arg == 'names':
            for n in nums: print(n, number_of(n), '|', GK.get(n, ''), '|', fullest(n))
        else:
            try: import cith1737_gloss as G; have = G.GLOSS
            except ImportError: have = {}
            for n in nums:
                if n not in have: print(f'    {n}: "",  # {fullest(n)}')
            for (line, n), key in keys.items():
                if key == line and line not in have: print(f'    {line!r}: "",')
    else:
        main()
