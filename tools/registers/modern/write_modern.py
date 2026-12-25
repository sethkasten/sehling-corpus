# -*- coding: utf-8 -*-
"""Write the CSVs of eight Lutheran lists of the twentieth and twenty-first centuries from their drafts in this folder:

  Common_Service_Book_1918_Table.csv   Common Service Book of the Lutheran Church (Philadelphia, 1918), "IX. Table of Hymns
                                       for Sundays and Festivals of the Church Year"
  Ohio_1908_Gospels_and_Epistles.csv   Evangelical Lutheran Hymnal (Columbus: Lutheran Book Concern, 1908), "Hymns for the
                                       Epistles" and "Hymns for the Gospels"
  Swedish_1921_Evangeliebok.csv        Evangelier och epistlar ... (1921), in Den svenska psalmboken (1932 printing): the
                                       hymns after each High Mass text
  Swedish_1938_Handbook_Proposal.csv   SOU 1938:2, the handbook committee's proposal: entrance and gradual hymns
  ELH_Chief_Hymns.csv                  "Suggested Chief Hymns for ELH" (Bethany Lutheran College)
  LSB_Hymn_of_the_Day.csv              Lutheran Service Book's Hymn of the Day list, one-year and three-year (LCMS Worship)
  LCMS_2024-25_Hymn_Suggestions.csv    LCMS Worship's hymn suggestions for the one-year lectionary, 2024-25
  EKD_2018_Hymns_of_the_Week.csv       the hymns of the week and day of the Ordnung gottesdienstlicher Texte und Lieder (2018)

A hymn cited by the number of an English hymnal is named by that number's row in the Lutheran Hymn Index; the German and
Swedish ones by names_modern.txt and, after it, names_1800s_2.txt and names_1800s.txt (first line|kind|value|why|literal
English|probable, the kinds as in ../write_1800s.py). `python3.13 write_modern.py` writes all; with a name (csb ...) one."""
import difflib, os, re, sqlite3, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import write_1800s as W
import write_1800s_2                       # its names override those of write_1800s
K = W.K

def lines(name):
    return [l.rstrip('\n') for l in open(os.path.join(HERE, name), encoding='utf-8') if l.strip() and l[0] != '#']

for _l in lines('names_modern.txt'):
    _p = _l.split('|'); assert len(_p) == 6, _l
    t, k = _p[:2]; W.NAMES[t] = _p[1:]
    for d in (W.LF, W.IX, W.SM, W.OR, W.GL): d.pop(t, None)
    W.OWN.discard(t); W.PR.discard(t)
    if k == 'lex': W.LF[t] = _p[2]
    elif k == 'idx': W.IX[t] = _p[2]
    elif k == 'same': W.SM[t] = (_p[2], _p[3])
    elif k == 'orig': W.OR[t] = _p[2]
    else: assert k == 'own', _l; W.OWN.add(t)
    if _p[4]: W.GL[t] = _p[4]
    if _p[5]: W.PR.add(t)

# ---- hymns cited by the number of an English hymnal ------------------------------------------------------------------
_DB = sqlite3.connect(os.path.join(K.REPO, 'Hymnal Index', 'hymnal.db'))
TITLE = {}
TWO_ROWS = {('ELHal', '364'): 'TLH 569'}      # Gerhardt's hymn, which the index has on two rows: the one whose words these are
def number_row(code, n):
    """the hymnal number's reference, with the letter 'a' where the book sets the hymn to two tunes, and its index row"""
    if (code, n) in TWO_ROWS: return TWO_ROWS[code, n], K.index_titles.row(TWO_ROWS[code, n])
    m = re.fullmatch(r'(\d+)([a-z]?)', n)
    for s in ([m[2]] if m[2] else ['', 'a']):
        hs = {h for h, in _DB.execute("SELECT hymn_id FROM hymn_numbers WHERE hymnal_code = ? AND number = ? AND "
                                      "COALESCE(suffix, '') = ? AND is_page = 0", (code, int(m[1]), s))}
        if len(hs) == 1: return f'{code} {m[1]}{s}', hs.pop()
    raise SystemExit(f'{code} {n} is not on one row of the index')
