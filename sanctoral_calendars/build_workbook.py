# -*- coding: utf-8 -*-
"""Build sanctoral_calendars.xlsx: the figures of the Reformation and after, and
their forerunners, on Lutheran, Union, Anglican and Hussite/Moravian calendars.

The totals are formulas. Excel and LibreOffice work them out when the file is
opened; check_workbook.py compares them with the entries once they are stored."""
import collections, os, re, sqlite3, sys
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L
from entries_and_names import HERE, SOURCES, attestations, lines, person, plain

OUT = os.path.join(HERE, '..', 'sanctoral_calendars.xlsx')
DB = os.path.join(HERE, '..', 'hymns.db')

LABELS = ['Lutheran', 'Union', 'Anglican', 'Hussite']
LIGHT = dict(zip(LABELS, (PatternFill('solid', fgColor=c) for c in ('DCE6F1', 'E6DFEC', 'E2EFDA', 'FCE4D6'))))
DARK = dict(zip(LABELS, (PatternFill('solid', fgColor=c) for c in ('2F5597', '7030A0', '548235', 'C55A11'))))
NAVY = PatternFill('solid', fgColor='1F3864')
CHURCH = {'L': 'Lutheran', 'R': 'Reformed', 'A': 'Anglican', 'C': 'Roman Catholic', 'O': 'Orthodox', 'M': 'Moravian / Unity of Brethren',
          'H': 'Hussite', 'W': 'Waldensian', 'K': 'Lollard or forerunner', 'E': 'Protestant, not classed', 'B': 'Baptist / Anabaptist',
          'Me': 'Methodist', 'Q': 'Quaker', 'X': 'Other or not classed', '': 'Other or not classed'}
CALENDARS = {'church calendar', 'church calendar with historical notes', 'church order', 'breviary', 'gradual', 'martyrology',
             "martyrs' calendar", 'daily texts', 'memorial days', 'parish calendar', 'passional', 'lives of the saints'}
ALMANACS = {'almanac', 'church almanac', 'historical calendar'}
MONTHS = 'January February March April May June July August September October November December'.split()
ROLES = [('martyr|märtyrer|mart\\.|mar\\.|burnt', 'martyr'), ('archbishop|bishop|bischof', 'bishop'), ('mission', 'missionary'),
         ('liederd|hymn|dichter|poet', 'hymn writer'), ('theolog|professor|prof\\.', 'theologian'),
         ('religious|nun|monk|abbess|prioress|monastic', 'monastic'), ('priest', 'priest'),
         ('pastor|pfarrer|präs|direktor|rev\\.', 'pastor'), ('artist|maler|sculptor', 'artist'), ('composer|musician|cantor', 'composer')]
# a list in hymns.db (where it counts as Lutheran) that the churches of the EKD share
UNION_HYMN_LISTS = {'EKD hymns of the week (2018)'}
WHOLE = '0;-0;"–"'


def font(**k):
    return Font(name='Arial', size=k.pop('size', 10), **k)


NOTE = font(color='7F7F7F', italic=True, size=9)
GREY = font(color='595959')


def group(kind):
    return 'Calendar' if kind in CALENDARS else 'Almanac' if kind in ALMANACS else 'Other'


def sort_year(code):
    return int(re.search(r'\d{4}', SOURCES[code]['sort']).group())


def day(d):
    m, x = d.split('-')
    return '' if m == '00' else f'{int(x)} {MONTHS[int(m) - 1]}'


def short_day(d):
    return 'no day' if d == '00-00' else d


def role(rows, given):
    text = ' '.join(a['piece'] for a in rows).lower()
    return given or next((r for p, r in ROLES if re.search(p, text)), '')


def era(died):
    m = re.search(r'\d{4}', died or '')
    if not m:
        return ''
    y = int(m.group())
    c = (y - 1) // 100 + 1
    return 'Before 1517' if y < 1517 else '21st century' if c == 21 else f'{c}th century'


