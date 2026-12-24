"""regkit.py: the toolkit for a register of songs for the Sundays and feasts (rebuilt 23 Dec 2026 after the old
scratchpad was lost; it writes the CSVs the old write_register.py wrote, column for column).

write(csv_name, ROWS, DAYMAP, ...): ROWS entries are (canvas, heading as printed, first line | 'SECTION:words' |
'NOTE:words', page, reading[, number]). A SECTION (a part of the book the register names) gives no row: its words go into
the notes of its day's rows ("The register adds: ..."). A NOTE goes into the notes of the rows that follow it under the
same day and reading. Naming, by first line: LEX_FORCE (a lexicon title) > IDX (an index row: its id, or a hymnal number
such as 'LSB 354') > SAME ((the title of the same hymn in another list, why)) > ORIG (the full first line) > the lexicon
by resolve.resolve() (a fuzzy match only at 0.9 or more; never for a line in LEX_NO) > the line itself. GLOSS gives the
literal English of a line that the lexicon does not gloss. FIX[(heading, line)] = (right page, note) for a misprint;
ROWNOTE[(heading, line)] = note. NUMKEY[(line, number as printed)] = the key a row's naming and gloss go by, where one
printed line names two songs (by their numbers); LANG[key] = the language of the song's original, where it is not lang
(German by default).

kb(): every named row of the committed hymn tables, for suggest(): what earlier lists call a first line."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from regpaths import WORK, REPO
import csv, os, re, sys, glob, difflib, collections, sqlite3
sys.path.insert(0, os.path.join(REPO, 'hymn_tables'))
import resolve, lexicon, index_titles, index_rows
LEXLIT = {c: lit for c, pats, lit, com, alt in lexicon.L}
NAMES = set(LEXLIT) | set(lexicon.LATIN_EN)
LABELS = {'Nuernberg 1778 Register': 'Nürnberg hymnal (1778)', 'Frankfurt 1748 Register': 'Frankfurt am Main hymnal (1748)',
          'Schweinfurt 1717 Register': 'Schweinfurt hymnal (1717)', 'Noerdlingen 1746 Register': 'Nördlingen hymnal (1746)',
          'Hildburghausen 1761 Register': 'Hildburghausen hymnal (1761)', 'Schleusingen 1768 Register': 'Schleusingen hymnal (1768)',
          'Striegau 1749 Register': 'Striegau hymnal (1749)', 'Freylinghausen 1705 Register': 'Freylinghausen hymnal (1705)',
          'Coburg 1763 Register': 'Coburg hymnal (1763)', 'Altenburg 1760 Register': 'Altenburg hymnal (1760)',
          'Braunschweig 1754 Register': 'Braunschweig hymnal (1754)', 'Brieg 1763 Register': 'Brieg hymnal (1763)',
          'Silesia 1787 Register': 'Silesian hymnal (1787)', 'Tallinn 1721 Register': 'Tallinn hymnal (1721)', 'Courland 1796 Register': 'Courland hymnal (1796)',
          'Riga 1764 Register': 'Riga hymnal (1764)', 'Tartu 1783 Register': 'Tartu hymnal (1783)', 'Reval 1706 Register': 'Reval hymnal (1706)', 'Elberfeld 1898 Liedertafel': 'Elberfeld hymnal (1898)',
          'Norwegian Synod 1870 Psalmebog': 'Norwegian Synod Psalmebog (1870)', 'Reuss 1897 Verzeichnis': 'Reuß hymnal (1897)',
          'Goerlitz 1807 Anweisung': 'Görlitz hymnal (1807)', 'Magdeburg 1817 Register': 'Magdeburg hymnal (1817)',
          'Lueneburg 1800 Register': 'Lüneburg hymnal (1800)', 'Swedish 1819 Psalmbok Register': 'Swedish Psalmbok (1819)'}
ORD = {1: 'first', 2: 'second', 3: 'third', 4: 'fourth', 5: 'fifth', 6: 'sixth', 7: 'seventh', 8: 'eighth', 9: 'ninth',
       10: 'tenth', 11: 'eleventh', 12: 'twelfth', 13: 'thirteenth', 14: 'fourteenth', 15: 'fifteenth', 16: 'sixteenth',
       17: 'seventeenth', 18: 'eighteenth', 19: 'nineteenth', 20: 'twentieth'}
def relabel(s):
    for a, b in LABELS.items(): s = s.replace(a, b)
    return s

# ---- how the lexicon matched (resolve.resolve's own path) ------------------------------------------------------------
def how(raw):
    raw = resolve.preclean(raw)
    n, n2, nf = resolve.norm(raw), resolve.norm(raw.replace('ß', 'ss')), resolve.fold(raw)
    for c, pats, lit, com, alt in resolve._COMPILED:
        for p in pats:
            if p.search(n) or p.search(n2): return 'pattern'
    best = 0.0
    for c, pats, lit, com, alt in resolve._COMPILED:
        cn, cf = resolve.norm(c), resolve.fold(c)
        if len(n) >= 8 and (cn.startswith(n) or n.startswith(cn)): return 'prefix'
        if len(nf) >= 7 and (cf.startswith(nf) or nf.startswith(cf)): return 'prefix'
        best = max(best, difflib.SequenceMatcher(None, n, cn).ratio(), difflib.SequenceMatcher(None, nf, cf).ratio())
    return f'fuzzy {best:.2f}'
def lex(t):
    """the lexicon's title for t, unless only a fuzzy match under 0.9 finds it"""
    c, lit, com, alt, ok = resolve.resolve(t)
    if not ok or c not in NAMES: return None
    h = how(t)
    return None if h.startswith('fuzzy') and float(h.split()[1]) < 0.9 else c

