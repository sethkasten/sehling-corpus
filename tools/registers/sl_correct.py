"""sl_correct.py: corrects the OCR's misreads in a line of the Silesian register (1787), word by word. A word that the
committed lists or the Hymn Index use stands; for any other, the same word in the book's register of its songs (sl_alpha:
the entry for the song on the same page) is taken if that is a known word; failing that, the nearest known word
(difflib, 0.75 or better). correct(t, page) -> (text, [(word, correction)])."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from regpaths import WORK, REPO
import re, sys, os, difflib, collections, sqlite3
import regkit as K
import sl_alpha as A

def key(w):
    return re.sub(r'[^a-zäöüß]', '', w.lower().replace('ſ', 's'))
SURF = collections.defaultdict(collections.Counter)
def _add(text):
    for w in re.findall(r"[A-Za-zÄÖÜäöüßſ']+", text or ''):
        k = key(w)
        if len(k) >= 2: SURF[k][w.replace('ſ', 's')] += 1
import csv, glob
for f in glob.glob(os.path.join(REPO, 'hymn_tables', '*.csv')):
    if 'Silesia_1787' in f: continue
    try: rows = list(csv.DictReader(open(f, encoding='utf-8')))
    except Exception: continue
    for r in rows:
        if r.get('original_language') == 'German':
            for col in ('first_line', 'original'): _add(r.get(col))
for c, pats, lit, com, alt in K.lexicon.L: _add(c)
db = sqlite3.connect(os.path.join(REPO, 'Hymnal Index', 'hymnal.db'))
for (g,) in db.execute('select german_title from hymns'): _add(g)
VK = {k: c.most_common(1)[0][0] for k, c in SURF.items()}
FREQ = {k: sum(c.values()) for k, c in SURF.items()}
VLIST = sorted(VK)
KEEP = {'o', 'a', 'v', 'u', 'm', 'n', 'p', 'ic', 'c', 's', 'h', 'g', 'l', 'j', 'st', 'ch', 'jc', 'chr'}   # abbreviations and stanza marks stay

# letters that look alike in this Fraktur, folded together before words are compared
SHAPE = str.maketrans({'s': 'f', 'ſ': 'f', 'b': 'h', 'c': 'e', 'u': 'n', 'ü': 'n', 'ä': 'a', 'ö': 'o', 'k': 'z', 'i': 'l', 'w': 'v',
                       'y': 'v', 'ß': 'f', 'd': 'a', 'x': 'r'})
def shape(k): return k.replace('rn', 'm').replace('in', 'm').replace('ni', 'm').translate(SHAPE)
SHAPES = collections.defaultdict(list)
for k in VK: SHAPES[shape(k)].append(k)
SLIST = sorted(SHAPES)
def sratio(a, b): return difflib.SequenceMatcher(None, shape(a), shape(b)).ratio()
def nearest(k):
    if shape(k) in SHAPES: return max(SHAPES[shape(k)], key=lambda b: FREQ[b])
    best = difflib.get_close_matches(shape(k), SLIST, n=6, cutoff=0.8)
    if not best: return None
    top = difflib.SequenceMatcher(None, shape(k), best[0]).ratio()
    tied = [w for b in best if difflib.SequenceMatcher(None, shape(k), b).ratio() >= top - 0.02 for w in SHAPES[b]]
    return max(tied, key=lambda b: FREQ[b])

def alpha_line(t, page):
    cands = A.BYPAGE.get(page, [])
    if not cands: return None
    ft = K.resolve.fold(t)
    sc = [(difflib.SequenceMatcher(None, ft, K.resolve.fold(c)[:len(ft) + 4]).ratio(), c) for c in cands]
    r, c = max(sc)
    return c if r >= 0.55 else None

# read by eye: lines the OCR broke apart, words to leave as printed, and words the nearest known word gets wrong
LINE = {'2008 fan ich doch für Dand': 'Was kan ich doch für Danck', 'Ich weiß mein Gott, das al': 'Ich weiß mein Gott, daß all',
        'Ach Gott wie manches Herz Beleid': 'Ach Gott wie manches Herzeleid',
        'Ach Gott, wie manches Her srkeld': 'Ach Gott, wie manches Herzeleid', 'Ach Gott, wie manches Herhel': 'Ach Gott, wie manches Herzel.',
        'Ach Gott, wie manches hers heleid': 'Ach Gott, wie manches Herzeleid', 'Dein Seel bes benck': 'Dein Seel bedenck',
        'Der Herr rist ist mein getreuer Hirt': 'Der Herr ist mein getreuer Hirt', 'Es t genug, so nimim, Herr': 'Es ist genug, so nimm, Herr',
        'Gott des Himmels und de der Ers den': 'Gott des Himmels und der Erden', 'Herr, du hast in deis nem Reich': 'Herr, du hast in deinem Reich',
        'Ich hab oft bey m mir selbst gedach': 'Ich hab oft bey mir selbst gedacht', 'Jesu Christ mei meins Lebens 2': 'O Jesu Christ, meins Lebens',
        'Kommut berzu mir, spricht': 'Kommt her zu mir, spricht', 'Komunt ber zu mir, spricht': 'Kommt her zu mir, spricht',
        'Mensch, wilt on leden soliglich': 'Mensch, willt du leben seliglich', 'Otheures Blut, orothe Fluth': 'O theures Blut, o rothe Fluth',
        'Sen mir tausendwal segriffset': 'Sey mir tausendmal gegrüsset', 'Von Gott will ich nicht las sey': 'Von Gott will ich nicht lassen',
        'Was kan ich de doch für Danck Dance': 'Was kan ich doch für Danck', 'Wenn mein Stunde lein 2c': 'Wenn mein Stündlein',
        '60 So wahr ich lebe, spricht dein': 'So wahr ich lebe, spricht dein', 'A Gott wie manches Herzeleid': 'Ach Gott wie manches Herzeleid',
        'AD Gott vom Himmel sich': 'Ach Gott vom Himmel sieh', 'Stimm von uns Herr, du': 'Nimm von uns Herr, du',
        'grofer Gott von Macht': 'O großer Gott von Macht', 'großer Gott von Macht': 'O großer Gott von Macht',
        'tiese Demuth, wer kan_': 'O tiefe Demuth, wer kan', 'meine Seel erhebe dich': 'O meine Seel erhebe dich',
        'Jesu Christ, mein schönstes': 'O Jesu Christ, mein schönstes', 'Jesu Christ, mein schönttes': 'O Jesu Christ, mein schönstes',
        'Ich rufzu dir, Herr Jesu Christ': 'Ich ruf zu dir, Herr Jesu Christ', 'Jch ruf zu dir Herr Jesu Christ': 'Ich ruf zu dir, Herr Jesu Christ',
        'Aus tieserNoth schrey': 'Aus tiefer Noth schrey', 'De. Vater dort oben wollen': 'Den Vater dort oben wollen',
        'Ewigkeit! du Donner Wort': 'O Ewigkeit! du Donner-Wort', 'Gott Lobes gekt nunmehr ic': 'Gott Lob, es geht nunmehr',
        'Gott ich thu dir dancken': 'O Gott, ich thu dir dancken', 'Gott, du bast in deinen S': 'Gott, du hast in deinem Sohn',
        'Sey Lob und Ehr dein 20': 'Sey Lob und Ehr dem', 'und Feft-Tage. === Zion klagt mit Angst und': 'Zion klagt mit Angst und',
        'Gott, da ich sonst keinen': 'Gott, da ich sonst keinen Rath', 'O heil. und guter Geist, du': 'O heiliger und guter Geist',
        'Wer hofst in': 'Wer hofft in', 'Wir seufzen mit Vers langen': 'Wir seufzen mit Verlangen',
        'Jesus meine Zuvers sicht, und': 'Jesus meine Zuversicht, und', 'Wenn mein Ständlein vors handen ist': 'Wenn mein Stündlein vorhanden ist', 'Wohl auf! hr': 'Wohl auf! ihr', 'Dheil. und guter Geist, du': 'O heiliger und guter Geist'}
NOFIX = {'sonst', 'sorgest', 'laufen', 'Kirche', 'christliche', 'christl', 'Nebst', 'Zeichne', 'Gedanck', 'größrer', 'gnung', 'leibh'}
WFIX = {'Josu': 'Jesu', 'tm': 'im', 'Dance': 'Danck', 'Born': 'Zorn', 'Chriff': 'Christ', 'Chriken': 'Christen', 'ben': 'bey', 'bleid': 'bleib', 'feud': 'seyd', 'send': 'seyd',
        'Al': 'All', 'fierben': 'sterben', 'Hihe': 'Höhe', 'ik': 'ist', 'Gortes': 'Gottes', 'dep': 'bey', 'bat': 'hast', 'Tas': 'Tag',
        'weth': 'weiß', 'schönttes': 'schönstes', 'big': 'bist', 'Sund': 'Sünd', 'Geses': 'Gesetz', 'thudie': 'thu dir', 'nein': 'mein',
        'baß': 'daß', 'Schuß': 'Schutz', 'Hery': 'Herz', 'Angk': 'Angst', 'Geodude': 'Gebäude'}

def correct(t, page=None):
    t = LINE.get(t, t)
    words = t.split(' ')
    # a word the register broke at a line's end ("Vers langen", "deis nem"): joined where the whole is a known word
    i = 0
    while i < len(words) - 1:
        a, b = key(words[i]), key(words[i + 1])
        if a and b and words[i + 1][:1].islower() and len(a) >= 2 and a not in KEEP and not words[i].endswith(',') \
                and (a + b in VK or (a not in VK and b not in VK and nearest(a + b) and sratio(a + b, nearest(a + b)) >= 0.9)):
            words[i:i + 2] = [words[i] + words[i + 1]]
        else: i += 1
    al = alpha_line(t, page) if page else None
    aw = al.replace(' ,', ',').split() if al else []
    amap = {}
    if aw:
        sm = difflib.SequenceMatcher(None, [key(w) for w in words], [key(w) for w in aw])
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag in ('equal', 'replace') and i2 - i1 == j2 - j1:
                for i, j in zip(range(i1, i2), range(j1, j2)): amap[i] = aw[j]
    out, ch = [], []
    for i, w in enumerate(words):
        m = re.match(r"^([^A-Za-zÄÖÜäöüßſ]*)([A-Za-zÄÖÜäöüßſ'\-]+?)([^A-Za-zÄÖÜäöüßſ]*)$", w)
        if not m: out.append(w); continue
        pre, core, post = m.groups(); k = key(core)
        if core in WFIX: ch.append((core, WFIX[core])); out.append(pre + WFIX[core] + post); continue
        if not k or k in VK or k in KEEP or '-' in core or core in NOFIX: out.append(w); continue
        new = None
        if i in amap and key(amap[i]) in VK and sratio(k, key(amap[i])) >= 0.6: new = VK[key(amap[i])]
        if new is None:
            n = nearest(k)
            if n: new = VK[n]
        if new:
            if core[:1].isupper() and new[:1].islower(): new = new[:1].upper() + new[1:]
            if i > 0 and core[:1].islower() and new[:1].isupper() and new.lower() in SURF[key(new)]: new = new.lower()
            ch.append((core, new)); out.append(pre + new + post)
        else: out.append(w)
    return ' '.join(out), ch

if __name__ == '__main__':
    import write_sl1787 as W
    seen = {}
    for r in W.ROWS:
        if r[2].startswith('SECTION:'): continue
        if r[2] in seen: continue
        seen[r[2]] = correct(r[2], r[3])
    for (v, s) in W.STZ.values():
        if s not in seen: seen[s] = correct(s, None)
    pairs = collections.Counter(p for t, (n, ch) in seen.items() for p in ch)
    print(len(pairs), 'distinct corrections')
    for t, (n, ch) in sorted(seen.items()):
        if ch: print(f'{t}  =>  {n}')
