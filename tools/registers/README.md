# The register toolkit

Scripts that turn an 18th-century hymnal's register of songs for the Sundays and feasts into a CSV in
`hymn_tables/`, named the way the committed lists name their hymns. Rebuilt on 23 December 2026, after the earlier
toolkit was lost with a cloud container; it writes the same columns as the CSVs made before it.

## Where things live

- The scripts live here. `regpaths.py` finds the repository (two folders up) and the work folder.
- The **work folder** holds the downloaded scans and the drafts, one subfolder for each book (`br1763/`, `sl1787/`, …).
  It comes from the environment variable `REGWORK`. Keep it in the session's scratchpad: downloads are untrusted data,
  so they never sit beside the scripts. Run any script that reads them with `python3 -I`.

## The shared tools

| Script | What it does |
|---|---|
| `regkit.py` | Naming and writing. `write()` writes a register's CSV from its rows; its `NUMKEY` names rows by song number, where one printed line stands for different songs, and `LANG` gives the language of a song's original (German unless given). `suggest()` reports what the committed lists, and the Lutheran Hymn Index, call a first line, and `decide()` turns that into a name. `check()` runs `merge_hymnals.check()` on a CSV not yet in its `LISTS`. A writer calls `exclude_from('<its CSV>')`, which leaves out the list being written and every register written after it (`ORDER`), so it never cites itself and an earlier writer still reproduces its CSV. `LOOSE` (Silesia on) ignores punctuation when it compares lines, and lets the lists that name one title vote together. |
| `deskew_lib.py` | Reads a two-column MDZ hOCR page: finds the skew, splits the columns at the gutter, and groups the words into lines. With `numcol`, a register's right-aligned page numbers place the gutter. |
| `mdz_save.py` | Saves MDZ hOCR pages: `mdz_save.py bsbID outdir first-last ...`. |
| `strip.py`, `strip_pages.py` | Crop printed lines from a register's page images, to read a page number on the image. |

## The naming order

`LEX_FORCE` (a lexicon title) > `IDX` (an index row: its id, or a hymnal number such as `LSB 354`) > `SAME` (another
list's title for the same hymn, with the reason, "… names it so") > `ORIG` (the full first line) > the lexicon through
`resolve.resolve()` (a fuzzy match only at 0.9 or better) > the line itself. Every row needs a literal English gloss.
The lexicon gives one for its hymns; the others take one from `suggest()` or from the register's gloss file.

## One register, step by step

1. `parse_<book>.py`: one draft line for each printed line or entry (`draft.txt` in the work folder).
2. `fix_<book>.py`: the decisions, by draft line. These cover headings, the parts of the book a day names, lines the
   OCR merged or misread, page misreads (corrected silently), and the register's misprints (`FIX`, with a note).
3. Check every page against the book's own register of songs. Where they disagree, check the body (the song's first
   line on the page) and the register's image.
4. Correct the OCR's misreads in the lines (Silesia: `sl_correct.py`, word by word against the words of the committed German
   lists and the book's register of songs, with the corrections read by eye).
