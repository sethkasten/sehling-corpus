# -*- coding: utf-8 -*-
"""Check sanctoral_calendars.xlsx against the entry files: every entry is there, and
the workbook's own totals agree with a separate count of the Attestation sheet."""
import collections, os, sys
from openpyxl import load_workbook
from entries_and_names import HERE, SOURCES, load_entries

wb = load_workbook(os.path.join(HERE, '..', 'sanctoral_calendars.xlsx'), data_only=True)
LABELS = ['Lutheran', 'Union', 'Anglican', 'Hussite']
bad = []

att = list(wb['Attestation'].iter_rows(min_row=2, values_only=True))
inbook, entered = collections.Counter(a[0] for a in att), collections.Counter(e['code'] for e in load_entries())
bad += [f'{c}: {inbook[c]} rows in the workbook, {n} entries' for c, n in entered.items() if inbook[c] < n]
bad += [f'{c}: in the entries but not in sources.txt' for c in entered if c not in SOURCES]
bad += [f'{c}: in sources.txt without an entry' for c in SOURCES if c not in entered]
bad += [f'{a[0]}: label {a[2]}' for a in att if a[2] != SOURCES[a[0]]['label']]

for sheet, kind, c0 in (('Figures', 'Figure', 6), ('Events', 'Event or group', 3)):
    want = collections.defaultdict(set)
    for a in att:
        if a[10] == kind and a[11] == 'Name or feast':
            want[a[9]].add((a[0], a[2]))
    for r in wb[sheet].iter_rows(min_row=6, values_only=True):
        have = r[c0:c0 + 5]
        if have[0] is None:
            sys.exit('The totals are not stored yet: open the workbook in Excel or LibreOffice and save it.')
        by = collections.Counter(l for _, l in want[r[0]])
        if have != tuple(by[l] for l in LABELS) + (len(want[r[0]]),):
            bad.append(f'{sheet}: {r[0]}: {have}, counted {dict(by)}')
errors = [f'{ws.title}!{c.coordinate} {c.value}' for ws in wb for row in ws.iter_rows() for c in row if isinstance(c.value, str) and c.value.startswith('#')]
bad += errors
print('\n'.join(bad) if bad else f'{len(att)} rows, {len(SOURCES)} sources: all totals agree')
sys.exit(bool(bad))