def header(ws, row, names):
    for i, h in enumerate(names, 1):
        c = ws.cell(row, i, h)
        c.font, c.fill = font(bold=True, color='FFFFFF'), NAVY
        c.alignment = Alignment(wrap_text=True, vertical='center')


def widths(ws, ws_widths):
    for i, w in enumerate(ws_widths, 1):
        ws.column_dimensions[L(i)].width = w


def cells(rows):
    """{source: text of its cell}: named days first, days of historical notes marked h."""
    out = {}
    for s in {a['code'] for a in rows}:
        named = sorted({a['date'] for a in rows if a['code'] == s and not a['hist']})
        noted = sorted({a['date'] for a in rows if a['code'] == s and a['hist']} - set(named))
        t, h = ', '.join(map(short_day, named)), ', '.join(map(short_day, noted))
        if s == 'GRAD':
            t += f" ({sum(a['code'] == s for a in rows)} books)"
        out[s] = (f'{t} (h {h})' if h else t) if named else h + ' h'
    return out


def usual_day(rows):
    for hist in (False, True):
        c = collections.Counter(d for _, d in {(a['code'], a['date']) for a in rows if a['hist'] == hist} if d != '00-00')
        if c:
            return min(c, key=lambda d: (-c[d], d))
    return ''


def n_sources(rows):
    return -len({a['code'] for a in rows if not a['hist']}), -len({a['code'] for a in rows})


def matrix(ws, title, sub, lead, data, order):
    """A row for each person or event, a column for each source. lead = [(header, width)]; data = [(values, cells)].
    Returns the first and last data row and the column of the first count."""
    ws['A1'], ws['A2'] = title, sub
    ws['A1'].font, ws['A2'].font = font(bold=True, size=14), GREY
    n, top = len(lead), 5
    names = [h for h, _ in lead] + [f'{x} sources' for x in LABELS] + ['All sources', 'Of these, church calendars', 'Historical notes only']
    header(ws, top, names)
    c0 = len(names) + 1
    a, b = L(c0), L(c0 + len(order) - 1)
    for r, t in ((3, 'Label'), (4, 'Kind')):
        ws.cell(r, c0 - 1, t).font = font(bold=True)
    for i, s in enumerate(order):
        m, last = SOURCES[s], False
        for r, v in ((3, m['label']), (4, group(m['type'])), (top, m['short'])):
            last = r == top
            c = ws.cell(r, c0 + i, v)
            c.font = font(bold=last, color='FFFFFF' if last else '000000', size=9)
            c.fill = (DARK if last else LIGHT)[m['label']]
            c.alignment = Alignment(text_rotation=90 if last else 0, wrap_text=last, horizontal='center', vertical='bottom' if last else 'center')
        ws.column_dimensions[L(c0 + i)].width = 9.5
    ws.row_dimensions[top].height = 112
    widths(ws, [w for _, w in lead] + [10.5] * (c0 - 1 - n))
    k = len(LABELS)
    for r, (vals, cs) in enumerate(data, top + 1):
        for i, v in enumerate(vals, 1):
            c = ws.cell(r, i, v or None)
            c.font, c.alignment = font(bold=i == 1), Alignment(vertical='top', wrap_text=i == 1)
        rng = f'${a}{r}:${b}{r}'
        named = f'({rng}<>"")*(RIGHT({rng},1)<>"h")'
        for i, lab in enumerate(LABELS, n + 1):
            ws.cell(r, i, f'=SUMPRODUCT((${a}$3:${b}$3="{lab}")*{named})')
        ws.cell(r, n + k + 1, f'=SUM({L(n + 1)}{r}:{L(n + k)}{r})')
        ws.cell(r, n + k + 2, f'=SUMPRODUCT((${a}$4:${b}$4="Calendar")*{named})')
        ws.cell(r, n + k + 3, f'=COUNTIF({rng},"* h")')
        for i in range(n + 1, c0):
            c = ws.cell(r, i)
            c.font, c.number_format, c.alignment = font(bold=i == n + k + 1), WHOLE, Alignment(horizontal='center', vertical='top')
        for s, t in cs.items():
            c = ws.cell(r, c0 + order.index(s), t)
            c.alignment = Alignment(horizontal='center', vertical='top', wrap_text=True)
            if t.endswith(' h'):
                c.font = NOTE
            else:
                c.font, c.fill = font(size=9), LIGHT[SOURCES[s]['label']]
    end = top + len(data)
    ws.freeze_panes, ws.auto_filter.ref, ws.sheet_view.zoomScale = ws.cell(top + 1, 2), f'A{top}:{b}{end}', 90
    return top + 1, end, n + 1