5. `write_<book>.py`: names each first line (`regkit.decide`, plus the register's own decisions), glosses the rest
   (`<book>_gloss.py`) and writes the CSV. Add the CSV to `regkit.ORDER`.

## Registers made with it

| Book | Scripts | State |
|---|---|---|
| Brieg 1763 (MDZ bsb11288554) | `parse_br1763.py`, `br_heads.py`, `fix_br1763.py`, `br_name.py`, `write_br1763.py`, `br1763_gloss.py` | loaded by `merge_hymnals.py` as `Brieg hymnal (1763)` (`Brieg_1763_Register.csv`) |
| Silesia 1787 (MDZ bsb10590338) | `parse_sl1787.py`, `fix_sl1787.py`, `sl_alpha.py`, `sl_check.py`, `sl_check2.py`, `sl_body.py`, `sl_resolve.py`, `sl_correct.py`, `write_sl1787.py`, `sl1787_gloss.py` | loaded by `merge_hymnals.py` as `Silesian hymnal (1787)` (`Silesia_1787_Register.csv`) |
| Cithara Sanctorum 1737 (Francke Foundations, VD18 10750436-001) | `cith_crop.py` (column crops of the page images), `cith1737_draft.txt` (read by eye: the days, readings, psalms, prayers and songs, and the first lines read in the hymnal's body), `cith1737_german.txt` (the hymnal's register of German originals), `write_cith1737.py`, `cith1737_gloss.py` | loaded by `merge_hymnals.py` as `Cithara Sanctorum (Leipzig, 1737)` (`Cithara_1737_Register.csv`) |
| Swedish hymnal 1695, printed 1697 (Gothenburg, GUPEA 2077/62592; archive.org) | `swe1697_draft.txt` (read by eye: the days, and each day's psalms by page and number), `swe1697_psalms.txt` (each psalm's first line, gloss and original, from Högmarck's *Psalmopoeographia* of 1736), `write_swe1697.py` | loaded by `merge_hymnals.py` as `Swedish hymnal (1695)` (`Swedish_1695_Psalms_of_the_Day.csv`) |
| Riga church handbook 1708 (Göttingen, PPN882065254) | `riga1708_draft.txt` (read by eye: the days and their songs), `write_riga1708.py` | loaded by `merge_hymnals.py` as `Riga church handbook (1708)` (`Riga_1708_Handbook_Songs.csv`) |
| Riga hymnal 1643 (Göttingen, PPN786644508) and Mancelius's Latvian hymnal 1643 (senie.korpuss.lv, `Manc1643_LGL`) | `riga1643_draft.txt` (read by eye) and `manc1643_draft.txt` (from the corpus's transcription): the days and their songs; `manc1643_latvian.txt` (the Latvian first line of each song), `write_1643.py` (both CSVs) | loaded by `merge_hymnals.py` as `Riga hymnal (1643)` (`Riga_1643_Register.csv`) and `Mancelius's Latvian hymnal (1643)` (`Mancelius_1643_Register.csv`) |
| Tallinn 1721 (DIGAR, `nlib-digar:111522` and `:100522`) | `tall1721_draft.txt` (read by eye: the days and their songs), `tall1721_german.txt` (the hymnal's register of German first lines), `tall1721_gloss.txt`, `write_tall1721.py` | loaded by `merge_hymnals.py` as `Tallinn hymnal (1721)` (`Tallinn_1721_Register.csv`) |
| Courland 1796 (National Library of Latvia, 1286629) | `cour1796_draft.txt`, `cour1796_german.txt`, `cour1796_gloss.txt` (as Tallinn's), `write_cour1796.py` | loaded by `merge_hymnals.py` as `Courland hymnal (1796)` (`Courland_1796_Register.csv`) |
| Riga 1764 (National Library of Latvia, 1284834) | `riga1764_draft.txt` (read by eye: the days and their songs by the German first lines), `write_riga1764.py` | loaded by `merge_hymnals.py` as `Riga hymnal (1764)` (`Riga_1764_Register.csv`) |
| Tartu 1783 (DIGAR, `nlib-digar:102325`) | `tart1783_draft.txt`, `tart1783_german.txt`, `tart1783_gloss.txt` (as Tallinn's), `write_tart1783.py` | loaded by `merge_hymnals.py` as `Tartu hymnal (1783)` (`Tartu_1783_Register.csv`) |
| Reval 1706 (Göttingen, PPN660949512) | `reval1706_draft.txt` (read by eye: the days and their songs by first line and page, or by number), `reval1706_register.txt` (the fuller first lines by page, and the songs behind the numbers), `write_reval1706.py` | loaded by `merge_hymnals.py` as `Reval hymnal (1706)` (`Reval_1706_Register.csv`) |
| Seven lists of 1812-1885: Henkel 1812 and 1838, the Danish hymnal of 1855, Löhe 1861, the Ohio Synod 1870 (archive.org), Altenhausen c. 1870 (*Siona* 27) and Kern (*Siona* 10, Munich bsb11648779) | `henkel1812_draft.txt`, `henkel1838_draft.txt`, `danish1855_draft.txt`, `loehe1861_draft.txt`, `ohio1870_draft.txt`, `altenhausen1870_draft.txt`, `kern1885_draft.txt` (the days and their hymns, with the reading and the place in the service); `danish1855_lines.txt`, `ohio1870_lines.txt`, `kern1885_lines.txt` (the first line of each hymn cited by number); `names_1800s.txt` (one table that names the hymns of all seven), `write_1800s.py` (all seven CSVs, or those named on the command line) | loaded by `merge_hymnals.py` (*Seven Lutheran lists of 1812-1885* in `HYMN_GUIDE.md`) |
| Ringwaldt 1582 (Staatsbibliothek zu Berlin, PPN896382192; two PDFs in the repository) | `ringwaldt1582_draft.txt` (read by eye: the days, and each song by part, tune and first line, with an English gloss), `write_ringwaldt1582.py` (does not use `regkit`) | loaded by `merge_hymnals.py` as `Ringwaldt, Die Evangelia (1582)` (`Ringwaldt_1582_Evangelia.csv`) |
| Hof 1592 (Sehling 11, pp. 407-477; Heidelberg's page images for pp. 412-414 and 432-451) | `hof1592_draft.txt` (read by eye: each day's songs by service and place, with the choices, the two choirs and the references to other days), `write_hof1592.py` (writes the references out and names the songs) | loaded by `merge_hymnals.py` as `Sehling 11, IV.20 (Hof, Ordo ecclesiasticus, 1592), pp. 407-477` (`Hof_1592_Ordo.csv`) |
| Six longer registers of 1800-1897 (archive.org): the Norwegian Synod's *Psalmebog* of 1870, Reuß 1897, Görlitz 1807, Magdeburg 1817, Lüneburg 1800 and the Swedish *Psalmbok* of 1819 | `norw1890_draft.txt`, `reuss1897_draft.txt`, `goerlitz1807_draft.txt`, `magdeburg1817_draft.txt`, `lueneburg1800_draft.txt`, `swedish1819_draft.txt` (the registers as printed, misprints and all: the days and their hymns); a `_lines.txt` beside each (the first line of each hymn, from the hymnal); `norw1890_pages.txt`, `norw1890_originals.txt` and `swedish1819_originals.txt` (the pages; the language of the originals); `names_1800s_2.txt` (names the hymns of all six, before `names_1800s.txt`), `write_1800s_2.py` (all six CSVs, or those named on the command line, with the corrections of the misprints) | loaded by `merge_hymnals.py` (*Six longer registers of 1800-1897* in `HYMN_GUIDE.md`) |

| Eight lists of 1908-2025 (`modern/`): the Ohio Synod's hymnal of 1908 and the *Common Service Book* of 1918 (archive.org), the Swedish Gospel book of 1921 (Project Runeberg) and handbook proposal of 1938 (SOU 1938:2), the ELH chief hymns, LSB's official Hymn of the Day list, the LCMS suggestions of 2024-25 and the EKD's hymns of the week of 2018 | in `modern/`: `ohio1908_draft.txt`, `csb1918_draft.txt`, `swe1921_draft.txt`, `swe1938_draft.txt`, `elh_draft.txt`, `lsb_draft.txt`, `lcms2024_draft.txt`, `ekd2018_draft.txt` (the days and their hymns, with the reading and the place in the service); `swe_openings.txt` (fuller first lines of the Swedish hymns); `names_modern.txt` (names the Swedish and German hymns, before the two tables of the 19th century), `write_modern.py` (all eight CSVs, or those named on the command line) | loaded by `merge_hymnals.py` (*Eight lists of the twentieth and twenty-first centuries* in `HYMN_GUIDE.md`) |
| The table of hymns for the Epistles and Gospels in *The Handbook to The Lutheran Hymnal* (pp. 612-614; photographs in `Hymnal Index/Hymnary Tables and PDFs/TLH/`) | in `modern/`: `tlh_handbook_table.txt` (a line for each day: the Epistle and its hymns, the Gospel and its hymns), `write_tlh_handbook.py` | loaded by `merge_hymnals.py` (*The table of* The Lutheran Hymnal*'s handbook* in `HYMN_GUIDE.md`) |

`baltkit.py` holds what the writers of the Estonian and Latvian lists share.

## The Anglican books (`anglican/`)

Nineteen English and Canadian books of 1709–1883 and three lists of 1908–2021, Canadian and American, read in December 2026 from the scans of the Internet Archive (the index of 2021 from its publisher's site). `<book>_table.txt` gives each
day and what the book names for it; `<book>_lines.txt`, where the table cites hymns by number or page, their first lines;
`romaine1775_notes.txt`, Romaine's notes on his psalms, in full. The head of each file says how to read it. `rows.py` turns
them into rows, `names.py` finds a first line in the Lutheran Hymn Index, and `write_lists.py` names the hymns of the
seven books of 1709–1860 loaded first and `write_lists_1829_1883.py` those of the twelve loaded after them, and `write_lists_1908_2021.py`, with the same rules and tables, those of the last three; they write the
CSVs that `merge_anglican.py` loads.
