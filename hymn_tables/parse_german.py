"""Mansfeld 1580: its songs by season, and its own list for each Sunday and
feast (Parts III and IV). Pfalz-Zweibrücken 1565 and Hohenlohe 1596, which this
once read too, are now lists keyed by the place in the service, written by
tools/registers/write_sehling_places.py."""
import re, sys
sys.path.insert(0, '/home/user/sehling-corpus/hymn_tables')
import extract

PROSE = re.compile(r'(wird bei uns|zweierlei|durch tegliche|jugent|fodert|ubung|gesangbüchlein|'
                   r'sol im anfange|Die vier Harzgrafschaften|verzeichnet ist|erheischunge|'
                   r'gehalten werden|prediget|monat|vesper zeit|abbrechen|geprediget|'
                   r'Textvorlage|Reinschrift|Konzept|Der hymnus|Der himnus|Oder$|'
                   r'siehe|vgl\.|Anm\.|^S\. \d|Schulmaister|schuelmeister|pfarrherr|'
                   r'Bedenken|frühere Ordnung|Fehlt|Wie Anm)', re.I)

def rows_mansfeld():
    SRC = 'Sehling 2, Grafschaft Mansfeld (Kirchenordnung), pp. 210-247'
    cit, vol, ps, pe, text = extract.load(1241)
    f = extract.flow(text)
    i = f.find('Ordnung gemeiner deutscher kirchen gesenge')
    seg = f[i: f.find('Zum andern, wird der catechismus bei uns sonderlich', i)]
    LAB = [
      (r'Im advent', 'Advent'),
      (r'Umb,? und nach weinachten, bis auf festum purificationis', 'Christmas to Purification'),
      (r'Auf purificationis', 'Purification of Mary (2 Feb)'),
      (r'In der fasten', 'Lent'),
      (r'In der marterwoche', 'Holy Week'),
      (r'Umb und nach ostern', 'Easter season'),
      (r'Umb,? und nach pfingsten', 'Pentecost season'),
      (r'Auf trinitatis', 'Trinity Sunday'),
    ]
    pat = re.compile('(' + '|'.join(p for p, _ in LAB) + r')\s*\.\s*', re.I)
    marks = list(pat.finditer(seg))
    out = []
    for k, m in enumerate(marks):
        occ = next(lab for p, lab in LAB if re.match(p, m.group(1), re.I))
        body = seg[m.end(): marks[k+1].start() if k+1 < len(marks) else len(seg)]
        for piece in re.split(r'\.\s*|\bOder\b\s*\.?\s*', body):
            t = extract.clean_title(piece).lstrip('*').strip()
            t = re.sub(r',?\s*J(?:\.\s*S\.?)?\s*$', '', t).strip()     # the sigla "J. S."
            if not t or len(t) < 8 or len(t) > 70 or PROSE.search(t): continue
            out.append((occ, t, SRC))
    # Part IV repeats five of Part I's hymns (Lent, the Purification, Trinity Sunday); once each
    from resolve import resolve
    have = {(o, resolve(t)[0]) for o, t, _ in out}
    return out + [r for r in rows_mansfeld_sundays(SRC) if (r[0], resolve(r[1])[0]) not in have]

# Parts III and IV: the hymn "in place of the sequence" on the apostles' days, and on each
# Sunday and feast. Christmas, Easter, Pentecost and Quasimodogeniti send the reader back to
# the season lists of Part I, which are not repeated here.
ORDINAL = {'dritte': 3, 'vierde': 4, 'fünfte': 5, 'sechste': 6, 'siebende': 7, 'achte': 8,
           'neunde': 9, 'zehende': 10, 'eilfte': 11, 'zwelfte': 12, 'dreizehende': 13,
           'vierzehende': 14, 'funfzehende': 15, 'sechzehende': 16, 'siebenzehende': 17,
           'achtzehende': 18, 'neunzehende': 19, 'zwanzigste': 20}
SUNDAY_PROSE = re.compile(r'^(, da man|Besi?ehe|Singet man|Dergleichen|Litanei|Hie sol|Hat gar|'
                          r'Item aus|Führ uns|Die drei letzten|Canticum|Herr Jesu Christ$)')

def rows_mansfeld_sundays(src):
    from parse_sunday import LENT, LENT_RE, entries, rows_from
    ls = extract.lines(1241, 'Ordnung der gesenge auf die aposteltage', 'Von gemeinen festen',
                       furniture=[r'\d+ Die vier Harzgrafschaften', r'\d+\. Kirchen-agenda für die prediger'])
    trin = lambda m: f"Trinity {ORDINAL.get(m.group(1) or m.group(2), m.group(1))}"
    labels = [
      (r'Ordnung der gesenge auf die aposteltage', 'Common of Apostles'),
      (r'IIII\.', None),
      (r'Aufs heilige Christfest\.', 'Epiphany 3'),    # "... until the third Sunday after Epiphany"
      (r'Do\. 4\. post Epiphan\.', 'Epiphany 4'), (r'Dom\. 5\. post Epiphan\.', 'Epiphany 5'),
      (r'Purificationis Mariae\.', 'Purification of Mary (2 Feb)'),
      (r'Am sontage? ' + LENT_RE + r'(?:, fastnachten)?\.', lambda m: LENT[m.group(1).lower()]),
      (r'Die fasten uber erstlich in gemein\.', 'Lent'),
      (r'Annunciationis\.', 'Annunciation (25 March)'),
      (r'Am heiligen osterfest\.|Am sontage Quasimodogeniti\.|Pfingsten\.|Nota\.', None),
      (r'Misericordias domini\.', 'Easter 2 (Misericordias Domini)'),
      (r'Jubilate\.', 'Easter 3 (Jubilate)'), (r'Cantate\.', 'Easter 4 (Cantate)'),
      (r'Vocem Iucunditatis\.', 'Easter 5 (Rogate/Vocem jucunditatis)'),
      (r'Ascensionis\.', 'Ascension'), (r'Exaudi\.', 'Sunday after Ascension (Exaudi)'),
      (r'Trinitatis\.', 'Trinity Sunday'),
      (r'Domin\. I\. post trinitatis\.', 'Trinity 1'),
      (r'Der ander sontag nach trinitatis\.', 'Trinity 2'),
      (r'(?:Der|Am) (\d+)\. sontag(?: nach trinitatis)?\.', trin),
      (r'Der ([a-zäöü]+) sontag\.|Der (siebenzehende)\.', trin),
      (r'Aufs fest Michaelis\.', 'St Michael (29 Sept)'),
    ]
    ents = [(occ, body.replace('Item darzu kan man nehmen das erste theil des gesanges:', ''))
            for occ, body in entries(ls, labels)]
    return rows_from(ents, src, SUNDAY_PROSE)

def parse_all():
    return rows_mansfeld()

if __name__ == '__main__':
    r = parse_all(); print(f'\n### MANSFELD: {len(r)} rows')
    for o, t, s in r[:16]: print(f'   {o:<46} | {t}')