def own_title(code, hid):
    t = _DB.execute('SELECT title FROM hymn_titles WHERE hymn_id = ? AND source = ?', (hid, code)).fetchone()
    return t[0].strip() if t else K.index_titles.title_of_row(hid)
def eng(code, n, printed, day, reading='', part='', page='', pdf='', line='', note='', number=None):
    r = dict.fromkeys(W.COLS, '')
    r.update(day_printed=printed, day=W.DAYS.get(day, day), reading=reading, part=part, number=number or n, page=page,
             pdf_page=pdf, original_language='English', confidence='certain')
    if (code, n) == ('LSB', '223'): r['lexicon'] = 'Te Deum laudamus'
    else:
        ref, hid = number_row(code, n); r['index_ref'] = ref; r['index_title'] = K.index_titles.title_of_row(hid)
        led = K.index_rows.hymn(hid)[0]
        if led: r['lexicon'] = led
        line = line or own_title(code, hid)
    r['first_line'] = r['literal_english'] = line.replace('’', "'")
    if note: r['note'] = note[:1].upper() + note[1:].rstrip('.') + '.'
    return r

def csb():
    out = []
    for l in lines('csb1918_draft.txt'):
        page, printed, day, ns = l.split('|'); have = {}; gs = ns.split(' / ')
        for g, x in enumerate(gs, 1):
            for y in x.split():
                a, _, b = y.partition('-')
                for n in range(int(a), int(b or a) + 1):
                    if n in have: continue            # a number that a range of the same day already has
                    have[n] = 1; note = []
                    if len(gs) > 1: note.append(f'group {g} of {len(gs)} of the day')
                    if b: note.append(f'one of the range "{y}"')
                    if printed in ('(Old Year)', '(New Year)'): note.append(f'under "{printed.strip("()")}"')
                    out.append(eng('CSB', str(n), printed, day, page=page, pdf=int(page) + 316, note='; '.join(note)))
    W.save('Common_Service_Book_1918_Table.csv', out)

def ohio():
    out = []
    for l in lines('ohio1908_draft.txt'):
        printed, day, ep, go = l.split('|')
        for rd, ns, page in ((W.E, ep, 103), (W.G, go, 104)):
            for n in ns.split():
                note = ''
                if n == '493*':
                    n, note = '493', ('printed "593", but the book has 516 hymns; read as 493, whose "eye that never '
                                      'sleeps" and "ear that never shuts" suit the Gospel of the deaf man (Mark 7:31-37)')
                out.append(eng('ELHal', n, printed, day, reading=rd, page=page, pdf=page + 510, note=note))
    W.save('Ohio_1908_Gospels_and_Epistles.csv', out)

def elh():
    W.save('ELH_Chief_Hymns.csv', [eng('ELH', n, printed, day, part='chief hymn', line=t) for printed, day, n, t in
                                   (l.split('|') for l in lines('elh_draft.txt'))])

def lsb():
    out = []
    for l in lines('lsb_draft.txt'):
        day, printed, part, years, n, title, note, pdf = l.split('|')
        if '/' in n: note = '; '.join(x for x in (note, f'given as {n}, the two tunes') if x)
        if n[-1] == '*': note = '; '.join(x for x in (note, 'not in the pew edition of the hymnal, but in its accompaniment book and Lutheran Service Builder') if x)
        out.append(eng('LSB', n.rstrip('*').split('/')[0], printed, day, part=part, pdf=pdf, line=title, number=n.rstrip('*'), note='; '.join(x for x in (years and f'series {years}', note) if x)))
    W.save('LSB_Hymn_of_the_Day.csv', out)

