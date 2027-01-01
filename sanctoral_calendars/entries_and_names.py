# -*- coding: utf-8 -*-
"""Read the calendar entries and give every printed name its person.

entries/CODE.txt holds what one source prints, a line for each name:
    MM-DD|name as printed|flag|note
flag: nothing = a name or feast, "event" = an event or group day, "H" = the name
stands only in a historical note. 00-00 = the source names no day.
"""
import collections, glob, os, re, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
FLAGS = {'', 'event', 'H', 'event H', 'H event', 'skip'}


def lines(name):
    """The lines of a table in this folder, without comments and blank lines."""
    with open(os.path.join(HERE, name), encoding='utf8') as fh:
        return [l.rstrip('\n') for l in fh if l.strip() and not l.startswith('#')]


def load_entries():
    out = []
    for path in sorted(glob.glob(os.path.join(HERE, 'entries', '*.txt'))):
        code = os.path.basename(path)[:-4]
        for n, l in enumerate(open(path, encoding='utf8'), 1):
            l = l.rstrip('\n')
            if not l.strip() or l.startswith('#'):
                continue
            p = l.split('|')
            flag = p[2].strip() if len(p) > 2 else ''
            note = [x.strip() for x in p[3:] if x.strip()]
            if flag not in FLAGS:                       # a note put in the flag's place
                note.insert(0, flag); flag = ''
            if flag == 'skip':
                continue
            if not re.fullmatch(r'\d\d-\d\d', p[0].strip()):
                raise SystemExit(f'bad date: {path}:{n}: {l[:80]}')
            out.append(dict(code=code, line=n, date=p[0].strip(), name=p[1].strip(),
                            event='event' in flag, hist='H' in flag.split(), note='; '.join(note)))
    for l in lines('graduals.txt'):
        state, title, year = l.split('|')
        out.append(dict(code='GRAD', line=0, date='07-06', name='Jan Hus', event=False, hist=False,
                        book=title, bookyear=year,
                        note='the feast is in the book' if state == '1' else
                        'the office was torn out by the censors; the study is certain that it was there'))
    return out


# ---------------------------------------------------------------- names
def plain(s):
    """Letters without accents."""
    for a, b in (('ß', 'ss'), ('ø', 'o'), ('Ø', 'O'), ('æ', 'ae'), ('œ', 'oe'), ('ł', 'l'), ('đ', 'd')):
        s = s.replace(a, b)
    return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')


ZERO_WIDTH = re.compile('[\u200b\u200c\u200d\ufeff]')


def search_form(s):
    s = plain(ZERO_WIDTH.sub('', s)).lower().replace('’', "'").replace('[', '').replace(']', '')
    return re.sub(r'\s+', ' ', re.sub(r'\.(?=[a-z(])', '. ', s)).strip()


PERSONS = []
for _l in lines('persons.txt'):
    _n, _d, _c, _r, _x = _l.split('|', 4)
    PERSONS.append((_n, _d, _c, _r, re.compile(r'(?:(?<=^)|(?<=[^a-z]))(?:' + _x + r')(?![a-z])')))
INFO = {p[0]: p[1:4] for p in PERSONS if '+' not in p[0]}          # name: died, own church, role


def match(name):
    """The persons named in a printed entry, in the order of the text."""
    s, out = search_form(name), []
    for names, _, _, _, rx in PERSONS:
        m = rx.search(s)
        if m and m.group(0).strip():
            out += [(m.start() + k, x) for k, x in enumerate(names.split('+'))]
            s = s[:m.start()] + '~' * (m.end() - m.start()) + s[m.end():]
    return [n for _, n in sorted(out)]


BY_PRINTED = {}
for _l in lines('persons_by_printed_name.txt'):
    _v = _l.split('|'); BY_PRINTED[_v[0]] = (_v + [''] * 5)[1:5]
INFO2 = {v[0]: tuple(v[1:4]) for v in BY_PRINTED.values()}
OWN_CHURCH = {n: l.split(': ', 1)[0] for l in lines('persons_own_church.txt') for n in l.split(': ', 1)[1].split('; ')}

TITLES = (r"(?:Dr|Rev|Prof|Pf|Pfr|Pfarrer|Pastor|Abt|Bp|Bischof|Bishop|Bl|Bls|St|SS|Kurf|Kurfürst|König|Präs|Pres|Syr|Sir"
          r"|Missionar|Miss|Cand|Br|Brother)")
ROLE_AFTER = (r"\s+(?:u\s+)?(?:um\s+)?(?:\d{4},?\s*)?(?:Zeug(?:e|in|en)|Theologen?|Dichter(?:in)?|Märtyrer(?:in)?|Bischof"
              r"|Regent(?:in)?|Künstler|Ordensmann|Quäker|Kantor|Ehefrau)\b.*$")


def printed_name(p, code):
    """A printed entry without titles, dates and descriptions, for persons not in persons.txt."""
    n = re.sub(r'\([^)]*\)', '', re.sub(r'\[|\]', '', p))
    if code != 'PIP56':
        n = re.split(r',\s', n)[0]
    n = re.split(r'\s*[†*]\s*\d|\s*[†*]\s*$|\s+geb\.|\s+died|\s+b\.\s*\d|\s+d\.\s*\d', n)[0]
    n = re.sub(ROLE_AFTER, '', re.sub(r'^[†*]\s*', '', n))
    n = re.sub(r'\.(?=[^\W\d_]{2})', '. ', re.sub(r'[\s,]*\d{4}\.?$', '', n))
    while re.match(r'^' + TITLES + r'\.?\s+\S', n):
        n = re.sub(r'^' + TITLES + r'\.?\s+', '', n)
    n = re.sub(r'^(Lehrer|Inspektor|Miss\.-Insp\.|The|Commemoration of)\s+', '', re.sub(r'\s+u(\s+um)?$', '', n))
    return n.strip() if re.search(r'(Jr|S)\.$', n) else re.sub(r'\s+', ' ', n).strip(' ,;:–-').rstrip('.')


