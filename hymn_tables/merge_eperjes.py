# -*- coding: utf-8 -*-
"""Fold into hymns.db the songs that the Eperjes Gradual of 1635 names for the service of each Sunday and
feast, as transcribed in Eperjes_1635_Cantiones.csv. Run it after merge_ingemann.py.

The Graduale Ecclesiae Hungaricae Epperiensis is the manuscript gradual of the Hungarian Lutheran
congregation of Eperjes (Prešov), compiled by its cantor Dániel Banszki of Breznóbánya and finished on
9 October 1635. It is read here in Ilona Ferenczi's edition (Musicalia Danubiana 9, Budapest, 1988), whose
second volume prints the gradual in transcription ("Eperjes 1635.2.pdf"; the first, the study, is
"Eperjes (1635).pdf"). At the end of the liturgy of a Sunday or feast, after its antiphon and psalm, a rubric
"Cantiones" names the songs for the day by their first words, often after a psalm; the editor completes
the incipits in square brackets and gives the leaf where a song is written out in the manuscript ("f 374v").
These rubrics, on 48 days from the First Sunday in Advent to the 25th after Trinity, are loaded as one
witness; the psalms are not. So are the songs written out in the gradual's feast chapters (list "feast
chapter"): every item that the alphabetic index of the edition's first volume marks as a cantio ("C") and
whose number falls in the chapter of Advent (on 'Advent'), of Christmas and New Year ('Christmas season'), of
the Passion with the Lamentations ('Passiontide'), of the Resurrection ('Easter season'), of the Ascension
('Ascension') or of the Holy Spirit ('Pentecost'): 58 songs. The chapter of the Trinity has none.

Christmas, Good Friday, Easter, Ascension and Whitsunday have no rubric: their songs are written out in
sections of their own ("Seqvuntur Cantiones de Nativitate"). Quasimodogeniti's rubric says only "Cantiones
sint de Resurrectione Domini"; Misericordias Domini, Jubilate, Exaudi and the 21st, 26th and 27th Sundays
after Trinity have none. Palm Sunday is referred to the First Sunday in Advent ("Dominica Palmarum: vide
Dominicam 1 Adventus") and takes its songs. The 6th Sunday after Trinity has two lists side by side,
"Cantiones" and "Cantiones pro VI", both loaded; the 4th is headed "Dominica III" a second time.

Each row gives the incipit as the edition prints it, the song's title (one spelling for all its incipits)
and a literal English gloss; a song in both a rubric and a feast chapter has the rubric's title. Songs are
named by the lexicon where their stanzas, written out in the edition, are the original's ('certain':
Vom Himmel hoch, A solis ortus cardine, Puer natus in Bethlehem, Christus der uns selig macht, Christ lag in
Todesbanden; Ein feste Burg by its incipit) or where an incipit and a stanza agree ('probable': a second Vom
Himmel hoch, Da Jesus an dem Kreuze stund, Jesus Christus unser Heiland, Komm Heiliger Geist Herre Gott, Nun
bitten wir den Heiligen Geist), or as Bornemisza's postil of 1584 names the song of the same first line, whose
text his hymnal of 1582 gives ('probable': Vater unser im Himmelreich, "Mi Atyank ki vagy mennyekben"; Erbarm
dich mein, o Herre Gott, "Ur Jsten irgalmaz nékem"). The others, Hungarian songs and psalm paraphrases, keep
their own titles.
"""
import csv, os, sqlite3, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lexicon
from resolve import resolve
from merge_sources import provenance

LIST = 'Eperjes_1635_Cantiones.csv'
WITNESS = 'Eperjes Gradual (1635)'
VIA = "its Cantiones, ed. Ferenczi"
NAMED = ('certain', 'probable')

def entries():
    return list(csv.DictReader(open(os.path.join(HERE, LIST), encoding='utf-8')))

def source(e):
    return f'{WITNESS} (via {VIA}; item {e["seq"]}, p. {e["page"]}, PDF p. {e["pdf_page"]})'

_BY_SOURCE = {}
def _entry(src):
    if not _BY_SOURCE:
        for e in entries():
            _BY_SOURCE[source(e)] = e
    return _BY_SOURCE[src]

def canonical(src):
    """the lexicon's hymn of a row whose source is this list's, or None: export_xlsx.py then names it by
    its Hungarian title"""
    e = _entry(src)
    return e['lexicon'] if e['lexicon'] and e['confidence'] in NAMED else None

def check(es, known):
    names = {e[0] for e in lexicon.L} | set(lexicon.LATIN_EN)
    for e in es:
        where = f'merge_eperjes: item {e["seq"]} ({e["title"]})'
        if e['day'] not in known:
            raise SystemExit(f'{where}: no such day {e["day"]!r}')
        if not e['title'] or not e['literal_english']:
            raise SystemExit(f'{where}: no title or gloss')
        if e['lexicon'] and e['lexicon'] not in names:
            raise SystemExit(f'{where}: {e["lexicon"]!r} is not in the lexicon')
        if e['lexicon'] and e['confidence'] not in NAMED:
            raise SystemExit(f'{where}: an identification that is not certain or probable names the hymn')

def rows(known):
    es = entries()
    check(es, known)
    out = []
    for e in es:
        com = resolve(e['lexicon'])[2] if e['lexicon'] else None
        out.append((e['day'], e['title'], e['literal_english'], com, source(e)))
    return out, es

def main():
    db = sqlite3.connect(os.path.join(HERE, '..', 'hymns.db'))
    c = db.cursor()
    if c.execute('SELECT 1 FROM hymn_prescriptions WHERE source LIKE ?', (WITNESS + ' (via%',)).fetchone():
        raise SystemExit('merge_eperjes: hymns.db has these rows already; rebuild it first '
                         '(build_hymn_db.py and the merges before this one)')
    known = {o for (o,) in c.execute('SELECT DISTINCT occasion FROM hymn_prescriptions')}
    rs, loaded = rows(known)
    c.executemany('INSERT INTO hymn_prescriptions (occasion,original_title,literal_english,'
                  'common_english,source) VALUES (?,?,?,?,?)', rs)
    have = {t for (t,) in c.execute('SELECT canonical_title FROM hymns')}
    new = sorted({e['lexicon'] for e in loaded if e['lexicon'] and e['confidence'] in NAMED} - have)
    for t in new:
        canon, lit, com, _alt, ok = resolve(t)
        assert ok and canon == t, t
        c.execute('INSERT INTO hymns VALUES (?,?,?,?)', (t, lit, com, 'Latin' if t in lexicon.LATIN_EN else 'German'))
    c.executemany('INSERT INTO translation_candidates VALUES (?,?,?,?,?)', provenance(new))
    db.commit()
    print(f'{WITNESS:<40}: {len(rs)} on {len({r[0] for r in rs})} occasions, {len({e["title"] for e in loaded})} songs')
    print(f'  named by the lexicon  : {sorted({e["lexicon"] for e in loaded if e["lexicon"]})}')
    print(f'  hymns new to the db   : {len(new)}  {new}')
    print(f'  total rows now        : {c.execute("SELECT COUNT(*) FROM hymn_prescriptions").fetchone()[0]}')
    db.close()

if __name__ == '__main__':
    main()