LCMS_DROP = {'N/A', 'Psalm 22', 'Litany', '319'}       # no hymn: "N/A", a psalm, the Litany, the Athanasian Creed
def lcms():
    out = []; dropped = 0
    for l in lines('lcms2024_draft.txt'):
        part, n, title, alt, pdf = l.split('|') if not l.startswith('@') else [''] * 5
        if n in LCMS_DROP: dropped += 1; continue
        note = []; code = 'LSB'; shown = n
        if n.endswith('*'):
            n = shown = n[:-1]; note.append("the list's asterisk: it differs from the hymn of the day of Lutheran Service Book, or that hymn stands elsewhere in the service")
        m = re.fullmatch(r'(TLH|LW) (\d+)', n)
        if m: code, n = m.groups()
        if '/' in n: n, note = n.split('/')[0], note + [f'given as {shown}, the two tunes']
        title = title.replace('Virgin- Born', 'Virgin-Born').replace(' (Nunc Dimittis)', '')
        m = re.search(r' \((sts\. .*?|or .*?)\)$', title)
        if m:
            title = title[:m.start()]; x = m[1]
            if x.startswith('sts'): x = 'stanzas ' + x[5:].replace('1, 25, 3', '1, 25 and 3')
            elif x == 'or 941': x = 'or LSB 941'
            note.append(x)
        if alt: note.append('given as a further choice ("' + alt + '")')
        out.append(eng(code, n, HEAD[0], HEAD[1], part=part, pdf=pdf, line=title.strip(), number=shown, note='; '.join(note)))
    print('not hymns, left out:', dropped)
    W.save('LCMS_2024-25_Hymn_Suggestions.csv', out)

def ekd():
    out = []
    for l in lines('ekd2018_draft.txt'):
        day, printed, k, n, fl, page = l.split('|')
        out.append(W.row(printed, day, '', f'{"first" if k == "1" else "second"} hymn', n, page, int(page) - 540, fl))
    W.save('EKD_2018_Hymns_of_the_Week.csv', out)

# ---- the two Swedish lists ---------------------------------------------------------------------------------------------
L19 = W.numbered('swedish1819_lines.txt')
O19 = {l.split('|')[0]: l.split('|')[1:] for l in W.lines('swedish1819_originals.txt')}
OPEN = dict(l.split('|', 1) for l in lines('swe_openings.txt'))
OPENS = {'518': 'Det går ett tyst och tåligt lamm', '520': 'O huvud, blodigt sårat', '530': 'Kom, Helge Ande!', '523': 'Vår blick mot helga berget går'}
LANG = {'Hell, morgonstjärna, mild och ren': 'German', 'Det går ett tyst och tåligt lamm': 'German', 'Ack, hjärtans ve': 'German',
        'O huvud, blodigt sårat': 'German', 'Välsignat är det hem förvisst': 'German', 'Nu upp och redo varen': 'German',
        'Är Gud i himlen för mig': 'German', 'Jag vet mig en sömn i Jesu namn': 'Norwegian', 'Du, för vars allmaktsord': 'English',
        'I dödens band låg Herren Krist': 'German', 'Helig, helig, helig, Herre Gud allsmäktig': 'English'}
NEW = {}
for _t in W.NAMES: NEW.setdefault(re.sub(r'\W', '', _t).lower(), _t)
def opening(n, printed):
    """the first line of no. n of Wallin's hymnal (1819) or of the New psalms (1921, from 501), as the names have it"""
    if n in L19: return L19[n]
    t = OPEN.get(n) or printed
    t = re.sub(r'^(?:\d )?[A-ZÅÄÖ]\w+\. ?[\d:, –-]+\. ', '', t); t = re.sub(r'\s*\(Dav\..*\)$', '', t).rstrip('.!') 
    t = NEW.get(re.sub(r'\W', '', t).lower()); assert t, (n, OPEN.get(n), printed)
    return t
