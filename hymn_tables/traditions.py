# -*- coding: utf-8 -*-
"""The church tradition of each witness of hymns.db. Every witness is Lutheran but those named in
NOT_LUTHERAN: the lists of the Church of England and the churches in communion with it ('Anglican') and of
the Moravian Church ('Moravian'), loaded for comparison and flagged so that they are not taken for
Lutheran ones. export_xlsx.py shows the flag (the Witnesses sheet's Tradition column, and a mark after
the witness's name in the by-day sheets and the Matrix), and appendix_8a.py counts no witness that is not
Lutheran, whatever its date.

    py hymn_tables/traditions.py      writes the flag of every witness into hymns.db (witness_traditions);
                                      run it last, after the merges
"""
import os, sqlite3

# witness (as in hymns.db's sources, before ' (via') -> its tradition
NOT_LUTHERAN = {
    'Heber, Hymns for the Weekly Church Service (1827)': 'Anglican',
    'Wordsworth, The Holy Year (1864)': 'Anglican',
    'Quebec, Psalms and Hymns (1834)': 'Anglican',
    'New Mitre Hymnal (1875)': 'Anglican',
    'Common Praise (1893)': 'Anglican',
    'English Hymnal (1906)': 'Anglican',
    'Layman, A Selection of Psalms and Hymns (1829)': 'Anglican',
    'Stretton, Church Hymns (1850)': 'Anglican',
    'Douglas, Notes on the New Hymnal (1921-22)': 'Anglican',
    'Lowrie, A Yearly Table of Hymns (1917)': 'Anglican',
    'Ken, Hymns for all the Festivals of the Year (1721)': 'Anglican',
    'Woodd, Select Psalms and Hymns, according to the Sundays and Holidays (1821)': 'Anglican',
    'The Hymnal 1940 (Episcopal Church)': 'Anglican',
    'Book of Common Praise (1938)': 'Anglican',
    'Songs of Praise (1931)': 'Anglican',
    'Wither, The Hymnes and Songs of the Church (1623)': 'Anglican',
    'Sarum Hymnal (1868)': 'Anglican',
    "The Parish-Clerk's Guide (1709)": 'Anglican',
    'Smart, Hymns for the Fasts and Festivals (1765)': 'Anglican',
    'Romaine, An Essay on Psalmody (1775)': 'Anglican',
    'Drummond and Miller, Select Portions of the New Version (1798)': 'Anglican',
    'Woodd, An Arrangement of Select Psalms and Hymns (1800)': 'Anglican',
    'Horne, A Manual of Parochial Psalmody (1829)': 'Anglican',
    'Rorison, Hymns Adapted to the Church Services (1860)': 'Anglican',
    'Cotterill, A Selection of Psalms and Hymns (1829)': 'Anglican',
    'Alford, Psalms and Hymns (1844)': 'Anglican',
    'Woodford, Hymns, arranged for the Sundays and Holy-days (1855)': 'Anglican',
    'A Church Hymn Book, by three clergymen (1855)': 'Anglican',
    'Darling, Hymns for the Church of England (1860)': 'Anglican',
    'Carlyle, A Manual of Psalmody (1861)': 'Anglican',
    'A Church Hymn Book, Toronto (1863)': 'Anglican',
    'Mercer, The Church Psalter and Hymn Book (1864)': 'Anglican',
    'Green, A Book of Church Hymns (1865)': 'Anglican',
    'Alford, The Year of Praise (1867)': 'Anglican',
    'The Hymnal Companion to the Book of Common Prayer (1877)': 'Anglican',
    'Westminster Abbey Hymn-Book (1883)': 'Anglican',
    'Book of Common Praise (1908)': 'Anglican',
    'Living Church Annual, Table of Hymns (1914)': 'Anglican',
    'The 1662 Book of Common Prayer: International Edition (2021)': 'Anglican',
}

def tradition(witness):
    """'Lutheran', 'Anglican' or 'Moravian'"""
    return NOT_LUTHERAN.get(witness, 'Lutheran')

def label(witness):
    """the witness's name, with its tradition after it when that is not Lutheran"""
    t = tradition(witness)
    return witness if t == 'Lutheran' else f'{witness} [{t}]'

def record(c):
    """(re)write witness_traditions: one row for every witness of hymn_prescriptions"""
    c.execute('CREATE TABLE IF NOT EXISTS witness_traditions ('
              'witness TEXT PRIMARY KEY, tradition TEXT NOT NULL)')
    c.execute('DELETE FROM witness_traditions')
    wits = {src.split(' (via')[0] for (src,) in c.execute('SELECT DISTINCT source FROM hymn_prescriptions')}
    missing = set(NOT_LUTHERAN) - wits
    if missing:
        raise SystemExit(f'traditions: no rows for {sorted(missing)}; run the merges first')
    c.executemany('INSERT INTO witness_traditions VALUES (?,?)', sorted((w, tradition(w)) for w in wits))
    return {t: sum(1 for w in wits if tradition(w) == t) for t in sorted({tradition(w) for w in wits})}

def main():
    db = sqlite3.connect(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'hymns.db'))
    counts = record(db.cursor())
    db.commit()
    db.close()
    print('witness_traditions:', ', '.join(f'{n} {t}' for t, n in counts.items()))

if __name__ == '__main__':
    main()