# ---- the index ------------------------------------------------------------------------------------------------------
PREF = index_titles.PREF
_db = sqlite3.connect(index_titles.DB)
_order = {c: o for c, o in _db.execute('SELECT code, sort_order FROM hymnals')}
_REFS = None
def _kb_refs():
    """the hymnal number the committed lists already use for each index row"""
    global _REFS
    if _REFS is None:
        _REFS = {}
        for r in kb():
            if r['index_ref']:
                try: _REFS.setdefault(index_titles.row(r['index_ref']), r['index_ref'])
                except SystemExit: pass
    return _REFS
def ref_of(hid):
    if hid in _kb_refs(): return _kb_refs()[hid]
    nums = _db.execute('SELECT hymnal_code, number, suffix FROM hymn_numbers WHERE hymn_id = ? AND is_page = 0', (hid,)).fetchall()
    nums.sort(key=lambda x: (PREF.index(x[0]) if x[0] in PREF else len(PREF), _order.get(x[0], 999), x[1]))
    for code, num, suf in nums:
        ref = f'{code} {num}{suf}'
        try:
            if index_titles.row(ref) == hid: return ref
        except SystemExit: continue
    raise SystemExit(f'regkit: no hymnal number names index row {hid} alone')
_ORIGS = None
def originals():
    """[(hid, German or other original first line)] of the index"""
    global _ORIGS
    if _ORIGS is None:
        _ORIGS = []
        for hid, g, o in _db.execute('SELECT id, german_title, original_title FROM hymns'):
            for t in ' / '.join(x for x in (g, o) if x).split(' / '):
                if t.strip(): _ORIGS.append((hid, t.strip()))
    return _ORIGS

# ---- the committed lists --------------------------------------------------------------------------------------------
_KB = None
EXCLUDE = set()      # the list being written: never its own evidence
# the registers made with this kit, in the order written: each is named from the lists committed before it, so that
# rerunning an earlier writer gives its committed CSV unchanged
ORDER = ['Brieg_1763_Register', 'Silesia_1787_Register', 'Cithara_1737_Register', 'Swedish_1695_Psalms_of_the_Day',
         'Riga_1708_Handbook_Songs', 'Riga_1643_Register', 'Mancelius_1643_Register', 'Tallinn_1721_Register', 'Courland_1796_Register', 'Riga_1764_Register', 'Tartu_1783_Register', 'Reval_1706_Register',
         # the seven of write_1800s.py, whose names are kept in names_1800s.txt
         'Henkel_1812_Gesangbuch', 'Henkel_1838_Church_Hymn_Book', 'Danish_1855_High_Mass_Psalms', 'Loehe_1861_Episteln_Evangelien',
         'Ohio_1870_Pericope_Hymns', 'Altenhausen_1870_Village_Hymns', 'Kern_1885_Service_Hymns',
         # not written with this kit, but later than all of these
         'Ringwaldt_1582_Evangelia',
         # the six of write_1800s_2.py, whose names are kept in names_1800s_2.txt
         'Norwegian_Synod_1870_Psalmebog', 'Reuss_1897_Verzeichnis', 'Goerlitz_1807_Anweisung', 'Magdeburg_1817_Register',
         'Lueneburg_1800_Register', 'Swedish_1819_Psalmbok_Register']