def swe(printed_day, day, reading, part, number, page, pdf, n, fl, stanzas, note, new=''):
    """a row named by the hymn's opening; the list's own line stands in the note where it is not that opening"""
    def alike(a, b):          # the same line but for the old spelling (af/av, Lof/Lov, stjerna/stjärna)
        a, b = (re.sub(r'[^a-zåäö]', '', x.lower()) for x in (a, b)); k = min(len(a), len(b), 24)
        return difflib.SequenceMatcher(None, a[:k], b[:k]).ratio() > .74
    op = opening(n, fl) if n else new; notes = []
    if stanzas: notes.append(f'stanza{"s" if re.search("[-,]", stanzas) else ""} {stanzas}')
    if not alike(fl, op): notes.append(f'the list gives the line "{fl}"')
    r = W.row(printed_day, day, reading, part, number, page, pdf, op, '; '.join(notes + ([note] if note else [])), 'Swedish')
    lang, author, about = O19.get(n, ('', '', '')) if n and n in L19 else (LANG.get(op, ''), '', '')
    r['original_language'] = 'Latin' if r['lexicon'] in K.lexicon.LATIN_EN else lang or ('German' if r['lexicon'] and op in L19.values() else 'Swedish')
    return r

SERIES = {'Gospel': 'old Gospel', 'High Mass text I': 'new texts, first year', 'High Mass text II': 'new texts, second year', 'Passion text': 'Passion text, year of the old Gospel',
          'Passion text I': 'Passion text, first year', 'Passion text II': 'Passion text, second year'}
def swe1921():
    out = []
    for l in lines('swe1921_draft.txt'):
        day, printed, text, lesson, n, st, fl, page, alt = l.split('|'); note = ''
        if alt: note = f'a footnote\'s choice in place of no. {alt[4:]}: "Eller N. Ps. {n}"'
        if n == '528': n, note = '523', note + '; the number is a misprint for 523, which has this line (528 is "Gammal är kyrkan, Herrens hus")'
        r = swe(printed, day, 'Gospel' if re.match(r'(Matt|Mark|Luk|Joh)\.', lesson) else 'Epistle', SERIES[text], n, page, '', n, fl, st, note)
        r['lesson'] = lesson.rstrip('.'); out.append(r)
    W.save('Swedish_1921_Evangeliebok.csv', out, extra=('lesson',))
def swe1938():
    out = []
    for l in lines('swe1938_draft.txt'):
        day, printed, part, new, st, old, ost, fl, note, scan = l.split('|')
        n = old.split()[-1] if old else ''; num = new
        if old: note = '; '.join(x for x in (note, f'{"Wallin" if old[0] == "W" else "New psalms"} no. {n}' + (f', st. {ost}' if ost and ost != st else '')) if x)
        op = 'Helig, helig, helig, Herre Gud allsmäktig' if fl.startswith('Helig, helig, helig sjunga') else fl
        out.append(swe(printed, day, '', part, num, int(scan) - 11, scan, n, fl, st, note, op))
    W.save('Swedish_1938_Handbook_Proposal.csv', out)

ALL = {'csb': csb, 'ohio': ohio, 'elh': elh, 'lsb': lsb, 'lcms': lcms, 'ekd': ekd, 'swe1921': swe1921, 'swe1938': swe1938}
HEAD = ['', '']
_plain = lines
def lines(name):
    """the lines of a draft; the LCMS draft's '## day|heading|page' lines set HEAD as they pass"""
    if name != 'lcms2024_draft.txt':
        yield from _plain(name); return
    for l in open(os.path.join(HERE, name), encoding='utf-8'):
        l = l.rstrip('\n')
        if l.startswith('## '): day, printed, _ = l[3:].split('|'); HEAD[:] = [printed, day]
        elif l and l[0] != '#': yield l
if __name__ == '__main__':
    for k in sys.argv[1:] or ALL: ALL[k]()
