# -*- coding: utf-8 -*-
"""Link the versions of one hymn in hymns.db: the German, the Danish, the Swedish, the Polish and the English lines of it, and
its second spellings, under one name. Run it last, after chief_hymns.py; it can be run again.

It adds two columns to hymn_prescriptions,

    hymn            the hymn's name, the same for all its versions: "Hymn (comparable)" of hymns.xlsx
    english_title   its English title, where one is known (english_titles.py), as the workbook gives it

and the table hymn_matches (hymn, same_as, confidence, note), which is Hymn_Matches.csv: the hymns that are another hymn in another
language or spelling. original_title, literal_english and common_english stay as the list prints or names the hymn. The names
are those of export_xlsx.load(), so that the database and the workbook agree.

    python3.13 hymn_tables/hymn_links.py           writes the columns and the table
    python3.13 hymn_tables/hymn_links.py --check   compares them with the tables and changes nothing
"""
import csv, sqlite3, sys
import english_titles, export_xlsx

def main():
    names = {r['id']: (r['ident'], r['eng'] or None) for r in export_xlsx.load(whole=True)}
    with open(english_titles.MATCHES, encoding='utf-8', newline='') as f:
        matches = [(r['hymn'], r['same_as'], r['confidence'], r['note'] or None) for r in csv.DictReader(f)]
    db = sqlite3.connect(export_xlsx.DB); c = db.cursor()
    if '--check' in sys.argv:
        now = {i: (h, e) for i, h, e in c.execute('SELECT id, hymn, english_title FROM hymn_prescriptions')}
        wrong = [i for i in names if names[i] != now.get(i)]
        same = sorted(matches) == sorted(c.execute('SELECT hymn, same_as, confidence, note FROM hymn_matches'))
        print(f'{len(names) - len(wrong)} of {len(names)} rows agree; hymn_matches {"agrees" if same else "differs"}')
        sys.exit(bool(wrong) or not same or set(now) != set(names))
    have = {r[1] for r in c.execute('PRAGMA table_info(hymn_prescriptions)')}
    for col in ('hymn', 'english_title'):
        if col not in have: c.execute(f'ALTER TABLE hymn_prescriptions ADD COLUMN {col} TEXT')
    c.executemany('UPDATE hymn_prescriptions SET hymn = ?, english_title = ? WHERE id = ?', [(h, e, i) for i, (h, e) in names.items()])
    c.execute('DROP TABLE IF EXISTS hymn_matches')
    c.execute('CREATE TABLE hymn_matches (hymn TEXT PRIMARY KEY, same_as TEXT NOT NULL, confidence TEXT NOT NULL, note TEXT)')
    c.executemany('INSERT INTO hymn_matches VALUES (?, ?, ?, ?)', matches)
    c.execute('CREATE INDEX IF NOT EXISTS ix_presc_hymn ON hymn_prescriptions(hymn)')
    left = c.execute('SELECT COUNT(*) FROM hymn_prescriptions WHERE hymn IS NULL').fetchone()[0]
    if left: raise SystemExit(f'hymn_links: {left} rows have no name')
    db.commit()
    n, titled = c.execute('SELECT COUNT(DISTINCT hymn), COUNT(DISTINCT CASE WHEN english_title IS NOT NULL THEN hymn END) FROM hymn_prescriptions').fetchone()
    rows = c.execute('SELECT COUNT(*) FROM hymn_prescriptions WHERE english_title IS NOT NULL').fetchone()[0]
    print(f'{n} hymns, {titled} with an English title, on {len(names)} rows ({rows} with the title); {len(matches)} matches')
    db.close()

if __name__ == '__main__':
    main()
