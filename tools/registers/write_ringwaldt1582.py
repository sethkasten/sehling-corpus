# -*- coding: utf-8 -*-
"""Write hymn_tables/Ringwaldt_1582_Evangelia.csv, Bartholomaeus Ringwaldt's songs on the Gospels (1582), from
ringwaldt1582_draft.txt (its head says how a line is made).

pdf_page is the page of the whole scan, 1-557: the first of the repository's two PDFs has 1-279, and the page of the
second is pdf_page less 279. The book has no page numbers, no numbers on its songs and no index.

A song keeps its own first line, or its first two lines (original) where another song begins like it. Three of the
prayers are hymns of later books and are named as those: two by the Lutheran Hymn Index, one as the Hermannstadt hymnal
(1770) has it. `python3.13 write_ringwaldt1582.py`."""
import csv, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'hymn_tables'))
import index_titles

COLS = ['seq', 'day_printed', 'day', 'reading', 'part', 'number', 'page', 'pdf_page', 'first_line', 'tune',
        'literal_english', 'original', 'original_language', 'confidence', 'lexicon', 'index_ref', 'index_title', 'same_as',
        'note']
PART = {'G': 'Gospel song', 'P': 'prayer after the Gospel song', 'H': 'prayer, a hymn in later books',
        'A': 'admonition after the Gospel song', 'S': 'another song'}
DAYS = {'Christmas Day': 'Christmas', 'Easter Day': 'Easter', 'New Year / Circumcision': 'New Year (Circumcision)',
        'Purification (2 Feb)': 'Purification of Mary (2 Feb)', 'Annunciation (25 Mar)': 'Annunciation (25 March)',
        'Conversion of St Paul (25 Jan)': 'Conversion of St Paul (25 Jan)', 'Easter 2 (Misericordias)': 'Easter 2 (Misericordias Domini)'}
INDEX = {'O Heilger Geist du höchstes Gut': 'ELH 26', 'GOtt heilger Geist hilff vns mit grund': 'LSB 693'}
SAME = {'GOtt Vater der du deiner schar': 'Gott Vater, der du deiner Schaar'}
SAYS = {'GOtt Vater der du deiner schar': 'Named as the Hermannstadt hymnal (1770) names it, for the crops there too'}

def main():
    rows, head, day = [], None, None
    for l in open(os.path.join(HERE, 'ringwaldt1582_draft.txt'), encoding='utf-8'):
        l = l.rstrip('\n')
        if not l or l[0] == '#': continue
        if l[0] == '=':
            head, day = l[2:].split('|'); continue
        p = l.split('|'); p += [''] * (6 - len(p))
        scan, part, tune, line, gloss, note = p
        first, _, second = line.partition(' // ')
        r = dict.fromkeys(COLS, '')
        notes = [note.rstrip('.')] if note else []
        r.update(seq=len(rows) + 1, day_printed=head, day=DAYS.get(day, day), reading='Gospel' if part == 'G' else '',
                 part=PART[part], pdf_page=int(scan[1:]) + (280 if scan[0] == 'b' else 0), first_line=first, tune=tune,
                 literal_english=gloss, original_language='German')
        if second: r.update(original=f'{first} / {second}', confidence='certain')
        if first in INDEX:
            r.update(index_ref=INDEX[first], index_title=index_titles.title_of_row(index_titles.row(INDEX[first])), confidence='certain')
        if first in SAME: r.update(same_as=SAME[first], confidence='certain'); notes.append(SAYS[first])
        assert (part == 'H') == (first in INDEX or first in SAME), first
        r['note'] = '. '.join(notes) + '.' if notes else ''
        rows.append(r)
    with open(os.path.join(HERE, '..', '..', 'hymn_tables', 'Ringwaldt_1582_Evangelia.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, COLS, lineterminator='\n'); w.writeheader(); w.writerows(rows)
    import collections
    print(len(rows), 'rows on', len({r['day'] for r in rows}), 'days;', dict(collections.Counter(r['part'] for r in rows)))
    return rows

if __name__ == '__main__':
    main()
