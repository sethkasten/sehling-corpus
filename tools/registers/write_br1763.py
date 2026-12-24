"""Write hymn_tables/Brieg_1763_Register.csv: the Brieg hymnal of 1763 (MDZ bsb11288554), its second register ("Das andere
Register auf die Sonn- und Festtage"; canvases 728-740): for each Sunday and feast, the parts of the book that fit it
(notes), the songs (first line as the register prints it, cut short, with the OCR's misreadings put right; page), and at
the day's end single stanzas ("v. N."), each named as its song is. The register gives one list a day, for no reading.
Naming: the lexicon; else what the committed lists call the same first line (regkit.suggest), with the decisions below."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from regpaths import WORK, REPO
import os, re, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import regkit as K, resolve
K.exclude_from('Brieg_1763_Register')
from br_heads import DAYMAP
import br_name as BN
sys.path.insert(0, os.path.join(K.REPO, 'hymn_tables'))
import merge_hymnals as M
WITNESS = {path[:-4]: w for w, path, via, nd in M.LISTS}
WITNESS.update({k.replace(' ', '_').replace('Nuernberg', 'Nuernberg'): v for k, v in K.LABELS.items()})
WITNESS.update({'Freylinghausen_1705_Register': 'Freylinghausen hymnal (1705)', 'Coburg_1763_Register': 'Coburg hymnal (1763)',
                'Altenburg_1760_Register': 'Altenburg hymnal (1760)', 'Braunschweig_1754_Register': 'Braunschweig hymnal (1754)'})

R, FIX, STZ = BN.rows()
ROWS = list(R)
VERS = 'The register gives these at the end of the day as single stanzas ("v.")'

# one printed line, two songs: by page
PAGEKEY = {('Auf, auf, mein herz', 141): 'Auf, auf, mein herz, mit freuden', ('Auf, auf, mein herz', 359): 'Auf! auf! mein herz und du',
           ('Meinen JEsum laß ich nicht', 186): 'Meinen JEsum laß ich nicht @186', ('Meinen JEs. laß ich nicht', 186): 'Meinen JEsum laß ich nicht @186',
           ('Meinen JEs laß ich nicht', 186): 'Meinen JEsum laß ich nicht @186'}
FIX[('Am 3. Oster-Feyertage.', 'Auf, auf, mein herz')] = (140, 'The register prints p. 141, where "Auf! mein herz, des HErren tag" '
    'begins; its first line is that of "Auf, auf, mein herz, mit freuden" on p. 140')
FIX[('Am 1. Pfingst-Feyertage.', 'O JEsu Christ, mein')] = (374, 'The register prints p. 384, where a song on God the Father '
    '("Ist GOtt mein Vater") ends and the Litany begins; "O JEsu Christ, mein schönstes licht" is on p. 374')

LEX_FORCE = {'GOtt du frommer': 'O Gott, du frommer Gott', "HErr J. C. wahr'r": 'Herr Jesu Christ, wahr Mensch und Gott',
             "HErr JEsu Chr. wahr'r": 'Herr Jesu Christ, wahr Mensch und Gott', 'HErr JEsu C., ich schrey': 'Herr Jesu Christ, ich schrei zu dir',
             'Komm, H. Geist, HErre': 'Komm, Heiliger Geist, Herre Gott', 'Litaney': 'Die deutsche Litanei',
             'Nimm von uns, HErr': 'Nimm von uns, Herr, du treuer Gott', 'Nun hilf uns, HErr, den': 'Herr Gott, dich loben wir'}
LEX_NO = {'Durch Adams fall und', 'Meinen JEsum laß ich nicht @186'}
IDX = {'Der HErr hat alles wohl': 5013, 'Freu dich, ängstliches': 4653, 'GOtt lob! mein JEsus': 4840, 'HErr JEsu Christ, dich': 'LSB 902',
       'HErr JEsu, licht der': 'TLH 138', 'Ich bin bey GOtt in': 5369, 'Ich halte GOtt in allem': 'LSB 719', 'Ich sterbe täglich': 2048,
       'JEsus nimmt die sünder': 'LSB 609', 'Wohl dem menschen': 'ELH 457', 'Lobe den HErren': 4341, 'Nun kommt das neue': 5055,
       'O wunder groß': 4073, 'Seele, geb auf Golgatha': 1382, 'Seelen-bräutigam': 600, 'Solt ich meinem GOtt': 2185,
       'Wohl dem, der JEsum': 1899, 'Zeuch uns nach dir': 1022, "O JEsu Christ, mein's": 2855, 'O JEsu Christ, mein': 2589,
       'Auf, auf, mein herz, mit freuden': 'LSB 467', 'Heilger Geist, kehr bey': 'LSB 913', 'GOtt Vater, Sohn und': 'KELG 188',
       'Nun danket all und': 'TLH 581', 'O grosser GOtt von': None, 'Du friedefürst, H. J. C.': 'ELHal 153',
       'HErr unser GOtt, laß nicht zu schanden werden': 'TLH 269', 'GOtt, gieb einen milden regen': 'ELHB 248'}
IDX = {k: v for k, v in IDX.items() if v is not None}
PROBABLE = {'Lobe den HErren'}
ORIG = {'Durch Adams fall und': 'Durch Adams fall und missethat', 'Zu dir, HErr JEsu': 'Zu dir, HErr JEsu, komme ich',
        'Auf! auf! mein herz und du': 'Auf! auf! mein herz und du mein ganzer sinn', 'JEsu, du mein': 'JEsu, du mein bräutigam',
        'Mein GOtt und Vater': 'Mein Gott und Vater, gib du mir', 'Mein GOtt und Vater, gieb du mir': 'Mein Gott und Vater, gib du mir',
        'Auf! du arme seele': 'Auf! du arme seele', 'Lobet den HErren, und dankt ihm seiner gaben': 'Lobet den HErren, und dankt ihm seiner gaben'}
# where an earlier list's own title is taken (regkit.suggest's verdict is overruled)
SAME_FORCE = {'Zu dir, HErr JEsu, komme ich': None}

def why(lists, kind):
    for l in lists:
        if l in WITNESS: return f'{WITNESS[l]} names it so'
    return None
def same_note(title):
    """the 'Named as ...' reason the committed lists give for same_as title"""
    c = collections.Counter()
    for r in K.kb():
        if r.get('same_as') == title:
            m = re.search(r'Named as (.+?)\.?$', r['note'] or '')
            if m: c[m.group(1)] += 1
    return c.most_common(1)[0][0] if c else None

SAME, GLOSS, AUTO = {}, {}, {}
def decide(t):
    """(kind, value, gloss) for first line t"""
    if t in LEX_FORCE: c = LEX_FORCE[t]; return ('lex', c, K.LEXLIT.get(c))
    res, idx = K.suggest(t)
    g = next((g for n, kv, g, l in res if g), None)
    if t in IDX:
        v = IDX[t]; hid = v if isinstance(v, int) else K.index_titles.row(v)
        gi = next((g for n, kv, gg, l in res if kv[0] == 'idx' and gg for g in [gg] if K.index_titles.row(kv[1]) == hid), None)
        return ('idx', v, gi or g)
    if t in ORIG: return ('orig', ORIG[t], g)
    c = K.lex(t)
    if c and K.how(t) in ('pattern', 'prefix') and t not in LEX_NO: return ('lex', c, K.LEXLIT.get(c))
    tot = sum(n for n, kv, gg, l in res)
    if res and res[0][0] >= 1 and res[0][0] >= 0.6 * tot:
        n, kv, gg, lists = res[0]
        if kv[0] == 'lex' and t not in LEX_NO: return ('lex', kv[1], K.LEXLIT.get(kv[1]) or gg)
        if kv[0] == 'idx': return ('idx', kv[1], gg)
        if kv[0] == 'same':
            return ('same', (kv[1], same_note(kv[1]) or why(lists, 'same')), gg)
        if kv[0] in ('orig', 'own'):
            w = why(lists, kv[0])
            if w: return ('same', (kv[1], w), gg)
    return ('own', None, g)

def song_key(t):
    return t
TABLES = {'lex': {}, 'idx': {}, 'same': {}, 'orig': {}}
def put(key, d, gloss_override=None):
    kind, v, g = d
    if kind == 'lex': TABLES['lex'][key] = v
    elif kind == 'idx': TABLES['idx'][key] = v
    elif kind == 'same': TABLES['same'][key] = v
    elif kind == 'orig': TABLES['orig'][key] = v
    if gloss_override or g: GLOSS[key] = gloss_override or g
    AUTO[key] = d

texts = sorted({r[2] for r in ROWS if not r[2].startswith(('SECTION:', 'NOTE:')) and (r[1], r[2]) not in STZ})
keys = set(texts) | set(PAGEKEY.values())
for t in keys:
    if t == 'Meinen JEsum laß ich nicht @186': AUTO[t] = ('own', None, None); continue
    put(t, decide(t))
from br1763_gloss import GLOSS as MYGLOSS
AUTO['HErr JEsu C. ich weiß'] = ('same', ('Herr Jesu Christ! ich weiß gar wohl', 'Hermannstadt hymnal (1770) names it so'), 'Lord Jesus Christ, I know full well')
AUTO['JEsu, meine liebe'] = ('same', ('JEsu, meine Liebe, die ich', 'Dresden hymnal (1726) names it so'), 'Jesus, my love')
AUTO['Zu dir, HErr JEsu'] = decide('Zu dir, Herr Jesu, komme ich')
AUTO['Auf! auf! mein herz und du'] = decide('Auf, auf, mein Herz, und du mein ganzer Sinn')
AUTO['GOtt des scepter, stuhl'] = AUTO.get('GOtt, des scepter') or decide('GOtt, des scepter')
for k in ('HErr JEsu C. ich weiß', 'JEsu, meine liebe', 'Zu dir, HErr JEsu', 'Auf! auf! mein herz und du', 'GOtt des scepter, stuhl'):
    for tb in TABLES.values(): tb.pop(k, None)
    ORIG.pop(k, None); put(k, AUTO[k])
for k, g in MYGLOSS.items(): GLOSS[k] = g
# the stanzas: named as their songs are
STZNOTE = {}
SONGS = sorted({v[2] for v in STZ.values() if v[2]})
for s in SONGS:
    if s == 'Wie bist du, seele, in mir so gar betrübt': put(s, AUTO['Wie bist du, seele'], GLOSS.get('Wie bist du, seele'))
    elif s not in AUTO: put(s, decide(s))
    if s in MYGLOSS: GLOSS[s] = MYGLOSS[s]
for (head, fl), (v, printed, song, sp) in STZ.items():
    if song is None:
        STZNOTE[(head, fl)] = VERS + '. ' + (f'The {K.ORD[v]} stanza of a song the register does not name; its page is blotted in this copy'
                                             if sp == '' else f'The {K.ORD[v]} stanza of the song on p. {sp}')
        AUTO.setdefault(fl, ('own', None, None)); continue
    d = AUTO[song]
    if fl in AUTO and AUTO[fl][:2] != d[:2] and fl not in texts: raise SystemExit(f'stanza {fl!r}: two songs')
    put(fl, d, GLOSS.get(song))
    note = f'The {K.ORD[v]} stanza of "{song}" (p. {sp})'
    if printed: note += f'; the register prints "v. {printed}"'
    STZNOTE[(head, fl)] = VERS + '. ' + note
ROWNOTE = dict(STZNOTE)
for r in ROWS:
    if r[2] in ('Meinen JEsum laß ich nicht', 'Meinen JEs. laß ich nicht', 'Meinen JEs laß ich nicht') and r[3] == 186:
        ROWNOTE[(r[1], r[2])] = 'Two songs on p. 186 begin so (nos. 201 and 202); the register does not say which'
    if r[2] == 'Nun hilf uns, HErr, den':
        ROWNOTE[(r[1], r[2])] = VERS + '. The part of "HErr GOtt, dich loben wir" (p. 415) that begins so'


def main():
    out = K.write('Brieg_1763_Register.csv', ROWS, DAYMAP, LEX_FORCE=TABLES['lex'], LEX_NO=LEX_NO, IDX=TABLES['idx'],
                  SAME=TABLES['same'], ORIG=TABLES['orig'], GLOSS=GLOSS, PROBABLE=PROBABLE, FIX=FIX, ROWNOTE=ROWNOTE, PAGEKEY=PAGEKEY)
    K.check('Brieg_1763_Register.csv')
    return out

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'missing':
        need = sorted({k for k, d in AUTO.items() if not GLOSS.get(k)})
        print(len(need), 'first lines without a gloss:'); [print('  ', repr(k), AUTO[k][0]) for k in need]
    elif len(sys.argv) > 1 and sys.argv[1] == 'own':
        for k, d in sorted(AUTO.items()):
            if d[0] == 'own': print('  ', repr(k))
    else:
        main()