def hymn_lists():
    """{list in hymns.db: (label, number of occasions, [its occasions that concern this search])}"""
    db = sqlite3.connect(f'file:{os.path.abspath(DB)}?mode=ro', uri=True)
    label = dict(db.execute('SELECT witness, tradition FROM witness_traditions'))
    names, occ, seen = sorted(label, key=len, reverse=True), collections.defaultdict(set), {}
    for o, s in db.execute('SELECT DISTINCT occasion, source FROM hymn_prescriptions'):
        if s not in seen:
            seen[s] = next(w for w in names if s.startswith(w))
        occ[seen[s]].add(o)
    return {w: ('Union' if w in UNION_HYMN_LISTS else label[w], len(occ[w]), occ[w]) for w in label}


HYMN_DAYS = [('Reformation (31 October)', r'^Reformation'), ('Augsburg Confession (25 June)', 'Augsburg Confession'),
             ('Jan Hus (6 July)', r'Hus \('), ('State days (30 January, 29 May, 5 November)', 'Gunpowder|Charles'),
             ("King's birthday and name day", "King's Birthday")]

ABOUT = [
    ('Sheets', None),
    ('Figures', 'One row per person, one column per source, with counts. Most attested first.'),
    ('Events', 'The same for events (Reformation Day, Augsburg Confession, state days, Moravian memorial days) and group days.'),
    ('Attestation', 'One row per entry: source, day, name as printed, person. Filter this one to sift.'),
    ('Sources', 'Title, link, how each source was read, and what to be careful about.'),
    ('Hymn index lists', 'All the lists in hymns.db, with the relevant days found.'),
    ('Not in the tables', 'Sources read with nothing to enter, and sources not seen.'),
    ('How to read it', None),
    ('Scope', 'Persons who died in 1517 or later, and the forerunners Waldo, Wyclif, the Lollards, Hus, Jerome of Prague and Savonarola. Other '
              "medieval figures are left out, even where a source has them. Goch, Wessel Gansfort, Wesel, Pico and Ursula Cotta are kept because "
              "almanacs list them for the Reformation's sake."),
    ('Labels', 'The label is that of the source, not of the person. "Hussite" covers Utraquist, Unity of Brethren and Moravian sources. "Own church" '
               "gives the person's own confession."),
    ('Union', 'Lists made for Lutheran, Reformed and United churches together: Piper 1856 and the Evangelischer Namenkalender. They have many '
              'Reformed and other names, and are not counted as Lutheran sources. Among the hymn lists, the EKD list of 2018 has this label too.'),
    ('Calendar or almanac', '"Of these, church calendars" leaves out almanacs, historical calendars, drafts, private lists, hymn lists and reports. '
                            'Almanacs often give a birthday or a day of death, not a feast.'),
    ('Historical notes', 'Names that stand only in a history column are marked "h" and are not counted in the source totals.'),
    ('Almanacs, what is left out', 'Statesmen, soldiers, scientists and secular poets; most foundings of synods and colleges.'),
    ('Misprints', 'Entered under the right day or name and not counted twice; the note says what is printed.'),
    ('Graduals', 'The 41 Czech graduals with the office of Hus count as one source on the Figures sheet and have their own rows on the '
                 'Attestation sheet.'),
    ('Repeated books', 'Books that share a calendar are counted separately, for example LSB and Treasury of Daily Prayer, or Lesser Feasts and '
                       'Fasts 2022 and 2024.'),
    ('Years and churches of persons', 'From the source where it prints them, otherwise added from general knowledge and not checked one by one. '
                                      'Blank where unknown.'),
    ('Joined names', 'Different spellings were joined by rule and read over. "Name as printed" lets you check any of them.'),
    ('Secondary sources', 'Calendars taken from Wikipedia or from studies are marked so on the Sources sheet. Check them in the book before '
                          'you cite them.')]