def exclude_from(name):
    """leave out of the evidence the list being written and every register written after it"""
    EXCLUDE.update(ORDER[ORDER.index(name):])
def kb():
    global _KB
    if _KB is None:
        _KB = []
        for f in sorted(glob.glob(os.path.join(REPO, 'hymn_tables', '*.csv'))):
            if os.path.basename(f)[:-4] in EXCLUDE: continue
            try: rows = list(csv.DictReader(open(f, encoding='utf-8')))
            except Exception: continue
            if not rows or 'first_line' not in rows[0] or 'same_as' not in rows[0]: continue
            for r in rows:
                r['_list'] = os.path.basename(f)[:-4]; _KB.append(r)
    return _KB
def kind_of(r):
    return ('lex', r['lexicon']) if r.get('lexicon') else ('idx', r['index_ref']) if r.get('index_ref') else \
           ('same', r['same_as']) if r.get('same_as') else ('orig', r['original']) if r.get('original') else ('own', r['first_line'])
def _f(s): return resolve.fold(s or '')
_KBF = None
def _kbf():
    """the committed lists' rows, folded once: {first three letters: [(folded line, row)]}"""
    global _KBF
    if _KBF is None:
        _KBF = collections.defaultdict(list)
        for r in kb():
            for t in {r['first_line'], r.get('original', '')}:
                ft = _f(t)
                if len(ft) >= 8: _KBF[ft[:3]].append((ft, r))
    return _KBF
_OF = None
LOOSE = False   # set by a writer: punctuation is ignored in comparing lines, and lists naming one title vote together
def _g(s): return re.sub(r'\s+', ' ', re.sub(r'[^\w\s]', '', s)).strip()
def suggest(line, full=None, k=4):
    """what earlier lists and the index call a first line: [(how many rows, (kind, value), a gloss, lists)], [(hid, original)]"""
    global _OF
    q = _f(full or line); ql = _f(line)
    if LOOSE: q, ql = _g(q), _g(ql)
    out = collections.defaultdict(lambda: [0, collections.Counter(), set()])
    seen = set()
    for ft, r in _kbf().get(q[:3], []):
        if id(r) in seen: continue
        if LOOSE: ft = _g(ft)
        m = min(len(ft), len(q))
        if (m >= 10 and (ft.startswith(q[:m]) or q.startswith(ft[:m]))) or (len(ql) >= 10 and ft.startswith(ql)) or \
           (len(q) >= 10 and difflib.SequenceMatcher(None, ft[:len(q)], q).ratio() >= 0.9):
            seen.add(id(r)); kv = kind_of(r); o = out[kv]; o[0] += 1; o[1][r['literal_english']] += 1; o[2].add(r['_list'])
    res = sorted(((v[0], kv, v[1].most_common(1)[0][0] if v[1] else '', sorted(v[2])[:3]) for kv, v in out.items()), key=lambda x: -x[0])
    if _OF is None: _OF = [(hid, t, _f(t)) for hid, t in originals()]
    idx = [(hid, t) for hid, t, ft in _OF if min(len(ft), len(q)) >= 10 and (ft.startswith(q[:min(len(ft), len(q))]) or q.startswith(ft[:min(len(ft), len(q))]))]
    return res[:k], idx[:k]

# ---- naming and writing ---------------------------------------------------------------------------------------------
def name(fl, row, LF, LEX_NO, IX, SM, OR, GL, PROBABLE):
    """fill row's naming columns for first line fl; return a note on the naming or None"""
    conf = 'probable' if fl in PROBABLE else 'certain'
    def gloss(default=None):
        g = GL.get(fl, default)
        assert g, f'GLOSS: no literal English for {fl!r}'
        row['literal_english'] = g
    if fl in LF:
        c = LF[fl]; assert c in NAMES, f'{c!r} is not in the lexicon'
        row['lexicon'] = c; row['confidence'] = conf; gloss(LEXLIT.get(c) or lexicon.LATIN_EN.get(c, (None,))[0]); return None
    if fl in IX:
        v = IX[fl]; hid = v if isinstance(v, int) else index_titles.row(v); ref = v if isinstance(v, str) else ref_of(hid)
        row['index_ref'] = ref; row['index_title'] = index_titles.title_of_row(hid); row['confidence'] = conf
        led = index_rows.hymn(hid)[0]
        if led: row['lexicon'] = led
        gloss(LEXLIT.get(led) if led else None); return None
    if fl in SM:
        nm, why = SM[fl]; row['same_as'] = nm; row['confidence'] = conf; gloss(); return 'Named as ' + why
    if fl in OR:
        row['original'] = OR[fl]; row['confidence'] = conf; gloss(); return None
    c = None if fl in LEX_NO else lex(fl)
    if c:
        row['lexicon'] = c; row['confidence'] = conf; gloss(LEXLIT.get(c)); return None
    gloss(); return None

