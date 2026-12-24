"""baltkit.py: what the writers of the Estonian and Latvian hymnals' Sunday lists share (Tallinn 1721, Courland 1796, Riga 1764,
Tartu 1783). These lists name the songs by their Estonian or Latvian first lines; each book also has a register of the German
first lines with the same pages, and that names the original.

A list's draft: "[n]" the image; "@ day" as headed; "> words" a direction, or a part of the book sung there; else "song | page". In a list
that names songs on the Gospel and on the Epistle, "G", "E", "G+E" or "-" (neither is named) stands before the songs of that reading.
A German register: "first line | page" ("391.533": two pages). A gloss file: "first words of the song | literal English[ | the German first line]"; the
German is given where a page has two songs, or where the register lacks the song; "=title" is a song of the book's own language."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import collections, os, re, unicodedata
import regkit as K
HERE = os.path.dirname(os.path.abspath(__file__))
def lines(name):
    with open(os.path.join(HERE, name), encoding='utf-8') as f:
        for l in f:
            l = l.rstrip('\n')
            if l.strip() and l[0] != '#': yield l
def k(line):
    """a first line's letters, plain and small, for matching"""
    s = ''.join(c for c in unicodedata.normalize('NFKD', line.lower().replace('ß', 'ss')) if not unicodedata.combining(c))
    return re.sub(r'\s+', ' ', re.sub(r'[^a-z ]', ' ', s.replace('ļ', 'l').replace('ſ', 's'))).strip()
def german(name):
    """{page: [German first lines]}"""
    g = collections.defaultdict(list)
    for l in lines(name):
        a, b = l.rsplit('|', 1)
        for n in b.split('.'): g[int(n)].append(a.strip())     # "391.533": the song stands twice
    return g
READING = {'G': 'Gospel', 'E': 'Epistle', 'G+E': 'Gospel and Epistle', '-': ''}
def draft(name, readings=False):
    """[(image, heading, 'SECTION:words' or song, page)], with the reading as a fifth part if readings"""
    out, image, head, reading = [], '', None, ''
    for l in lines(name):
        if l[0] == '[': image = l[1:-1]; image = int(image) if image.isdigit() else image
        elif l[0] == '@': head, reading = l[2:], ''
        elif readings and l in READING: reading = READING[l]
        elif l[0] == '>': out.append((image, head, 'SECTION:' + l[2:], ''))
        else:
            a, b = l.rsplit('|', 1); out.append((image, head, a.strip(), int(b) if b.strip() else ''))
        if readings and l[0] not in '[@' and l not in READING: out[-1] += (reading,)
    return out
class Namer:
    """names each song by its German original: own (what this list calls a German line, before what the earlier lists call it),
    glosses, the German register, the register's name in a note"""
    def __init__(self, glosses, register, own, lang='', note='German, by the hymnal\'s German register: "{}"'):
        self.g, self.reg, self.own, self.note, self.lang = [], german(register) if register else {}, own, note, lang
        for l in lines(glosses):
            p = [x.strip() for x in l.split('|')]; self.g.append((k(p[0]), p[1], p[2] if len(p) > 2 else ''))
        self.used, self.kind, self.known = set(), {}, {}     # known: a German line looked up once
        self.t = dict(LEX_FORCE={}, IDX={}, SAME={}, ORIG={}, LEX_NO=set(), GLOSS={}, LANG={}, PAGEKEY={})
    def song(self, line, page):
        """(gloss, German first line, or '=' and the title of a song of the book's own language)"""
        q = k(line); hits = [x for x in self.g if q.startswith(x[0])]
        if not hits: raise SystemExit(f'no gloss for {line!r} | {page}')
        x = max(hits, key=lambda x: len(x[0])); self.used.add(x[0])
        ger = x[2]
        if not ger:
            r = self.reg.get(page, [])
            if len(r) != 1: raise SystemExit(f'{line!r} | {page}: the German register has {r}')
            ger = r[0]
        return x[1], ger
    def name(self, line, page):
        """put the line's name into the tables of K.write; return the German first line, if it has one"""
        gloss, ger = self.song(line, page); t = self.t; printed = line
        if self.kind.get(line, (0, 0, ger))[2] != ger:     # the same words begin two songs, on two pages
            line = f'{line} | {page}'; t['PAGEKEY'][(printed, page)] = line
        t['GLOSS'][line] = gloss
        if ger[0] == '=':
            t['ORIG'][line] = ger[1:]; t['LANG'][line] = self.lang; self.kind[line] = ('own', ger[1:], ger); return ''
        kv = self.own.get(ger) or self.known.get(ger) or self.known.setdefault(ger, K.decide(ger))
        kind, v = kv[0], kv[1]
        if kind == 'own': kind, v = 'orig', ger
        self.kind[line] = (kind, v, ger)
        if kind == 'lex': t['LEX_FORCE'][line] = v
        elif kind == 'idx': t['IDX'][line] = v
        elif kind == 'same': t['SAME'][line] = v if isinstance(v, tuple) else (v, K.same_note(v) or K.why([kv[2]]))
        else: t['ORIG'][line] = v
        return ger
    def unused(self): return [x[0] for x in self.g if x[0] not in self.used]
    def show(self, pages):
        for line, (kind, v, ger) in sorted(self.kind.items(), key=lambda x: (pages.get(x[0]) or 0, x[0])): print(pages.get(line), '|', line, '|', self.t['GLOSS'][line], '|', ger, '|', kind, v)
def once(rows, notes, N, says='The list also names another version of the hymn, "{}" (p. {})'):
    """a hymn that a list names in two versions on one day is one row (of each reading): the first, with the second in its note"""
    out, first = [], {}
    for r in rows:
        image, head, line, page = r[:4]
        if not line.startswith('SECTION:'):
            kind = N.kind.get(f'{line} | {page}') or N.kind[line]; key = (head, str(kind[1][0] if isinstance(kind[1], tuple) else kind[1]), r[4])
            if key in first:
                notes[first[key]] = '. '.join(x for x in (says.format(line, page), notes.get(first[key])) if x); continue
            first[key] = (head, line)
        out.append(r)
    return out
