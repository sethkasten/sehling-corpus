#!/usr/bin/env python3
"""Extract the hymnals saved from Hymnary.org as page folders into one CSV each.

Usage: python3 extract_hymnary.py [CODE ...]   (default: every folder in HYMNARY_FOLDERS
                                                and TITLE_FOLDERS)

Each folder (ACS/, AH/, ... TCH/, then ELH/, ... CWP/, SSB70/, SSB03/, CBUELC/) holds
Hymnary.org's table of a hymnal's hymns, saved a page at a time as <CODE>1.html,
<CODE>2.html, ... (or <CODE>-1.html, ...; a table on one page as <CODE>.html) The
table gives each hymn's number, first line and tune; the CSV, <CODE>/<CODE>_index.csv
(<CODE>_index_hymnary_alphabetical.csv for TCH and SSB03, which take their numbers
from their own indexes: ALPHABETICAL), keeps them as printed there, in the book's
order:

  number      as Hymnary gives it: '20', '20a' (a text printed twice, with two
              tunes: 20a and 20b), '1A' (the CW Psalter's settings of a psalm:
              1A, 1B, ...), 'D1' (a doxology in the book's own doxology
              section), 'd1' (Hymnary's placeholder when it lacks the book's
              numbers: The Concordia Hymnal, the Salmebog of 1903)
  first_line  Hymnary's first line: a hymn in another language followed by its
              English one in parentheses ('Stille Nacht, heilige Nacht! (Silent
              night, holy night)'), or the reverse; variant readings in brackets
              ('From all that [who] dwell below the skies')
  tune        tune name; empty where Hymnary has none, '[...]' where it has only
              the tune's first line

ELW's 'Front matter' (p.1) and 'Psalms' (1, its psalter) aren't hymns and are
left out, and so are the Church Book's tunes printed apart (469a-472c). build_db.py reads the CSVs (HYMNARY_CSVS) and takes the variants apart.

A hymnal can have more hymns than Hymnary.org's table of it: SUPPLEMENTS names a CSV in its folder (number, first
line, tune, note) whose rows are added after the table's. The Church Book's are the 62 "Additional Hymns" (589-650)
of the enlarged book (copyright 1891), which Hymnary's table of the music edition of 1872 lacks, transcribed from the
scan of its printing of 1900 (CBUELC/Church_Book_for_the_Use_of_Evangelical_Lutheran_Congregations.pdf): the first
lines its index of first lines gives, and for the numbers that index lost in the scan, the hymn pages'.
"""
import csv
import re
import sys
from collections import Counter
from pathlib import Path

from lxml import html

HERE = Path(__file__).resolve().parent
# Hymnary.org's page folders, in the order they were added to the master index.
HYMNARY_FOLDERS = ("ACS", "AH", "ALH", "CSB", "ELHal", "ELW", "HCH", "HS91", "SBH", "THOS",
                   "TBW07", "TBW67", "CHPPPW", "CHL", "TCSSH", "TCH",
                   "ELH", "CW93", "CWS", "CW21", "LBW", "WOV", "CWP", "SSB70", "SSB03", "CBUELC")
# Hymnals whose Hymnary.org table lacks the book's numbers, listing the hymns in
# alphabetical order as d1, d2, ...: the numbers come from the book's own index
# (tch_index.csv, ssb03_index.csv), and the table is kept beside it for checking, as
# <CODE>_index_hymnary_alphabetical.csv (<CODE>_index.csv would be the same file as
# the book's index on a case-insensitive disk).
ALPHABETICAL = ("TCH", "SSB03")
# Hymnals whose Hymnary.org tables give titles only: the master index already has
# their numbers (TLH, LW, HS'98), so build_db.py takes each hymn's first line as its
# title in that book and links nothing by them.
TITLE_FOLDERS = ("TLH", "LW", "HS98")
NUMBER = re.compile(r"[A-Za-z]?\d+[A-Za-z]?")
SKIP = {("ELW", "p.1"), ("ELW", "1")}  # ELW's 'Front matter' and 'Psalms' (its psalter)
# The Church Book (1872, with music) prints more tunes for four hymns apart, on pp. 604-607,
# and Hymnary lists them under the hymns' numbers lettered, with no first line: 469a-c, ...
SKIP |= {("CBUELC", f"{n}{letter}") for n, letters in ((469, "abc"), (470, "abcde"), (471, "abc"), (472, "abc"))
         for letter in letters}


# hymns a hymnal has beyond Hymnary.org's table of it, from the book: {code: CSV in its folder}
SUPPLEMENTS = {"CBUELC": "cbuelc_supplement.csv"}


def page_number(path, code):
    return int(path.stem[len(code):].lstrip("-") or 1)  # 'TLH1', 'HS98-1', or 'CWS' (one page)


def read_folder(code):
    """[(number, first line, tune)] from the folder's pages, in page order."""
    folder = HERE / code
    pages = sorted(folder.glob(f"{code}*.html"), key=lambda p: page_number(p, code))
    if not pages:
        raise SystemExit(f"{folder}: no {code}N.html pages")
    numbers = [page_number(p, code) for p in pages]
    if numbers != list(range(1, len(pages) + 1)):
        raise SystemExit(f"{folder}: pages {numbers}, expected 1-{len(pages)}")
    out = []
    for path in pages:
        doc = html.fromstring(path.read_bytes().decode("utf-8"))
        for tr in doc.xpath('//tr[contains(@class, "result-row")]'):
            number, first_line, tune = (" ".join(td.text_content().split()) for td in tr.findall("td")[:3])
            if (code, number) in SKIP:
                continue
            if not NUMBER.fullmatch(number) or not first_line:
                raise SystemExit(f"{path.name}: unexpected row {number!r} {first_line!r}")
            out.append((number, first_line, tune))
    if code in SUPPLEMENTS:
        with open(folder / SUPPLEMENTS[code], newline="", encoding="utf-8") as f:
            out += [(r["number"], r["first_line"], r["tune"]) for r in csv.DictReader(f)]
    repeated = [n for n, c in Counter(n for n, _, _ in out).items() if c > 1]
    if repeated:
        raise SystemExit(f"{code}: numbers listed twice: {repeated}")
    return out


def main():
    codes = sys.argv[1:] or HYMNARY_FOLDERS + TITLE_FOLDERS
    for code in codes:
        rows = read_folder(code)
        name = f"{code}_index_hymnary_alphabetical.csv" if code in ALPHABETICAL else f"{code}_index.csv"
        target = HERE / code / name
        with open(target, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["number", "first_line", "tune"])
            w.writerows(rows)
        kinds = Counter("doxology" if n.startswith("D") else "placeholder" if n.startswith("d")
                        else "lettered" if n[-1].isalpha() else "hymn" for n, _, _ in rows)
        print(f"wrote {target.relative_to(HERE)}: {len(rows)} entries ({', '.join(f'{c} {k}' for k, c in kinds.items())})")


if __name__ == "__main__":
    main()