def write(csv_name, ROWS, DAYMAP, *, LEX_FORCE={}, LEX_NO=set(), IDX={}, SAME={}, ORIG={}, GLOSS={}, PROBABLE=set(), FIX={},
          NUMFIX={}, DAYNOTE={}, ROWNOTE={}, PAGEKEY={}, NUMKEY={}, LANG={}, lang='German', numcol='page',
          add_label='The register adds: ', repo=REPO):
    """PAGEKEY[(line, printed page)] = the key its naming and gloss go by, where one printed line names two songs"""
    cols = ['seq', 'day_printed', 'day', 'reading', 'number', 'folio', numcol, 'pdf_page', 'first_line', 'literal_english',
            'original', 'original_language', 'confidence', 'lexicon', 'index_ref', 'index_title', 'same_as', 'note']
    if numcol != 'page': cols.insert(cols.index(numcol) + 1, 'page')
    sections = collections.defaultdict(list)
    for c, head, fl, num, rd, *_ in ROWS:
        if fl.startswith('SECTION:'): sections[(head, rd)].append(fl[8:])
    out, notes_now = [], {}
    for c, head, fl, num, rd, *rest in ROWS:
        if fl.startswith('SECTION:'): continue
        if fl.startswith('NOTE:'): notes_now[(head, rd)] = fl[5:]; continue
        key = PAGEKEY.get((fl, num), fl)
        if rest and rest[0] != '' and (fl, int(rest[0])) in NUMKEY: key = NUMKEY[(fl, int(rest[0]))]
        row = dict.fromkeys(cols, '')
        row.update(seq=len(out) + 1, day_printed=head, day=DAYMAP[head], reading=rd, pdf_page=c, first_line=fl,
                   original_language=LANG.get(key, lang))
        if num != '': row[numcol] = int(num)
        if rest and rest[0] != '': row['number'] = int(rest[0])
        notes = []
        n2 = name(key, row, LEX_FORCE, LEX_NO, IDX, SAME, ORIG, GLOSS, PROBABLE)
        if (head, fl) in FIX and num != '' and int(num) != FIX[(head, fl)][0]:
            row[numcol], fixnote = FIX[(head, fl)]; notes.append(fixnote)
        if (head, fl) in NUMFIX and rest and int(rest[0]) != NUMFIX[(head, fl)][0]:
            row['number'], fixnote = NUMFIX[(head, fl)]; notes.append(fixnote)
        if notes_now.get((head, rd)): notes.append(notes_now[(head, rd)].rstrip('.'))
        if head in DAYNOTE: notes.append(DAYNOTE[head])
        if (head, fl) in ROWNOTE: notes.append(ROWNOTE[(head, fl)])
        sec = sections.get((head, rd), []) + (sections.get((head, ''), []) if rd else [])
        if sec: notes.append(add_label + '; '.join(f'"{s.rstrip(".")}"' for s in sec))
        if n2: notes.append(n2)
        row['note'] = relabel('. '.join(notes) + '.') if notes else ''
        out.append(row)
    path = os.path.join(repo, 'hymn_tables', csv_name)
    with open(path, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, cols); w.writeheader(); w.writerows(out)
    c = collections.Counter('lexicon' if r['lexicon'] else 'index' if r['index_ref'] else 'same_as' if r['same_as']
                            else 'original' if r['original'] else 'own' for r in out)
    heads = {r['day_printed'] for r in out}
    print(len(out), 'rows on', len({r['day'] for r in out}), 'days;', dict(c))
    print('headings with no row:', [h for h in dict.fromkeys(x[1] for x in ROWS) if h not in heads])
    return out

def check(csv_name, new_days=()):
    """merge_hymnals.check() on a CSV that is not yet in its LISTS; new_days are the days it brings into hymns.db"""
    sys.path.insert(0, os.path.join(REPO, 'hymn_tables'))
    import merge_hymnals as M
    con = sqlite3.connect(os.path.join(REPO, 'hymns.db'))
    known = {o for (o,) in con.execute('SELECT DISTINCT occasion FROM hymn_prescriptions')}
    es = M.entries(os.path.join(REPO, 'hymn_tables', csv_name))
    M.check(csv_name, es, known, set(new_days))
    print('check passed:', len(es), 'entries')

