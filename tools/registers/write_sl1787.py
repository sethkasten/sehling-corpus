"""Write hymn_tables/Silesia_1787_Register.csv: the Silesian hymnal of 1787 (Breslau, Korn; MDZ bsb10590338), its "Register
auf die Sonn- und Fest-Tags-Evangelien und Episteln" (canvases 1200-1214; fix_sl1787.py): for each Sunday and feast the
songs on the Gospel ('Gospel') and on the Epistle ('Epistle'); most saints' days and the wedding mass have one list (no
reading). The register names the parts of the book that fit a day (notes) and single stanzas, giving each one's song
("Aus dem Liede: Durch Adams Fall ist ganz v. 8. Ich bitt, o 18"): a stanza is named as its song is."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from regpaths import WORK, REPO
import os, re, sys, collections
import regkit as K
K.exclude_from('Silesia_1787_Register'); K.LOOSE = True
import fix_sl1787 as F

DAYS = {'Am 1. Advent.': 'Advent 1', 'Am 2. Advent.': 'Advent 2', 'Am 3. Advent.': 'Advent 3', 'Am 4. Advent.': 'Advent 4',
        'Am 1. Weyhnachts-Feyertage.': 'Christmas', 'Am 2. Weyhnachts-Feyertage.': 'Christmas (Second Day, 26 Dec)',
        'Am 3. Weyhnachts-Feyertage.': 'Christmas (Third Day, 27 Dec)', 'Am Sonnt. nach Weyhnachten.': 'Sunday after Christmas',
        'Am Neu-Jahrs-Tage.': 'New Year (Circumcision)', 'Am Sonnt. nach dem N. Jahr.': 'Sunday after New Year',
        'Auf das Fest der Erscheinung.': 'Epiphany', 'Am Sonntage Septuagesimä.': 'Septuagesima', 'Am Sonntage Sexagesimä.': 'Sexagesima',
        'Am Sonntage Quinquagesimä oder Esto mihi.': 'Quinquagesima (Estomihi)', 'Am Sonntage Invocavit.': 'Lent 1 (Invocavit)',
        'Am Sonntage Reminiscere.': 'Lent 2 (Reminiscere)', 'Am Sonntage Oculi.': 'Lent 3 (Oculi)', 'Am Sonntage Lätare.': 'Lent 4 (Laetare)',
        'Am Sonntage Judica.': 'Lent 5 (Judica)', 'Am Sonntage Palmarum.': 'Palm Sunday', 'Am grünen Donnerstage.': 'Maundy Thursday',
        'Am Char-Freytage.': 'Good Friday', 'Am heiligen Oster-Feste.': 'Easter', 'Am Oster-Montage.': 'Easter Monday',
        'Am Oster-Dienstage.': 'Easter Tuesday', 'Am Sonntage Quasimodogeniti.': 'Easter 1 (Quasimodogeniti)',
        'Am Sonntage Miseric. Domini.': 'Easter 2 (Misericordias Domini)', 'Am Sonntage Jubilate.': 'Easter 3 (Jubilate)',
        'Am Sonntage Cantate.': 'Easter 4 (Cantate)', 'Am Sonnt. Rogate oder Vocem Jucunditatis.': 'Easter 5 (Rogate)',
        'Am Fest der Himmelfahrt.': 'Ascension', 'Am Sonntage Exaudi.': 'Sunday after Ascension (Exaudi)',
        'Am heiligen Pfingst-Feste.': 'Pentecost', 'Am Pfingst-Montage.': 'Pentecost Monday', 'Am Pfingst-Dienstage.': 'Pentecost Tuesday',
        'Am Feste der heil. Dreyeinigkeit.': 'Trinity Sunday', 'Am 1. Sonntage nach Trinitatis.': 'Trinity 1',
        'Am Fest-Tage St. Andreä.': 'St Andrew (30 Nov)', 'Am Fest-Tage St. Thomä.': 'St Thomas (21 Dec)',
        'Am Fest-Tage Pauli Bekehr.': 'Conversion of St Paul (25 Jan)', 'Am Fest Mariä Reinigung.': 'Purification of Mary (2 Feb)',
        'Am Fest-Tage St. Matthiä.': 'St Matthias (24 Feb)', 'Am Fest Mariä Verkündigung.': 'Annunciation (25 March)',
        'Am Fest-Tage St. Philippi und Jacobi.': 'SS Philip and James (1 May)', 'Am Fest-Tage St. Joh. des Täufers.': 'St John the Baptist (24 June)',
        'Am Fest-Tage St. Petri und Pauli.': 'St Peter and St Paul (29 June)', 'Am Fest-Tage Mariä Heimsuchung.': 'Visitation of Mary (2 July)',
        'Am Fest-Tage Mariä Magdal.': 'St Mary Magdalene (22 July)', 'Am Fest-Tage St. Jacobi.': 'St James (25 July)',
        'Am Fest-Tage St. Bartholomäi.': 'St Bartholomew (24 Aug)', 'Am Fest-Tage Johannis Enthauptung.': 'Beheading of St John the Baptist (29 Aug)',
        'Am Fest-Tage St. Matthäi.': 'St Matthew (21 Sept)', 'Am Fest-Tage Michaelis.': 'St Michael (29 Sept)',
        'Am Fest-Tage St. Simonis und Judä.': 'SS Simon and Jude (28 Oct)', 'Bey Braut-Messen.': 'Wedding'}
ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX',
         'XXI', 'XXII', 'XXIII', 'XXIV', 'XXV', 'XXVI', 'XXVII']
def day_of(h):
    if h in DAYS: return DAYS[h]
    m = re.match(r'Am (\d)\. Sonn\w*\.? nach Epiphan\.', h)
    if m: return f'Epiphany {m.group(1)}'
    m = re.match(r'Am ([IVX]+)\. Sonn\w*\.? nach Trinit', h)
    if m: return f'Trinity {ROMAN.index(m.group(1)) + 1}'
    raise SystemExit(f'no day for {h!r}')
DAYMAP = {h: day_of(h) for h in dict.fromkeys(r[1] for r in F.ROWS)}

# the OCR's misreads corrected (sl_correct), then one form for each line it spelt several ways
import sl_correct as C
CORR = {}
for r in F.ROWS:
    if r[2].startswith('SECTION:'): continue
    if len(r) > 5:
        CORR.setdefault(r[2], C.correct(r[2])[0]); CORR.setdefault(r[5][2], C.correct(r[5][2], r[3])[0])
    else: CORR.setdefault(r[2], C.correct(r[2], r[3])[0])
REP = K.unify(list(CORR.values()))
def fixed(t): return REP[CORR[t]]
ROWS, STZ = [], {}
for r in F.ROWS:
    if r[2].startswith('SECTION:'): ROWS.append(r[:5]); continue
    t = fixed(r[2])
    if len(r) > 5: STZ[(r[1], t)] = ({'u': '11'}.get(r[5][1], r[5][1]), fixed(r[5][2]))   # the OCR reads a Fraktur 11 as u
    ROWS.append((r[0], r[1], t, r[3], r[4]))
FIX = {(h, fixed(t) if t in CORR else t): v for (h, t), v in F.FIX.items()}

# section headings the parse took for songs: a page span where a page should be
SECNAME = {'Die Creus-und Anfechtungs-Lies Der': 'Die Creuz- und Anfechtungs-Lieder', 'Die Creus-und Anfechtungs-Lies der': 'Die Creuz- und Anfechtungs-Lieder',
           'Nebst den Tisch: i.dern': 'nebst den Tisch-Liedern', 'Und der Ewigkeit': 'und der Ewigkeit', 'Vom Schuß der heil. Engel': 'Vom Schutz der heil. Engel',
           'Vom jüngsten Gerichte': 'Vom jüngsten Gerichte', 'Von der christl. Kirche': 'Von der christl. Kirche', 'Vor die christliche Kirche': 'Vor die christliche Kirche'}
SPAN = {'673-601': '673-692'}   # the OCR's misreading (the last digit is blotted; the register prints 673-692 on Epiphany 6)
_rows = []
for r, raw in zip(ROWS, F.ROWS):
    if isinstance(r[3], str) and re.fullmatch(r'\d+\s*-\s*\d+', r[3]) and not r[2].startswith('SECTION:'):
        txt = SECNAME[raw[2]] + ' ' + SPAN.get(r[3], r[3])
        prev = _rows[-1] if _rows else None
        if txt[0].islower() and prev and prev[1] == r[1] and prev[4] == r[4] and prev[2].startswith('SECTION:'):
            _rows[-1] = prev[:2] + (prev[2] + ', ' + txt,) + prev[3:]; continue
        r = (r[0], r[1], 'SECTION:' + txt, '', r[4])
    _rows.append(r)
ROWS = _rows

# naming, decided by the register's own tables first (the rest by regkit.decide on what the committed lists call a line)
LEX_FORCE = {'So wahr ich lebe, spricht dein': 'So wahr ich leb, spricht Gott der Herr', 'Gott, du frommer Gott': 'O Gott, du frommer Gott',
             'Nimm von uns Herr, du': 'Nimm von uns, Herr, du treuer Gott', 'Gelobet seyst du I. C': 'Gelobet seist du, Jesu Christ',
             'Sey Lob und Ehr dem': 'Sei Lob und Ehr dem höchsten Gut', 'Aus tiefer Noth schrey': 'Aus tiefer Not schrei ich zu dir',
             'Ich ruf zu dir, Herr Jesu Christ': 'Ich ruf zu dir, Herr Jesu Christ', 'Ach Gott vom Himmel sieh': 'Ach Gott, vom Himmel sieh darein',
             'Nun hilf uns': 'Herr Gott, dich loben wir', 'Herr Gott dich loben wir': 'Herr Gott, dich loben wir'}
IDX = {'Der Herr hat alles wohl': 5013, 'Gott Lob, mein Jesus macht': 4840, 'Das walt Gott Vater, und': 3619, 'Gott, du hast in deinem Sohn': 1276,
       'O Jesu Christ, mein schönstes': 2589, 'Wohl dem Menschen, der nicht': 'ELH 457', 'Gelobet sey der Herr mein': 'TLH 38'}
# where the register's line differs from the form the lists know (decided by the second)
ALIAS = {'Ach Gott wie manches Herzeleid': 'Ach Gott, wie manches Herzeleid', 'O Ewigkeit! du Donner-Wort': 'O Ewigkeit, du Donnerwort',
         'Zion klagt mit Angst und': 'Zion klagt mit Angst und Schmerzen', 'Wann ich in Angst und Noth': 'Wenn ich in Angst und Noth',
         'Was bist du, Seele, in mir so gar': 'Wie bist du, Seele, in mir so gar betrübt', 'Nach dir, o Gott, verlanget': 'Nach dir, o Herr, verlanget mich',
         'O großer Gott von Macht': 'O großer Gott von Macht', 'O tiefe Demuth, wer kan': 'O tiefe Demuth', 'O meine Seel erhebe dich': 'O meine Seel erhebe dich'}
ORIG = {'O Jesu Christ, meins Lebens': 'O Jesu Christ, meins Lebens Licht', 'O Jesu Christ, meins Lebens Licht': 'O Jesu Christ, meins Lebens Licht',
        'Es ist genug, so nimm, Herr': 'Es ist genug, so nimm, Herr, meinen Geist',
        'Mein Gott und Vater, gieb': 'Mein Gott und Vater, gib du mir', 'Mein Gott und Vater gib': 'Mein Gott und Vater, gib du mir',
        'Mein Gott und Vater, gib du': 'Mein Gott und Vater, gib du mir',
        'O meine Seele auf, was willt': 'O meine Seele, auf! was willt du ganz erliegen'}
SAME_FORCE = {'Herr Jesu Christ, ich weiß gar': ('Herr Jesu Christ! ich weiß gar wohl', 'Hermannstadt hymnal (1770) names it so')}
LEX_NO = set()
# one printed line, two songs (by page): no. 756 on p. 447 (Gerhardt's) and no. 757 on p. 448
KEY448 = 'Also hat Gott die Welt geliebt @448'
PAGEKEY = {(r[2], 448): KEY448 for r in ROWS if K._g(K._f(r[2])).startswith(K._g(K._f('Also hat Gott die Welt'))) and r[3] == 448}
ROWNOTE = {}
from sl1787_gloss import GLOSS as MYGLOSS

TABLES = {'lex': {}, 'idx': {}, 'same': {}, 'orig': {}}
GLOSS, AUTO = {}, {}
def put(key, d, gloss=None):
    kind, v, g = d
    if kind in TABLES: TABLES[kind][key] = v
    if gloss or g: GLOSS[key] = gloss or g
    AUTO[key] = d
def decision(t):
    if t in LEX_FORCE: c = LEX_FORCE[t]; return ('lex', c, K.LEXLIT.get(c))
    if t in IDX: return K.decide(t, IDX=IDX)
    if t in SAME_FORCE: return ('same', SAME_FORCE[t], None)
    if t == KEY448: return ('own', None, None)
    if t in ORIG: return ('orig', ORIG[t], None)
    return K.decide(ALIAS.get(t, t), LEX_NO=LEX_NO)

texts = sorted({r[2] for r in ROWS if not r[2].startswith('SECTION:') and (r[1], r[2]) not in STZ})
for t in texts + [KEY448]: put(t, decision(t))
# the stanzas: each is named as the song the register gives ("Aus dem Liede: ..."), under its own key
PAGEFIX = {(h, t): p for (h, t), (p, note) in FIX.items()}
SONGPAGE = {'Herzallerliebster Gott, der du': 752, 'Zeuch ein zu deinen Thoren': 425}   # the register gives the stanza's page
for r in ROWS:
    if (r[1], r[2]) not in STZ: continue
    v, song = STZ[(r[1], r[2])]
    if song not in AUTO: put(song, decision(song))
    key = f'{r[2]} @@{song}'
    PAGEKEY[(r[2], r[3])] = key
    put(key, AUTO[song], GLOSS.get(song))
    p = PAGEFIX.get((r[1], r[2]), r[3])
    if v == 'part': note = f'The part of "{song}" (p. {p}) that begins so'
    else:
        note = f'The {K.ORD[int(v)]} stanza of "{song}" (p. {p})'
        if song in SONGPAGE and p != SONGPAGE[song]: note = f'The {K.ORD[int(v)]} stanza of "{song}" (p. {p}; the song begins on p. {SONGPAGE[song]})'
    ROWNOTE[(r[1], r[2])] = note
for r in ROWS:
    if (r[2], r[3]) in PAGEKEY and PAGEKEY[(r[2], r[3])] == KEY448:
        ROWNOTE[(r[1], r[2])] = ('Two songs begin so: no. 756 on p. 447 (Paul Gerhardt\'s, "das merke, wer es höret") and no. 757 on '
                                 'p. 448 (to the tune "Ich ruf zu dir, Herr Jesu Christ"); this is the second')
for k, g in MYGLOSS.items():
    for key in [k] + [x for x in AUTO if x.endswith(' @@' + k)]: GLOSS[key] = g

def main():
    out = K.write('Silesia_1787_Register.csv', ROWS, DAYMAP, LEX_FORCE=TABLES['lex'], LEX_NO=LEX_NO, IDX=TABLES['idx'],
                  SAME=TABLES['same'], ORIG=TABLES['orig'], GLOSS=GLOSS, FIX=FIX, ROWNOTE=ROWNOTE, PAGEKEY=PAGEKEY)
    K.check('Silesia_1787_Register.csv')
    return out

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'missing':
        need = sorted({k.split(' @@')[-1] if ' @@' in k else k for k, d in AUTO.items() if not GLOSS.get(k)})
        print(len(need), 'without a gloss:'); [print(f'  {k!r}: {AUTO.get(k, ("?",))[0]}') for k in need]
    elif len(sys.argv) > 1 and sys.argv[1] == 'own':
        for k, d in sorted(AUTO.items()):
            if d[0] == 'own' and ' @@' not in k: print('  ', repr(k))
    else:
        main()