YEAR_IS_DEATH = {'EVNK', 'LFF22', 'LFF24', 'TEC79', 'CW00', 'ACNA19', 'SCO23', 'NZ89', 'CAN62', 'BAS85', 'SACH', 'WAL',
                 'AUS95', 'FOXE', 'KOR', 'IRE04', 'LCA17', 'GC99'}


def printed_death(p, code):
    m = re.search(r'(?:†|gest\.|\bd\.|died|mar\.|martyr,|martir,|mart\.|burnt,|ermordet,?|\bm\.)\s*(?:c\. )?(1\d{3}|20\d\d)', p)
    if m:
        return m.group(1)
    if re.search(r'(\*|geb\.|\bb\.|born|consecrated|ordained)\s*', p):
        return ''
    y = re.findall(r'(?<!\d)(1[2-9]\d\d|20[01]\d)(?!\d)', p) if code in YEAR_IS_DEATH else []
    return y[-1] if y else ''


# ---------------------------------------------------------------- events
_ev = [(a, re.compile(b)) for a, b in (l.split('|', 1) for l in lines('events.txt'))]
EVENTS = _ev[3:] + _ev[:3]


def event_name(s):
    t = search_form(s)
    if re.search("b'k conc|konkordienb", t):            # printed together with the Augsburg Confession
        return 'Book of Concord (1580)'
    return next((a for a, rx in EVENTS if rx.search(t)), None)


# dated notes on a person's life that give no day to the person
LIFE_NOTE = re.compile(r"lands,|arr\. |arrived|\bar\. |zieht|tritt|tauft|Ankunft|n\. Bethel|nach Afrika|with Indians|Spener ord|"
                       r"Miss\. founded|wird luth|w\. Doktor|begibt sich|Elf Missionare|First nat|landet in|Goetwasser|for India|"
                       r"escapes|First missionaries|first missionaries")
CONSECRATIONS = (('Seabury', 'Samuel Seabury'), ('Inglis', 'Charles Inglis'), ('Barbara', 'Barbara Clementine Harris'))


def attestations():
    """One dict for each person or event in each entry: the entry + who, kind, piece, died."""
    out = []
    for r in load_entries():
        text = ZERO_WIDTH.sub('', r['name'])

        def add(who, kind, piece, died=''):
            out.append(dict(r, who=who, kind=kind, piece=piece, died=died))
        own = lambda n: re.sub(r'^[†*\[]+|\]$', '', n).strip()
        if r['event']:
            bishop = next((n for k, n in CONSECRATIONS if k in text), None)
            if bishop:
                add(bishop, 'figure', text)
                out[-1]['note'] = '; '.join(x for x in (r['note'], 'kept on the day of the consecration') if x)
                continue
            pieces = text.split('; '); names = [event_name(p) for p in pieces]
            if len(pieces) > 1 and len(set(names)) == len(pieces) and None not in names:
                for p, n in zip(pieces, names):
                    add(n, 'event', p)
            else:
                add(event_name(text) or next((n for n in names if n), None) or own(text), 'event', text)
            continue
        for p in re.split(r'; ' if r['code'] == 'FOXE' else r'; (?=[A-ZÄÖÜÓ†*\[0-9"])', text):
            if LIFE_NOTE.search(p):
                e = event_name(p)
                add(e if e and e.startswith('Mühl') else own(p), 'event', p)
                continue
            who = match(re.sub(r'\((?:died |c\. |†)?\d[^)]*\)', '', p))
            for n in who:
                add(n, 'event' if 'group day' in n else 'figure', p)
            if not who:
                n = printed_name(p, r['code'])
                add(BY_PRINTED[n][0] if n in BY_PRINTED else n, 'figure', p, printed_death(p, r['code']))
    return out


# ---------------------------------------------------------------- persons
FIELDS = 'code short title label church year sort type url how note'.split()
SOURCES = {v[0]: dict(zip(FIELDS, v)) for v in (l.split('|') for l in lines('sources.txt'))}
ANGLICAN = {c for c, m in SOURCES.items() if m['label'] == 'Anglican'}
# American and other Lutheran lists whose otherwise unknown names are taken to be Lutherans
LUTHERAN = {'AK52', 'WK08', 'WK47', 'GC99', 'GS16', 'SACH', 'PROP', 'ANN', 'LCA17', 'ELCA', 'ELWW', 'INGR', 'BLOG13', 'BRO59', 'CUC'}


def person(name, rows):
    """died, own church (code), role"""
    if name in INFO:
        return INFO[name]
    if name in INFO2:
        return INFO2[name]
    years = [a['died'] for a in rows if a['died']]
    died = collections.Counter(years).most_common(1)[0][0] if years else ''
    codes = {a['code'] for a in rows}
    if codes == {'FOXE'}:
        return died, 'K' if died and int(died) < 1517 else 'E', 'confessor' if 'conf' in rows[0]['piece'].lower() else 'martyr'
    church = OWN_CHURCH.get(name) or ('A' if codes & ANGLICAN else 'L' if codes & LUTHERAN else '')
    return died, church, ''