def main():
    rows = attestations()
    order = sorted(SOURCES, key=lambda c: (LABELS.index(SOURCES[c]['label']), sort_year(c), c))
    place = {s: i for i, s in enumerate(order)}
    figures, events = collections.defaultdict(list), collections.defaultdict(list)
    for a in rows:
        (figures if a['kind'] == 'figure' else events)[a['who']].append(a)
    about = {}
    for who, v in figures.items():
        died, church, given = person(who, v)
        about[who] = (died, CHURCH[church], role(v, given))

    wb = Workbook()
    intro = wb.active
    intro.title = 'Read me'

    # Figures and Events
    data = sorted(figures.items(), key=lambda x: (*n_sources(x[1]), plain(x[0].split()[-1]), x[0]))
    f0, f1, count = matrix(
        wb.create_sheet('Figures'), 'Figures of the Reformation and after, and their forerunners, by source',
        'Cells give the day as month-day. "h" = the source gives the person only in a historical note. Sorted by number of sources; use the '
        'filter arrows to sift.',
        [('Figure', 34), ('Died', 9), ('Era', 13), ('Own church', 25), ('Role', 14), ('Most common day', 10)],
        [([w, about[w][0], era(about[w][0]), about[w][1], about[w][2], usual_day(v)], cells(v)) for w, v in data], order)
    data = sorted(events.items(), key=lambda x: (*n_sources(x[1]), x[0]))
    matrix(wb.create_sheet('Events'), 'Events and group days, by source',
           'Same layout as the Figures sheet. Days of events only; persons stand on the Figures sheet.',
           [('Event or group day', 52), ('Class', 17), ('Most common day', 10)],
           [([w, 'Group of persons' if 'group day' in w.lower() else 'Event', usual_day(v)], cells(v)) for w, v in data], order)

    # Attestation
    ws = wb.create_sheet('Attestation')
    names = ['Source code', 'Source', 'Label', 'Church or country', 'Year', 'Sort year', 'Kind of source', 'Day', 'Date', 'Figure or event',
             'Class', 'How it stands', 'Name as printed', 'Died', 'Own church', 'Role', 'Note']
    header(ws, 1, names)
    for r, a in enumerate(sorted(rows, key=lambda a: (place[a['code']], a['date'], a['line'])), 2):
        m, title, year, sy = SOURCES[a['code']], None, None, sort_year(a['code'])
        if 'book' in a:
            title, year = a['book'], a['bookyear']
            sy = int((re.search(r'\d{4}', year) or re.search(r'\d{4}', str(sy))).group())
        fig = a['kind'] == 'figure'
        died, church, rl = about[a['who']] if fig else ('', '', '')
        for i, v in enumerate([a['code'], title or m['short'], m['label'], m['church'], year or m['year'], sy, m['type'], short_day(a['date']),
                               day(a['date']), a['who'], 'Figure' if fig else 'Event or group',
                               'Historical note' if a['hist'] else 'Name or feast', a['piece'], died, church, rl, a['note']], 1):
            ws.cell(r, i, v or None).font = font(size=9)
        ws.cell(r, 3).fill, ws.cell(r, 6).alignment = LIGHT[m['label']], Alignment(horizontal='center')
    an = len(rows) + 1
    widths(ws, [11, 24, 11, 30, 13, 9, 32, 8, 15, 42, 15, 15, 58, 10, 25, 16, 70])
    ws.freeze_panes, ws.auto_filter.ref = 'A2', f'A1:{L(len(names))}{an}'

    # Sources
    ws = wb.create_sheet('Sources')
    names = ['Source code', 'Column heading', 'Title', 'Label', 'Church or country', 'Year', 'Kind', 'Group', 'Figures entered', 'Events entered',
             'Historical notes', 'Link or place', 'How it was read', 'Note']
    header(ws, 1, names)
    col = lambda x: f'Attestation!${x}$2:${x}${an}'
    for r, s in enumerate(order, 2):
        m = SOURCES[s]
        for i, v in enumerate([s, m['short'], m['title'], m['label'], m['church'], m['year'], m['type'], group(m['type']),
                               f'=COUNTIFS({col("A")},A{r},{col("K")},"Figure",{col("L")},"Name or feast")',
                               f'=COUNTIFS({col("A")},A{r},{col("K")},"Event or group")',
                               f'=COUNTIFS({col("A")},A{r},{col("K")},"Figure",{col("L")},"Historical note")',
                               m['url'], m['how'], m['note']], 1):
            c = ws.cell(r, i, v or None)
            c.font, c.alignment = font(size=9), Alignment(wrap_text=True, vertical='top')
            if 9 <= i <= 11:
                c.number_format, c.alignment = WHOLE, Alignment(horizontal='center', vertical='top')
        ws.cell(r, 4).fill = LIGHT[m['label']]
        if m['url'].startswith('http'):
            ws.cell(r, 12).hyperlink, ws.cell(r, 12).font = m['url'], font(size=9, color='0563C1', underline='single')
    sn = len(order) + 1
    ws.cell(sn + 1, 2, 'Total').font = font(bold=True, size=9)
    for i in (9, 10, 11):
        c = ws.cell(sn + 1, i, f'=SUM({L(i)}2:{L(i)}{sn})')
        c.font, c.alignment, c.border = font(bold=True, size=9), Alignment(horizontal='center'), Border(top=Side(style='thin'))
    widths(ws, [11, 18, 46, 11, 26, 13, 20, 10, 10, 10, 10, 48, 36, 56])
    ws.row_dimensions[1].height, ws.freeze_panes, ws.auto_filter.ref = 30, 'C2', f'A1:{L(len(names))}{sn}'

    # Hymn index lists
    ws = wb.create_sheet('Hymn index lists')
    ws['A1'] = 'Every list in hymns.db, and the days in it that concern this search'
    ws['A2'] = 'x = the list gives hymns or psalms for that day. No list has any other figure of the Reformation or later.'
    ws['A1'].font, ws['A2'].font = font(bold=True, size=14), GREY
    header(ws, 4, ['Hymn list', 'Label', 'Occasions in the list'] + [a for a, _ in HYMN_DAYS] + ['Relevant days'])
    lists = sorted(hymn_lists().items(), key=lambda x: (LABELS.index(x[1][0]), x[0]))
    for r, (w, (lab, n, occ)) in enumerate(lists, 5):
        vals = [w, lab, n] + ['x' if any(re.search(p, o) for o in occ) else None for _, p in HYMN_DAYS] + [f'=COUNTIF(D{r}:H{r},"x")']
        for i, v in enumerate(vals, 1):
            c = ws.cell(r, i, v)
            c.font, c.alignment = font(size=9), Alignment(horizontal='left' if i < 3 else 'center')
        ws.cell(r, 2).fill, ws.cell(r, 9).number_format = LIGHT[lab], WHOLE
    hn = len(lists) + 4
    for r, lab in enumerate([x for x in LABELS if any(v[0] == x for _, v in lists)], hn + 1):
        vals = [f'{lab} lists with the day', None, f'=COUNTIF(B5:B{hn},"{lab}")']
        vals += [f'=COUNTIFS($B$5:$B${hn},"{lab}",{L(i)}$5:{L(i)}${hn},"x")' for i in range(4, 9)]
        for i, v in enumerate(vals, 1):
            c = ws.cell(r, i, v)
            c.font, c.number_format, c.alignment = font(bold=True, size=9), WHOLE, Alignment(horizontal='left' if i < 3 else 'center')
    widths(ws, [62, 11, 12, 14, 16, 10, 20, 14, 11])
    ws.row_dimensions[4].height, ws.freeze_panes, ws.auto_filter.ref = 54, 'B5', f'A4:I{hn}'

    # Not in the tables
    ws = wb.create_sheet('Not in the tables')
    header(ws, 1, ['Status', 'Label', 'Source', 'Note'])
    rest = [l.split('|') for l in lines('not_entered.txt')]
    for r, v in enumerate(rest, 2):
        for i, x in enumerate(v, 1):
            c = ws.cell(r, i, x or None)
            c.font, c.alignment = font(), Alignment(wrap_text=True, vertical='top')
        ws.cell(r, 2).fill = LIGHT[v[1]]
    widths(ws, [34, 11, 80, 62])
    ws.freeze_panes, ws.auto_filter.ref = 'A2', f'A1:D{len(rest) + 1}'

    # Read me
    ws, k = intro, len(LABELS)
    widths(ws, [30] + [13] * (k + 1) + [44])
    ws['A1'] = 'Reformation and later figures on sanctoral calendars'
    ws['A2'] = 'Lutheran, Union, Anglican and Hussite/Moravian calendars, church orders, breviaries and almanacs, 1416–2027'
    ws['A1'].font, ws['A2'].font = font(bold=True, size=16), GREY
    header(ws, 4, ['What is in the tables'] + LABELS + ['All'])
    src = lambda x: f'Sources!${x}$2:${x}${sn}'
    fig = lambda i: f'Figures!${L(count + i)}${f0}:${L(count + i)}${f1}'
    table = [('Sources', lambda i, l: f'=COUNTIF({src("D")},"{l}")'),
             ('of these, church calendars', lambda i, l: f'=COUNTIFS({src("D")},"{l}",{src("H")},"Calendar")'),
             ('of these, almanacs', lambda i, l: f'=COUNTIFS({src("D")},"{l}",{src("H")},"Almanac")'),
             ('Rows on the Attestation sheet', lambda i, l: f'=COUNTIF({col("C")},"{l}")'),
             ('Different figures named', lambda i, l: f'=COUNTIF({fig(i)},">0")')]
    for r, (t, fn) in enumerate(table, 5):
        ws.cell(r, 1, t).font = font()
        for i, l in enumerate(LABELS):
            ws.cell(r, i + 2, fn(i, l))
        # a person named under several labels counts once
        ws.cell(r, k + 2, f'=COUNTIF({fig(k)},">0")' if t.startswith('Different') else f'=SUM(B{r}:{L(k + 1)}{r})')
        for i in range(2, k + 3):
            c = ws.cell(r, i)
            c.font, c.number_format = font(bold=i == k + 2), '#,##0;-#,##0;"–"'
    for r in range(4, 5 + len(table)):
        for i in range(2, k + 3):
            ws.cell(r, i).alignment = Alignment(horizontal='center')
    r = 5 + len(table) + 1
    for a, b in ABOUT:
        c = ws.cell(r, 1, a)
        if b is None:
            r += 1
            c.value, c = None, ws.cell(r, 1, a)
            c.font = font(bold=True, size=12, color='1F3864')
        else:
            c.font, c.alignment = font(bold=True), Alignment(vertical='top', wrap_text=True)
            ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=k + 3)
            c = ws.cell(r, 2, b)
            c.font, c.alignment = font(), Alignment(wrap_text=True, vertical='top')
            ws.row_dimensions[r].height = 14 * max(1, -(-len(b) // 112), -(-len(a) // 28)) + 2
        r += 1
    ws.sheet_view.showGridLines = False

    for ws in wb.worksheets:
        ws.page_setup.orientation, ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 'landscape', 1, 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True
    wb.save(OUT)
    print(f'{os.path.relpath(OUT)}: {len(order)} sources, {len(figures)} figures, {len(events)} events and group days, {len(rows)} entries')


if __name__ == '__main__':
    sys.exit(main())