# ---- deciding a first line's name from the committed lists (the logic write_br1763.py first used) -------------------
_WITNESS = None
def witness_labels():
    """the hymns.db witness name of each committed list (merge_hymnals.LISTS, and the registers not yet merged)"""
    global _WITNESS
    if _WITNESS is None:
        import merge_hymnals as M
        _WITNESS = {path[:-4]: w for w, path, via, nd in M.LISTS}
        _WITNESS.update({k.replace(' ', '_'): v for k, v in LABELS.items()})
    return _WITNESS
def why(lists):
    for l in lists:
        if l in witness_labels(): return f'{witness_labels()[l]} names it so'
    return None
def same_note(title):
    """the reason ('... names it so') the committed lists give where they name a hymn by title"""
    c = collections.Counter()
    for r in kb():
        if r.get('same_as') == title:
            m = re.search(r'Named as (.+?)\.?$', r['note'] or '')
            if m: c[m.group(1)] += 1
    return c.most_common(1)[0][0] if c else None
def decide(t, LEX_FORCE={}, IDX={}, ORIG={}, LEX_NO=set()):
    """(kind, value, gloss) for first line t: the register's own tables first, then the lexicon, then what most of the
    committed lists that print the line call it"""
    if t in LEX_FORCE: c = LEX_FORCE[t]; return ('lex', c, LEXLIT.get(c))
    res, idx = suggest(t)
    g = next((g for n, kv, g, l in res if g), None)
    if t in IDX:
        v = IDX[t]; hid = v if isinstance(v, int) else index_titles.row(v)
        gi = next((gg for n, kv, gg, l in res if kv[0] == 'idx' and gg and index_titles.row(kv[1]) == hid), None)
        return ('idx', v, gi or g)
    if t in ORIG: return ('orig', ORIG[t], g)
    c = lex(t)
    if c and how(t) in ('pattern', 'prefix') and t not in LEX_NO: return ('lex', c, LEXLIT.get(c))
    if LOOSE:
        merged = {}
        for n, kv, gg, lists in res:
            if kv[0] in ('same', 'orig', 'own'):
                key = ('t', _g(_f(kv[1])))
                if key in merged:
                    m = merged[key]; best = m[1] if ['same', 'orig', 'own'].index(m[1][0]) <= ['same', 'orig', 'own'].index(kv[0]) else kv
                    merged[key] = (m[0] + n, best, m[2] or gg, sorted(set(m[3]) | set(lists)))
                else: merged[key] = (n, kv, gg, lists)
            else: merged[kv] = (n, kv, gg, lists)
        res = sorted(merged.values(), key=lambda x: -x[0])
    tot = sum(n for n, kv, gg, l in res)
    if res and res[0][0] >= 0.6 * tot:
        n, kv, gg, lists = res[0]
        if kv[0] == 'lex' and t not in LEX_NO: return ('lex', kv[1], LEXLIT.get(kv[1]) or gg)
        if kv[0] == 'idx': return ('idx', kv[1], gg)
        if kv[0] == 'same': return ('same', (kv[1], same_note(kv[1]) or why(lists)), gg)
        if kv[0] in ('orig', 'own') and why(lists): return ('same', (kv[1], why(lists)), gg)
    return ('own', None, g)
def unify(texts):
    """one printed form for the forms the OCR gave one line: the commonest, with capitals, commas and umlauts preferred"""
    key = lambda t: re.sub(r'[^a-z]', '', resolve.fold(t))
    groups = collections.defaultdict(collections.Counter)
    for t in texts: groups[key(t)][t] += 1
    rep = {}
    for c in groups.values():
        best = max(c, key=lambda t: (c[t], 'GOtt' in t or 'HErr' in t, t.count(','), any(x in t for x in 'äöüß'), len(t)))
        for t in c: rep[t] = best
    return rep
# ordinals past the table's end (a long song's stanzas)
_UNITS = ['', 'first', 'second', 'third', 'fourth', 'fifth', 'sixth', 'seventh', 'eighth', 'ninth']
for _n in range(21, 41):
    ORD.setdefault(_n, {2: 'twent', 3: 'thirt', 4: 'fort'}[_n // 10] + ('y-' + _UNITS[_n % 10] if _n % 10 else 'ieth'))
