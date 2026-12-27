# -*- coding: utf-8 -*-
"""One label to each day of hymns.db. The sources were read at different times, and some spell a day's label
otherwise than the rest ("Quinquagesima (Esto mihi)" beside "Quinquagesima (Estomihi)"), so that the workbook
gave such a day two rows and divided its witnesses between them. SPELLINGS turns every other spelling into the
day's own. It takes only labels that name one and the same day: a season ("Lent"), a service of a day
("Christmas (Dawn)"), two days under one heading ("Septuagesima & Sexagesima") and the saint whose day is the
second of Christmas keep labels of their own.

    py hymn_tables/day_labels.py      changes the labels in hymns.db; run it after the merges
"""
import os, re, sqlite3

SPELLINGS = {
    'St Laurence (10 Aug)': 'St Lawrence (10 Aug)',
    'Christmas Day': 'Christmas',
    'Christmas 1': 'Sunday after Christmas',        # the modern lists' names for the two Sundays
    'Christmas 2': 'Sunday after New Year',
    "New Year's Eve": "New Year's Eve (31 Dec)",
    'Holy Innocents': 'Holy Innocents (28 Dec)',
    'Quinquagesima': 'Quinquagesima (Estomihi)',
    'Quinquagesima (Esto mihi)': 'Quinquagesima (Estomihi)',
    'Lent 4 (Mid-Lent / Laetare)': 'Lent 4 (Laetare)',
    'Easter 5 (Rogate/Vocem jucunditatis)': 'Easter 5 (Rogate)',
    'Body and Blood of Christ': 'Corpus Christi',
    'Trinity xxiiii': 'Trinity 24',
    'Easter, Wednesday': 'Easter Wednesday',        # Hof's weekday sermon of Easter week
    'Pentecost, Wednesday': 'Pentecost Wednesday',
    'St Michael (29 September)': 'St Michael (29 Sept)',
}

def main():
    db = sqlite3.connect(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'hymns.db'))
    c = db.cursor()
    for table in ('hymn_prescriptions', 'editorial_assignments'):
        for other, label in SPELLINGS.items():
            c.execute(f'UPDATE {table} SET occasion = ? WHERE occasion = ?', (label, other))
            if c.rowcount: print(f'  {c.rowcount:>3} rows of {table}: {other} -> {label}')
    # two labels that differ only in case or points would be two spellings of one day
    seen = {}
    for (o,) in c.execute('SELECT DISTINCT occasion FROM hymn_prescriptions').fetchall():
        k = re.sub(r'[^\w&-]+', ' ', o.lower()).strip()
        if k in seen: raise SystemExit(f'day_labels: {o!r} and {seen[k]!r} are one day')
        seen[k] = o
    db.commit()
    print(f'{len(seen)} day labels')

if __name__ == '__main__':
    main()
