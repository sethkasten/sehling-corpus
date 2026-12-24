"""br_name.py: naming Brieg 1763's rows: one printed form for each first line the OCR spelt several ways, the song of
each stanza, and a proposal for each first line (the lexicon; else what the committed lists call it)."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from regpaths import WORK, REPO
import os, re, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import regkit as K, resolve
import fix_br1763 as F

# the songs of the stanzas: (page, first word of the stanza) -> (the song's first line, the page it begins on)
STZSONG = {
    (24, 'Ich'): ('Ich laß dich nicht, du mußt mein JEsus bleiben', 23), (31, 'Dein'): ('O lieber Christ, verzage nicht', 30),
    (33, 'Lobt'): ('Von GOtt will ich nicht lassen', 33), (34, 'Ach'): ('Warum betrübst du dich, mein herz', 33),
    (34, 'Der'): ('Warum betrübst du dich, mein herz', 33), (34, 'Alles'): ('Warum betrübst du dich, mein herz', 33),
    (36, 'Du'): ('Wenn ich in angst und noth', 36), (36, 'HErr'): ('Wenn ich in angst und noth', 36),
    (38, 'Er'): ('Wer in dem schutz des höchsten ist', 37), (51, 'Laß'): ('HErr Christ, der einig GOtts Sohn', 51),
    (53, 'Nun'): ('Liebster JEsu, sey willkommen', 52), (53, 'O'): ('Lob sey dem allmächtigen GOtt', 53),
    (55, 'Wohl'): ('Menschenkind, merk eben', 54), (60, 'Er'): ('Adam hat im paradies', 60),
    (65, 'Wenn'): ('Für freuden laßt uns springen', 65), (81, 'Drum'): ('Wir Christenleut', 81),
    (92, 'Nun'): ('Ach! wo soll ich ruhe finden', 91), (93, 'Künftig'): ('Auf! mein herz, geh mit zu grabe', 92),
    (101, 'Es'): ('Fließt, ihr augen, fließt von thränen', 101), (108, 'Ja'): ('JEsu, deine tiefen wunden', 108),
    (113, 'O'): ('JEsu, meiner seelen licht', 113), (115, 'O'): ('Liebster Heiland, bist du mein', 115),
    (127, 'Ich'): ('O theures blut, o rothe flut', 126), (133, 'Heile'): ('Sey mir tausendmal gegrüßet', 133),
    (136, 'Lob'): ('Wacht auf, ihr meine sinnen', 134), (138, 'Laß'): ('Wenn meine sünd mich kränken', 137),
    (141, 'Sterbe'): ('Auf, mein herz, des HErren tag', 141), (142, 'Tod'): ('Auf, mein herz, des HErren tag', 141),
    (161, 'Am'): ('Als vierzig tag nach ostern warn', 160), (165, 'Dir'): ('HErr, auf erden muß ich leiden', 165),
    (166, 'Meine'): ('HErr, auf erden muß ich leiden', 165), (167, 'Wohl'): ('Süßester JEsu, wohin', 167),
    (176, 'JEsu'): ('JEsu, meine freud und wonne', 176), (176, 'Weg'): ('JEsu, meine freude', 176),
    (176, 'Gute'): ('JEsu, meine freude', 176), (176, 'Weicht'): ('JEsu, meine freude', 176),
    (178, 'Deines'): ('JEsu, meiner seelen leben', 177), (182, 'JEsus'): ('JEsus ist der schönste', 181),
    (187, 'Nicht'): ('Meinen JEsum laß ich nicht, weil er sich für mich gegeben', 187),
    (188, 'Einen'): ('Meines lebens beste freude', 188), (194, 'Nun'): ('Seelen-bräutigam, JEsu, GOttes lamm', 193),
    (196, 'Wenn'): ('Wer ist wol, wie du', 195), (197, 'HErr'): ('Wie schön leuchtet der morgenstern', 197),
    (197, 'Wie'): ('Wie schön leuchtet der morgenstern', 197), (202, 'Ach'): ('GOtt, du hast in deinem Sohn', 202),
    (202, 'Was'): ('GOtt, du hast in deinem Sohn', 202), (203, 'JEsu'): ('GOtt, gieb einen milden regen', 203),
    (211, 'Nun'): ('O Heil- und guter Geist', 210), (214, 'Beschirm'): ('Zeuch ein zu deinen thoren', 213),
    (214, 'Erfülle'): ('Zeuch ein zu deinen thoren', 213), (224, 'Komm'): ('JEsu, kraft der blöden herzen', 224),
    (238, 'Ob'): ('Der HErr ist mein getreuer hirt', 237), (260, 'Ob'): ('Aus tieffer noth schrey ich zu dir', 259),
    (263, 'Als'): ('HErr JEsu Christ, du höchstes gut', 262), (265, 'Ich'): ('Ich armer mensch, ich armer sünder', 265),
    (273, 'Gieb'): ('Allein zu dir, HErr JEsu Christ', 273), (280, 'Ist'): ('Süßer Christ, du, du bist meine', 279),
    (280, 'Und'): ('Wo soll ich fliehen hin', 280), (281, 'Darum'): ('Wo soll ich fliehen hin', 280),
    (282, 'HErr'): ('Erbarm dich mein, o HErre GOtt', 282), (295, 'Es'): ('Der glaub ist eine zuversicht', 294),
    (296, 'Wer'): ('Durch Adams fall ist ganz verderbt', 296), (297, 'Ich'): ('Durch Adams fall ist ganz verderbt', 296),
    (297, 'Mein'): ('Durch Adams fall ist ganz verderbt', 296), (297, 'Noch'): ('Es ist das heil uns kommen her', 297),
    (298, 'Die'): ('Es ist das heil uns kommen her', 297), (298, 'Ob'): ('Es ist das heil uns kommen her', 297),
    (298, 'Sey'): ('Es ist das heil uns kommen her', 297), (306, 'Gen'): ('Nun freut euch, lieben Christen gmein', 305),
    (307, 'HErr'): ('Warum solt ich mich denn grämen', 306), (346, 'Selig'): ('Kommt, und laßt euch JEsum lehren', 346),
    (369, 'Heut'): ('Kommt her zu mir, spricht GOttes Sohn', 368), (369, 'Wenn'): ('Kommt her zu mir, spricht GOttes Sohn', 368),
    (370, 'Ihr'): ('Kommt her zu mir, spricht GOttes Sohn', 368), (370, 'Lasset'): ('Lasset uns mit JEsu ziehen', 370),
    (371, 'Ach'): ('Mein GOtt und Vater, gieb du mir', 370), (372, 'Wer'): ('Mir nach, spricht Christus, unser held', 371),
    (375, 'Ach'): ('O JEsu Christ, mein schönstes licht', 374), (375, 'Du'): ('O JEsu Christ, mein schönstes licht', 374),
    (380, 'Christus'): ('Weltlich ehr und zeitlich gut', 379), (380, 'O'): ('Weltlich ehr und zeitlich gut', 379),
    (380, 'Glaub'): ('Weltlich ehr und zeitlich gut', 379), (388, 'Gieb'): ('Vater unser im himmelreich', 388),
    (388, 'All'): ('Vater unser im himmelreich', 388), (388, 'Führ'): ('Vater unser im himmelreich', 388),
    (389, 'Von'): ('Vater unser im himmelreich', 388), (394, 'Entzünde'): ('Herzallerliebster GOtt', 394),
    (394, 'Verleihe'): ('Herzallerliebster GOtt', 394), (395, 'Es'): ('Herzlich lieb hab ich dich, o HErr', 394),
    (395, 'Ach'): ('Herzlich lieb hab ich dich, o HErr', 394), (395, 'Verleih'): ('Ich ruff zu dir, HErr JEsu Christ', 395),
    (395, 'Laß'): ('Ich ruff zu dir, HErr JEsu Christ', 395), (395, 'Las'): ('Ich ruff zu dir, HErr JEsu Christ', 395),
    (395, 'Ich'): ('Ich ruff zu dir, HErr JEsu Christ', 395), (399, 'Gute'): ('Eins ist noth, ach HErr, dis eine', 398),
    (405, 'Gib'): ('O GOtt, du frommer GOtt', 405), (405, 'Hilf'): ('O GOtt, du frommer GOtt', 405),
    (406, 'Wenn'): ('O GOtt, du frommer GOtt', 405), (407, 'Himmels'): ('Sieh, hier bin ich, ehrenkönig', 407),
    (421, 'Amen'): ('Lobet GOtt unsern HErren', 421), (422, 'Er'): ('Lobet GOtt unsern HErren', 421),
    (424, 'Wohl'): ('Nun preiset alle GOttes barmherzigkeit', 424), (426, 'Ich'): ('Sey lob und ehr dem höchsten gut', 426),
    (429, 'HErr'): ('Womit soll ich dich wohl loben', 429), (429, 'O'): ('Womit soll ich dich wohl loben', 429),
    (437, 'Was'): ('Dank sey GOtt in der höhe', 437), (437, 'Wir'): ('Dank sey GOtt in der höhe', 437),
    (444, 'Deinen'): ('GOtt des himmels und der erden', 443), (447, 'Dein'): ('Ich dank dir, lieber HErre', 447),
    (455, 'Mein'): ('O GOtt, ich thu dir danken', 455), (492, 'Nimm'): ('Den Vater dort oben', 492),
    (497, 'Durch'): ('Lobet den HErren, und dankt ihm seiner gaben', 497),
    (497, 'Er'): ('Lobet den HErren, und dankt ihm seiner gaben', 497), (498, 'Ein'): ('Nun laßt uns GOtt dem HErren', 497),
    (498, 'Sein'): ('Nun laßt uns GOtt dem HErren', 497), (520, 'Erhalte'): ('Groß ist, o grosser GOtt, die noth', 520),
    (523, 'Mache'): ('HErr unser GOtt, laß nicht zu schanden werden', 523), (525, 'Die'): ('Nimm von uns, HErr, du treuer GOtt', 524),
    (532, 'Laß'): ('Zion klagt mit angst und schmerzen', 531), (533, 'Ich'): ('Ach GOtt, wie manches herzeleid', 532),
    (533, 'Drum'): ('Ach GOtt, wie manches herzeleid', 532), (533, 'JEsu'): ('Ach GOtt, wie manches herzeleid', 532),
    (533, 'Wenn'): ('Ach GOtt, wie manches herzeleid', 532), (537, 'Mein'): ('Frisch, frisch hinnach, mein geist und herz', 536),
    (547, 'Wer'): ('Ist GOtt für mich, so trete', 546), (554, 'Ich'): ('Schwing dich auf zu deinem GOtt', 552),
    (554, 'GOttes'): ('Schwing dich auf zu deinem GOtt', 552), (561, 'Er'): ('Wer nur den lieben GOtt läßt walten', 561),
    (561, 'Denk'): ('Wer nur den lieben GOtt läßt walten', 561), (561, 'Es'): ('Wer nur den lieben GOtt läßt walten', 561),
    (562, 'Bist'): ('Wie bist du, seele, in mir so gar betrübt', 562), (567, 'Dein'): ('Ach lieben Christen, seyd getrost', 566),
    (577, 'Ob'): ('Freu dich sehr, o meine seele', 576), (577, 'Laß'): ('Freu dich sehr, o meine seele', 576),
    (585, 'Ein'): ('HErr JEsu Christ, wahr mensch und GOtt', 584), (586, 'Mein'): ('HErr, nun laß in friede', 585),
    (606, 'Laß'): ('O JEsu Christ, meins lebens licht', 606), (607, 'Am'): ('O JEsu Christ, meins lebens licht', 606),
    (607, 'Nun'): ('O mensch, bedenk zu dieser frist', 607), (613, 'In'): ('Valet will ich dir geben', 613),
    (615, 'Mein'): ('Wenn mein stündlein vorhanden ist', 615), (615, 'Weil'): ('Wenn mein stündlein vorhanden ist', 615),
    (626, 'O'): ('Es ist gewißlich an der zeit', 626), (630, 'Nur'): ('JEsus, meine zuversicht', 630),
    (634, 'Laß'): ('Mein GOtt, die arme welt', 634), (635, 'Wach'): ('O ewigkeit, du donnerwort', 634), ('', 'O'): (None, '')}

def key(t):
    return re.sub(r'[^a-z]', '', resolve.fold(t))
def unify(texts):
    """one printed form for the forms the OCR gave one line: the commonest, GOtt and commas preferred"""
    groups = collections.defaultdict(collections.Counter)
    for t in texts: groups[key(t)][t] += 1
    rep = {}
    for k, c in groups.items():
        best = max(c, key=lambda t: (c[t], 'GOtt' in t or 'HErr' in t, t.count(','), any(x in t for x in 'äöü'), len(t)))
        for t in c: rep[t] = best
    return rep

def rows():
    """the rows with one form for each line, and each stanza's (stanza, the stanza the register prints, song, its page)"""
    texts = [r[2] for r in F.ROWS if not r[2].startswith('SECTION:')]
    rep = unify(texts)
    out, stz = [], {}
    for r in F.ROWS:
        if r[2].startswith('SECTION:'): out.append(r); continue
        t = rep[r[2]]
        if len(r) > 5:
            p = F.FIX.get((r[1], r[2]), (r[3],))[0]
            w = re.match(r'\w+', t).group(0)
            song, sp = STZSONG[(p, w)]
            v, vm = r[5][1], r[5][2]
            stz[(r[1], t)] = (vm[0] if vm else v, v if vm else None, song, sp)
            out.append((r[0], r[1], t, r[3], r[4]))
        else:
            out.append((r[0], r[1], t, r[3], r[4]))
    fix = {(h, rep.get(t, t)): v for (h, t), v in F.FIX.items()}
    return out, fix, stz

if __name__ == '__main__':
    R, FX, STZ = rows()
    songs = sorted({r[2] for r in R if not r[2].startswith('SECTION:') and (r[1], r[2]) not in STZ}, key=str.lower)
    sset = sorted({v[2] for v in STZ.values() if v[2]}, key=str.lower)
    print(len(songs), 'song lines;', len(sset), 'stanza songs')
    for label, items in (('SONG', songs), ('STZSONG', sset)):
        for t in items:
            c = K.lex(t); h = K.how(t) if c else ''
            res, idx = K.suggest(t)
            tot = sum(n for n, kv, g, l in res)
            top = res[0] if res else None
            if c and h in ('pattern', 'prefix'): verdict = f'LEX {c}'
            elif top and top[0] >= 2 and top[0] >= 0.6 * tot: verdict = f'{top[1][0].upper()} {top[1][1]} ({top[0]}/{tot})'
            else: verdict = '?? ' + ' | '.join(f'{n}:{kv[0]}:{kv[1][:30]}' for n, kv, g, l in res[:3]) + (f' || idx {idx[:2]}' if idx else '')
            print(f'{label[0]} {t[:34]:34} {verdict[:150]}')
