# Hymn Tables — Reference Guide

`hymns.db` is a SQLite database of the **chief-hymn prescriptions** found
in the corpus: the places where a church order assigns a specific hymn to
a specific Sunday, feast or occasion. See `CORPUS_GUIDE.md` for the
corpus itself and `DB_GUIDE.md` for `eko.db`; this covers the hymn tables
specifically. Where and how hymns were sung in the services is treated in
[`LITURGICAL_AND_ECCLESIASTICAL_LIFE.md`](LITURGICAL_AND_ECCLESIASTICAL_LIFE.md#ch8),
Chapter 8, whose Appendix 8.A condenses the Compare by day sheet of
`hymns.xlsx` into a table of the chief hymn of each Sunday and feast.

## Building or rebuilding it

```
py hymn_tables/build_hymn_db.py
```

**`hymns.db` is committed** (1.9 MB), so you can query it straight away
without building anything. Rebuild only if you change a parser or a
source.

The builder reads the pre-extracted `hymn_tables/rows_*.json` files, not
the corpus, so it needs **no `eko.db`** — it runs in about a second. It
also reads the Lutheran Hymn Index, `Hymnal Index/hymnal.db`, for the
English titles (see below). Like `eko.db`, it always rebuilds from scratch,
so a rebuild overwrites the committed copy; commit the result if you meant
to change it.

`build_hymn_db.py` loads only the Sehling orders. The hymnal and
compilation sources are added by a second step, which must follow it:

```
py hymn_tables/build_hymn_db.py
py hymn_tables/merge_sources.py
py hymn_tables/merge_krusemark.py
py hymn_tables/merge_thompson.py
py hymn_tables/merge_te_laudamus.py
py hymn_tables/merge_lbw.py
py hymn_tables/merge_sbh.py
py hymn_tables/merge_finnish.py
py hymn_tables/merge_slovak.py
py hymn_tables/merge_elberfeld.py
py hymn_tables/merge_ingria.py
py hymn_tables/merge_zavorka.py
py hymn_tables/merge_tasbh.py
py hymn_tables/merge_latvia.py
py hymn_tables/merge_ingemann.py
py hymn_tables/merge_eperjes.py
py hymn_tables/merge_hymnals.py
py hymn_tables/merge_anglican.py
py hymn_tables/day_labels.py         # one label to each day, after the merges
py hymn_tables/traditions.py         # flags the lists that are not Lutheran; run it last
```

The workbook and the book's table follow from the database. Both scripts
need `openpyxl`:

```
py hymn_tables/export_xlsx.py            # writes hymns.xlsx
py hymn_tables/appendix_8a.py --check    # is Appendix 8.A of the book current?
```

`appendix_8a.py` applies the rules of the book's §8.A.2 and prints the
table as Markdown; `--check` compares it with the table in the book, and
`--stats` prints the figures that §8.A.4 quotes. Run it after any change to
the database, and paste its output over the table in §8.A.3 if they differ.
Appendix 8.A is frozen until it is redone at the end of the project: a
witness loaded from now on goes in `LATER` in `appendix_8a.py`, whatever its
date or language, so that the table stays as it is, and neither the table nor
the appendix's text is changed for it.

To re-extract from the sources instead — after an OCR fix, say — re-run
the parsers. The first five *do* need `eko.db` (see `DB_GUIDE.md`), since
they read the document text out of it; the rest read the source documents
committed alongside them:

```
py hymn_tables/parse_weissenfels.py      # these five need eko.db
py hymn_tables/parse_pommern.py
py hymn_tables/parse_latin.py
py hymn_tables/parse_german.py
py hymn_tables/parse_sunday.py
py hymn_tables/parse_liliencron.py       # reads the committed OCR text
py hymn_tables/parse_ludecus.py          # needs python-docx
py hymn_tables/parse_hotd_selnecker.py
py hymn_tables/parse_krusemark.py        # needs PyMuPDF; reads the root PDF
py hymn_tables/parse_thompson.py         # reads Thompson's eight list files
```

Each prints what it found; each also exposes a `parse()`/`parse_all()`
returning `(occasion, title, source)` tuples, which is how the `rows_*.json`
files are produced. `parse_thompson.py` writes `rows_thompson.json` itself,
with one dict to a row, and `parse_thompson.py --compare` sets its three
Sehling orders beside `rows_sunday.json` (see *Thompson's lists* below).

## Two layers of evidence

The database holds **59,915 prescriptions** from **201 witnesses**, 162 of them Lutheran and thirty-nine the
Anglican lists loaded for comparison (*Lists of other churches*, below), in two
quite different evidentiary layers. Keep them apart when you draw
conclusions:

| Layer | Rows | What it is |
|---|---:|---|
| Sehling church orders | 1,851 | 16th-c. orders prescribing hymns, read from the corpus itself |
| Hymnals and compilations | 58,064 | hymnals, other lists and modern conflations, read from separate documents |

A row in the first layer is a church *ordering* what shall be sung. A row
in the second is a hymnal or editor *recording* what was sung, sometimes
centuries later. They are not the same claim. Some lists of the second
layer are orders too, such as Antwerp's of 1567, but they are not in
Sehling and are read from a later transcription (*Thompson's lists*,
below).

### Witness vs. compilation, and why it matters

Several of these sources are **compilations that cite other sources**.
Liliencron's concordance collates fifteen hymnals; the Hymn of the Day
table collates eight schemes. So each row names two things, folded into
the `source` column as `Witness (via Compilation)`:

- the **witness** — whose appointment this actually is (Keuchenthal 1573, Carpzov, Selnecker…)
- the **compilation** — the document it was read out of

**Deduplication is on the witness, not the document.** Selnecker appears
three times over: in his own prose account, in Liliencron as `Se.`, and in
the Hymn of the Day table as `S`. He is counted **once**, with every
attesting compilation listed:

```sql
SELECT occasion, original_title, source FROM hymn_prescriptions
WHERE source LIKE 'Selnecker%' AND source LIKE '%;%';
```
> `Sunday after Ascension (Exaudi) | Wo Gott der Herr nicht bei uns hält |`
> `Selnecker (via Hymn of the Day table; Liliencron concordance; Selnecker's own account)`

53 such overlapping attestations were folded this way. Counting sources
rather than witnesses would have inflated Selnecker roughly threefold.

### Sigla do not mean the same thing in different compilations

**`K.` in Liliencron is Keuchenthal's *Kirchengesänge* of 1573. `K` in the
Hymn of the Day table is the modern SELK hymnal.** The sigla are
namespaced per compilation in the parsers and must never be pooled. The
same applies to `S`/`Se.` and to `L`/`LL`/`LK`.

## Which orders are covered

Twelve Sehling orders carry a hymn table worth extracting. They are **not**
all the same kind of document:

| Source | Rows | Kind |
|---|---:|---|
| Hof, *Ordo ecclesiasticus* 1592 (`Sehling 11, IV.20`, pp. 407–477) | 1,082 | German and Latin, every song of every service of the year, by its place in the service (*The full scheme of Hof*, below) |
| Pommern, Agenda 1569 (`Sehling 4`, pp. 425–480) | 166 | Low German, per-Sunday, 2–4 options each |
| Mansfeld, *Kirchen-Agenda* 1580 (`Sehling 2`, pp. 210–247) | 165 | German: by season (Part I), then per Sunday and feast, 2–4 options each (Parts III–IV) |
| Pfalz-Zweibrücken 1565 (`Sehling 18, I/23`, pp. 337–341) | 121 | German, **3-week rotating cycle** by liturgical slot |
| Pirna, Lauterbach's *Kirchenordnung*, 1555–1569 (`Sehling 1, Nr. 128`, pp. 642–643) | 42 | German, two hymns per Sunday, Septuagesima → Advent 4, of which the second (after the epistle) is taken; the high feasts mostly Latin |
| Nördlingen 1579 (`Sehling 12, VIII.7`, pp. 335–393) | 66 | German, the psalm after the epistle, per Sunday (54); Latin office hymns (12) |
| Nördlingen, St George's, 1544/1555 (`Sehling 12, VIII.5`, pp. 321–323) | 61 | German, the psalm after the epistle, per Sunday and feast; taken from Naumburg |
| Weissenfels 1578 (`Sehling 1, Nr. 159`, pp. 693–696) | 55 | German, one hymn per Sunday, Advent 1 → Trinity 25 |
| Naumburg, St Wenzel, 1537/38 (`Sehling 2, Nr. 13`, pp. 76–77) | 48 | German, the psalm after the epistle, one per Sunday and feast |
| Hohenlohe 1596 (`Sehling 15, Nr. 54`, pp. 641–660) | 21 | German, by feast |
| Anhalt, *Ordnung der deutschen Gesänge*, 1551 (`Sehling 2, Nr. 116`, pp. 555–556) | 18 | German, the hymn before the gospel, by feast and season; a rotation after Trinity |
| Heilbronn 1543 (`Sehling 17, II/17`, pp. 320–326) | 6 | Latin Vespers propers |

Naumburg and Weissenfels, with one hymn for each Sunday, are the closest
things in the corpus to a modern *Hauptlied* / *Wochenlied* table; Naumburg's
list of 1537/38 is the earliest of the tables here, and St George's at
Nördlingen took it over (1544/1555). Note
that the term `Hauptlied` itself appears **nowhere** in the corpus — it is
later terminology. Searching for it finds nothing; these tables are what the
concept actually looks like in the 16th century.

**Occasion labels keep the source's own span.** An entry for a season keeps
it (`Christmas to Purification`, `Easter to Ascension`, `Trinity season` for
Anhalt's rotation), and an entry for two days keeps them together
(`Pentecost & Pentecost Monday`, `Lent 5 (Judica) & Palm Sunday`, `Trinity 26
& 27`). The feasts of the Virgin and of the apostles as a class are
`Feasts of the Virgin Mary` and `Common of Apostles`. Pirna's order is
undated, and shares one record in `eko.db` with the visitors' recess of 1555
that Sehling prints before it. Sehling dates it probably after 1555, since
its passage on the poor and the schools uses that recess; Lauterbach, the
first superintendent of Pirna, died in 1569 (Sehling 1, p. 635). The source
string dates it 1555–1569.

**One label to a day.** The sources were read at different times, and some had
come in with a day spelled otherwise: *Easter 5 (Rogate/Vocem jucunditatis)*
in 34 lists beside *Easter 5 (Rogate)* in 89, *Quinquagesima (Esto mihi)*
beside *(Estomihi)*, *Ss* beside *SS Philip and James*. The workbook then gave
the day two rows and divided its witnesses between them. `day_labels.py`, run
after the merges, gives each day one label, and stops the build if two labels
differ only in case or points. A season, a service of a day, two days under one
heading, and the saint whose day falls on the second, third or fourth day of
Christmas keep labels of their own.

All twelve are Lutheran orders, and none is an Interim order (traditions as in
[`LITURGICAL_AND_ECCLESIASTICAL_LIFE.md`](LITURGICAL_AND_ECCLESIASTICAL_LIFE.md#ch1), Chapter 1).
The hymnals and compilations below are Lutheran too.

### The hymnal and compilation sources

The table counts the rows whose source names the list. A row that two compilations attest counts for both, so the
column adds up to 53 more than the 58,064 rows. The sections after the table describe the sources one by one. What a
section says under "What it shows." about the other witnesses counts those that were loaded when it was written: a list
loaded later is not in the figures. When names of hymns are corrected the figures are counted anew among the same
witnesses, last in December 2026.

| Source | Rows | Witnesses | What it is |
|---|---:|---:|---|
| Liliencron, *de tempore* concordance (pp. 61–77) | 1,827 | 15 | Collates fifteen hymnals, 1545–1694, Sunday by Sunday |
| Krusemark, *Hymns ABC* (2018) | 1,047 | 19 | Three-year series collating seventeen lists for the LSB one-year lectionary |
| Thompson, dissertation, Appendix 2 | 382 | 4 | His transcriptions of the lists of Antwerp 1567, Annaberg 1579, Eler 1588 and Magdeburg 1632 |
| Hymn of the Day conflation table | 336 | 11 | Modern table collating Carpzov, Gehrke, SELK, Selnecker, Zion, LW and others; its column for LSB is replaced by the official list |
| Ludecus, *Ordo cantionum Germanicarum* (1589) | 312 | 1 | A single order, German incipits with English translation |
| Selnecker, own account | 81 | 1 | His prose description of the scheme he kept |
| *Te Laudamus* (2024), its table of chief hymns | 85 | 1 | The chief hymn of each Sunday and feast, by its number in the hymnal |
| Hymn of the Week of the *Service Book and Hymnal*, American Lutheran Church (1965) | 62 | 1 | One hymn to each Sunday and festival, from the index of its records *a Time for Singing*, by SBH number |
| *Lutheran Book of Worship* (1978), its Hymns for the Church Year | 82 | 1 | Its de tempore series for the three-year lectionary: the starred hymns of each Sunday and festival, by number |
| Finnish church handbooks of 1614, 1629, 1669 and 1694, their gradual hymns | 557 | 4 | The hymn sung between the Epistle and the Gospel, in Finnish, named by the German, Latin, Swedish or Danish hymn it translates where that can be told |
| Ruščin, *Pramene slovenskej hudby* XI (2023), Table 2 | 139 | 2 | Slovak hymns for the Sundays after Trinity, in Czech: the register of the *Cithara Sanctorum* (Levoča, 1674) and the manuscript hymnal B III-107 |
| *Gesangbuch für die Evangelisch-Lutherische Kirche* (Elberfeld, 1898), its Liedertafel | 462 | 1 | Three hymns against the Epistle and three against the Gospel of each Sunday and festival, by number |
| The liturgical calendar of the Church of Ingria (Russian Lutheran Church), 2025-26 | 79 | 1 | The hymn between the Epistle and the Gospel of each Sunday and feast of 2026, with its alternatives, by its number in the church's Russian hymnal |
| Závorka, *Písně chval božských* (Prague, 1602-06), its Rubryka | 209 | 1 | The hymns of the High Mass of each Sunday and feast, in Czech: the sequence or the hymn in its place, and the hymns after the Gospel and after the sermon |
| The Eperjes Gradual (1635), ed. Ferenczi (Budapest, 1988), its Cantiones | 338 | 1 | The songs named at the end of the liturgy of each Sunday and feast, and those written out in its feast chapters, in Hungarian: the incipit as the edition completes it, the title and a literal English gloss |
| *Augustana Service Book and Hymnal*, Supplement (2022), its Office Hymns as a review lists them | 77 | 1 | The chief hymn of each Sunday and feast of the one-year series and of some saints' days, by first line, found through the same text's number in another hymnal |
| The Latvian Lutheran Proprium (Riga, 2006), its Sunday hymns | 29 | 1 | The hymn before the Gospel on 28 days from Advent 1 to Trinity Sunday, in Latvian, by first line and hymnal number, named by the hymn it translates where the first line shows it |
| Ingemann, *Høimesse-Psalmer til Kirkeaarets Helligdage* (Copenhagen, 1825) | 73 | 1 | One poet's hymns for the High Mass of each Sunday and holy day of the Danish church year, by first line |
| The Icelandic hymnal, *Sálmabók til kirkju- og heimasöngs* (1886; sixth printing, Reykjavík, 1899), its table of hymns for the holy days | 134 | 1 | Two or three hymns on the Gospel (and Epistle) of each Sunday and holy day, by number; named by the hymn they translate where the text shows it |
| *Psalmebog for Kirke og Hjem* (Copenhagen, 1905 printing), its table of hymns for the Sundays | 257 | 1 | The hymns it names for each Sunday and holy day under each of the Danish church's two series of Gospels, by number and first line |
| Landstad, *Kirkesalmebog* (1869-70; Minneapolis printing, 1903), its hymns for the High Mass | 303 | 1 | The hymns it prints for each Sunday and holy day under "Til Høimesse", by number and first line; named by the hymn they translate where the attribution and the text show it |
| Guldberg, *Psalme-Bog* (Copenhagen, 1778), its register of subjects | 106 | 1 | The hymns it puts under the feasts and seasons, Advent to the Trinity, by first line and page, with a literal English gloss; the book has no list for the Sundays |
| Vopelius, *Neu Leipziger Gesangbuch* (Leipzig, 1682), its *Kirchen-Ordnung* | 333 | 1 | The hymns of the Leipzig churches for each Sunday and feast, Advent to the 27th Sunday after Trinity, by first line and page; an old German witness, which Appendix 8.A counts |
| Olearius, *Evangelischer Lieder-Schatz* (Jena, four volumes, 1705-07), its hymns on the Gospels | 75 | 1 | The hymn on the Gospel of each Sunday and feast that heads his section on it, Advent to the 27th Sunday after Trinity, with the feasts, by first line, volume and page; an old German witness, a scheme like Carpzov's, which Appendix 8.A counts |
| *Betrachtungen der Sonn- und Festtäglichen Evangelien in Liedern* (Wernigerode, 1755), its songs on the Gospels | 99 | 1 | A song written for the book on the Gospel of each Sunday and feast, Advent to the 27th Sunday after Trinity, with the feasts and saints' days, by number, first line and page, with a literal English gloss and the Gospel and tune its heading names; each by its own first line; an old German witness of new songs, which Appendix 8.A does not count |
| Sartorius, *Sonn- und Fest-Tägliche Andachten* (Hermannstadt, 1747), the hymns of its church music | 128 | 1 | The hymns whose stanzas the music for each Sunday and feast sings among its Bible sayings, Advent to the 27th Sunday after Trinity, with the feasts, one row for each hymn and day, by the first line of the first stanza sung and the page of the book, with a literal English gloss and the stanzas in the note; an old German witness, like Bach's Leipzig usage, which Appendix 8.A counts |
| Laurenti, *Evangelia melodica* (Bremen, 1700), its songs on the Gospels | 149 | 1 | The songs Laurenti wrote for the book on the Gospel of each Sunday and feast, Advent to the 27th Sunday after Trinity, with the feasts, two to most days, and on Thanksgiving, which the book does not name, the song of thanks that closes it, by first line and the page of the book, with a literal English gloss; each by its own first line, unless the Lutheran Hymn Index or the Elberfeld hymnal names it; an old German witness of new songs, which Appendix 8.A does not count |
| The Hermannstadt hymnal, *Das vollständig vermehrte Herrmannstädtische Gesang-Buch* (Hermannstadt, 1770), its hymns under the feasts and seasons and its order of hymns for the Passion sermons | 223 | 1 | The hymns under its headings of the feasts and seasons, each heading's on its feast or season, the angels' on St Michael, the prayers for rain, sunshine and the harvest on Thanksgiving and the last things on `The Last Sundays` (207 rows); and the hymn of each Passion sermon of Lent, on the Monday and Thursday of each week and on Good Friday (16 rows); by first line and the page of the book, with a literal English gloss; the book has no list for the Sundays; an old German witness, which Appendix 8.A counts only on Maundy Thursday and Good Friday |
| The Ulm hymnal, *Ulmisches Kirchen-Gesang-Buch* (Ulm, 1739), its "Anweisung der Gesänge" | 172 | 1 | The hymns it names for the Gospel of each Sunday and feast, two to most days, "in church or at home", beside the section of the book that the day's list opens with, by first line and the page of the book, with a literal English gloss; an old German witness, which Appendix 8.A does not count |
| The Marburg hymnal, *Vollständiges Marburger Gesangbuch* (Marburg, 1750), its register of hymns for the Gospels and Epistles | 417 | 1 | The hymns its "Verzeichniß" names, which "can be sung", for the Gospel and for the Epistle of each Sunday, two to nine and one to four, and in one list of two to four for the great feasts and the saints' days, beside the section of the book that some feasts open with, by first line and the page of the book, with a literal English gloss; an old German witness, loaded after Appendix 8.A was frozen, which it does not count |
| The Gotha hymnal, *Geistliches neuvermehrtes Gothaisches Gesang-Buch* (Gotha, 1767), its register of hymns for the Sunday and feast Gospels | 549 | 1 | For each Sunday, feast and apostle's day the hymns that the old Gotha hymnal gave it, the "Jesuslieder" that suit it and the day's song from the book's new appendix (most of them Erdmann Neumeister's), one to eleven a day, beside the section of the book that some days open with, by first line and the page of the book, with a literal English gloss; an old German witness, loaded after Appendix 8.A was frozen, which it does not count |
| The Leipzig hymnal, *Das privilegirte Vollständige und vermehrte Leipziger Gesangbuch* (Leipzig, 1767), its second register, of hymns for the Sundays and feasts | 247 | 1 | One to five hymns for each Sunday and feast, named by their first words, cut short, beside the section of the book that some days open or end with, by first line and the page of the book, with a literal English gloss; Christmas, New Year, Epiphany, Maundy Thursday, Easter, Pentecost and the Reformation festival have only a section of the book, and so no row; an old German witness, loaded after Appendix 8.A was frozen, which it does not count |
| The Mitau hymnal, *Mitauisches Gesangbuch* (Mitau, 1771), its Sunday songs on the Gospels and Epistles | 153 | 1 | The songs it sets on the Gospel and the Epistle of each Sunday and feast, one to four on the Gospel and none to four on the Epistle, most of them new songs to the tunes of older hymns, by number, first line, tune and the page of the book, with a literal English gloss; Maundy Thursday, St John the Baptist and the Visitation have only a section of the book, and so no row; an old German witness, loaded after Appendix 8.A was frozen, which it does not count |
| The Lauban hymnal, *Neues Laubanisches Gesang-Buch* (Lauban, 1795), its fourth register, of hymns on the Gospels and Epistles | 981 | 1 | The book's hymns that the register sets on the Gospel (three to twelve) and on the Epistle (two to ten) of each Sunday and feast, and on the morning and vesper services of Maundy Thursday and Good Friday, by number and first line, cut short as the register prints it, with a literal English gloss; an old German witness, loaded after Appendix 8.A was frozen, which it does not count |
| The Frankfurt an der Oder hymnal, *Geistliche Lieder D. M. Luth.* (Andreas Eichorn, 1590), its register of hymns for the Sundays and feasts | 185 | 1 | One to ten hymns that one may sing on each Sunday and feast, some days sharing a heading (this database's combined days), by first line and the book's leaf; an old German witness, loaded after Appendix 8.A was frozen, which it does not count |
| Nikolaus Herman, *Die Sontags Euangelia vnd von den fürnemsten Festen vber das gantze Jar* (Wittenberg, 1561; Wolkan's reprint, 1895), its songs on the Sunday Gospels and the feasts | 94 | 1 | Herman's song on the Gospel of each Sunday, Advent to the 27th Sunday after Trinity, and his songs for the feasts of Christ and of the saints, with more for Christmas, Easter, the Ascension and Pentecost, by Wolkan's number and first line, with a literal English gloss; an old German witness, but a book of songs for the home and school, loaded after Appendix 8.A was frozen, which it does not count |
| Bartholomaeus Ringwaldt, *Die Euangelia Auff alle Sontag vnd Fest / durchs gantze Jar* (Frankfurt an der Oder, 1582), his songs on the Gospels | 200 | 1 | Ringwaldt's song on the Gospel of each Sunday, Advent to the 26th Sunday after Trinity, and of the feasts and saints' days, each with its prayer, and more songs for Christmas, the Supper, the Passion, Easter, the Ascension and weddings, with Psalms 23, 51 and 130, by first line, tune and the page of the scan, with a literal English gloss; the workbook takes the songs and the three prayers that later books have as hymns; an old German witness, but one poet's book of new songs, loaded after Appendix 8.A was frozen, which it does not count |
| The Dresden court chapel, its orders of worship in the court diaries of Elector Johann Georg II (c. 1650-80; Frandsen's compilation, JSCM Instrumenta 5), the chorale after the Epistle in the morning service | 141 | 1 | The chorale after the Epistle, the de tempore hymn of the Saxon order, of the morning service of each Sunday and feast, year by year, by Frandsen's incipit and the page of her compilation, with the years in the note; the CSV also keeps the day's other chorales (introit, before and after the sermon; 531 rows in all), which are not loaded; an old German witness, a record of what one chapel sang rather than a book's list, loaded after Appendix 8.A was frozen, which it does not count |
| The Marburg hymnal, *Marburger Gesangbüchlein* (1702), its register of the psalms and songs for the feasts and Sundays | 144 | 1 | One to five songs that one may sing on each Sunday and feast, Advent to the 26th Sunday after Trinity, with the songs its rubrics set on the great feasts after the Epistle and after the sermon, after the Passion sermons and at the prayer-day sermons, by first line and the page of the book, with a literal English gloss; an old German witness, loaded after Appendix 8.A was frozen, which it does not count |
| The Strassburg hymnal, *Kirchen-Gesangbuch* (Strassburg: Paul Ledertz, 1616), its register of the church songs for the Sunday and feast Gospels | 179 | 1 | One to nine songs that one may sing on each Sunday and feast, Advent to the 27th Sunday after Trinity, some days sharing a heading (this database's combined days), its cross-references to the Christmas, Easter and Ascension songs expanded, by first line and the page of the book, with a literal English gloss; an old German witness, loaded after Appendix 8.A was frozen, which it does not count |
| The Meiningen hymnal, *Geistliches neu-vermehrtes Gesang-Buch* (Meiningen: Niclaus Hassert, 1683), its register of the hymns on the Gospels and Epistles of the Sundays and feasts | 859 | 1 | For each Sunday and feast, Advent to the 27th Sunday after Trinity, the hymns on the Gospel and on the Epistle (the reading), a named stanza a row of its hymn, its references to another day's list expanded, by first line and the page of the book, the register's misprints corrected, with a literal English gloss; an old German witness, loaded after Appendix 8.A was frozen, which it does not count |
| The Lüneburg hymnal, *Lüneburgisches GEsang-Buch* (Lüneburg: Johann Stern, 1694), its first register, of hymns for the Sundays and feasts | 540 | 1 | Two to twenty hymns for each Sunday and feast, Advent to the 25th-27th Sundays after Trinity, some days sharing a heading (this database's combined days), by first words, cut short, and the page of the book, with a literal English gloss; an old German witness, loaded after Appendix 8.A was frozen, which it does not count |
| The Reval hymnal, *Neu Eestnisches Gesangbuch* (Reval: Adolph Simon, 1673), its register of hymns for the Sundays and feasts | 338 | 1 | The book's Estonian hymns for the seasons of Advent and Lent, Easter, each Sunday and feast, the feasts of Mary, St Michael and the apostles' days, most by the first lines of their German originals, thirteen by their own Estonian ones (the book's German register naming the originals of most of these), with the page of the book and a literal English gloss; the lower half of its first page is lost; an old witness, loaded after Appendix 8.A was frozen, which it does not count |
| Johann Crüger, *Erneuertes Gesangbüchlein* (Frankfurt am Main: Christoph Wust, 1662), its register of hymns on the Gospels of the feasts and Sundays | 232 | 1 | One to six hymns for each Sunday and feast (a day that only refers to a part of the book has none), by first line and the page of the book, with a literal English gloss; an old German witness, loaded after Appendix 8.A was frozen, which it does not count |
| The "Wagner hymnal", *Andächtiger Seelen geistliches Brand- und Gantz-Opfer* (Leipzig: Andreas Zeidler, 1697), vol. 3, its songs on the Gospels and Epistles | 166 | 1 | A new song on the Gospel of each Sunday and feast and, for most days, one on the Epistle or the Vesper lesson, by first line and the page of the book, with a literal English gloss, each named by its own first line; an old German witness, loaded after Appendix 8.A was frozen, which it does not count |
| Thomas Kingo, *Den forordnede Kirke-Psalme-Bog* (1699), reprint of 1833 after the edition of 1778, its psalms for the Sundays and feasts | 92 | 1 | The hymn of the Høymesse sung at once after the Epistle, with its alternatives (the pulpit verse, closing hymn and Aftensang hymns are in the CSV but not loaded), by first line and the page of the book, with a literal English gloss; an old witness, loaded after Appendix 8.A was frozen, which it does not count |
| The Dresden hymnal, *Das Privilegirte Ordentliche und Vermehrte Dreßdnische Gesang-Buch* (1726), its second register, of the songs for the Sundays and feasts | 246 | 1 | Two to five songs that may be sung on each Sunday and feast, with the council election and weddings, by first line and the page of the book, with a literal English gloss; songs that one line names together by their pages are each a row, named from the book's first register; an old German witness, loaded after Appendix 8.A was frozen, which it does not count |
| The Nürnberg hymnal, *Singender Mund eines glaubigen Christen* (Nürnberg: Endter, 1713), its "Anweisung" of the songs before and after the sermon | 216 | 1 | Two or three songs on the Gospel of each Sunday and feast, with the apostles' days, to be sung before and after the sermon, by first line and the page of the book, with a literal English gloss; an old German witness, loaded after Appendix 8.A was frozen, which it does not count |
| The Altdorf hymnal, *Altdorffische neu-eingerichtete Lieder-Tafel* (Altdorf: Meyer, 1752), its register of the Sundays and feasts | 145 | 1 | Two or three songs for each Sunday and three apostles' days (the great feasts and other saints' days refer to parts of the book), by first line and the page of the book, with a literal English gloss; an old German witness, loaded after Appendix 8.A was frozen, which it does not count |
| The Weißenfels hymnal, *Weißenfelsisches Gesang-Buch* (Weißenfels: Richter, 1750), its registers of the songs on the Sunday and feast Gospels and for the apostles' days | 340 | 1 | Three to five songs for each Sunday and feast ("Insonderh.", after the parts of the book it names), with the Baptism of Christ and the early service of Palm Sunday, by first line and the column of the book, with a literal English gloss; an old German witness, loaded after Appendix 8.A was frozen, which it does not count |
| The Greiz hymnal, *Geistreiches Greizisches vermehrtes Gesang-Buch* (Greiz: Sieghart, 1766), its second register, of the songs that agree with the Sunday and feast Gospels | 214 | 1 | One to six songs for each Sunday and feast (a day that only refers to parts of the book has none; Palm Sunday takes the songs of the two days it refers to), by first line and the page of the book, with a literal English gloss; an old German witness, loaded after Appendix 8.A was frozen, which it does not count |
| The Gera hymnal, *Geist-reiches neu-vermehrtes Gerauisches Gesang-Buch* (Gera: Winter, 1725), its register of the songs that suit the Sunday and feast Gospels and Epistles | 156 | 1 | One to four songs for each Sunday and feast, with the apostles' days and the church dedication (a day that only refers to parts of the book has none), by first line and the page of the book, with a literal English gloss; an old German witness, loaded after Appendix 8.A was frozen, which it does not count |
| The Nördlingen hymnal, *Nördlingisches Gesang-Buch: oder: Singendes Haus- und Kirchen-Paradieß* ([Nördlingen]: Weysenhaus, 1746), its register of the songs that agree with the Sunday, feast and holy-day Gospels and Epistles | 910 | 1 | About seven songs on the Gospel and seven on the Epistle of each Sunday, Advent to the 26th after Trinity, and a list on the Gospel of each feast and apostles' day, by first line and the page of the book, with a literal English gloss; an old German witness, loaded after Appendix 8.A was frozen, which it does not count |
| The Hildburghausen hymnal, *Hildburghäusisches Gesang-Buch* (Hildburghausen: Hanisch, 1761), its registers of the hymns that agree with the Sunday and feast Gospels and Epistles, and of the feasts and apostles' days | 1,664 | 1 | About ten hymns on the Gospel and on the Epistle of each Sunday, Advent to the 27th after Trinity (on most feast days the Gospel alone), with the church dedication, the Reformation feast and the harvest festival, by first words and the book's hymn number, with a literal English gloss; an old German witness, loaded after Appendix 8.A was frozen, which it does not count |
| The Schweinfurt hymnal, *Seelen-erquickendes Harpffen-Spiel* (Schweinfurt: Morich, 1717), its second register, on the Sundays and feasts | 628 | 1 | A few songs on the Epistle and more on the Gospel of each Sunday and feast, after the parts of the book it names, by first line and the page of the book, with a literal English gloss; an old German witness, loaded after Appendix 8.A was frozen, which it does not count |
| The Frankfurt am Main hymnal, *Franckfurtisches Kirchen-Gesang-Buch* (Frankfurt am Main: Möller and others, 1748), its register of the songs that suit the Sunday and feast Gospels | 335 | 1 | Six songs for each Sunday and feast (the great feasts refer only to parts of the book and have none), by first line and the book's number and page, with a literal English gloss; an old German witness, loaded after Appendix 8.A was frozen, which it does not count |
| The Schleusingen hymnal, *Geistliche Herzens-Music oder vermehrtes Schleusingisches Gesang-Buch* (Schleusingen: Müller, 1768), its register of the Sundays and feasts | 354 | 1 | One to six songs and single stanzas on the Gospel and on the Epistle of each Sunday and feast, after the parts of the book it names (a stanza is named as its hymn), by first line and the page of the book, with a literal English gloss; an old German witness, loaded after Appendix 8.A was frozen, which it does not count |
| The Striegau hymnal, *Herzens-Music oder Schlesisches Gesang-Buch* (Striegau, 1749), its register of the songs that may fitly be sung on the Sundays and feasts | 646 | 1 | One list a day, not divided by Gospel and Epistle, of one to 22 songs, by first line and the page of the book, with a literal English gloss; an old German witness, loaded after Appendix 8.A was frozen, which it does not count |
| The Nürnberg hymnal, *Nürnbergisches allgemeines Gesang-Buch* (Nürnberg: Endter, 1778), its register of the songs that agree with the chief teachings of the Sunday and feast Gospels and Epistles | 526 | 1 | Two to nine songs on the Gospel and three to five on the Epistle of each Sunday and feast, by first line and the page of the book, with a literal English gloss (the reprint of 1784 has the same register); an old German witness, loaded after Appendix 8.A was frozen, which it does not count |
| The Freylinghausen hymnal, *Geist-reiches Gesang-Buch* (Halle: Waysenhaus, 1705), its second register, of the songs that agree with the Sunday and feast Gospels and Epistles | 1,098 | 1 | About seven songs on the Gospel and seven on the Epistle of each Sunday and feast, by first line and the page of the book, with a literal English gloss; an old German witness, loaded after Appendix 8.A was frozen, which it does not count |
| The Coburg hymnal, *Coburgisches Gesang-Buch* (Coburg: Findeisen, 1763), its register of the songs and psalms that agree with the Sunday and feast Gospels and Epistles | 918 | 1 | About seven songs on the Gospel and five on the Epistle of each Sunday and feast, their first lines cut short and read at their pages in the book, and the songs for the pulpit on 13 feasts, with a literal English gloss; an old German witness, loaded after Appendix 8.A was frozen, which it does not count |
| The Altenburg hymnal, *Geistliches Neu-vermehrtes Altenburgisches Gesang- und Gebet-Buch* (Altenburg: Richter, 1760), its register of the songs on the Sunday and feast Epistles and Gospels | 1,158 | 1 | About six songs on the Epistle and eight on the Gospel of each Sunday and feast, by first line and the column of the book, and single stanzas at the end of the day, named as their hymns, with a literal English gloss; an old German witness, loaded after Appendix 8.A was frozen, which it does not count |
| The Braunschweig hymnal, *Vollständiges Braunschweigisches Gesang-Buch* (Braunschweig: Meyer, 1754), its second register, of the songs on the Sunday and feast Gospels | 393 | 1 | One to ten songs on the Gospel of each Sunday and feast, by first line and the page of the book, with a literal English gloss; an old German witness, loaded after Appendix 8.A was frozen, which it does not count |
| The Brieg hymnal, *Briegisches neu-auserlesen Evangelisches Gesang-Buch* (Brieg: Tramp, 1763), its second register, on the Sundays and feasts | 936 | 1 | One list a day, not divided by Gospel and Epistle, of five to 18 songs and single stanzas (named as their hymns), by first line and the page of the book, with a literal English gloss; an old German witness, loaded after Appendix 8.A was frozen, which it does not count |
| The Silesian hymnal, *Allgemeines und Vollständiges Evangelisches Gesang-Buch für die Königl. Preuß. Schlesis. Lande* (Breslau: Korn, 1787), its register of the songs on the Sunday and feast Gospels and Epistles | 879 | 1 | About eight songs and single stanzas (named as their hymns) on the Gospel and three on the Epistle of each Sunday and feast, by first line and the page of the book, with a literal English gloss; an old German witness, loaded after Appendix 8.A was frozen, which it does not count |
| The *Cithara Sanctorum* (Leipzig, 1737), Tranovský's Czech hymnal, its first register, of the psalms, prayers and songs for the Sunday and feast Gospels and Epistles | 601 | 1 | About four songs on the Gospel and three on the Epistle of each Sunday and feast of the whole year, by first line (in Czech) and the hymnal's song number, with a literal English gloss; named by the German or Latin song it translates where the hymnal's register of its German songs gives one; an old witness in Czech, loaded after Appendix 8.A was frozen, which it does not count |
| The Swedish hymnal, *Then Swenska Psalm-Boken* (1695; Stockholm: Burchardi Tryckeri, 1697), its psalms between the Epistle and the Gospel of each Sunday and feast | 256 | 1 | Two to six psalms a day, commonly three, printed between the day's Epistle and Gospel, by first words (in Swedish), the hymnal's number and its page, with a literal English gloss; named by the German, Latin or Danish hymn it translates where Högmarck (1736) names one; an old witness in Swedish, loaded after Appendix 8.A was frozen, which it does not count |
| The Riga church handbook, *Hand-Buch* (Riga: Nöller, 1708), the Swedish handbook of 1693 in German, its psalms and songs for the Sundays, feasts and prayer days | 266 | 1 | The songs to be sung after the Epistle, commonly three a day, by first line, with a literal English gloss; an old German witness, loaded after Appendix 8.A was frozen, which it does not count |
| The Riga hymnal, *Vollständiges Rigisches Gesangbüchlein* (Riga: Schröder, 1643), its list of the songs that suit the Gospels of the feasts and Sundays | 433 | 1 | One to twelve songs a day, by first line and the page of the book, with a literal English gloss; an old German witness, loaded after Appendix 8.A was frozen, which it does not count |
| Mancelius's Latvian hymnal, *Lettische Geistliche Lieder vnd Psalmen* (Riga: Schröder, 1643), its list of the same title | 216 | 1 | One to eight songs a day, a shorter form of the Riga hymnal's list, by the German title that stands over the Latvian song and the page of the book, with a literal English gloss; an old witness for songs in Latvian, loaded after Appendix 8.A was frozen, which it does not count |
| The Reval hymnal, *Vollständiges Revalisches Gesang-Buch* (1706), its register of songs on the Epistles and Gospels | 401 | 1 | One to nineteen songs a day, by first line, and page or number in the book, with a literal English gloss; an old German witness, loaded after Appendix 8.A was frozen, which it does not count |
| The Estonian hymnal of Tallinn, *Eesti-Ma Kele Koddo- ning Kirko-Ramat* (1721), its register of songs for the Sundays and feasts | 318 | 1 | One to seven songs a day, by Estonian first line and page, named by their German originals, with a literal English gloss; an old witness for songs in Estonian, loaded after Appendix 8.A was frozen, which it does not count |
| The Latvian hymnal of Riga, *Latwiska Dseesmu Grahmata* (Riga: Frölich, 1764), its register of songs on the Sunday and feast Gospels | 742 | 1 | Five to fifteen songs a day, by the German first line and page, with a literal English gloss; an old witness for songs in Latvian, loaded after Appendix 8.A was frozen, which it does not count |
| The Estonian hymnal of Tartu, *Tarto-Ma Kele Laulu-Ramat* (1783), its register of songs on the Gospels and Epistles | 808 | 1 | One to seventeen songs a day, by Estonian first line and page, named by their German originals, with a literal English gloss; an old witness for songs in Estonian, loaded after Appendix 8.A was frozen, which it does not count |
| The Latvian hymnal of Courland, *Kursemmes jauna un pilniga Dseesmu-Grahmata* (Mitau: Steffenhagen, 1796), its register of songs for the feasts and Sundays | 695 | 1 | Three to fifteen songs a day, by Latvian first line and page, named by their German originals, with a literal English gloss; an old witness for songs in Latvian, loaded after Appendix 8.A was frozen, which it does not count |
| Guðbrandur, *Vísnabók* (Hólar, 1612), its psalms on the Sunday Gospels | 75 | 1 | The psalm on the Gospel of each Sunday and feast, Advent to the 27th Sunday after Trinity, by first line, with a literal English gloss and the tune its heading names; Icelandic psalms, each by its own first line; an old witness in Icelandic, which Appendix 8.A does not count |
| The church order of Riga (1592), its songs for the seasons and the hymns of its Mass | 19 | 1 | The songs its hymnal prints for Christmas, by first line and leaf, and from its register the Easter and Ascension hymns of the leaves this copy lacks; and, from the order of 1530 that it reprints, as Sehling prints it, the German hymns its Mass names after the Alleluia on the ordinary Sundays, Christmas, Easter and Pentecost; Low German and Latin; an old German witness, which Appendix 8.A counts |
| Heczko, *Kancjonał czyli Śpiewnik dla chrześcijan ewangelickich* (Cieszyn, 1865; sixteenth edition, [1914?]), its choice of hymns for the Gospels and Epistles | 722 | 1 | Five hymns for the Gospel and five for the Epistle of each Sunday and holy day, by number, in Polish; named by the hymn they translate where the note and the text show it |
| Fiedler, *Kancyonał* (Brzeg, 1880; Robert Fiedler's revision, his preface of 1859), its register of hymns for the Sundays and feasts | 615 | 1 | The hymns its third register names by first line for the Gospel and the Epistle of each Sunday and feast, by page, in Polish; named by the German hymn that its register of hymns from the German gives, else as Heczko's Kancjonał names the same hymn |
| Jesperssøn, *Graduale* (Copenhagen, 1573; facsimile, 1935), its order of the Mass for the Sundays and feasts | 333 | 1 | The Danish hymns of the Mass of each Sunday and feast, Advent to the Sundays after Trinity: the Danish introit, the Danish Alleluia, the sequence, the songs from the pulpit, the offertory and the song after the blessing, a season's order on each day it is kept; named by the German or Latin hymn they translate; the workbook takes only the Danish Alleluia and the songs from the pulpit (51 rows); an old witness in Danish, which Appendix 8.A does not count |
| The Icelandic *Graduale*, Guðbrandur Þorláksson's (Hólar, 1594), its second edition (Hólar, 1607) and its sixth (Skálholt, 1691), the Masses for the Sundays and feasts | 310 | 3 | The hymn its Mass in Icelandic sings for the Alleluia and its sequence, each so named in the source, and the sequence of the Latin Mass where it prints one, Advent to the 27th Sunday after Trinity, a season's hymns on each day its rules give them (97, 99 and 114 rows); named by the German or Latin hymn they translate; old witnesses in Icelandic, which Appendix 8.A does not count |
| Bornemisza, *Prédikációk egész esztendő által minden vasárnapra rendeltetett evangéliomból* (Detrekő, 1584), the songs of each day's first sermon | 405 | 1 | The songs that the section "Ezkorra való éneklésről" (of the singing for this time) of the first sermon on each Sunday's and feast's Gospel names by their first words, Advent to the 27th Sunday after Trinity, in Hungarian, with a literal English gloss and the page of Bornemisza's hymnal of 1582 where the song begins; named by the German or Latin hymn where the text of the song in Bornemisza's hymnal of 1582 shows it, else by the Eperjes Gradual's title where the Gradual has the song, else by its own; the workbook takes only the day's songs (293 rows), not the Creed songs, the song before the sermon or the register of songs for trouble that Epiphany 4's section is; an old witness in Hungarian, which Appendix 8.A does not count |
| The Gospel book of the Evangelical Lutheran Church of Finland, *Evankeliumikirja* (1999; revised edition, 2021), its hymns of the day | 302 | 1 | The hymns of the day ("Pv") of each Sunday and holy day, two to five, by number in the Finnish hymnal of 1986; named by the hymn they translate where the church's own account of the hymn gives it |
| *The Lutheran Hymnary* (Minneapolis, 1913), its section "The Church Year" | 361 | 1 | The hymns it prints under each Sunday and holy day, one to twenty-two, and for Lent and Passion Week, by number; each is its own row of the Lutheran Hymn Index |
| The General Council's *Church Book* (1868; printing of 1900), its table of hymns for Sundays, festivals and other occasions | 1,283 | 1 | Five to fifty-three hymns to each Sunday, festival and occasion, by number, and no chief hymn among them; each named by its row of the Lutheran Hymn Index, by its CBUELC number, the additional hymns of the enlarged book (589-650) included; a modern witness |
| Paul Henkel, *Das neu eingerichtete Gesang-Buch* (2nd edition, New Market, Virginia: Ambrosius Henkel, 1812; first edition, 1810), its hymns on the Sunday and feast Gospels | 96 | 1 | The hymn or hymns printed under each Sunday and feast, on the Gospel, by number and first line; a modern witness in German |
| Paul Henkel, *Church Hymn Book* (2nd edition, enlarged by Ambrose Henkel, New Market: Solomon Henkel, 1838), its hymns for the Gospels and Epistles | 292 | 1 | Two or more hymns printed for the Gospel and for the Epistle of each Sunday and feast, by number and first line; a modern witness in English |
| *Psalmebog til Kirke- og Huus-Andagt* (Copenhagen, 1855; 81st printing, 1893), its list of High Mass psalms | 67 | 1 | One psalm for the High Mass of each Sunday and feast, by number; a modern witness in Danish |
| Löhe, *Die Episteln und Evangelien des Kirchenjahres* (Nürnberg: Sebald, 1861), its hymns for each day | 549 | 1 | Two to nine hymns a day, for the Epistle and the Gospel, by first line, drawn from old Lutheran lists; a modern witness |
| The Ohio Synod's *Gesang-Buch für Gemeinden des Evangelisch-Lutherischen Bekenntnisses* (Columbus, 1870), its list of hymns for the pericopes | 456 | 1 | Three hymns for the Epistle and three for the Gospel of each Sunday and feast, by number; a modern witness in German |
| Altenhausen near Magdeburg (c. 1870), its hymns as Th. Plügge remembers them (*Siona* 27, 1902) | 82 | 1 | The opening and chief hymns of a village's Sundays and feasts, each with its place in the service; no reading; the workbook takes the chief hymns (47 rows); a modern witness |
| Kern, "Vorschläge" (*Siona* 10, 1885), his hymns for the chief services | 580 | 1 | An opening hymn, a chief hymn and closing stanzas for the Gospel and for the Epistle of each Sunday and feast, by number in the Bavarian hymnal of 1854, each with its place in the service; the workbook takes the chief hymns (314 rows); a modern witness |
| The Norwegian Synod's *Psalmebog* (1870; printing of Decorah, 1890), its register of hymns for the Sundays, feasts and other occasions | 439 | 1 | Two to twenty-four hymns a day, by number, for the High Mass and for evensong; no reading; the workbook leaves out the evensong's (317 rows remain); a modern witness in Dano-Norwegian |
| Reuß, elder line, *Gesangbuch* (20th edition, Greiz, 1897), its hymns and stanzas for the Gospels and Epistles | 1,502 | 1 | About ten hymns or single stanzas for the Gospel and as many for the Epistle of each Sunday and feast, by number; a modern witness in German |
| *Das vermehrte Görlitzische Gesang-Buch* (Görlitz, 1807), its instruction on the hymns for the Sundays and feasts | 528 | 1 | Two to seven hymns for the Gospel and two to six for the Epistle of each Sunday and feast, by number; an older hymnal reprinted |
| The Magdeburg hymnal (Faber, 1817), its register of the hymns for the Gospels and Epistles | 1,074 | 1 | Five to twelve hymns for the Gospel and as many for the Epistle of each Sunday and feast, by first line and page; an older hymnal reprinted |
| The Lüneburg hymnal (12th edition, Stern, 1800), its list of hymns for the Gospels and Epistles | 1,518 | 1 | Hymns for the Gospel and the Epistle of each Sunday and feast, first with their openings, then by number alone; the register of 1770 |
| *Svenska Psalm-Boken af år 1819* (Chicago, 1884), its list of psalms for the High Mass texts | 4,367 | 1 | Hymns, by number, for the old Gospel of each Sunday and feast and for two series of new texts; the workbook takes the old Gospel's (1,729 rows); a modern witness in Swedish |
| The Ohio Synod's *Evangelical Lutheran Hymnal* (Columbus, 1908), its hymns for the Epistles and Gospels | 581 | 1 | Five hymns for the Epistle and five for the Gospel of each Sunday and feast, by number; a modern witness in English |
| *Common Service Book* (Philadelphia, 1918), its Table IX | 1,579 | 1 | Five to thirty-five hymns for each Sunday and festival, by number, with ranges taken hymn by hymn; no chief hymn; a modern witness |
| The Swedish Gospel book of 1921 (hymnal printing of 1932), its hymns after the High Mass texts | 273 | 1 | One hymn, or two, after the old Gospel and after each text of two new series; the workbook takes the old Gospel's (103); a modern witness |
| The Swedish handbook proposal of 1938 (SOU 1938:2) | 149 | 1 | A hymn for the entrance and one for the gradual of each Sunday and feast; the workbook takes the graduals (74); a modern witness |
| "Suggested Chief Hymns for ELH" (Bethany Lutheran College) | 70 | 1 | One chief hymn for each Sunday and feast, by title; a modern witness |
| *Lutheran Service Book* (2006), LCMS Worship's Hymn of the Day list | 226 | 1 | The hymn of the day in the one-year and the three-year lectionaries; the workbook takes the one-year's (128); a modern witness |
| LCMS Worship's hymn suggestions, one-year lectionary, 2024-25 | 400 | 1 | Entrance, hymn of the day, distribution and closing hymns; the workbook takes the hymns of the day (71); a modern witness |
| The EKD's *Ordnung gottesdienstlicher Texte und Lieder* (2018), its hymns of the week | 214 | 1 | Two hymns for each Sunday and holy day, by number in the *Evangelisches Gesangbuch*; a modern witness |
| Heber, *Hymns, written and adapted to the weekly church service of the year* (New York, 1827) | 89 | 1 | **Anglican.** His hymns for each Sunday and holy day, by first line |
| Wordsworth, *The Holy Year* (new edition, 1864), its calendar of hymns | 151 | 1 | **Anglican.** The hymns its calendar gives each Sunday and holy day, his own and those of its Supplement, by number |
| *A Selection of Psalms and Hymns for every Sunday and principal festival*, Diocese of Quebec (Toronto, 1834), its general index | 64 | 1 | **Anglican.** The hymn its index gives each Sunday and festival beside three psalms, by number |
| *The New Mitre Hymnal* (1875), its arrangement of hymns for every Sunday | 256 | 1 | **Anglican.** Four or more hymns for each Sunday and holy day, by number |
| *Common Praise* (twelfth edition, 1893), its hymns appropriate for particular Sundays | 427 | 1 | **Anglican.** Seven hymns for each Sunday and the chief holy days, by number |
| *The Sarum Hymnal* (Salisbury and London, 1868), its Kalendar | 115 | 1 | **Anglican.** The hymns that its Kalendar gives each Sunday and holy day after the third collect, by number |
| *The English Hymnal* (1906), its hymns arranged for Sundays and holy days | 61 | 1 | **Anglican.** The first hymn of the Holy Communion of each day, sung before the Gospel, by number |
| *A Selection of Psalms and Hymns, adapted in portions, for every Sunday and festival of the Church of England*, by a Layman (London, 1829) | 58 | 1 | **Anglican.** The morning hymn of each Sunday and holy day, by first line |
| Stretton, *Church Hymns; or, Hymns for the Sundays, Festivals and other Seasons of the Ecclesiastical Year* (London, 1850) | 195 | 1 | **Anglican.** The hymns it gives each Sunday and holy day, one to three, by first line |
| Ken, *Hymns for all the Festivals of the Year* (1721), in *Bishop Ken's Christian Year* (London, 1868) | 91 | 1 | **Anglican.** His poem for each Sunday and holy day, by first line; devotional verse, not hymns for congregational singing |
| Woodd, *A New Metrical Version of the Psalms of David; with an Appendix of Select Psalms and Hymns* (new edition, 1821; first printed 1794), Part II, "Select Psalms and Hymns, according to the Sundays, Holidays, &c." | 116 | 1 | **Anglican.** The hymns it gives each Sunday and holy day, one to six, by first line; the psalms of his metrical psalter that it names for each day (the introits) are left out |
| Wither, *The Hymnes and Songs of the Church* (London, 1623), the second part's songs for the feasts, saints' days, Rogation and Ember weeks | 37 | 1 | **Anglican.** One song to each feast and saint's day (two at Christmas), to Rogation week, St George's day and the Ember weeks, by number and first line; the song for every Sunday and those for other occasions are left out |
| Lowrie, "A Yearly Table of Hymns", in *The Living Church Annual and Churchman's Almanac* (Milwaukee, 1917) | 66 | 1 | **Anglican.** The morning hymn before the sermon of each Sunday and holy day, by number in the Hymnal of 1892 and first line |
| Douglas, "Notes on the New Hymnal", second series, in *The Living Church* (Milwaukee, 1921-22) | 106 | 1 | **Anglican.** The Sequence hymn of each Sunday and holy day, sung between the Epistle and the Gospel, with his alternatives, by number in the Hymnal of 1916 and first line |
| *The Hymnal 1940* (Protestant Episcopal Church in the U.S.A.), its Liturgical Index | 87 | 1 | **Anglican.** The Sequence hymn of each Sunday and holy day, "for the place of the ancient Gradual and Sequence in the Holy Communion", by number, with Hymnary.org's first line |
| *The Book of Common Praise* (Church of England in Canada, revised 1938), its table of hymns for the Sundays and holy days | 90 | 1 | **Anglican.** The morning service's "Praise (Sequence)" hymn of each Sunday and holy day, by number, with Hymnary.org's first line; a second number in a cell too |
| *The Parish-Clerk's Guide: or, the Singing Psalms used in the Parish-Churches suited to the Feasts and Fasts* (London, 1709), its psalms for the feasts and fasts | 71 | 1 | **Anglican.** One to nine portions of the Old Version for each of fourteen feasts, fasts and state days, by psalm and verse, with the first line of each portion from editions of 1705 and 1713; its portions for any Sunday are left out |
| Smart, "Hymns and Spiritual Songs for the Fasts and Festivals of the Church of England", in *A Translation of the Psalms of David* (London, 1765) | 35 | 1 | **Anglican.** His own hymn for each feast, saint's day and state day, by number and first line; poems, like Ken's |
| Romaine, *An Essay on Psalmody* (London, 1775), "a Collection out of the Book of Psalms, suited to every Sunday in the Year" | 182 | 1 | **Anglican.** Two psalms for the morning and one for the afternoon of each Sunday and chief holy day, by first line, the Old Version altered, with his notes; the workbooks take the 126 of the morning |
| Drummond and Miller, *Select Portions of the New Version of Psalms, for every Sunday throughout the Year* (10th edition, London, 1798; first edition, 1790) | 117 | 1 | **Anglican.** The two morning psalms of each Sunday, and the one psalm of each of five holy days and state days, by first line; the evening psalms are left out |
| Woodd, *The Psalms of David, and other Portions of the Sacred Scriptures* (3rd edition, London, 1800; first edition, 1794), "An Arrangement of Select Psalms and Hymns, according to the Sundays, &c. throughout the Year" | 124 | 1 | **Anglican.** The psalms and hymns it gives each Sunday and holy day, one to four, by page and first line; another choice than the edition of 1821 makes |
| Horne, *A Manual of Parochial Psalmody* (London, 1829), its arrangement of psalms and hymns | 317 | 1 | **Anglican.** The psalms and hymns of each Sunday and chief holy day at five places in the service, by number and first line, with the passage of the day that many refer to; the workbooks take the 66 before the morning sermon |
| Rorison, *Hymns adapted to the Church Services throughout the Christian Year* (2nd edition, London, 1860; first edition, 1850-51), its table of use throughout the year | 455 | 1 | **Anglican** (Scottish Episcopal). The hymns and psalms of each Sunday and chief holy day at seven places in the service, by number and first line; the workbooks take the 65 before the morning sermon |
| Cotterill, *A Selection of Psalms and Hymns for Public and Private Use, adapted to the Festivals of the Church of England* (1829), its index by the Sundays | 149 | 1 | **Anglican.** The psalms and hymns applicable to each Sunday's lessons, collect, Epistle or Gospel, one to nine, by page and first line |
| Alford, *Psalms and Hymns, adapted to the Sundays and Holydays throughout the Year* (London, 1844), its contents | 144 | 1 | **Anglican.** The one or two psalms and hymns of each Sunday and holy day, by number and first line |
| Woodford, *Hymns, arranged for the Sundays and Holy-days of the Church of England* (London, 1855), its table | 363 | 1 | **Anglican.** Two hymns for the morning and two for the evening of each Sunday and holy day, by number and first line; the workbooks take the 182 of the morning and Ember Week |
| *A Church Hymn Book*, compiled by three clergymen (1855), its hymns proper for Sundays and holy days | 249 | 1 | **Anglican.** Four hymns to a Sunday, one or two to most other days, by number and first line |
| Darling, *Hymns for the Church of England* (London, 1860), its table | 389 | 1 | **Anglican.** Four hymns or so to each Sunday and holy day, by number and first line; the workbooks take the first, 94, which he calls the most appropriate |
| Carlyle, *A Manual of Psalmody* (2nd edition, London, 1861), its calendar index | 498 | 1 | **Anglican.** Two psalms or hymns to each of the three services of a Sunday, and one list to each holy day, by number and first line; the workbooks take the 274 of the Sunday mornings and the holy days |
| *A Church Hymn Book for the use of Congregations of the United Church of England and Ireland* (3rd edition, Toronto, 1863), its table | 226 | 1 | **Anglican.** The hymns of the morning and evening of each Sunday and chief holy day, by number and first line; the workbooks take the 122 of the morning |
| Mercer, *The Church Psalter and Hymn Book* (rearranged edition, London, 1864), its hymns proper for Sundays and holy days | 441 | 1 | **Anglican.** Three hymns for the morning and three for the evening of each Sunday and chief holy day, with alternatives, by number and first line; the workbooks take the 222 of the morning |
| Green, *A Book of Church Hymns* (1865) | 257 | 1 | **Anglican.** The hymns printed under each Sunday and holy day, one to seven, by number and first line; the workbooks leave out the one marked for the evening |
| Alford, *The Year of Praise* (London, 1867) | 265 | 1 | **Anglican.** Four hymns to each Sunday and chief holy day and one to each other holy day, by number and first line; the workbooks take the 90 first ones, meant for the Introit |
| *The Hymnal Companion to the Book of Common Prayer*, with tunes (London, 1877), its tables of suitable hymns | 624 | 1 | **Anglican.** Eight hymns to each Sunday and four or so to each holy day, by number and first line |
| *The Westminster Abbey Hymn-Book* (London, 1883) | 187 | 1 | **Anglican.** The hymns printed under each Sunday from Advent to Trinity Sunday, mostly four, and under each holy day, by number and first line |
| *Songs of Praise*, enlarged edition (London, 1931), its hymns arranged for Sundays and other days | 51 | 1 | **Anglican.** The hymn of each day marked (G), the Gospel's, under the Communion, by number, with Hymnary.org's first line; the great days mark none |
| *The Book of Common Praise* (Church of England in Canada, 1908), its "Hymns for Sundays and Holy Days" | 650 | 1 | **Anglican.** Eight to ten hymns for each Sunday, by number, and two to four solos or anthems; the workbooks take the hymns (535) |
| "A Table of Hymns for 1914", in *The Living Church Annual* (Milwaukee, 1914) | 624 | 1 | **Anglican.** Four hymns for the morning and four for the evening of each Sunday and holy day of one year, by number in the Hymnal of 1892; the workbooks take the morning's (312) |
| *The 1662 Book of Common Prayer: International Edition* (InterVarsity Press, 2021), its liturgical index of hymns | 52 | 1 | **Anglican.** One hymn for the Epistle and one for the Gospel of each Sunday and holy day from Advent to the fifth Sunday in Lent, by title; unfinished |

#### Krusemark, and why only part of it is here

Krusemark collates seventeen lists (Stuckwisch, Gehrke, Reuning, Eckardt,
LCMS, ELS, Zion Detroit, Dietrich, Judisch, Thompson, Gerhardt, Carpzov,
Liliencron, Bach, Stiller, the LSB Hymnal Committee, and his own Years
A/B/C), explained in his own guide on pp. 95–96.

**His own series closes each occasion.** On most days it is Years A, B
and C. Where the three-year series does not run, it is one list headed
*Every Year*, or two headed *Even Year* and *Odd Year*. These are lists
of his own, loaded as the witnesses `Krusemark, Every Year`, `Krusemark,
Even Year` and `Krusemark, Odd Year`; a *Choir* heading inside a list is
only a subdivision of it. (Builds before October 2026 read *Every Year*,
*Even Year* and *Odd Year* as subdivisions, and so gave his picks to the
list printed before them: Stiller, the plan of c. 1700, Judisch, Zion or
the unattributed *Other*.)

**The pages after the occasions are not his lists.** His Explanation
(pp. 95–96) and two pages that only name saints' days (pp. 98 and 100)
are not read. Holy Innocents (p. 99) is, though its heading is set in
the text size and not as an occasion heading; it is loaded as
`Holy Innocents (28 Dec)`.

**Only his Hymn-of-the-Day entries are loaded — 1,047 of 6,749.** His
lists also carry opening, distribution, offering and closing hymns, which
are real data but are *not* chief hymns; mixing them in would destroy the
meaning of this table. The full extraction, with every entry and its
`hod` flag, hymnal siglum and number, is kept in
`hymn_tables/rows_krusemark_raw.json` if you want the rest.

**The Hymn of the Day is marked only by underlining**, and Word writes
underlines as thin filled rectangles rather than as a text attribute — so
`pdftotext` loses them entirely. `parse_krusemark.py` recovers them
geometrically, matching sub-2pt rules to the spans above them. Three
lists (Judisch, Liliencron, SELK) are wholly Hymns of the Day by
definition and carry no underlining; they are flagged from his guide
rather than from the page.

**His Easter numbering differs from this database's.** Krusemark counts
Easter Day as Easter 1, so his *Easter 2, Quasimodo Geniti* is the Sunday
recorded here as `Easter 1 (Quasimodogeniti)`. The mapping in
`merge_krusemark.py` shifts them back; be careful if you re-derive
occasions from his raw JSON, which preserves his own labels.

**His hymns are named by their numbers.** He gives each hymn by its title
and its number in a hymnal (LSB, TLH, WH, ELH, LW), which the source keeps
(`Gehrke (via Krusemark, Hymns ABC (2018); TLH 383)`). `export_xlsx.py`
names the hymn by that number, through the Lutheran Hymn Index
(`merge_krusemark.identify`, `index_rows.py`), as it names *Te Laudamus*'s.
991 of his 1,047 rows are named so: 610 as hymns of the lexicon, 381 as
hymns it lacks, which take the index's title for the row
(`merge_krusemark.index_title`), as *Te Laudamus*'s do. So his lists join
where they print different hymnals' wordings of one hymn, and join TL's and
the other modern lists' rows of it; two aliases of `export_xlsx.py` join the
Hymn of the Day table's "Soul, Adorn Thyself with Gladness" and "One Thing's
Needful, Lord This Treasure" to the index's titles. The other 56 are named by
title: his rows without a number (German or Latin titles, "Passion hymns",
the Hymnoglypt translations he cites without one), two pages of the
liturgy (LSB 198, 231), and two misprints, whose numbered rows do not bear
his titles (LSB 566 for 556, Carpzov's "Dear Christians, one and all,
rejoice"; LSB 906 for 942, Eckardt's "Kyrie! God, Father in heav'n
above"). His lists of the old usage (Carpzov, Bach, Stiller, the plan of
c. 1700: `merge_krusemark.HISTORICAL`) give a German hymn by the number of
a modern hymnal; where that number is a translation of the Latin hymn, the
hymn is its German version, which Liliencron's English column gives the same
title. The plan's "Come, Holy Ghost, Creator blest" (LSB 498/9) is Luther's
*Komm, Gott Schöpfer, Heiliger Geist*, and Carpzov's "O Christ, who art the
Light and Day" (LSB 882) is *Christe, der du bist Tag und Licht*, as the
Leipzig hymnals of 1605, 1627 and 1694 give them for Pentecost and
Invocavit. Builds before November 2026 read his titles alone. 55 rows were
then unmatched whose numbers name a lexicon hymn (Bach's *Das neugeborne
Kindelein* and *Nimm von uns, Herr, du treuer Gott*, the plan's *Helft mir
Gotts Güte preisen* and *Kommt her zu mir, spricht Gottes Sohn*, the modern
lists' *Such, wer da will, ein ander Ziel*); 16 were taken for a lexicon
hymn of a like title that their numbers deny; and 14 for another lexicon
hymn than their numbers name (LSB 696, *O Gott, du frommer Gott*, was *Auf
meinen lieben Gott*).

**His *Thompson* column is not loaded.** It comes from Jason Thompson's
dissertation (Appendix 2), which collates **Ludecus with twelve other
lists**, and Krusemark underlines the hymns that three or more of those
lists give (his p. 95). So the column is a tally, not a witness. Ludecus is
in this database in his own right, and Thompson's own transcriptions of
eight of his lists are loaded or checked against the corpus (*Thompson's
lists*, below). Counting the column as well would count those lists twice.
Its rows stay in `rows_krusemark_raw.json`. (Builds before this one loaded
its underlined rows as the witness `Thompson, diss. App. 2 (Ludecus +
twelve 16th-c. lists)`, and warned that Ludecus might be counted twice.)

The nine lists now loaded, Ludecus and Thompson's eight, account for most
of the column. Krusemark underlines 84 pairs of a day and a hymn. Counting
the hymns those lists give for the chief hymn and the sermon, the places
the column covers, 73 of the 84 pairs are given on the same day by at
least two of the nine lists, and 44 by three or more. The rest of the
column's support comes from lists of Thompson's that are not in this
folder.

**His *Liliencron* is not the Liliencron source above.** Krusemark's is a
single de tempore plan of c. 1700 taken from Paul Graff; the other is
Liliencron's concordance of fifteen hymnals, where "Liliencron" is the
compiler rather than a witness. They occupy different rows and do not
collide.

Liliencron's fifteen: Spangenberg 1545, Keuchenthal 1573, Selnecker,
Gesius 1601, Leipzig *Geistliche Lieder* 1605, Stiphelius 1607, Augsburg
1619, Liegnitz 1625–30, Helmstedt 1626, Schein 1627, Erhardi/Frankfurt
1659, Schleswig-Holstein 1665, Darmstadt 1687, Goslar 1687, Leipzig
*Kirchenandachten* 1694.

#### Thompson's lists

Jason Thompson, *A Handbook for Reconstructing 16th Century Lutheran
Masses* (doctoral dissertation, Indiana University, 2013), Appendix 2,
sets out the hymns of the Sunday and feast services in a number of orders
and hymnals. Eight of his lists are in `hymn_tables`, one text file to a
list: the list's name and year on the first line, then one line to a hymn,
`Occasion, Hymn`. **A hymn whose place in the service is not given in
parentheses is the chief hymn**; `(introit)`, `(before sermon)`, `(after
sermon)`, `(postlude)` and `(distribution)` name the others.

| File | In `hymns.db` as | Chief hymns | Other places |
|---|---|---:|---|
| `andorff 1567.txt` | `Antwerp (Andorff, 1567)` | 28 | — |
| `annaberg 1579.txt` | `Annaberg (1579)` | 132 | — |
| `eler 1588.txt` | `Eler, Cantica sacra (1588)` | 45 | introit, distribution, postlude |
| `magdeburg 1613.txt` | not loaded | 0 | after the sermon only |
| `magdeburg 1632.txt` | `Magdeburg (1632)` | 177 | — |
| `naumburg 1538.txt` | Sehling order, read from the corpus | (48) | introit, before and after the sermon |
| `anhalt 1551.txt` | Sehling order, read from the corpus | (14) | — |
| `pirna pre-1569.txt` | Sehling order, read from the corpus | (39) | introit |

*Andorff* is Antwerp, whose Lutheran congregation of the Augsburg
Confession had its church order printed in 1567. Franz Eler's *Cantica
sacra* is the Hamburg hymnal of 1588.

`parse_thompson.py` reads the files into `rows_thompson.json`, every place
in the service included, and `merge_thompson.py` loads the chief hymns of
the four lists outside Sehling, with the source `Witness (via Thompson,
diss. App. 2)`. Their `original_title` is Thompson's incipit; their English
titles come from the lexicon. A list that gives one hymn twice on a day is
counted once (one row of Magdeburg 1632). Thompson's "Christmastide",
"Eastertide" and "Trinitytide" are `Christmas season`, `Easter season` and
`Trinity season`; Appendix 8.A counts the first two for Christmas Day and
Easter Day, the feasts at their head.

The files are kept as Thompson gives them, and `parse_thompson.py` mends
their slips: misspelt occasions (`Triniyt 2`, `Quinquagelima`, `Micahel`)
and places (`intorit`, `psotlude`), misspelt titles (`halleuljah`, `Aus
tiefre not`), and a few readings set out in its `FIX`:
- `Allein nach dir Herr Jesu Christ`, which Thompson queries himself, is
  *Allein zu dir*, as Magdeburg 1632 has it on seven other Sundays;
- `Der Herr fährt auf mit grossem Schall` is the second line of Alber's
  Ascension hymn *Nun freut euch, Gottes Kinder, all*;
- `Der Tag der ist so` and `Christ unser Herr` (on St John the Baptist's
  day) are openings cut short.

The Latin introits, sequences and tracts, the litany and the Nicene Creed
are kept in `rows_thompson.json` without a title, as not hymns. A
reference to another day (`"as on Trinity 4"`) is not followed, as in
`parse_sunday.py`.

The lists add six hymns to the lexicon:
- *Kyrie, Gott Vater in Ewigkeit* and *Ich weiß, dass mein Erlöser lebt*,
  from Magdeburg 1632. The second is not Paul Gerhardt's hymn of that
  opening, which is later.
- *O Herr Gott, Schöpfer aller Ding* and *O Gott Vater in Ewigkeit*, from
  Antwerp.
- *O Jesu Christ, dein Nam, der ist*, from Antwerp, which Liliencron's
  hymnals and Ludecus also give and which the lexicon lacked.
- The Pentecost antiphon *Komm, Heiliger Geist, erfüll die Herzen deiner
  Gläubigen*, which Antwerp and Ludecus both give beside Luther's *Komm,
  Heiliger Geist, Herre Gott*. Ludecus's antiphon had been read as Luther's
  hymn.

**What the lists check.** Three of the lists are Sehling orders that
`parse_sunday.py` reads from the corpus. `parse_thompson.py --compare`
sets Thompson's chief hymns beside that reading, day by day:

| Order | Days that agree | Where they differ |
|---|---:|---|
| Naumburg 1537/38 | 45 of 47 | Thompson follows the order's "likewise" from Christmas to the Purification, which this database does not follow; and he gives the apostles' hymn to the apostles only, where the order gives it to St John the Baptist too |
| Anhalt 1551 | 6 of 13 | Thompson spreads the Advent hymn over the four Sundays; takes the Purification hymn, which the order sets before the early sermon and "before the epistle" (corrected from "before the gospel", Sehling notes) and at vespers, where this database takes only the hymn before the gospel; and gives only the first of the nine hymns that the order rotates after Trinity |
| Pirna | 39 of 42 | Thompson gives no second hymn for Advent 1, 2 and 4, which the order has |

So the corpus reading stands, but for Pirna. Its list names two German
hymns for most Sundays, and builds before this one took both. Thompson
marks the first as the introit, and the order's feasts bear him out: for
the Ascension it names the introit *Viri Galilaei*, the Kyrie, the gradual
and the sequence, and then *Christ fuhr gen Himmel*. `parse_sunday.py` now
takes only the last hymn of each Pirna day, and 38 introit hymns have left
the table.

#### Te Laudamus

`hymn_tables/TL_Chief_Hymns.md` is the table of chief hymns of *Te Laudamus*
(2024), one line to an occasion, each hymn named by its number in the
hymnal: `Advent 1: 151`. A number can carry the letters of the parts or
settings the hymnal prints (`159a/b`, `204a/b`); a slash joins two numbers
of one hymn (`202/203a/b`: TL prints *O Mensch, bewein dein Sünde groß* as
202 and 203), and `OR` gives a second hymn for the day (`Trinity 4: 274 OR
275`). `merge_te_laudamus.py` loads the 85 chief hymns of its 84 occasions,
with the source `Te Laudamus (2024) (via its chief-hymn table; TL 151)`.

Each number is looked up in TL's index of hymn titles (`Hymnal Index/Hymnary
Tables and PDFs/Te Laudamus/te_laudamus_index.csv`), which gives the row its
`original_title` as TL prints it (*From Heaven High I Come to Earth*), and in
the Lutheran Hymn Index, whose row names the hymn: the hymn of the lexicon
matched to that row (`index_titles.INDEX`; of a Latin hymn and its German
version on one row, the one the row's German or Latin title is, so TL 169,
Luther's *Christum wir sollen loben schon*, is not *A solis ortus cardine*).
56 rows are hymns of the lexicon. The other 29 are later hymns the lexicon
does not hold (Gerhardt's *O Haupt voll Blut und Wunden*, Neumark's *Wer nur
den lieben Gott lässt walten*, Rinkart's *Nun danket alle Gott*, the *Dies
irae*, ...), and keep their English titles, as the other modern lists do.
`common_english` is the title the index gives the row (`index_titles.title`).

The occasions are those of the other modern lists (Krusemark's): `Christmas`,
`Sunday after Christmas`, `Quinquagesima (Estomihi)`, `Easter 5
(Rogate)`; TL's *Epiphany 6 (Transfiguration)* is `Epiphany
6`, the Sunday whose old gospel is the Transfiguration, and *Holy Saturday
(Matins)* is `Holy Saturday`. An entry for two services keeps them together:
`Christmas (Midnight & Dawn)`, `Easter Evening & Easter Monday`, `Pentecost
Evening & Pentecost Monday`.

`export_xlsx.py` identifies TL's rows by their numbers
(`merge_te_laudamus.canonical`, through `index_rows.py`, as it does
Krusemark's, LBW's and the SBH list's), since an English title can stand for two
hymns (*If God Had Not Been on Our Side*: see *Hymn identity across
languages*). `bridge.py` has four more index titles that the modern lists
give (*Of the Father's Love Begotten*, *O Mortal, Mourn Thy Grievous Sin*,
*We Thank Thee, Jesus, Dearest Friend*, *O Lord, We Praise Thee*), so their
rows and TL's are one hymn in the workbook. *Te Laudamus* is a modern witness
and is not counted in Appendix 8.A (`MODERN` in `appendix_8a.py`).

#### Lutheran Book of Worship

`Hymnal Index/LBW-hotd/` holds the three pages of *Lutheran Book of
Worship*'s "Hymns for the Church Year" (1978, pp. 929–931), and
`hymn_tables/LBW_Hymns_Church_Year.csv` transcribes them: every hymn of each
Sunday and festival, 240 on 66 days, with its LBW number, its star and the
letters of the lectionary years it suits. Every number agrees with the title
the Lutheran Hymn Index gives its row. A star marks the hymns "which
constitute a contemporary adaptation of the traditional Lutheran de tempore
series", and `merge_lbw.py` loads only these, 82 on 63 days, as the chief
hymns of one witness, `Lutheran Book of Worship (1978)`, as only Krusemark's
Hymns of the Day are loaded. Of the starred hymns, those without letters
serve every year of the three-year lectionary and the others the years they
name, so a day's rows are those of all three years. The source keeps LBW's
day and letters: `Lutheran Book of Worship (1978) (via its Hymns for the
Church Year, 13 Pentecost; LBW 303, A)`.

LBW's days are those of the three-year lectionary, whose Sundays read other
Gospels than the old series'. They take this database's labels by their
place in the church year:

- Easter Day is the first Sunday of Easter, so *2 Easter* is `Easter 1
  (Quasimodogeniti)` and *7 Easter* `Sunday after Ascension (Exaudi)`.
- The Holy Trinity is the first Sunday after Pentecost, so *2 Pentecost* is
  `Trinity 1` and *27 Pentecost* `Trinity 26`. *Christ the King*, the last
  Sunday after Pentecost, is `Trinity 27`, the last Sunday of the year.
- *Baptism of Our Lord* and *Transfiguration* take the labels of the modern
  one-year lists, `Baptism of Christ (Octave of Epiphany)` and
  `Transfiguration`, and the *Sunday of the Passion* is `Palm Sunday`.
- *7 Epiphany* and *8 Epiphany*, which the old series lacks, are `Epiphany 7`
  and `Epiphany 8`.

So a day's LBW hymn need not be the hymn of the same Gospel: LBW's Good
Shepherd Sunday, *4 Easter*, is `Easter 3 (Jubilate)`. On 11 days the old
witnesses give LBW's hymn for the same day, most of them feasts (*Nun komm*
on Advent 1, *Christ lag* at Easter, *Komm, Heiliger Geist* at Pentecost);
after Trinity, where the three-year readings part from the old ones, hardly
ever.

Each hymn is found by its LBW number through `index_rows.py`, as TL's are.
39 rows are hymns of the lexicon; the other 43 are hymns it lacks (Coffin's
*Iordanis oras praevia*, Kingo's and Ingemann's Danish hymns, English hymns
from Wesley to Franzmann), which keep the index's English titles. A hymn
whose index row is another translation of a lexicon hymn than the row the
lexicon names it by keeps its own row's title: LBW 284, "Creator Spirit,
heav'nly dove", is *Veni creator Spiritus* by its row's original, but its
row is not that of "Come, Holy Ghost, Creator Blest".
`original_title` is LBW's title as printed, `common_english` the index's
title for the row. *Lutheran Book of Worship* is a modern witness and is not
counted in Appendix 8.A.

#### The Service Book and Hymnal's Hymn of the Week

The *Service Book and Hymnal* (SBH, 1958) appointed no chief hymns, but the
American Lutheran Church set out a Hymn of the Week for it in 1965: one hymn
to each Sunday and festival, in *The Hymn-of-the-Week Songbook* (Augsburg,
1965) and on three records, *a Time for Singing: around the year with the
Hymn-of-the-Week*, whose sleeve indexes the 62 hymns by the seasons. A
photograph of the sleeve is in the owner's Google Drive (`Hymnal Project/Large
PDFs/Hymn of the week - a songbook (SBH Companion).jpg`), and
`hymn_tables/SBH_Hymn_of_the_Week.csv` transcribes its index: each hymn's
side, its page in the songbook, the heading it stands under, its title, its
SBH number and the day it falls on. `merge_sbh.py` loads the 62 as one
witness, `Hymn of the Week (SBH, 1965)`, with the source `Hymn of the Week
(SBH, 1965) (via a Time for Singing, side 4; SBH 374, songbook p. 37)`.

The sleeve lists the hymns "in the order of their appropriateness for the
seasons of the church year", and the order of the records is the order of
the year; the songbook's pages are not (below). The records are stacked,
sides 1–3 playing first and 4–6 after, and the sleeve prints sides 4, 5 and
6 from right to left under sides 3, 2 and 1. Read so, its seasons hold one
hymn to a day:

- Advent 1–4; Christmas, the Sunday after Christmas and `Christmas 2`;
- the Epiphany, Epiphany 1–4 and the `Transfiguration`, which the SBH keeps
  on the last Sunday after the Epiphany;
- the three 'Gesima Sundays, Lent 1–5, Palm Sunday and Good Friday;
- Easter, Easter 1–5, the Ascension and Exaudi;
- Pentecost, the Holy Trinity and Trinity 1–27 (the sleeve's four "cycles" of
  the Trinity season), ending with *Wake, Awake* on Trinity 27;
- the Reformation and All Saints' Day.

The Gospels bear the order out: *The King of Love My Shepherd Is* falls on
Misericordias Domini, *O Bread of Life* on Laetare, *Take My Life* on
Trinity 9 (the unjust steward), *Deck Thyself with Joy and Gladness* on
Trinity 20 (the wedding garment) and *Shepherd of Tender Youth* on Trinity
24 (Jairus's daughter). The days of the third Christmas hymn and the sixth
Epiphany hymn are the editor's reading: a hymn of the week goes with a
Sunday, New Year's Day falls in the week of the Sunday after Christmas, and
*God's Word Is Our Great Heritage* suits the Transfiguration's "hear him"
and its Epistle's "more sure word of prophecy" (2 Peter 1:19). On 10 days
its hymn is one the old witnesses give for the same day (*Vom Himmel hoch*
at Christmas, *Komm, Heiliger Geist* at Pentecost, *Wachet auf* on Trinity
27).

The pages are probably not misprinted, though 12 and 46 stand twice and 11,
33, 55 and 63 are wanting. Two short hymns seem to share each of pages 12
and 46 (*Children of the Heavenly Father* and *Come, Thou Bright and Morning
Star*; *My God, How Wonderful Thou Art* and *In Christ There Is No East or
West*), and four long hymns to run from a left-hand page across the opening
(*Of the Father's Love Begotten*, 10–11; *Come, Holy Spirit, God and Lord*,
32–33; *Ye Watchers and Ye Holy Ones*, 54–55; *For All the Saints*, 62–63),
so that the 62 hymns fill pages 1–64 exactly. Three times the songbook
leaves the order of the year so that a long hymn starts on a left-hand page:
*Jesus Shall Reign* (Epiphany 3) stands on 9, before Epiphany 1; *Ye
Watchers* (Trinity 22) before Trinity 21's hymn (56); *For All the Saints*
(1 November) before the Reformation's (64). Where the pages and the records
part, the readings side with the records: *Lord, Keep Us Steadfast in Thy
Word* goes with Trinity 21's "sword of the Spirit, which is the word of God"
(Ephesians 6:17), and *O Lord of Life* (61, after Trinity 26 and 27) with
Trinity 25's dead in Christ (1 Thessalonians 4:13–18). The songbook itself
has not been seen.

Each hymn is found by its SBH number through `index_rows.py`. The index
numbers the SBH's hymns of two tunes 8a and 8b, which the sleeve cites as 8
(`index_rows.rows_lettered`). 17 are hymns of the lexicon; the other 45,
English hymns for the most part, keep the index's English titles.
`original_title` is the sleeve's title, `common_english` the index's title
for the row. The list is a modern witness and is not counted in Appendix 8.A.

#### The Finnish church handbooks

Four Finnish church handbooks (*Käsikirja*) of the seventeenth century give
a hymn for each Sunday and feast, sung between the Epistle and the Gospel:
the gradual hymn (*graduaalivirsi*), "a psalm or hymn of praise drawn out of
Scripture", as the handbook of 1614 puts it. The scans are in `Hymnal
Index/Hymnal PDFs for hotd/`:

| Witness | Scan | PDF pages | Rows | Days |
|---|---|---|---:|---:|
| `Finnish handbook (Sorolainen, 1614)` | `Sorolainen 1614.pdf` | 38–43 | 90 | 67 |
| `Finnish handbook (Elimaeus, 1629)` | `Elimaeus 1629.pdf` | 32–35 | 84 | 68 |
| `Finnish handbook (Gezelius, 1669)` | `Gezelius 1669.pdf` | 30–33 | 88 | 67 |
| `Finnish handbook (1694)` | `Karoliininen Käsi-kiria 1694.pdf` | 65–81 | 295 | 80 |

Olavi Rimpiläinen's study of the chief service in the diocese of Viipuri
(*Päiväjumalanpalvelus Viipurin hiippakunnassa puhdasoppisuuden aikana*,
1980) led to them: his appendices give the 1629 list and set the 1614 and
1694 lists side by side. The lists here are read from the prints, which
correct him in places; the transcriptions' notes say where:

- the 1614 handbook's "Vdhen wuoden päiven" is the name of New Year's Day,
  set in the type of the hymns, and not a hymn: the 1629, 1669 and 1694
  handbooks print it as a heading over the same hymn;
- his table leaves out two of the 1694 hymns (*Kylwäjä Siemenens* on
  Sexagesima, *Kehu Kielen* on Palm Sunday) and the last four for the days
  of thanksgiving, fasting and prayer, gives *Mailman menon turhudest* twice
  on Trinity 26, and marks the Nunc dimittis of 1614 at the Purification
  "Sama" (the same) for 1694, which does not have it;
- his reprint of the 1629 list has "synnisie" for "synnisit", "Betlehem",
  the heading "Pyhiltä" for "Pyhinä", and *O laupias HErra Jumala* without
  "Isä".

His appendices do not give the list of the handbook of 1669, Bishop
Johannes Gezelius's (*Käsikiria Jumalan Palweluxesta ja Christilisistä
Kircon menoista*, Turku: Peter Hansson, 1669), which is read from its scan
alone. It is the list of 1614 again, hymn for hymn, with these differences:
Christmas and Easter have one hymn each, the first of the two of 1614 (at
Easter in the wording of 1694, *Jesus Christus uhrix meille*, "a sacrifice
for us", for *vfrixi tuli*, "became a sacrifice"); the New Year is a day of
its own, its name in the margin with the others', and it and the Baptism of
Christ stand in the order of 1694; and the Holy Week hymn that 1614 prints
as "O Jesu cuin." is printed in full, *O Jesu cuings olet pijnattu*.

Each transcription (`hymn_tables/Sorolainen_1614_Gradual_Hymns.csv`,
`Elimaeus_1629_Gradual_Hymns.csv`, `Gezelius_1669_Gradual_Hymns.csv`,
`Karoliininen_1694_Gradual_Hymns.csv`) gives, row by row in the order of the
print: the PDF page; the heading and number the hymn stands under; its title
as printed; a literal English gloss; the day; the German, Latin, Swedish or
Danish hymn it translates, where that can be told; the lexicon's title for it;
for a hymn the lexicon lacks, the title another witness has it under
(`same_as`); how sure the identification is; and a note. Hands later than the
print have added hymns in the margins of the 1614 copy; these are not
transcribed. The 1669 transcription takes its glosses and identifications from
the 1614 rows of the same hymns, so that the two name them alike.

**Identification.** The Finnish hymns are mostly translations, of German
hymns above all, and many incipits render the German word for word: *Ole
kijtetty JEsu Christ* is *Gelobet seist du, Jesu Christ*, *Linna luja on
Jumala* is *Ein feste Burg ist unser Gott*, *Juur Wirtais wieres Babylon*
is *An Wasserflüssen Babylon*. For the rest two later books help. The Swedish
hymnal of 1695 sets nearly the same hymns on the same days (*The Swedish
hymnal*, below), and Högmarck's account of it (1736) names the originals of
most of them. The old Finnish hymnal of 1701 has the hymns' whole texts; it was
read in its printing of 1877 (*Suomalainen wirsi- ja ewankeliumi-kirja*,
archive.org, `suomalainenwirs00unkngoog`). The notes give a hymn's number in
both books.

A hymn is `certain` when it renders the original, `probable` when it agrees
with it in sense, or is the same psalm's or the same Gospel's hymn on a day
that suits it, and `possible` when it could be one of two hymns or is guessed
from the day. Only certain and probable identifications name the hymn in
`hymns.db` (`canonical()` and `name()` in `merge_finnish.py`); a possible one
stays in the note. Of the 557 rows, 491 are named by the hymn they translate:

| Handbook | By the lexicon | By another witness's title | By another handbook's spelling | By their own title | Rows |
|---|---:|---:|---:|---:|---:|
| 1614 | 46 | 31 | 10 | 3 | 90 |
| 1629 | 46 | 30 | 5 | 3 | 84 |
| 1669 | 46 | 32 | 6 | 4 | 88 |
| 1694 | 156 | 104 | 1 | 34 | 295 |

The second column holds the hymns the lexicon lacks. Most have the title of
the Swedish list, as *Isä Jumala kijttäkäm* has *Gudh Fader wilje wij prisa*.
The third holds hymns whose original is not known, spelled as one of the other
handbooks spells them, so that the four agree. The last column has the hymns
that stand in one handbook only or lack an original, among them the Athanasian
Creed in verse and the Nunc dimittis. Two hymns call for a word:

- *Tule Pyhä Hengi luoja*, the Veni Creator, is counted as Luther's German
  version of it, *Komm, Gott Schöpfer, Heiliger Geist*, by the editor's choice;
- *Jos eij HErra auta meitä*, a Psalm 124 hymn, was counted until December 2026
  as Luther's *Wär Gott nicht mit uns diese Zeit*. Its text in the old Finnish
  hymnal (no. 85, seven stanzas) shows that it is the other German hymn on the
  psalm, Jonas's *Wo Gott der Herr nicht bei uns hält*: the enemies who would
  swallow us, the waves that thirst for blood and God's name made a cloak for
  knavery are Jonas's. The Swedish and the Riga lists have Jonas's hymn on the
  same three days, Epiphany 4, Trinity 17 and the Conversion of St Paul.

**Days.** The 1614, 1629 and 1669 handbooks give one hymn to a day, now and
then two; the 1694 handbook three or four to most days, and twelve at
Pentecost. All of a day's hymns count for it, as the several hymns of one
day do for any witness. The days take this database's labels:

- the handbooks keep the Transfiguration on the 7th Sunday after Trinity
  ("Transfigurationis Christi" between VI and VIII in 1614, no. 7 in 1629,
  "Transfig. Christi" between VI and VIII in 1669, "VII. Christuxen
  kirkastamisest" in 1694), and that Sunday's hymns are the
  `Transfiguration`'s;
- the 1614, 1629 and 1669 handbooks give `Septuagesima & Sexagesima` one
  heading; the 1614 and 1629 handbooks print the `Baptism of Christ (Octave
  of Epiphany)` between Christmas and New Year, the 1669 and 1694 handbooks
  between New Year and the Epiphany;
- the week before Easter ("Timmintaij wijckon", 1614; "Tymindä wijcoll",
  1669) is `Holy Week`;
- the 1629 handbook adds a 27th Sunday after Trinity: it gives the second of
  the 1614 handbook's two hymns for Trinity 22 a Sunday of its own and moves
  the hymns after it down one (Rimpiläinen, n. 40);
- the 1694 handbook's sixth Sunday after the Epiphany has the three hymns of
  the 27th after Trinity, to which it refers the singer;
- new to the database are `St Matthias (24 Feb)`, from all four, and from
  the 1694 handbook `St Andrew (30 Nov)`, `St Thomas (21 Dec)`, `SS Philip
  and James (1 May)`, `St Bartholomew (24 Aug)`, the `Rogation days`
  (*Rucous Päiwinä*, which Rimpiläinen equates with the Swedish handbook's
  *gångdagar*) and the `Days of public thanksgiving, fasting and prayer`.

**What they show.** The handbooks sing many of the German *de tempore* hymns
in Finnish on the same days. Of the 60 days of Appendix 8.A for which it
gives a hymn, the 1614 handbook gives on 27 a hymn that the German witnesses
give for the day, and on ten the table's leading hymn: *Wohl dem, der in
Gottes Furcht steht* on Epiphany 2, *Es ist das Heil uns kommen her* on
Septuagesima and Trinity 6, *Ein feste Burg* on Invocavit, *Ich ruf zu dir* on
Reminiscere, *Vater unser* on Rogate, *Komm, Heiliger Geist* at Pentecost, *Es
war einmal ein reicher Mann* on Trinity 1, *Ach Gott, vom Himmel* on Trinity 8
and *Nun lob, mein Seel* on St Michael's Day. On Epiphany 4 it has the second
of the table's two hymns, *Wo Gott der Herr nicht bei uns hält*. The 1629
handbook agrees on 26 days and the 1669 handbook on 27, each with the same ten
leading hymns; the 1694 handbook agrees on 47 of 62, and has the leading hymn
on 23.

Most of the other Finnish hymns are in the Swedish hymnal, and many of these
retell the day's Gospel: *Taivan waldacunda on wedhetty* (the labourers in the
vineyard) on Septuagesima, *Yxi ricas mies wäkeva työs* (the great supper and
the wedding feast) on Trinity 2 and 20, *Jumala on wedhetty miehen werraxi*
(the lost sheep) on Trinity 3, *Jerusalem pyhä caupungi* on Trinity 10, *Yxi
cuningas tahdoi lucu laske* (the unforgiving servant) on Trinity 22. All of
these are in the list of 1614, so the scheme is older than the Swedish hymnal
of 1695.

**Appendix 8.A.** The handbooks are old witnesses, but Appendix 8.A, a
table of the German orders and hymnals, does not count them, nor the Slovak
lists, Závorka's Czech hymnal, the Eperjes Gradual and Bornemisza's Hungarian postil, Jesperssøn's Danish gradual, Guldberg's Danish hymnal, Guðbrandur's Icelandic *Vísnabók* and the Icelandic *Graduale* below (`OTHER_LANGUAGES` in `appendix_8a.py`;
the book's §8.A.1). `appendix_8a.py --other-languages` prints the table with
all of them counted, and `--stats` names the days whose hymns would change,
for each group and for all six. The four Finnish handbooks would change 17
days. They would add a hymn on seven: *Es ist das Heil* on Sexagesima, *Christ,
unser Herr, zum Jordan kam* on Advent 4, *Ich ruf zu dir* on Jubilate, *O Herre
Gott, begnade mich* on Trinity 3, *Nun lob, mein Seel* on Trinity 19, *Nun
komm, der Heiden Heiland* at the Annunciation, and *Riemuitcan Maa Taiwas
wahwast* on the apostles' days. On Epiphany 4 the two hymns on Psalm 124,
Luther's and Jonas's, would stand level, with 15 of 27 witnesses each. On nine
others hymns would fall below the line: *Ihr lieben Christen, freut euch nun*
on Advent 2 and the last Sundays, *Vom Himmel kam der Engel Schar* on Christmas
Day, *Wo Gott der Herr* on Lent 5 (which would then have no hymn), *Christe,
der du bist Tag und Licht* and *Ich ruf zu dir* on Invocavit, *Ein feste Burg*
on Reminiscere, *Gott der Vater wohn uns bei* on Oculi, *Nun freut euch, lieben
Christen gmein* on Palm Sunday and *Kommt her zu mir* on Trinity 1. The book's
§8.A.4 still gives the 14 days of the time before the hymns were named; it is
left as it is until the appendix is taken up again.

`merge_finnish.py` loads the four lists after `merge_sbh.py`, with sources
such as `Finnish handbook (1694) (via its gradual hymns; item 47, PDF p.
68)`.

#### The Slovak lists (Ruščin)

The Slovak Lutherans sang in Czech, from Juraj Tranovský's *Cithara
Sanctorum* (Levoča, 1636) and its later editions. Peter Ruščin's article
on the songs on the Sunday Gospels (*postilové piesne*) and the lists of
songs for the Sundays of the church year in the Slovak Lutheran sources of
the Baroque ("Postilové piesne a rozpisy spevov na nedele cirkevného roka v
slovenských evanjelických prameňoch obdobia baroka", in *Pramene slovenskej
hudby XI: Hudba a liturgia*, Bratislava, 2023, pp. 133–154; the volume is
`Hymnal Index/Hymnal PDFs for hotd/Pramene slovenskej hudby Hudba a
liturgia.pdf`) sets out in its Table 2 (pp. 146–151, PDF pp. 148–153) the
songs that five sources give for the Sundays after Trinity:

| Source | Rows | Loaded as |
|---|---:|---|
| The register of the *Cithara Sanctorum* (Levoča, 1674), "Poznamenání písní některých k obecným nedělím po sv. Trojici případných" | 99 | `Cithara Sanctorum (Levoča, 1674)` |
| The manuscript hymnal B III-107 of the Literary Archive of the Slovak National Library, Martin, from central Slovakia | 40 | `Slovak manuscript B III-107 (c. 1674-1720)` |
| Eliáš Mlynárových, *Písniční knížečka*, 2nd ed. (Kežmarok, 1707), its "Nedělní písničky na evangelia" | 27 | not loaded |
| Matej Bodó, *Zvuk evangelium věčného* (1743) | 27 | not loaded |
| Ján Blasius, *Rozkoše aneb Okrasa domu Božího* (1741, 1745) | 28 | not loaded |

Ruščin's Table 1 gives the order of the seventeenth-century service: after
the Epistle a hymn "de tempore" or a song on the Gospel; after the Gospel
the Creed (*My všickni věříme*); after the sermon a hymn "de tempore" or
one of the register. Tranovský left the cantor to choose the hymns of the
day, and the Levoča editions of the Cithara from the second half of the
century added the register for the Sundays after Trinity, which the seasons
did not guide: four hymns to a Sunday, for 25 Sundays. The editions of the
eighteenth century extend it to the whole year, with up to eight or nine
hymns to a day; Ruščin does not set that register out, but that of the
edition of Leipzig, 1737, is loaded from the hymnal itself (*The Cithara
Sanctorum (1737)*, below).
The manuscript B III-107, which Ruščin dates c. 1674–1720 (1674–1710 in the
table, 1655–1720 in his abstract), gives the songs a congregation sang
before and after the sermon ("po kázni") on these Sundays: songs on the
Gospel by Jakub Kunvaldský or of unknown origin, and hymns of the register.

The register and the manuscript are lists of the hymns of the day, and
`merge_slovak.py` loads them as two witnesses, after `merge_finnish.py`,
with sources such as `Cithara Sanctorum (Levoča, 1674) (via Ruščin's table;
item 1, PDF p. 148)`. The three collections are not loaded: each gives its
author's own new text on each Gospel, sung to a known tune, which no other
witness can share, and Ruščin finds that they were little sung in church.

`hymn_tables/Ruscin_Slovak_Trinity_Songs.csv` transcribes all five columns,
221 songs. For each it gives the Sunday and its Gospel; the source; the
title as printed; a literal English gloss; the tune it names ("♪"), with
the German hymn of that tune where it is clear; "after the sermon" for the
manuscript's songs so marked; the day; the German or Latin hymn it
translates; the lexicon's title; how sure the identification is; and a
note. The identifications follow the rules of the Finnish lists. The Czech
Psalm 124 hymn *Jestliť Bůh s námi nebude*, on Trinity 23, is counted as
Jonas's *Wo Gott der Herr nicht bei uns hält*, the commoner of the two
German Psalm 124 hymns on that day, by the editor's rule for the Finnish
Psalm 124 hymn.

**What they show.** 27 of the register's 99 hymns are identified as certain
or probable, 21 of them hymns of the lexicon, and many of them are the
German hymns of the day in Czech. On 12 of its 25 Sundays the register gives
a hymn that the German witnesses give for the same day, and on 5 the
leading hymn of Appendix 8.A: *Es war einmal ein reicher Mann* on Trinity 1,
*Vater unser* on Trinity 7, *Ach Gott, vom Himmel sieh darein* on Trinity 8,
*Es ist das Heil uns kommen her* on Trinity 13 and *Wo Gott der Herr* on
Trinity 23. *Warum betrübst du dich, mein Herz* (Trinity 15), *Dies sind die
heilgen zehn Gebot* (Trinity 18) and *Aus tiefer Not* (Trinity 19) are
among the other hymns the table shows for their days. Of the manuscript's
40 songs, 6 are identified as certain or probable. Three identifications
rest on Heczko's Polish hymnal (1914), which has these Czech hymns in
Polish with their authors' names (*Má duše se nespouštěj*, *V tebeť sem ó
můj Bože*, *Zachovej nás při svém*; see *Heczko's Kancjonał (1914)*).

**Appendix 8.A.** Like the Finnish handbooks, the Slovak lists are old
witnesses in another language than German, and Appendix 8.A does not count
them. Counted alone, they would change six days: Trinity 15 would have *Warum
betrübst du dich, mein Herz* at its head, above *Vater unser*, and Trinity 19
*Aus tiefer Not*, above *Allein zu dir*; Trinity 18 would have *Dies sind die
heilgen zehn Gebot* level with *Es ist das Heil uns kommen her* (15 of 30
each); Trinity 20 would gain *Wie schön leuchtet der Morgenstern*; and Trinity
23 would lose *Wär Gott nicht mit uns diese Zeit*, and the last Sundays *Ihr
lieben Christen, freut euch nun*.

#### The Elberfeld hymnal (1898)

The *Gesangbuch für die Evangelisch-Lutherische Kirche* (Elberfeld: Verlag
des Lutherischen Büchervereins, 1898), which the Gießen University Library's
record gives to the Evangelisch-Lutherische Kirche Altpreußens, the Old
Lutheran church of Prussia, has in its appendix a table of the
Epistles and Gospels with their hymns, "Verzeichnis der Episteln und
Evangelien mit Liedertafel" (appendix pp. 79–82). For each of 77 Sundays
and festivals, from Advent 1 to the 27th Sunday after Trinity, with the
second and third days of the high feasts, the feasts of the Virgin, St John
the Baptist and St Michael, the Reformation and the dedication of a church,
it gives a psalm, the Epistle and the Gospel, and against each reading three
hymn numbers ("Liedernummer"): six hymns to a day, 462 references to 310 of
the book's 744 hymns. The order of service at the front of the book does not
say where they are sung; it names only the creed hymn (no. 192 or 193) and
the Amen after a spoken creed (no. 246). So all six count for the day, as the several
hymns of one day do for any witness.

The repository has the book as the text and ALTO XML of the library's
digitization of its copy, Gb 195 (`Hymnal Index/Hymnal PDFs for
hotd/Gesangbuch für die Evangelisch-Lutherische Kirche.txt` and `.xml`;
urn:nbn:de:hebis:26-digisam-123435). Their OCR loses the numbers of the
table and of the alphabetical register of first lines (appendix pp. 83–92),
so both were read from the library's page images (its images 751–754 and
755–764, at digisam.ub.uni-giessen.de). The register sets 95 against three first lines and
270 against two; the hymns so numbered were read in the body of the book.

`hymn_tables/Elberfeld_1898_Liedertafel.csv` gives, for each reference, the
page and image; the day as printed and its psalm; the reading and its
pericope as printed; the hymn's place among the reading's three; its number;
its first line as the register prints it, cut short; a literal English
gloss; the day's label; the lexicon's hymn; the hymn's row in the Lutheran
Hymn Index, by a hymnal number on it (`index_ref`, since a row's id moves as
rows are added to the index), and that row's title; the common English title; and a note.
`merge_elberfeld.py` loads it after `merge_slovak.py` as one witness,
`Elberfeld hymnal (1898)`, with sources such as `Elberfeld hymnal (1898)
(via its Liedertafel; item 2, no. 14, p. 79)`.

**Names.** A hymn is named by the lexicon where its first line or its index
row is a hymn the lexicon has (49 hymns); else by its row in the Lutheran
Hymn Index (175), found by the German first line, so that the same hymn in
this book and in an American hymnal is one hymn (*Macht hoch die Tür* is
*Lift Up Your Heads, Ye Mighty Gates*, as in the lists that name their
hymns by number); else by its first line (86). A first line that only begins
like a hymn of the lexicon is not taken for it: Paul Gerhardt's Psalm 1
(*Wohl dem Menschen, der nicht wandelt*, no. 265) and his *Ich weiß, daß
mein Erlöser lebt* (no. 730) are not the older hymns of those openings in
the lexicon, nor is Johann Heermann's *So wahr ich lebe, spricht dein Gott*
(no. 324) the *So wahr ich leb, spricht Gott der Herr* of Ludecus. Martin
Behm's *O heilige Dreifaltigkeit* and *O heiligste Dreifaltigkeit, voll
Majestät* (nos. 507, 190) are not *O lux beata Trinitas* (*O Licht, heilige
Dreifaltigkeit*), though `index_rows.hymn` once took their index rows for
it, and the index's row for *Ich weiß, daß mein Erlöser lebt* is Samuel
Medley's English hymn (see *Hymn identity across languages*, below). A hymn
the lexicon names must be the lexicon's hymn of its index row, if
`index_rows.hymn` gives one, and the build stops if it is not. *Nun singet
und seid froh* (no. 43) is the German form of *In dulci jubilo*. The notes
give these and the other doubtful cases.

**Days.** New to the database are `Christmas (Second Day, 26 Dec)` and
`Christmas (Third Day, 27 Dec)`: the book keeps them with readings of
Christmas (Titus 3 and Luke 2:15–20; Hebrews 1 and John 1), not as the
feasts of St Stephen and St John, under which some of the old witnesses
give hymns for those days.
The Gospel for Estomihi is printed "Luk. 18, 31—48", for 31–43.

**What it shows.** 158 of its 310 hymns are found in another witness. Of the
68 days of Appendix 8.A for which it gives hymns, it gives on 34 a hymn that
the old German witnesses give for the day, and on 7 the table's leading
hymn: *Gelobet seist du, Jesu Christ* on Christmas Day, *Ich ruf zu dir* on
Epiphany 3, *Mit Fried und Freud* at the Purification, *Es ist das Heil uns
kommen her* on Septuagesima, *Komm, Heiliger Geist, Herre Gott* at
Pentecost, *Nun lob, mein Seel, den Herren* on Trinity 12 and *Mitten wir
im Leben sind* on Trinity 16.

**Appendix 8.A.** It is a modern witness, of 1800 onward, which the table
leaves out (`MODERN` in `appendix_8a.py`).

#### The Church of Ingria's calendar (2025-26)

The Russian Lutheran Church (the Evangelical Lutheran Church of Ingria,
elci.ru) publishes a liturgical calendar, "Литургический календарь 2025-26"
(`Hymnal Index/Hymnal PDFs for hotd/Ingria liturgical calendar 2025-26.pdf`).
It runs through 2026, from 29 December 2025 to 3 January 2027, a week to a
page, on the one-year lectionary with the Sundays after Trinity. For each
Sunday and feast it gives the theme, the colour, the introit, the psalm and
the readings, and a line of hymn numbers ("Гимны"), with alternatives in
parentheses. The church first put hymn numbers in its calendar for 2021-22,
chosen by the pastor and the chief organist of its cathedral of St Mary.

The numbers are those of the church's hymnal, "Сборник гимнов
Евангелическо-Лютеранской Церкви Ингрии" (2015, 1,010 pages, on elci.ru; not
in the repository). Its table of contents gives each hymn's number and first
line, two pages short of the true pages (hymn 1 is on p. 228, not 226), and
each hymn closes with its credits, the author, the translator or the source,
under the tune named above it.

The calendar does not say what each place in its line is. A line has seven
places, which follow the hymnal's order of the Eucharistic service: the
opening hymn; the Gloria ("Laudamus"; in Advent, in Lent and at Christmas a
hymn in its place); the hymn between the Epistle and the Gospel; then four
more, of the creed or the sermon, the offering, the communion and the end.
The third is the hymn between the readings, the gradual hymn of the Finnish
order that the church keeps and the place of the Finnish handbooks' hymns
above. It and its alternatives are loaded by `merge_ingria.py`, after
`merge_elberfeld.py`, as one witness, `Church of Ingria calendar (2025-26)`,
with sources such as `Church of Ingria calendar (2025-26) (via its liturgical
calendar; item 4, no. 64, PDF p. 2)`; the transcription keeps the whole line.
On Good Friday the calendar gives eleven hymns for three services, without
saying which is sung between the readings, and none is loaded. New Year's Day
and the 2nd Sunday after Christmas fall twice, in 2026 and in 2027, with the
same hymns, and each hymn is loaded once.

`hymn_tables/Ingria_2025-26_Hymns_of_the_Day.csv` has a row for each hymn of
the day and each alternative: the PDF page and the date; the day as printed,
with its Epistle and Gospel; the whole line of hymns; the hymn's place; its
number, and the stanzas where the calendar gives them; its Russian first line
from the hymnal's contents; a literal English gloss; the hymnal's credit, in
English; the original, its language and how sure the identification is; the
day's label; the lexicon's hymn; the original's row in the Lutheran Hymn
Index, by a hymnal number on it (`index_ref`), and that row's title; the common English title; and a note.

**Names.** Most of the hymns are Russian, Finnish or English. Where the credit
and the text show a translation, the transcription names the original,
`certain` or `probable`; a `possible` original is a note. A hymn is named by
the lexicon where its original is a hymn of the lexicon (8: *Nun komm, der
Heiden Heiland*, *Corde natus ex parentis*, *Wie schön leuchtet der
Morgenstern*, Luther's Easter hymn *Jesus Christus, unser Heiland, der den Tod
überwand*, which the hymnal prints without an author, *O Herre Gott, dein
göttlich Wort*, probable, *Jesu, meine Freude*, *Erhalt uns, Herr, bei deinem
Wort* and *Jesaja, dem Propheten*); else by the index's title for the
original's row (18, most of them English hymns, such as *Rock of Ages* and
*Thy Strong Word*); else by the original's title (5); else by its Russian
first line. `export_xlsx.norm` keeps Cyrillic letters: it had kept only a-z,
so that every Russian title came to the same empty key, and the Russian hymns
the lexicon does not name had all been taken for one hymn.

**Days.** The 1st Sunday after the Epiphany is kept as the Baptism of the Lord
(`Baptism of Christ (Octave of Epiphany)`), and the 2nd Sunday after Christmas
is `Christmas 2`. The last three Sundays of the church year take the old
series' days by their Gospels: the third from the end (Matthew 24:15-27) is
`Trinity 25`, the second-last (Matthew 25:1-13) `Trinity 27`, and the last,
Judgment Sunday (Matthew 25:31-46), `Trinity 26`.

**What it shows.** Of the 55 days of Appendix 8.A for which it gives hymns, it
gives on four a hymn that the old German witnesses give for the day, *Nun
komm, der Heiden Heiland* on Advent 4, *Wie schön leuchtet der Morgenstern* on
the Epiphany (Sartorius's), *Erhalt uns, Herr, bei deinem Wort* on Sexagesima
and *Jesus Christus, unser Heiland, der den Tod überwand* on
Quasimodogeniti (one of Vopelius's Easter hymns), and on none the table's
leading hymn.

**Appendix 8.A.** It is a modern witness, which the table leaves out (`MODERN`
in `appendix_8a.py`).

#### Závorka's Rubryka (Prague, 1602-06)

*Písně chval božských* ("Songs of the praises of God"), the hymnal of Tobiáš
Závorka Lipenský, Utraquist dean of Doubravník in Moravia, was printed at
Prague by Jiří Jakub Dačický. Its title page is dated 1602; the printing is
said to have been finished in 1606. It is in Czech: the chants of the Mass
(introits, Kyries, Alleluias, sequences) and hymns, ordered by the church year
in lettered gatherings, 660 leaves in all. It is read here from the copy of the
National Library of the Czech Republic, 54 B 38, in Manuscriptorium's images
(IIIF manifest `AIPDIG-NKCR__54_B_38_____2HE0NZ0-cs`, CC BY-NC 4.0); it is not
in the repository, and its leaves are cited by the images' labels.

The Rubryka (ff. 7r-15r, in two columns) is the book's order for the year. For
each Sunday and feast it names, by incipit and by leaf of the book, what is
sung at the early service ("Ráno"), at the High Mass ("na Summě"), after the
noon meal ("Po obědě"), at Vespers and at the Masses of Wednesday and Friday.
For the High Mass it gives the Introit, the Kyrie and the Gloria, the Alleluia,
the sequence ("Proza"), the Creed hymn ("Patrem"), a hymn after the Gospel
("po Ewangelium") and one after the sermon ("po kázanj"), and the Sanctus, not
every part every week. `merge_zavorka.py` loads, after `merge_ingria.py`, as
one witness, `Závorka, Písně chval božských (1602-06)`, with sources such as
`Závorka, Písně chval božských (1602-06) (via its Rubryka; item 3, f. 7r b)`,
the hymns of the High Mass that are not its Ordinary:

- the sequence, or the hymn sung instead of it ("místo Prozy"), and on Judica
  a hymn given after it; and the hymns sung after the tract, after an Alleluia
  verse, after the Passion or as an antiphon before the Introit, which take the
  place of the sequence on those days;
- the hymn after the Gospel and the hymn after the sermon, with their
  alternatives;
- the songs the Rubryka gives for a Sunday as such ("Pjsničky"), on four
  Sundays.

That is 209 hymns on 90 days. The morning songs are transcribed but not
loaded; the songs after the noon meal, at Vespers and on the weekdays are not
transcribed. At Rogate the Rubryka gives an early Mass with its own sermon, and
its hymn after the sermon counts for the day.

`hymn_tables/Zavorka_1602_Rubryka.csv` has a row for each hymn: the Rubryka's
leaf and column; the day as printed and its label; the slot; whether it is an
alternative; the incipit as printed, in the old spelling (w for v, g for j, au
for ou), often cut short; the title in modern spelling; a literal English
gloss; the leaf of the book the Rubryka gives; whether the hymn was named from
that leaf; the Latin original, the lexicon's hymn and how sure the
identification is; whether it is loaded; and a note. Seven days for which the
Rubryka names no hymn, only leaves of the book or "all" of a feast, close the
file.

**Names.** The book prints over a hymn translated from the Latin the Latin's
first words ("Grates nunc omnes reddamus, Domino Deo, &c."). Where such a hymn
was read on its leaf and is the Latin's in Czech, the transcription names the
original: *Grates nunc omnes* (Christmas), *Victimae paschali laudes* (Easter),
*Cum rex gloriae* (the antiphon before the Introit at Easter), *Sancti Spiritus
adsit nobis gratia* (Pentecost Monday and Trinity 8), *Johannes Jesu Christo
multum dilecte* (St John) and *Dies irae* (Advent 2 and Trinity 26, a strophic
version to a hymn tune), all certain; *Stabat mater dolorosa* (Judica and Holy
Cross), a free version whose lines on the Mother alternate with new lines on
Christ and the Christian, probable; and the Pentecost antiphon "Přijdiž, ó
svatý Duše", not read on its leaf, *Veni Sancte Spiritus, reple tuorum corda
fidelium*, probable. A hymn is named by the lexicon where the original is one
of its hymns (*Grates nunc omnes*, *Victimae paschali laudes*, and the
antiphon as the lexicon's German prose of it, *Komm, Heiliger Geist, erfüll
die Herzen deiner Gläubigen*); else by the original's title; else by its Czech
title. *Slovo dobré* (Advent 1), headed "Verbum bonum & suave", keeps its
Czech title: its first words are the Latin's, but its text, on the fall and
the redemption, is new. The other hymns keep their Czech titles.

**Sequences by leaf.** On eight days the Rubryka gives the sequence by its leaf
alone ("Proza F iiii"). The transcription names it from that leaf, where one
begins, and says so (`from_leaf`): Easter's is the Czech *Victimae paschali
laudes*, St John's the Czech *Johannes Jesu Christo*, and Judica's, among the
propers that begin on D v, the Czech *Stabat mater*; those of Epiphany 1,
Epiphany 5, Sexagesima and Trinity 5 (the one sequence of the book's section
on the Word of God) and St Bartholomew are Czech proses. New Year's ("Prozy
wiz B 39") is a choice, at a leaf so printed, and is not named.

**Days.** The days take this database's labels. Three saints' days are new:
`Jan Hus (6 July)`, `St Margaret (13 July)` and `Dispersion of the Apostles
(15 July)`. The early services of Christmas and Easter are `Christmas (Dawn)`
and `Easter (Sunrise)`, and the Sunday before Advent, the last of the year, is
`Trinity 27`.

**One hymn with the Slovak lists.** The Rubryka's song for the 1st Sunday after
Trinity, *Slušíť na to každý čas*, is the *Cithara Sanctorum*'s hymn of the
same Sunday, which Ruščin's table cuts to *Slušiť na to každý č.*. An alias in
`export_xlsx.py` makes them one hymn, and the Slovak row's gloss reads "č." as
*čas*; it had read *člověk*. The morning songs, not loaded, share more with
the register: *Pamatuj, člověče* is the Rubryka's morning song and a hymn of
the register on Trinity 11. Heczko's Polish hymnal (1914) has *Slušíť na to
každý čas* too, as Jan Silván's (no. 698).

**What it shows.** Of the 65 days of Appendix 8.A for which it gives hymns, it
gives on three a hymn that the old German witnesses give for the day, each a
Latin piece in Czech: *Grates nunc omnes* at Christmas, *Victimae paschali
laudes* at Easter and the antiphon *Veni Sancte Spiritus* at Pentecost. On
none does it give a hymn the table shows.

**Appendix 8.A.** It is an old witness in another language than German, which
the table does not count (`CZECH`, in `OTHER_LANGUAGES` of `appendix_8a.py`).
Counted alone, it would change only the four days whose hymns have just a
quarter of the day's witnesses since Sartorius's list was counted (the book's
§8.A.4): the Sunday after Christmas, Quinquagesima, Palm Sunday and the last
Sundays (before, it changed no day; before Olearius's list was counted, it
would have left Lent 5 with no hymn). Counted with the Finnish and Slovak
lists, it would also leave Palm Sunday with no hymn of its witnesses (7 of
29); those two alone would leave Trinity 9, where *Dies sind die heilgen zehn
Gebot* and *Es wolle Gott uns gnädig sein* have nine witnesses each, with no
hymn (9 of 37).

#### The Eperjes Gradual (1635)

The *Graduale Ecclesiae Hungaricae Epperiensis* is the manuscript gradual of
the Hungarian Lutheran congregation of Eperjes (Prešov), compiled by its
cantor Dániel Banszki of Breznóbánya and finished, by his colophon, on 9
October 1635 (some items were added in 1642, 1650 and 1652). It is read in
Ilona Ferenczi's edition, *Graduale Ecclesiae Hungaricae Epperiensis 1635*
(Musicalia Danubiana 9, Budapest, 1988), whose second volume prints the
gradual in transcription, with a text layer (`Hymnal Index/Hymnal PDFs for
hotd/Eperjes 1635.2.pdf`); the first, the study, is `Eperjes (1635).pdf`.
At the end of the liturgy of a Sunday or feast, after its antiphon and
psalm, a rubric "Cantiones" names the songs for the day by their first
words, often after a psalm (`Psal: 24 Ad te Domine levavi: p.775`). The
editor completes the incipits in square brackets and gives the leaf where
the manuscript writes a song out (`Ebregyél fel világ büneid[bül; f 374v]`).

`merge_eperjes.py` loads, after `merge_ingemann.py`, every song these
rubrics name, as one witness, `Eperjes Gradual (1635)`, with sources such as
`Eperjes Gradual (1635) (via its Cantiones, ed. Ferenczi; item 1, p. 27, PDF
p. 29)` (the edition's page and the PDF's): 280 rows on 48 days, from the
First Sunday in Advent to the 25th after Trinity, of 126 songs
(`hymn_tables/Eperjes_1635_Cantiones.csv`). The rubrics were read in the
text layer and checked line by line against the page images; the psalms are
not loaded. Christmas, Good Friday, Easter, Ascension and Whitsunday have no
rubric, since their songs are written out in sections of their own
("Seqvuntur Cantiones de Nativitate"). Quasimodogeniti's says only
"Cantiones sint de Resurrectione Domini"; Misericordias Domini, Jubilate,
Exaudi, the Sunday after the Circumcision and the 21st, 26th and 27th
Sundays after Trinity have none. Palm Sunday is referred to the First Sunday
in Advent ("Dominica Palmarum: vide Dominicam 1 Adventus") and takes its two
songs. The 6th Sunday after Trinity has two lists side by side, "Cantiones"
and "Cantiones pro VI", both loaded; the 4th is headed "Dominica III" a
second time, between the Third and the Fifth; on the 20th one song is named
twice and loaded once. The notes of Epiphany 1 and 2 ("Vel: de Nativitate":
or the Christmas songs) and Invocavit ("Ab hac dominica mane Litaniam
Majorem. Vel: de Passione cantiones accipiuntur") are in the rows' notes.

The same witness has the songs written out in the gradual's feast chapters
(list `feast chapter`, with the item's number in the edition): every item
that the alphabetic index of the first volume (pp. 203-214) marks as a
cantio ("C") and whose number falls in the chapter. They are 58: 4 on
`Advent`, 16 of Christmas and the New Year on `Christmas season`, 24 of the
Passion and the Lamentations on `Passiontide`, 6 on `Easter season`, 3 on
`Ascension` and 5 of the Holy Spirit on `Pentecost`; the chapter of the
Trinity has none, and the songs of the appendix (chapter XIV), to which the
Sunday rubrics refer, are not a feast's. Six numbers that the index's text
layer lost were read on its page image (p. 207). The page of an item whose
number the edition's text layer lost is that of the item before it. In all,
338 rows on 54 days, of 178 songs.

Each row gives the incipit as the edition prints it, the song's title (one
spelling for all its incipits, from the fullest of them) and a literal
English gloss. Incipits that differ only in spelling are one song ("Hogy
panaszolkodik", "Hogy panaszolkodgyék", "Hogy panaszolkodék"); those that
differ in a word are kept apart ("Halat adok néked" and "Halat adunk néked
mindenhato irgalmas Ur Isten"; "Boldog az ollyan ember ez világon", "… ö
lelkében" and "… az Istenben"), and so are incipits too short to place
("Halat adunk tenéked", "Boldog az illen ember"); a song in both a rubric
and a feast chapter has the rubric's title. Songs are named by the lexicon
where the stanzas the edition writes out are the original's, 'certain':
"Jm az magos menybül jövek" (the Circumcision and Christmas), whose stanzas
are Luther's *Vom Himmel hoch* ("Ha é világ nagyob volna, arany s-gyönyböl
rákot volna" is "Und wär die Welt vielmal so weit"); "Tellyes é széles
világon", *A solis ortus cardine*; "Gyermek születék Betlehemben", *Puer
natus in Bethlehem* ("A kígyónak mérge nélkül" is "Sine serpentis
vulnere"); "Christus mi idvözitönk", headed "Patris Sapientia", whose
stanzas are Weisse's *Christus, der uns selig macht* ("Éyel értünk fogaték,
mint lator"); and "Kristus halál fogságaba", *Christ lag in Todesbanden*.
"Erös varunk nekünk az Isten" (Invocavit) is *Ein feste Burg*, 'certain' by
its incipit. Five are 'probable', an incipit and one stanza agreeing: a
second *Vom Himmel hoch* ("Menybül jövek most hozzátok"), *Da Jesus an dem
Kreuze stund*, *Jesus Christus, unser Heiland, der den Tod überwand*, *Komm,
Heiliger Geist, Herre Gott* and *Nun bitten wir den Heiligen Geist*. Two
more are 'probable' because Bornemisza's postil of 1584 names the songs of
their first lines, whose text his hymnal of 1582 gives (*Bornemisza's postil
(1584)*, below): "Mi Atyank ki vagy mennyekben" (six days) is Luther's *Vater
unser im Himmelreich*, and "Ur Jsten irgalmaz nékem" (four days), Psalm 51, is
after Hegenwalt's *Erbarm dich mein, o Herre Gott*; the edition prints no
stanzas of them. The others, Hungarian songs and psalm paraphrases, keep
their Hungarian titles.

**Appendix 8.A.** It is an old witness in another language than German,
which the table does not count (`HUNGARIAN`, in `OTHER_LANGUAGES` of
`appendix_8a.py`). Counted alone, it would change seven days. On Pentecost
*Komm, Gott Schöpfer, Heiliger Geist* would fall below the line (17 of 34);
Trinity 11 would have *Erbarm dich mein, o Herre Gott* at its head (17 of 33),
above *Aus tiefer Not*; Invocavit would lose *Ich ruf zu dir, Herr Jesu Christ*
(11 of 31) and Trinity 3 *Allein zu dir, Herr Jesu Christ* (9 of 30), under
three fifths of their leading hymns; and Quinquagesima, Palm Sunday and the
last Sundays would lose their hymns on the line (the book's §8.A.4). It no
longer raises *Vom Himmel hoch* above *Christum wir sollen loben schon* on
Christmas Day: Sartorius's list has done so. (Before Riga was counted, it would
also have taken *Erstanden ist der heilige Christ* from Easter Day; Riga's
Easter hymns have done so. Before Olearius's list was counted, it would also
have taken *Christe, der du bist Tag und Licht* from Invocavit and left Lent 5
with no hymn.)
Counted with the Finnish, Slovak and Czech lists, it would also drop *Allein zu
dir, Herr Jesu Christ* on Trinity 3 and *Wohl dem, der in Gottes Furcht steht*
on Trinity 7, where it sings *Erbarm dich mein* and *Vater unser*, leave Palm
Sunday without a hymn of its witnesses (*Christus, der uns selig macht*, 7 of
29), and put Quinquagesima's *Durch Adams Fall* (6 of 25) under a quarter,
shown as the editor's assignment. `HUNGARIAN` also holds Bornemisza's postil of 1584
(*Bornemisza's postil (1584)*, below), and `--stats` counts the two together.

#### Bornemisza's postil (1584)

Péter Bornemisza (1535–1584), Lutheran preacher and superintendent in Upper
Hungary, printed at his own press at Detrekő (Plavecké Podhradie) a postil on
the Gospels of the Sundays and feasts, *Prédikációk egész esztendő által
minden vasárnapra rendeltetett evangéliomból* (Sermons on the Gospel appointed
for every Sunday through the whole year; Detrekő, 1584), from the First Sunday
in Advent to the 27th after Trinity. The scan (`Hymnal Index/Hymnal PDFs for
hotd/Bornemisza (1584)/`, eight PDFs) is of 723 page images without a text
layer, each an opening of two pages; "PDF p." in a source is the image's
number in that series, by which the PDFs are named (`-1-100.pdf` to
`-701-723.pdf`). Most Gospels have several sermons. The first sermon of a day,
after its title and a summary, has a section "Ezkorra való éneklésről" (of the
singing for this time): a sentence on what the songs are to praise
("Dicsérjük az Úr Istent ének szóval is, és mondjunk olyan éneket, kiben
…"), then the songs by their first words, labelled "Ének" (the song), "Más"
(another), "Avagy" (or), "Utól" (after), "Ezek után" (after these) or "Ismét"
(again), or listed without labels, often in two columns, and then the
collect ("Imádsága fol. 1"). The days were found from the running heads and
the notes in the margins ("Karácson után harmad napra", "Hétfőre Judica
vasárnap után"), and the sections read on the page images.

`merge_hymnals.py` loads every song these sections name, 405 rows on 70 days,
as one witness, `Bornemisza, Prédikációk (1584)`, with sources such as
`Bornemisza, Prédikációk (1584) (via its songs for the Sundays and feasts;
item 1, Ének, fol. 1r, PDF p. 7)`
(`hymn_tables/Bornemisza_1584_Predikaciok_Songs.csv`). The leaf is counted
from the first sermon's (fol. 1r, PDF p. 7), since the printed foliation has
slips (CLXXX for 183). The book numbers the Sundays after the Epiphany on to
Palm Sunday, the 6th to the 14th being Septuagesima to Palm Sunday ("Hatodik
vasárnapra az kijelenés után, alias Septuagesima vasárnapra"). Christmas has
a sermon for its eve and one for each of the three days after it; the fourth
day (28 December), whose sermon is on the Christmas Gospel, not the Innocents,
is on a day new to the database, `Christmas (Fourth Day, 28 Dec)`. The history
of the Passion, preached on the Monday, Wednesday and Friday of the week after
Judica, is on `Passiontide`; Holy Week has the Lord's Supper on its Monday
(`Holy Monday`), the washing of feet on Maundy Thursday and the Passion on
Good Friday. The second sermons of Easter Monday and of the New Year, and the
sermons of Easter Tuesday and Pentecost Tuesday, only repeat songs or send the
reader to those above, and add no rows.

Each row has a kind. Of the 405, 293 rows on 69 days are the day's own songs
(`day`); 25 are Creed songs (`Creed`: "Hiszünk mind egy Istenben", "Mi
hiszünk az egy Istenben" and "Az keresztyénségben igaz vallás az hitben",
known by their company in the lists of Palm Sunday, Good Friday and Trinity
27); 33 are the song before the sermon (`sermon`: "Jer, mi kérjük a
Szentlelket"); and 54 are the register that Epiphany 4's section is in place
of a list for the day (`register`): the songs for four kinds of trouble
("Mikor közönséges háborúságink vadnak", "Mikor ördög háborgat", "Mikor az
bűn háborgat", "Mikor ez világ háborgat", "Mikor az halál háborgat"), the
day's own being the "Mostani ének" (the song for now) before its Gospel. The
workbook, and Appendix 8.A, take only the rows of kind `day`
(`BORNEMISZA_KINDS` in `merge_hymnals.py`), as with Jesperssøn's gradual;
`hymns.db` has them all. So the Passion history, whose songs are the Creed
songs and the song before the sermon, has no row in the workbook. The songs
that end some sermons ("Utolsó ének") and those for the afternoon lesson
("Az tanúság előtt") are not loaded.

Each row gives the song's first words as the book prints them, in modern
spelling, completed in square brackets where the 1582 hymnal or the Eperjes
Gradual has more ("Hallgasd meg, Atya Isten, az mi szükségünket"); the day as
printed; and a literal English gloss.

The songs were then looked up in Bornemisza's hymnal of 1582, *Énekek három
rendben* (Detrekő, 1582; `Hymnal Index/Hymnal PDFs for hotd/Bornemisza
(1582)/`, eight PDFs of 704 page images, without a text layer), to which the
postil sends the reader: "Ezeket itt is ezen könyvben megtalálod utól"
(Christmas Day), "az melyet ehhez nyomtattam" (which I printed for this one;
Trinity 10). Its first part (pp. 15–353 of the scan) has the songs of the
feasts, from Christmas to the Trinity, then those of the Creed, the Ten
Commandments, the Lord's Prayer and the Supper, the general songs
("Közönséges isteni dicséretek"), the psalms and the songs for burial; the
second and third parts have songs of doctrine and of biblical history. Its
headings name the author (Luther, Batizi, Huszár, Szegedi, Sztárai, Dévai,
Melius), the tune ("Az Iam cantemus nótájára") and the subject. 122 of the 130
songs were found: `hymnal_1582` gives the page of the scan where each begins
("p. 108") and the leaf that its register gives ("fol. 47"), and the row's note
what its heading says. This copy's register runs only from F to S: a hand has
noted that three leaves are missing after the last page of the text ("Utána 3
levél [z iii, z iiii, aa] hiányzik"), and the register breaks off after S; the
songs of other letters were found by the headings of the pages. Not found:
"Az hatalmas Isten, királyok királya" and "Tudni adta nyilván szent Pál" (the
hymnal uses both as the names of tunes), "Úr Jézus Krisztus, ne hagyj
elvesznünk", "Légy irgalmas Úr Isten minékünk" (the register's leaf for it is
lost in the binding), the angels' song "Dicsőség, Úr Isten, te néked
magasságban", and the two songs Palm Sunday takes from Gál Huszár's, whose
hymnbook has not been seen.

A song is named by the lexicon where the 1582 hymnal's text of it is the
German or Latin hymn's, stanza by stanza ('certain'): Luther's *Christ lag in
Todesbanden* ("Krisztus az mi bűneinkért meghala", Easter Monday), *Ein feste
Burg* (Psalm 46, "Erős várunk nekünk az Isten", Invocavit), *Wir glauben all
an einen Gott* ("Mi hiszünk az egy Istenben", headed "Luther Mártoné"), *Nun
bitten wir den Heiligen Geist* ("Jer, mi kérjük a Szentlelket", the song
before the sermon, also headed so) and *Aus tiefer Not schrei ich zu dir*
(Psalm 130, "Bűnösök hozzád kiáltunk": "bízzunk az Istenben és nem az mi
érdemünkben" is "auf Gott will hoffen ich, auf mein Verdienst nicht bauen"),
and *Puer natus in Bethlehem* ("Gyermek született Betlehemben", the fourth day
of Christmas). It is 'probable' where the postil's first words could mean more
than one song of the hymnal, or the song follows the original freely:
- *Vater unser im Himmelreich*: "Mi Atyánk, ki vagy mennyekben", the postil's
  commonest song (24 days). The hymnal's first song of that first line is
  Luther's through all nine stanzas ("éhségtől és dög haláltól ...
  fösvénységtől, nagy sok szorgalmatosságtól" is "vor Seuchen und vor teurer
  Zeit ... der Sorg und Geizes müßig gehn"), and its register cites the next
  as "Mi Atyánk ki vagy mennyekben, te fiaid".
- *Ach Gott, vom Himmel sieh darein*: the hymnal's Psalm 12 is Luther's,
  stanza by stanza; the postil names it, under the world's hypocrites, only
  as "O vr Isten tekencz".
- *Erbarm dich mein, o Herre Gott*: Psalm 51, "Úr Isten, irgalmazz nékem"
  (Septuagesima and Trinity 3), whose eight-line stanzas follow Hegenwalt's,
  with his additions ("mellyet bánok szívem szerént" is "und ist mir leid").
- *Conditor alme siderum*: "Mindeneknek teremtője", a free version with
  stanzas of its own, to its tune (Advent 4 and Trinity 24).
- *Veni sancte Spiritus*: Gál Huszár's "Könyörögjünk az Istennek Szent
  Lelkének" (Pentecost), a paraphrase of the sequence ("bocsássa ki magas
  mennyből az ő világát" is "emitte caelitus lucis tuae radium").
- *Gloria laus et honor* (Palm Sunday, from Gál Huszár's songs) and *Mitten
  wir im Leben sind* (the burial song "Az mi életünknek közepette", headed
  "Media vita", one stanza), by their first lines.

Three are named by a Latin original that the lexicon lacks: "Immáron az nap
feljövén" (three days) is *Iam lucis orto sidere* word for word, named by the
Hymn Index's row for it (LSB 870, "Now That the Daylight Fills the Sky"); the
Easter song "Krisztus feltámada, mi bűnünket elmosá, és kiket ő [szerete]",
the hymnal's "régi közönséges dicséret", is the Latin cantio *Christus
surrexit, mala nostra texit*, not *Christ ist erstanden*, whose tune it
shares; and "Valamely ember idvözülni akar" (Trinity Sunday) is the
Athanasian Creed, *Quicunque vult salvus esse*. "Hiszünk mind egy Istenben",
whose first words are those of *Wir glauben all*, is not Luther's: it is a
Creed song of three stanzas to another tune ("Az ő kegyes szűz Máriát").
Some are noted in their rows, not named: Batizi's Pentecost song draws on the
sequence and the antiphon of the Holy Spirit, the hymnus "Jövel, Szentlélek Úr
Isten, ki Atyával" has the first stanza of *Nunc Sancte nobis Spiritus*, and
"Mint bízik ez világ" translates the Latin poem *Cur mundus militat sub vana
gloria*, which the hymnal also prints in Latin.

A song that the Eperjes Gradual names too, and that is not named so, is named
by the Gradual's title for it (`same_as`: 45 songs, 181 rows), so that the two
Hungarian witnesses group in the workbook; four are 'probable', where one book
gives fewer words than the other ("Boldog az illen ember") or a word differs
("álnokságában" for the postil's "csalárdságában"). The Gradual names the
Lord's Prayer and Psalm 51 by the same first lines; its edition prints no
stanzas of them, and its rows of them are named as the postil's are
('probable'). The rest, 100 of the
293 rows of the day, are Hungarian songs and psalm paraphrases, which keep
their own first lines; the 1582 hymnal gives their authors and psalms, noted
in the rows. Its other psalm songs are made from the Latin psalter, not from
the German psalm hymns: Psalm 128, "Boldogok azok, kik Istent félik", is sung
on the Sunday of the wedding at Cana, as the German lists sing Luther's *Wohl
dem, der in Gottes Furcht steht*, but it is not his. Ferenczi suggests that
the Eperjes Gradual took its system of rubrics from this postil (the Gradual's
edition, vol. I, p. 68): on Trinity 10 the postil's first column of three
songs, "Mennyi sokat szól az Isten embernek", "Felséges Isten, néked
jelentjük" and "Emlékezzél, mi történék", is the Gradual's list, in the same
order.

**Appendix 8.A.** It is an old witness in another language than German,
which the table does not count (`HUNGARIAN`, with the Eperjes Gradual, in
`OTHER_LANGUAGES` of `appendix_8a.py`). Counted alone, it would change seven
days: Trinity 5 would gain *Vater unser im Himmelreich* (9 of 30), level with
*Vergebens ist all Müh und Kost*; Invocavit, where it sings *Ein feste Burg*,
would lose *Ich ruf zu dir, Herr Jesu Christ* (11 of 31), and Trinity 3 *Allein
zu dir, Herr Jesu Christ* (9 of 30); and the Sunday after Christmas,
Quinquagesima, Palm Sunday and the last Sundays would lose their hymns on the
line (the book's §8.A.4). (Before Sartorius's list was counted, it changed
Trinity 5 alone; before Olearius's list was counted, it would also have taken
*Christe, der du bist Tag und Licht* from Invocavit and left Lent 5 with no
hymn.) Counted with the Eperjes Gradual, the two Hungarian books would change
ten days: the four whose hymns are on the line (Quinquagesima's *Durch Adams
Fall*, 5 of 22, shown as the editor's assignment); Invocavit, which would lose
*Ich ruf zu dir*; Pentecost, which would lose *Komm, Gott Schöpfer*; Trinity 3
and Trinity 7, where both sing *Erbarm dich mein* and *Vater unser*, and
*Allein zu dir, Herr Jesu Christ* (9 of 31) and *Wohl dem, der in Gottes Furcht
steht* (10 of 33) would fall below the line; Trinity 5, as above (9 of 31); and
Trinity 11, which would have *Erbarm dich mein* at its head (17 of 34). Counted
with the Finnish, Slovak and Czech lists too, they would also drop *Ihr lieben
Christen, freut euch nun* on Advent 2, *Allein zu dir* on Epiphany 3, *Warum
betrübst du dich* on Laetare, *Nun freut euch, lieben Christen gmein* on Trinity
18 and *Es ist gewisslich an der Zeit* on the last Sundays, set *Vater unser*
level with *Warum betrübst du dich* on Trinity 15 (19 of 37 each), leave *Wo
Gott zum Haus nicht gibt sein Gunst* alone on Trinity 5 and *Ach Gott, vom
Himmel sieh darein* alone on Trinity 20, and leave Quasimodogeniti with no hymn
of its witnesses (3 of 13).

#### The Augustana Service Book and Hymnal's Supplement (2022)

The *Augustana Service Book and Hymnal* is the hymnal the Evangelical
Lutheran Diocese of North America (ELDoNA) is preparing, and its Supplement
(Malone, Texas: Repristination Press, 2022) gives in its Office Hymns a chief
hymn for each Sunday and feast of the one-year series and for some saints'
days. Neither the Supplement nor an index of it has been seen. The list comes
from a review of it, "Tacky Hymns 103" on the blog *A Fort Made of Books*
(RobbieFish, 12 November 2023,
<https://afortmadeofbooks.blogspot.com/2023/11/tacky-hymns-103.html>), which
gives each hymn's number, day and first line, and names the tune it is set
to: the Supplement prints no tune names, the reviewer says, though it often
gives the German first line of the original. The hymns of the year are
numbered 1-65, Advent 1 to Trinity 27; the saints' days follow from 67 to 109
with gaps, it seems for days the full hymnal will add, so that the list's
sanctoral is partial. 109, *Jesus calls us; o'er the tumult*, has no day in
the list. Cecil Frances Alexander wrote it for St Andrew's Day (30 Nov), which
stands there, after All Saints, if the saints' days run from December to
November, and it is loaded as St Andrew's (the project owner's decision).
`merge_tasbh.py` loads all 77 after `merge_zavorka.py` as one witness,
`Augustana Service Book and Hymnal, Supplement (2022)`, with sources such as
`Augustana Service Book and Hymnal, Supplement (2022) (via A Fort Made of
Books, Tacky Hymns 103, 2023; TASBH 31)`.

`hymn_tables/TASBH_2022_Chief_Hymns.csv` has a row for each hymn: its
number; the day as the list gives it and its label here; the first line; the
tune as the reviewer names it; the number of the same text in another hymnal
of the Lutheran Hymn Index (`ref`), or the lexicon's hymn where the index
lacks it; whether it is loaded; and a note.

**Names.** Each hymn is found through its `ref` (TLH 95 for *Savior of the
heathen, come*, which TLH prints as *Savior of the nations, come*; ELH, ELHB,
TLHy, HCSS or THOS where TLH lacks the text), whose row must bear the first
line (`index_rows.agreement`, 0.8 or more), and named as *Te Laudamus*'s and
LBW's are: the lexicon's hymn on that row, else a hymn the lexicon lacks,
which keeps the index's title. 43 are hymns of the lexicon. Trinity 15's *Why
art thou thus cast down, my heart*, which the index lacks, is the lexicon's
English title of *Warum betrübst du dich, mein Herz*, whose tune it has, and
is named by the lexicon. Three need care:

- *We all believe in one true God* (Trinity Sunday and Trinity 19), to WIR
  GLAUBEN ALL AN EINEN GOTT, VATER, is Tobias Clausnitzer's hymn on the
  Apostles' Creed (TLH 252), not Luther's creed hymn (TLH 251). The index
  records the German of Clausnitzer's row only as far as it opens like
  Luther's, so `index_rows.hymn` took it for Luther's; `NOT_ITS_ORIGINAL`
  now keeps it apart. Reuning's Reformation hymn (LSB 953), which the
  workbook had counted as Luther's, is Clausnitzer's too.
- *Thee Lord, our God, we praise* (Trinity 18), to HERR GOTT, DICH LOBEN
  WIR, is Luther's Te Deum, on the index row of KELG 337 and WELS'12 1.
  ELHal 356 opens the same way, on a row of its own: a lead for the index.
- *O Christ, who art the light and day* (Lent 1) is taken as TLH 559's, from
  the Latin *Christe qui lux es et dies*; ELHB 34, from the German *Christe,
  der du bist Tag und Licht*, opens alike.

**Days.** The days take this database's labels, as *Te Laudamus*'s do:
Christmas 1 is the Sunday after Christmas, the Circumcision and Name of Jesus
New Year, Lent 6 Palm Sunday, Easter 1-5 Quasimodogeniti to Rogate, the
Sunday after the Ascension Exaudi, and the Presentation of our Lord the
Purification (2 Feb); the Transfiguration, between Epiphany 5 and
Septuagesima, is `Transfiguration`. Four saints' days are new: `St Lucy (13
Dec)`, `St Henry of Finland (19 Jan)`, `St Titus (26 Jan)` and `St Patrick
(17 March)`. The list gives no dates; St Henry's, 19 January, is the date of
the review's list of the book's festivals, and St Andrew's is `St Andrew (30
Nov)`.

**Appendix 8.A.** It is a modern witness, which the table does not count
(`MODERN` in `appendix_8a.py`): the table and the figures of §8.A.4 are
unchanged.

#### The Latvian Proprium (2006)

The book of propers of the Evangelical Lutheran Church of Latvia (LELB) and
the Latvian Evangelical Lutheran Church Abroad (LELBāL), *PROPRIUM
ekumēniskajām perikopēm: Rokasgrāmata dievkalpošanai LELB un LELBāL
draudzēs*, vol. 2, part 1 (Riga, October 2006; `Hymnal Index/Hymnal PDFs for
hotd/Latvia 2006.pdf`), is the pastor's book of their joint liturgical
commission (Juris Cālītis, Sarma Eglīte and Vilis Kolms) for the three-year
Revised Common Lectionary. For each Sunday and feast it gives the readings
of years A, B and C, the colour, the introit, the psalm, the prayer, the
Gospel verse and the preface, and on 28 days, from Advent 1 to Trinity
Sunday, a hymn, "Dziesma", by its first line and its number in a hymnal the
book does not name. The foreword places the Gospel verse "after the Alleluia
and before the Sunday hymn and the Gospel reading", so that this is the hymn
of the day, sung before the Gospel, the place of the Finnish handbooks'
gradual hymns. The Epiphany and the Sundays after it, the Transfiguration,
Lent 1 and 2, the third Sunday of Easter and the Sundays after Pentecost
have none. Misericordia Domini has two, the second after a slash, and both
are loaded: 29 rows. `merge_latvia.py` loads them after `merge_tasbh.py` as
one witness, `Latvian Lutheran Proprium (2006)`, with sources such as
`Latvian Lutheran Proprium (2006) (via its Sunday hymns; item 12, no. 293,
PDF p. 27)`.

`hymn_tables/Latvia_2006_Sunday_Hymns.csv` has a row for each hymn: the PDF
page; the day as printed; the number; the first line; a literal English
gloss; the original, its language and how sure the identification is; the
day's label; the lexicon's hymn; the original's row in the Lutheran Hymn
Index, by a hymnal number on it (`index_ref`), and that row's title; and a
note.

**Names.** The book gives only the first line and the number, so a hymn's
original is told from its first line alone: `certain` where it is the
original's word for word (*Kā būs man tevi saņemt*, *Wie soll ich dich
empfangen*; *Es dziļās bēdās nosaucos*, *Aus tiefer Not*; *Sirdsmīļais
Jēzu*, *Herzliebster Jesu*; *Ak galva asiņaina*, *O Haupt voll Blut und
Wunden*), `probable` where it agrees in sense on a day that suits it
(*Tröstet, tröstet meine Lieben* on Advent 2, *Macht hoch die Tür* on Advent
3, *Vom Himmel hoch* at Christmas, *Gott Lob, ein Schritt zur Ewigkeit* on
New Year's Eve, *Once in royal David's city*, *Christ ist erstanden* at
Easter, *Alleluia! Sing to Jesus* at the Ascension). A hymn is then named as
the Ingrian calendar's are: by the lexicon (5), else by the index's title
for the original's row (6), else by its Latvian first line (18). Six
originals are only `possible` and stay in the note, among them *Jesu, meine
Freude* for *Jēzus man dod prieku* ("Jesus gives me joy") and *Ich will dich
lieben, meine Stärke* for *Mans gaišums, tevi mīlēt gribu* ("my light", not
"my strength"); the hymnal the numbers refer to would settle them.

**Days.** The book names the Lenten and Easter Sundays as of old, and they
take those days' labels: its fourth to seventh Sundays of Easter are
Misericordia Domini, Jubilate, Cantate and Exaudi (the Revised Common
Lectionary has no Rogate, the foreword says). The second Christmas day
(*Otrie Ziemsvētki*) has Christmas Day's readings and is `Christmas (Second
Day, 26 Dec)`; the Name of Jesus (1 January) is `New Year (Circumcision)`.
New to the database is `New Year's Eve (31 Dec)` (*Vecgads*).

**What it shows.** Of the 23 days of Appendix 8.A for which it gives a hymn,
it gives on two a hymn that the old German witnesses give for the day, and
the table shows: *Vom Himmel hoch* at Christmas and *Christ ist erstanden*
at Easter. It is a modern witness, which the table does not count.

#### Ingemann's Høimesse-Psalmer (1825)

B. S. Ingemann's *Høimesse-Psalmer til Kirkeaarets Helligdage* (Copenhagen:
Andreas Seidelin, 1825; `Hymnal Index/Hymnal PDFs for hotd/Ingemann
1825.pdf`, a Google Books scan of the copy in the National Library of
Scotland) is one poet's cycle of hymns for the High Mass of each Sunday and
holy day of the Danish church year, 73 in all. Each is headed by its number,
its day, the Gospel of the day (chapter and verse, and the matter of the
reading) and the melody it is sung to, and most are on the day's Gospel. The
book has no preface. It is not a list chosen from a hymnal, but it gives each
day its hymn, and is loaded as a witness of the Danish church's year:
`merge_ingemann.py` loads all 73 after `merge_latvia.py` as one witness,
`Ingemann, Høimesse-Psalmer (1825)`, with sources such as `Ingemann,
Høimesse-Psalmer (1825) (via its hymns; no. XVII, p. 29, PDF p. 41)`.

`hymn_tables/Ingemann_1825_High_Mass_Hymns.csv` has a row for each hymn: its
number, page and PDF page; the day as printed; the Gospel or lesson as
printed; the melody; the first line; a literal English gloss; the day's
label; and a note. The first lines come from the text and from the book's
register (PDF pp. 140-142), and were checked against the scan where the two
disagree: no. IX is *Jesus, Frelser, Saliggjører!* (the register has
"Jesu"), no. XLII *Han sidder hos Guds høire Haand* (the register has
"ved"). The Gospel references are kept as printed, where the print errs too
(Luke 24:11 for Emmaus, Mark 9:1 for the paralytic, John 3:10 for "Saa
elskede Gud Verden"). The hymns are Ingemann's own, none a translation, and
each is named by its Danish first line.

**Days.** The days are the Danish church's after the reduction of its holy
days in 1770, with this database's labels. St Stephen's Day, the second day
of Christmas, has two hymns, as Easter Day has; the contents head the second
of each "Samme Dag" (the same day). The Annunciation stands before Palm
Sunday, where the Danish church kept it, in the place of Judica, which the
book does not have; All Saints stands between the 21st and 22nd Sundays after
Trinity, on the first Sunday of November; the Epiphany itself has no hymn.
Quinquagesima's Gospel is Christ's baptism. Five Passion hymns, printed
between Maundy Thursday and Good Friday for no day, are `Passiontide`. New to
the database is `General Prayer Day (Store Bededag)` (*Almindelig Bededag*,
the fourth Friday after Easter).

**Appendix 8.A.** It is a modern witness, which the table does not count
(`MODERN`); none of its hymns is one of the old German witnesses'.

#### The Icelandic hymnal (1886)

The hymnal of the Icelandic church from 1886, *Sálmabók til kirkju- og
heimasöngs* (sixth printing, Reykjavík: Prestaekknasjóðurinn, 1899;
`Hymnal Index/Hymnal PDFs for hotd/Sálmabók til kirkju- og heimasöngs (1886
(1899 reprint)).pdf`, a HathiTrust scan of the copy in the University of
California), begins with a table, "Tilvísun til sálma út af guðspjöllum (og
pistlum) helgidaganna" (PDF p. 19): for each Sunday and holy day, the numbers
of two or three hymns on its Gospel (and Epistle). The book's order of
service has the priest choose the hymns of the Mass from the book: "after the
Epistle shall be sung the hymn which the priest has chosen for it in the
book", and after the Gospel the hymn he has found to suit his sermon. The
table is his guide to that choice, and its hymns are the de tempore hymns of
the book. `merge_hymnals.py` loads all 134 numbers, on 67 days, as one
witness, `Icelandic hymnal (1886)`, with sources such as `Icelandic hymnal
(1886) (via its table of hymns for the holy days; item 6, no. 469, PDF p.
450)`, the PDF page being that of the hymn's text.

`hymn_tables/Salmabok_1886_Holy_Day_Hymns.csv` has a row for each number:
the day as printed (the table's ditto marks written out), the number, the
PDF page of the hymn, its first line, its author and mark as the book's
register of first lines ("Upphöf sálmanna", PDF pp. 604-622) gives them, a
literal English gloss, the original, its language and how sure the
identification is, the day's label, the lexicon's hymn, the original's row in
the Lutheran Hymn Index (`index_ref`) and that row's title, and a note. The
first lines are the register's, checked against the text; where the two
differ, the text's (nos. 104, 118 and 123). The authors are the register's
initials, which the book's list of authors expands: V. B. is Valdimar Briem,
H. H. Helgi Hálfdánarson, St. Th. Stefán Thorarensen, B. H. Björn
Halldórsson, and so on. The day's numbers on Christmas, Good Friday, Easter and Ascension end
with "o. fl." (and others).

**Originals.** The register marks with an x a hymn that "is translated from
a foreign language, or for which another hymn, foreign or Icelandic, has
served as model", and with an asterisk one whose author is unknown. Of the 52
hymns so marked in the table, 33 are identified from their text. Seventeen
are Danish hymns that *Psalmebog for Kirke og Hjem* gives on the same days
(below; two of them among the numbers it gives bare), ten of them Kingo's
(*Hvad er det for en Snække* on Epiphany 4, *Se, hvor nu Jesus træder* on Palm
Sunday) and three Brorson's (*Den store hvide Flok* on All Saints). Six are
Ingemann's, from his *Høimesse-Psalmer* (1825), five of them on the same days
(*Svo mikil heims ei neyð er nein*, his *I Verden er ei Nød saa stor*, on
Advent 2). The rest are Kingo's Easter hymn *Som den gyldne Sol frembryder*;
Luther's *Gelobet seist du* and *Vom Himmel hoch*, and *Puer natus in
Bethlehem*, at Christmas; Aquinas's *Pange lingua gloriosi corporis
mysterium* and the sequence *Lauda Sion* on Maundy Thursday; Gesenius's *Wenn
meine Sünd' mich kränken* on Trinity 2; Weissel's *Macht hoch die Tür* on
Advent 1; and two English hymns, Milman's *Ride on, ride on in majesty* on
Palm Sunday and Bonar's *I heard the voice of Jesus say* on Trinity 26. Four
are only probable: *Macht hoch die Tür*, of which the Icelandic keeps the first
stanza and goes its own way after; Kingo's *Mig lyster nu at træde* and *Vor
Gud er idel Kærlighed*; and Ingemann's *I Underværkers Land jeg boer*, his
hymn for Trinity 7, on Trinity 15. The lexicon's *Pange lingua gloriosi* is not used
for Aquinas's hymn, since its English is Venantius Fortunatus's Passion hymn.
A hymn is named by the lexicon (3), else by the index's row for its original
(9), else by the original's own first line (21), Ingemann's as he printed it
in 1825, so that the translation and the Danish lists group together; the
rest by their Icelandic first lines.

**Days.** The table follows the Danish church year, as Ingemann's book does:
the second day of Christmas is `St Stephen (26 Dec)` (its second hymn is
Ingemann's for St Stephen's day); the Annunciation stands in the place of
Judica; the general day of prayer (*bænadagur*, the Danish Store Bededag)
between Easter 3 and 4; All Saints between Trinity 22 and 23. Epiphany 6 and
Trinity 27 have the same two hymns.

**Misprints.** The second number of Advent 2 is damaged: "46" and the right
side of a curved third digit, not a 4; it is taken as 466, a hymn on that
Sunday's Gospel. Trinity 5 has "104 107", where 107 is on the widow's son at
Nain (the Gospel of Trinity 16, where the table gives it again); it is
probably a misprint for 105, on the day's Gospel, and is loaded as printed,
with a note. The register misprints no. 239 as 139, and gives 355 to two
hymns; the text settles both.

**Appendix 8.A.** It is a modern witness (`MODERN`), which the table does not
count. Of its originals, *Gelobet seist du* and *Vom Himmel hoch* at
Christmas are among the old German witnesses' hymns for the day.

#### Psalmebog for Kirke og Hjem (1905)

*Psalmebog for Kirke og Hjem* (Copenhagen, 1905 printing; `Hymnal
Index/Hymnal PDFs for hotd/Psalmebog for Kirke og Hjem 1905.pdf`, an Internet
Archive scan) closes with a table, "Psalmer til Søn- og Helligdags-
Evangeliernes første (I.) og anden (II.) Tekstrække" (PDF pp. 721-736): for
each Sunday and holy day, the hymns for the Gospel of the first series and of
the second, which the Danish church read in alternate years. Each series names
one to four hymns by number and first line, most often two, and adds further
numbers bare. A
feast with one Gospel (the Epiphany, Epiphany 6, All Saints) names its hymns
without a series. `merge_hymnals.py` loads the named hymns, 257 on 63 days, as
one witness, `Psalmebog for Kirke og Hjem (1905)`, with sources such as
`Psalmebog for Kirke og Hjem (1905) (via its table of hymns for the Sundays;
item 7, series I, no. 269, PDF p. 721)`, the PDF page being the table's. The
bare numbers are not loaded. Christmas Day, Good Friday, Easter Day, Ascension
Day and Pentecost give only a run of numbers, the hymnal's section for the
feast, and have no rows; Trinity 27 refers to Epiphany 6 ("Se 6. Søndag efter
Helligtrekonger") and takes its three hymns.

`hymn_tables/PfKoH_1905_Sunday_Hymns.csv` has a row for each named hymn: the
day as printed, the series, the number, the table's page, the first line, the
author and translator as the book's notes on its hymns (*Oplysninger om
Psalmernes Forfattere og Oversættere*, PDF pp. 737-757, nos. 1-616) give them,
a literal English gloss, the original as for the Icelandic hymnal, and a note.
The notes stop at no. 616; the six hymns after it in the table have no author.

**Originals.** The notes name each hymn's author and translator, which, with
the text, tells the originals: the German hymns of Luther, Gerhardt, Nicolai,
Neander, Weissel, Laurenti, Richter and others (19 rows named by the lexicon,
the rest by the index's row for the original, or by its German or Latin first
line), and Danish hymns that the index has (Kingo's, Brorson's, Grundtvig's,
Boye's, Arrebo's, Johan Frederiksen's *I Jesu Navn skal al vor Gerning ske*
and two by unknown authors), which are named by the index's title. Grundtvig's free
versions are identified only where the text follows the original: *Det lakker
nu ad Aften brat* is Selnecker's *Ach bleib bei uns*, *Guds Søn kom ned fra
Himmerig* Speratus's *Es ist das Heil*. Seven hymns are Ingemann's from his
*Høimesse-Psalmer* of 1825, named by his first lines of 1825: four on the
same days (*I Verden er ej Nød saa stor* on Advent 2, *I Gud jeg vil mig
glæde* on Epiphany 2, *Der er et helligt Værge* on Trinity 24, *Lov og Tak og
evig Pris* on Trinity 26); *Glæd dig, Zion, glæd dig, Jord* on Palm Sunday,
his hymn for Advent 1, whose Gospel, the entry into Jerusalem, is the same;
and two on other days.

**Misprints.** Trinity 22 has "562. Skal Kærlighed sin Prøve staa", the
first line of no. 563 (562 is "De rige byd, at de sig ej"); Trinity 25 has "259. I Verden
er ej Nød saa stor", which is no. 269, as on Advent 2 and in the register.
Both are loaded by the first line, with a note.

**What it shows.** The Icelandic hymnal of 1886 follows the Danish church's
hymns of the day: 17 of its translated hymns are the Danish hymns this book
gives on the same days, Kingo's above all (*Hvad er det for en Snække* on
Epiphany 4, *Se, hvor nu Jesus træder* on Palm Sunday, *Nu nærmer sig vor
Pinsefest* on Exaudi), and two of Ingemann's of 1825 stand on the same days
in all three books, *I Verden er ei Nød saa stor* on Advent 2 and *Lov og Tak
og evig Priis* on Trinity 26. It is a modern witness (`MODERN`), which the table of Appendix
8.A does not count.

#### Landstad's Kirkesalmebog (1903)

M. B. Landstad's *Kirkesalmebog* (1869-70), the hymnal of the Church of Norway, was printed also in
Minneapolis for the Norwegian Lutherans of America. `Hymnal Index/Hymnal PDFs for hotd/Landstads
Kirkesalmebog 1903.pdf` is a Google Books scan of the printing of 1903, in Fraktur; its prayer of the
church prays for "vor Præsident" and "denne Stats Guvernør". Its numbers are those of 1870: "Fra Fjord og
Fjære" is no. 137 in both, as the paper on Landstad in the same folder says.

The church year (nos. 95-578) gives for each Sunday and holy day the hymns "Til Høimesse" (for the
High Mass; on Christmas Day, Easter Day, the general day of prayer and Pentecost "Til Ottesang og
Høimesse", for matins and the High Mass), printed in full; then the first lines of a few hymns printed
elsewhere ("O Krist, du sande Lys og Vei. Nr. 193", "Salmerne paa 2den Søndag efter Paaske"); then those
"Til Aftensang", for evensong. Christmas Eve, New Year's Eve and the Passion have no hymns for the High
Mass. The book's order of the High Mass (*Form for Høimesse-Gudstjenesten*, PDF pp. 724-728) sings the
hymn of the day after the Creed, before the sermon ("8. Høimessesalme"), and the day's hymns are the
choice for it. `merge_hymnals.py` loads the hymns printed under "Til Høimesse", 303 on 67 days, as one
witness, `Landstad, Kirkesalmebog (1903)`, with sources such as `Landstad, Kirkesalmebog (1903) (via its
hymns for the High Mass; item 3, no. 97, PDF p. 102)`, the PDF page being the hymn's first. The hymns
only named, the hymns for evensong, and the two hymns the general day of prayer has "Til Tolvprædiken"
(for the noon sermon, nos. 392-393) are not loaded.

`hymn_tables/Landstad_1903_High_Mass_Hymns.csv` has a row for each hymn: the day as the book heads it,
the number, the PDF page, the first line, the attribution printed under the hymn, a literal English
gloss, the original, its language and how sure the identification is, the day's label, the lexicon's
hymn, the original's row in the Lutheran Hymn Index (`index_ref`) and that row's title, and a note. The
attribution is given as printed. By the book's abbreviations (PDF p. 39) L. is Latin, T. German
(*Tysk*), D. Danish, Ukj. unknown, Forf. author, Overs. translator and V. stanza; of several names the
first is the author, the others the translator and reviser ("Georg Weissel. N. J. Holm. Landstad").

**The scan.** The scan lacks about two dozen pairs of pages (printed pp. 150-151, 188-189, 246-247,
278-279, 310-311, 364-365, 380-381, 456-457, 464-465, 502-503 and 510-511 among them) and blurs p. 132,
and its text is Google's reading of the Fraktur. The first lines were read from that text, checked
against the book's alphabetical register (PDF pp. 24-38), whose numbers were paired with their lines by
the places of the words on the page, and against the page images where the two disagree. The text drops
a large initial O ("store Konge, Davids Søn"), which the register's alphabetical order restores, and
reads the Fraktur J as F or I; the attributions are given with J.

**The Bergen printing of 1899.** `Landstads Kirkesalmebog 1899.pdf` (Bergen: E. B. Giertsen, 1899;
HathiTrust's copy, umn.31951m01432797c, with a text layer) is the same book, hymn for hymn and number
for number (the hymns of the third Sunday in Advent, nos. 115-118, stand on the same day in both), and
fills what the 1903 scan lacks. The CSV's `pdf_page_1899` gives the page in it, and a row's note says
what it was read for. So:

- 18 hymns of the lists begin on a missing page. Their first lines are the register's, checked in the
  1899 printing (the register's "Den signede Dag er os nu ted", no. 139, is the book's reading); their
  PDF page is empty.
- Nos. 198 (Epiphany 1, "Hvor gaar du hen, o søde Himmel-Søn") and 350 (Easter, Birgitte Boye's "Han er
  opstanden! store Bud") are on missing pages and missing from the register too, whose page from "Guds
  Engle sang i Stjernetal" to "Hvor To og Tre forsamlet er" the scan lacks. They are read in the 1899
  printing.
- Next to a missing page the scan cannot always show where the hymns for the High Mass end and those for
  evensong begin. Of the 37 hymns so placed (nos. 119-120, 175-182, 230-235, 251-253, 266, 272, 290-293,
  403, 431-438, 454 and 462-463), 17 stand before the day's "Til Aftensang" in the 1899 printing and are
  loaded: nos. 175-179 (New Year), 230-231 (Epiphany 5), 253 (Sexagesima), 266 (Lent 1, Luther's *Ein
  feste Burg*), 290 (Laetare), 403 (Rogate), 431-434 (Pentecost), 454 (Trinity 1) and 462 (Trinity 2).
  The other 20 belong to evensong. The 1899 text reads the heading on New Year's Day and on the fifth
  Sunday after Epiphany as "Til Astensang" (the long s as s); the page images show it, at the top of the
  page before nos. 180 and 232. Where both texts miss a heading, the other printing's supplies it (that
  before no. 270 on Lent 1 in 1903, that before no. 463 on Trinity 2 in 1899).
- The attribution of 24 hymns is on a missing or blurred page. All but nos. 197 and 198 take it from the
  1899 printing's register of authors (PDF pp. 1027 ff.), which names the author and, for a translation,
  the language and the translator ("Tysk ... Oversat af Brorson"); it is given in English ("J. H. Böhmer
  (German); tr. Brorson"). For no. 434 the 1903 scan's line ("M. B. Landstad") is kept, and the
  register's "Grundtvig, after the old day-song" is noted.
- The text misreads the number of no. 362; the page shows it among the hymns for the High Mass of Easter
  Monday.

**Days.** The book keeps the Danish and Norwegian church year: the Annunciation in the place of Judica,
the general day of prayer (Store Bededag) between Easter 3 and 4, and All Saints ("Alle Helgens Dag.
Reformationsfest") between Trinity 21 and 22. It has no Trinity 27.

**Originals.** 112 of the 303 hymns are identified, 101 certainly and 11 probably: 56 German, 46
Danish, 5 Norwegian, 4 Latin and one Swedish (Olaus Petri's *O Fader vår, barmhärtig och god*). The
attribution names the author, and the text shows the original: Luther's hymns (*Kom, du Folke-Frelser
sand*, *Den Herre Krist i Dødsens Baand*, *Kom hid, og hør de ti Bud-Ord*), and Gerhardt's, Heermann's,
Nicolai's and others'. A hymn is named by the lexicon (30 rows), else by the index's row for its original
(54), else by the original's first line (28). Danish hymns that *Psalmebog for Kirke og Hjem* or the
Icelandic hymnal give are named as those books name them, though Landstad spells them otherwise (Kingo's
*Hvad er det for en Snekke* is *Hvad er det for en Snække*), so that the lists group together. Danish and
Norwegian hymns that the index has, Landstad's own among them (*Jeg veed mig en Søvn i Jesu Navn*), are
named by its title. Each of the rest, most of them Kingo's, Brorson's, Grundtvig's and Landstad's, is
named by its first line. Four are taken, probably, as PfKoH's hymns of the same day with another first
line: Søren Kjær's *Løft Hoved op, al Kristendom* (PfKoH's *Rejs op dit Hoved, al Kristenhed*), Grundtvig's *Kvinde, se din Tro er stor* (PfKoH's *Kvindelil, din Tro er stor*), and Kingo's *Min
Sol, min Lyst, min Glæde* and *O Gud, hvor jammerlig* (an older form of *Din Kirke-Mark, o Gud*).
Ämilie Juliane's *Wer weiß, wie nahe mir mein Ende* is named by the index's row for TLH 598, *Who Knows
When Death May Overtake Me*; the index once kept it on the row of LSB 598, *Once in the Blest Baptismal
Waters*, a very loose version of it, nearly a reimagining, and named it by that baptismal hymn, until the
two were given rows of their own (`Hymnal Index/README.md`, step 15). PfKoH's no. 553,
Liebenberg's *Jesus, Herre, paa dit Ord*, is named by the index's row for Landstad's no. 482, the same
hymn on the same Sunday.

**What it shows.** Landstad's lists hold to the Danish hymns of the day: 46 of his hymns are hymns that
PfKoH gives on the same day, on 35 days, Kingo's above all, and 50 group with PfKoH or the Icelandic
hymnal, on 38 days. They also keep the old Lutheran hymns of the day where the German orders sang them:
*Herr Christ, der einig Gotts Sohn* on Advent 1, *Gelobet seist du* at Christmas, *Wohl dem, der in
Gottes Furcht steht* on Epiphany 2, *Wenn wir in höchsten Nöten sein* on Epiphany 4, *Jesus Christus,
unser Heiland* on Maundy Thursday, *Christ lag in Todesbanden* and *Christ ist erstanden* at Easter (and
probably *Erstanden ist der heilig Christ*), *Komm, Heiliger Geist, Herre Gott* at Pentecost, *Dies sind
die heilgen zehn Gebot* on Trinity 6 and *Ach Gott, vom Himmel sieh darein* on Trinity 8. It is a modern
witness (`MODERN`), which the table of Appendix 8.A does not count.

**The American Landstad of 1895.** *Salmebog for Lutherske Kristne i Amerika* (Minneapolis: Den Forenede Kirkes
Forlag, 1895; archive.org `salmebogforluthe0000unse`) is "M. B. Landstads Salmebog med nogle Forandringer og et
Tillæg", with 96 hymns added at the end. Its church year is Landstad's, hymn for hymn and number for number: the
scan's text gives 261 of the 303 hymns loaded here at the same number, 232 of them under a heading "Til Høimesse"
that it can read, and its register has nearly all of the other 42. So it is not loaded.

#### Guldberg's Psalme-Bog (1778)

Ove Høegh-Guldberg's *Psalme-Bog, eller En Samling af gamle og nye Psalmer* (Copenhagen, 1778), the
hymnal of the Danish church from 1778, is `Hymnal Index/Hymnal PDFs for hotd/Guldberg 1778/` (two files,
the book's pp. 1-350 and 351-649, with a poor text layer). It has no list for the Sundays: its registers
are of first lines, of subjects and of the hymns whose tunes are not all known, and its Collects, Epistles
and Gospels for the year print the readings alone. Its second register, "Register over de Materier,
hvortil Psalmerne kan henføres" (second file, PDF pp. 97-100), opens with the feasts and seasons in the
order of the year, and these headings are loaded, each hymn by its first line and the page of the book it
begins on (the register gives pages, not the hymns' numbers: it gives hymn 412, "Nat! som Evighed
besynger", as p. 394, its page): `Om Christi Tilkommelse i Kiødet eller Advents-Sange` (3, `Advent`), `Om
Christi Fødsel eller Jule-Sange` (11, `Christmas season`), `Nyt-Aars Psalmer` (4, `New Year
(Circumcision)`), `Ved Aarets Slutning` (1, `New Year's Eve`, new to the database; `export_xlsx.py` sorts
it before New Year), `Om Jesu Lidelse og Død eller Passions-Psalmer` (42, `Passiontide`), `Om Christi
Begravelse` (2, `Holy Saturday`), `Om Christi Opstandelse eller Paaske-Psalmer` (11, `Easter season`), `Om
Christi Himmelfart` (7, `Ascension`), `Om den Hellig Aands Gaver og Virkninger eller Pindse-Psalmer` (13,
`Pentecost`) and `Om den Tree-eenige Guds Væsen, Egenskaber og Velgierninger` (12, `Trinity Sunday`): 106
rows on 10 days (`hymn_tables/Guldberg_1778_Feast_Hymns.csv`), loaded by `merge_hymnals.py` as the witness
`Guldberg, Psalme-Bog (1778)`, with sources such as `Guldberg, Psalme-Bog (1778) (via its register of
subjects; item 1, p. 39, PDF p. 97)`. The Trinity's heading is the Triune God's being, attributes and
benefits, and has hymns of creation among its own (*Siig stolte Hav*); it stands where Trinity Sunday
stands in the year. The headings after it, from God's grace and creation on, and the names and offices of
Jesus between New Year and the Passion, are not loaded. The register was read on the page images; the
first letters the binding cuts off were read on the hymns' own pages ("Vilde Adam sig tilegnet", p. 409;
"Trællende din Siel den stræber", p. 410). Some hymns are the short pieces of the liturgy at the front of
the book (pp. 2-9), which the register also puts under the feasts.

Each row gives the first line, a literal English gloss and what the hymn is, where that can be told, as
the other hymnals' rows do. The hymns also in Landstad's list take its identifications (*Hvorledes skal jeg
møde*, *Wie soll ich dich empfangen*; *Fryd dig du Christi Brud!*, TLH 57; *Naglet til et Kors paa Jorden*,
the *Stabat mater*, 'probable'; *O seyerrige Frelsermand!*, *Ach wundergroßer Siegesheld*; and others).
Luther's and the old hymns in Danish are named by the lexicon (*O Lamm Gottes, unschuldig*, *Nun bitten wir
den Heiligen Geist*, *Allein Gott in der Höh sei Ehr*, *Wir glauben all an einen Gott*; *Komm, Gott
Schöpfer*, 'probable'), and later German hymns by their titles (*Jesu, deine tiefen Wunden*, *Wenn mich die
Sünden kränken*; *Herzliebster Jesu*, *O Haupt voll Blut und Wunden* and *Komm, o komm, du Geist des
Lebens*, 'probable'). The rest, Danish hymns, many of them Guldberg's own or revised by him, keep their
first lines.

**Appendix 8.A.** It is an old witness in another language than German, which the table does not count
(`DANISH`, in `OTHER_LANGUAGES` of `appendix_8a.py`). Counted alone, it would bring *Nun bitten wir den
Heiligen Geist* level with *Komm, Heiliger Geist, Herre Gott* at the head of Pentecost (28 of 34 each), and
raise *Komm, Gott Schöpfer, Heiliger Geist* to 18, but change no hymn shown; counted with the Finnish,
Slovak, Czech and Hungarian lists, it would change nothing they do not. `DANISH` also holds Jesperssøn's
Gradual of 1573 (*Jesperssøn's Graduale (1573)*, below), and `--stats` counts the two together.

#### Vopelius's Neu Leipziger Gesangbuch (1682)

Gottfried Vopelius's *Neu Leipziger Gesangbuch* (Leipzig, 1682), the Leipzig hymnal of the generation
before Bach, is `Hymnal Index/Hymnal PDFs for hotd/Vopelius 1682/` (four files, pp. 1-295, 296-590, 591-884
and 885-1179 of the whole scan, without a text layer). At the head of its first register it prints a
"Kirchen-Ordnung dieser Christlichen Lieder, auff die Jahrs-Fest und Sontage gerichtet" (fourth file, PDF
pp. 264-275), the hymns for each Sunday and feast of the Leipzig churches from Advent to the 27th Sunday
after Trinity, with the Purification, the Annunciation, St John the Baptist, the Visitation, St Michael and
the feasts of the Apostles (`Common of Apostles`), each by first line and the page of the book. It was read
on the page images: 333 rows on 69 days (`hymn_tables/Vopelius_1682_Kirchen_Ordnung.csv`), loaded by
`merge_hymnals.py` as the witness `Vopelius, Neu Leipziger Gesangbuch (1682)`, with sources such as
`Vopelius, Neu Leipziger Gesangbuch (1682) (via its Kirchen-Ordnung; item 1, p. 6, PDF p. 1148)` (the PDF
page is the whole scan's: the fourth file's page + 884).

Where the order gives one list for two Sundays (Advent 3 and 4, Reminiscere and Oculi, Laetare and Judica),
the list is loaded on each; so is its Easter list, which is for Easter Day "wie auch an denen nachfolgenden
Sontagen Quasimodogeniti, Misericordias Domini, Jubilate, Cantate". Its lists for Christmastide ("In der
heiligen Weynacht-Zeit"), for Lent ("In der Fasten-Zeit bis auff Palmarum") and for the weeks after the
Purification (*Dies absoluti praetereunt*) are on the seasons, `Christmas season`, `Lent` and `Purification
to Septuagesima`, which Appendix 8.A counts for Christmas Day, for no day and for the Purification. Not
loaded: its generic entries ("und die andere Advends-Lieder", "Nechst den Passions-Liedern", "Item: Vom
Creutz, Verfolgung", with page ranges), the responsory and the preface it names for each feast, the
Passions it sets on Palm Sunday and Good Friday ("secundum Matthaeum", "secundum Johannem"), and the
hymns for the Communion, morning, evening and meals that follow the year.

Each row gives the first line as printed, a literal English gloss and the hymn. `resolve.py` names 273 rows
by the lexicon; where it erred, the CSV gives the right hymn: *Gloria, laus et
honor* (the resolver took the "Rex Christe" of its first line for *Rex Christe factor omnium*), Luther's
Communion hymn on Maundy Thursday ("JEsus Christus unser Heyland, der von uns") and his Easter hymn on
Easter Day, *Als Jesus geboren war* at Epiphany ("zu Herodes Zeiten"), but not the Christmas *Als Christus
gebohren war*, and two hymns it had taken for others of like opening (*Als Jesus Christus in der Nacht*, *O
Heiliger Geist, o heiliger Gott*). Twelve rows (ten hymns) are named by the
Lutheran Hymn Index (*Laßt uns alle fröhlich sein*, LSB 390; Keymann's *Freuet euch, ihr Christen alle*,
TLH 96; *Hilf, Herr Jesu, laß gelingen*, TLH 120; *Wo soll ich fliehen hin*; Heermann's *Als Jesus
Christus in der Nacht*; *O Heiliger Geist, o heiliger Gott*; *Fit porta Christi pervia*; *Haec est dies*;
*Ermuntre dich, mein schwacher Geist*; Behm's "O Jesu Christ, meins Lebens Licht", 'probable', as TLH 148's
*Herr Jesu Christ, meins Lebens Licht*). Sixteen rows (eight hymns) take the spelling of another list that has the same hymn,
so that they group (`same_as`: Ludecus's *Quem pastores laudauere*, *Surrexit Christus hodiè Alleluia*,
*Ascendit Christus hodiè Alleluia*, *Sündiger Mensch schaw wer du*, *Aus tieffer not last vns zu Gott*;
*Victimae paschali laudes*; Elberfeld's *Nun ist es Zeit, zu singen hell* and *Verzage nicht, o frommer
Christ*), and 32 rows keep their own first lines (*Als der gütige Gott*, *Mittit ad virginem*, *Heut sind die
lieben Engelein*, *Ex legis observantia*, *Dicimus grates tibi*, and others).

**Appendix 8.A.** It is an old German witness, and the table counts it (the book's §8.A.1, among the
single orders and schemes). Counting it changed the hymns shown on 13 days: Septuagesima, Trinity 1, 2, 3
and 17 each lose a lesser hymn (*Es spricht der Unweisen Mund wohl*, *Nun hört zu, ihr Christenleute*, *Es
wolle Gott uns gnädig sein*, *Nun freut euch, lieben Christen gmein*, *Wär Gott nicht mit uns diese Zeit*);
Easter Day gains *Erstanden ist der heilige Christ*, Trinity 6 *Durch Adams Fall*, Trinity 18 *Nun freut
euch*, Trinity 23 *Wär Gott nicht mit uns*, the last Sundays *Es ist gewisslich an der Zeit*, and the
apostles' days *Herr Gott, dich loben wir*; Sexagesima's two hymns are now level (9 of 27 each), and
Quasimodogeniti, which the old witnesses had left open, now has *Christ lag in Todesbanden* (3 of 8), and
its assignment, *O filii et filiae*, has been withdrawn. Quinquagesima keeps its hymn, *Durch Adams Fall*, but as the witnesses' (5 of 18),
not the editor's.

#### Olearius's Evangelischer Lieder-Schatz (1705-07)

Johann Christoph Olearius (1668-1747), deacon at Arnstadt and a hymnologist, published his *Evangelischer
Lieder-Schatz, darinn allerhand auserlesene Gesänge, so sich auff alle Sonn- und Fest-Tags Evangelia
schicken, angezeiget* (Jena: Bielcke) in four volumes, of 1705 (two), 1706 and 1707, under a general title of
1707. The scans are the Augsburg copy (Staats- und Stadtbibliothek, Th Lt E 431) that the Bayerische
Staatsbibliothek digitized: `Hymnal Index/Hymnal PDFs for hotd/Olearius (1707).pdf`, the first volume
(bsb11288848), and `Olearius 2.pdf` to `Olearius 4.pdf` (bsb11288849-51), without a text layer. For each
Sunday and feast, the book heads a section with the day and a hymn on its Gospel and treats that hymn at
length: its author, its worth, its history and its commentators, then a sermon outline ("Disposition").

- **Volume 1** (1705): Advent to Quinquagesima, with the three days of Christmas, New Year, the Epiphany and
  the Purification, 21 hymns; its register marks them with a star, the others the sections only mention
  with a dash. The book's page is the PDF page less 23.
- **Volume 2** (1705): Invocavit to Trinity Sunday, with the Annunciation, Maundy Thursday ("Die
  Viridium"), Good Friday and the second and third days of Easter and Pentecost, 23 hymns, listed at its
  head ("Ordentliches Verzeichniß derer hierinn abgehandelten Gesänge"). The printed numbering gets ahead
  of the scan after Easter Day: the book's page is the PDF page less 5, then 4, then 3.
- **Volume 3** (1706): the 1st to the 13th Sunday after Trinity, with St John the Baptist and the
  Visitation, 15 hymns, listed at its head as well. The book's page is the PDF page less 31.
- **Volume 4** (1707): the 14th to the 27th Sunday after Trinity, St Michael and the apostles' days
  ("Festo Apostolico", `Common of Apostles`), 16 hymns. The book's page is the PDF page less 3.

The hymns were read from the headings, one a day, 75 in all, and checked against the register and the two
lists; where they differ, the heading's page is kept (the third volume's list gives Trinity 2's section
p. 13 and Trinity 10's p. 105, but they begin on pp. 23 and 106). Two headings misprint their day, and the row's note says so: Rogate's
*Vater unser* is headed "Dom. Exaudi.", but the second volume's list ("Vocem Jucund.") and the order of the
sections (Cantate, this, the Ascension, Exaudi) give Rogate; and the 16th Sunday's *Nun laßt uns den Leib
begraben* is headed "Dom. XI.", between the 15th and the 17th.

`merge_hymnals.py` loads the 75 hymns (`hymn_tables/Olearius_1705-07_Lieder_Schatz.csv`) as the witness
`Olearius, Evangelischer Lieder-Schatz (1705-07)`, with sources such as `Olearius, Evangelischer
Lieder-Schatz (1705-07) (via its hymns on the Gospels; item 22, vol. 2, p. 1, PDF p. 6)`. Each row gives the
volume, the day and the first line as printed and a literal gloss. Sixty-three are named by the lexicon
(Easter Monday's *JEsus Christus unser Heyland* as Luther's Easter hymn, "der den Todt überwand", as the
section quotes it); eight by their rows in the Lutheran Hymn Index, as the other lists name them (*Nun
danket alle Gott*, LSB 895; *Jesu, meines Lebens Leben*, TLH 151; *Verzage nicht, du Häuflein klein*, TLH 263;
*Wer nur den lieben Gott läßt walten*, TLH 518; *Wer Gott vertraut*, TLH 437; *Ach Gott, wie manches
Herzeleid*, KELG 352; *Nun laßt uns Gott dem Herren*, WELS12 18; and *Mir ist ein geistlich Kirchelein*,
KELG 334, the German of *Mihi sacellum coelicum*); three by another list's spelling of them, so that they
group (*Ach, was soll ich Sünder machen*, *Ach, wie flüchtig, ach wie nichtig* and *O großer Gott von
Macht*, `same_as`); and Trinity 7's *Danket dem Herren, denn er ist sehr freundlich*, the Deo gratias of the
Bohemian Brethren in Michael Weiße's German, keeps its own first line. The second and third days of
Christmas, Easter and Pentecost are days that Appendix 8.A does not show. The notes keep what he says on
authorship where it matters: he expounded *Nun danket alle Gott* on the Sunday after Christmas 1703, in place
of the exordium, as the last Sunday of the year; he gives *Das alte Jahr vergangen ist* to Johann Steuerlein,
not Basilius Förtsch; *Danksagen wir alle Gott*, the German of *Grates nunc omnes*, stands among the
Christmas hymns in most hymnals but is sung above all at the Epiphany; and Trinity 18's *Ich weiß, daß mein
Erlöser lebt* is neither Caspar Melissander's hymn of 1573 of that opening nor the work of Duke Johann
Wilhelm of Saxony, in whose honour it was made (the lexicon names the hymns of that opening together).

**Appendix 8.A.** Olearius preached on these hymns, and his list is a scheme like Carpzov's (the hymns on
which Carpzov preached): an old German witness, which the table counts (the book's §8.A.1, among the single
orders and schemes). Of the 69 days of the table that he gives a hymn, his is shown on 29 and leads on 17.
Counting him changes the hymns shown on five days: Lent 5 has *Wo Gott der Herr* (6 of 22), which without
him, level with *Christus, der uns selig macht* at five of 21, would be under a quarter, and the day
without a hymn; Palm Sunday gains his *Nun freut euch, lieben Christen gmein* (6 of 24), Maundy Thursday
his *Gott sei gelobet und gebenedeiet* (3 of 8), beside Luther's Communion hymn; Trinity 6 loses *Durch
Adams Fall* (14 of 31); and on Trinity 11 *Erbarm dich mein, o Herre Gott* comes level with *Aus tiefer
Not* at its head (16 of 32 each). Quinquagesima's *Durch Adams Fall* keeps its five of twenty, with *Herr
Jesu Christ, wahr Mensch und Gott*, his hymn for the day, next at four. (Epiphany 5's *Ach Gott, vom
Himmel sieh darein* had two thirds of the day's witnesses with him, 14 of 21, until Sartorius's list was
counted.) The figures that §8.A.4 quotes for the lists in other languages change with him (and above,
under each list).

#### The Wernigerode Betrachtungen (1755)

The *Betrachtungen der Sonn- und Festtäglichen Evangelien in Liedern* (Wernigerode: Waisenhaus, printed by
Johann Georg Struck, court printer, 1755) are `Hymnal Index/Hymnal PDFs for hotd/Betrachtungen der Sonn-und
Festtaglichen Evangelien in Liedern (Vernigerode 1755)-1-100.pdf` and `-101-201.pdf`, the copy of the
Universitäts- und Landesbibliothek Sachsen-Anhalt in Halle, in two files with a text layer. The book does not
name its author: its prefatory poem asks the reader to remember "den Verfasser" in prayer. The Halle library's
catalogue gives it to Count Heinrich Ernst zu Stolberg-Wernigerode (1716-1778). It holds 101 songs: a Sunday
song (1), one song on the Gospel of each Sunday and feast (2-100), and a closing meditation on keeping every
day as a feast (101), with a register of first lines (pp. 190-192).

Each song is headed by its number, its day and Gospel, and its tune: "2. Am 1. Sonntage des Advents,
Matth. 21, 1-9. Mel. Zerfließ, mein Geist, in JEsu etc." The songs run from Advent to the 27th Sunday after
Trinity, with the three days of Christmas, New Year, the Epiphany, Holy Week, the second and third days of
Easter and Pentecost, the feasts of Mary (her Nativity among them), St John the Baptist, St Michael, the
apostles' days, St Nicholas, St Lawrence, Holy Cross, St Catherine, All Saints, the Reformation and the
dedication of a church. Where a day has two readings, the book has a song for each:

- the second and third days of Christmas, kept as Christmas or as St Stephen's and St John's day, each with
  its own Gospel: loaded on `Christmas (Second Day, 26 Dec)` and `St Stephen (26 Dec)`, and on `Christmas
  (Third Day, 27 Dec)` and `St John the Evangelist (27 Dec)`;
- the Sunday after New Year: the flight into Egypt (Matthew 2) and the baptism of Christ (Matthew 3);
- Palm Sunday: the entry into Jerusalem (Matthew 21) and the Last Supper (Matthew 26);
- the 27th Sunday after Trinity: three songs, on the ten virgins (Matthew 25), on Matthew 24 and on the
  Beatitudes (Matthew 5).

St Nicholas's day (`St Nicholas (6 Dec)`) is new to the database. The Ascension's heading is printed without
its number (44).

`merge_hymnals.py` loads the 99 songs (`hymn_tables/Wernigerode_1755_Gospel_Songs.csv`) as the witness
`Betrachtungen der Evangelien in Liedern (Wernigerode, 1755)`, with sources such as `Betrachtungen der
Evangelien in Liedern (Wernigerode, 1755) (via its songs on the Gospels; item 1, no. 2, PDF p. 10)`; the PDF
page runs through both files (1-201), and the book's page is four less. Each row gives the day as printed,
the number, the first line and a literal gloss, and its note the Gospel and the tune. The book prints the
stanzas as prose, so the first line is the stanza's first verse line by the metre of its tune, in the book's
spelling with its lower-case nouns ("Mein König kommt, mir den verheiss'nen segen"); where the register's
text could be read, its first words and pages agree with the headings. The songs were written for the book:
none is, by its first line, a hymn of the lexicon or of another witness, and each is named by its own first
line. Trinity 26's *König, dessen majestät* is not *O König, dessen Majestät*, and St Nicholas's *O wie
selig seyd ihr doch, ihr seelen* only begins like the tune it names, *O wie selig seyd ihr doch, ihr
frommen*. The tunes it names most often are *JEsus ist das schönste licht* (eight songs) and *Wie wohl ist
mir, o freund der seelen* (five); older tunes, such as *Wer nur den lieben Gott läßt walten*, *Valet will
ich dir geben* and *Wie schön leuchtet der Morgenstern*, stand beside them.

**Appendix 8.A.** The book is old and German, but its songs are new, and it names none of the hymns the
other witnesses choose among: the table does not count it (`NEW_SONGS` in `appendix_8a.py`; the book's
§8.A.1). Counted, it would add a witness on 69 of the table's 70 days, raising each day's total by one, and
change the hymns shown only on the four days whose hymns have just a quarter of the day's witnesses since
Sartorius's list was counted (the book's §8.A.4): the Sunday after Christmas, Quinquagesima, Palm Sunday and
the last Sundays. Laurenti's book of new songs (below) is set aside in the same way.

#### Sartorius's Sonn- und Fest-Tägliche Andachten (1747)

Johann Sartorius the younger (1712-1787), cantor at Hermannstadt (Sibiu) in Transylvania and afterwards pastor at
Holzmengen, set the texts of his *Sonn- und Fest-Tägliche Andachten, Über die gewöhnliche Ewangelische Texte,
Bestehend aus Übereinstimmenden Sprüchen, Heiliger Schrifft, und meist üblichen Ewangelischen Kirchen-Liedern, Zum
nützlichen Gebrauch des öffentlichen Gottes-Dienstes, und Auffmunterung gottseliger Andacht, In die Music
übersetzet* (Hermann-Stadt: Stadt-Druckerey, 1747; [1] leaf, 164 pp., [13] leaves; VD18 10929800) to music for the
services of the year. The copy is the Göttingen library's, which it digitized (Niedersächsische Staats- und
Universitätsbibliothek, PPN723932387); it is not in the repository, and its page images were read one by one. The
book's page is the image's number less two. A later printing (Hermannstadt: Samuel Schardi, 1768; 135 pp.; VD18
1411092X) is bound with the Hermannstadt hymnal of 1770 in the copy of the Württembergische Landesbibliothek
(Gesangbuch-Datenbank no. 8693), which the library has digitized (http://digital.wlb-stuttgart.de/purl/kxp1748011448;
its page is the image's number less six). It reprints the 1747 cycle. Its register ("Wie die Andachten nach Ordnung
derer Son- und Festtage nach einander folgen") has the same days in the same order, and the days compared page by
page give the same hymns and stanzas: Advent 1 (*Nun freut euch*, stanzas 1, 4, 5 and 6), Trinity 12 (*Allein zu
dir*, stanza 1 for "C. C.", and *Ein Arzt ist uns gegeben* from stanza 4) and Easter Tuesday (*Surrexit Christus
hodie*, stanza by stanza in Latin and German). It prints Easter Tuesday's Gospel "Luc. 24, 36.-47.", where 1747 has
"Luc. 34, 36. 37". It is not loaded as a witness of its own. The hymnal of 1770, arranged by the articles of faith,
has no list of hymns for the Sundays: only lists for the four days of penitence, for the Passion sermons of Lent on
Mondays and Thursdays, and a twelve-week cycle of hymns for the weekday prayers. Its hymns under the feasts and seasons
and its list for the Passion sermons are loaded (*The Hermannstadt hymnal (1770)*, below).

Each day's piece (*Andacht*) sets its Gospel, or a saying of it, and Bible sayings that answer it for the solo
voices (Bassus, Tenor, "C. C.", "A. T.", "C. A. T. B." and the like), a little verse of its own, and stanzas of the
church's hymns, most for the choir ("Chor."), each with its number ("1. v.", "4. v."). Some are sung by the solo
voices: lines of *Ach bleib bei uns, Herr Jesu Christ* and of *Ach Gott, wie manches Herzeleid* return that way. The
book runs from Advent to the 27th Sunday after Trinity (pp. 1-119), then "Folgen die Fest-Täge": the apostles'
days, the feasts of Mary, St John the Baptist, St Michael, and the second and third days of Christmas, Easter and
Pentecost (pp. 121-164), 82 days. The register (pp. 165-167, "Wie die Andachten nach Ordnung derer Sonn- und
Fest-Täge, nach einander folgen") puts them in the order of the year; `day_printed` is its entry for each day. The
second day of Christmas is "oder auf das Fest S. Stephani" and the third "oder auf das Fest Sct. Johannis des
Evangelisten"; they are loaded on `Christmas (Second Day, 26 Dec)` and `Christmas (Third Day, 27 Dec)`, as the
register names them. After the register come the texts of a Passion music, which it does not list; they are not
loaded.

`merge_hymnals.py` loads each hymn that a day's piece sings, one row for each hymn and day, 128 rows on 80 days
(`hymn_tables/Sartorius_1747_Andachten.csv`), as the witness `Sartorius, Sonn- und Fest-Tägliche Andachten (1747)`,
with sources such as `Sartorius, Sonn- und Fest-Tägliche Andachten (1747) (via the hymns of its church music for
the Sundays and feasts; item 1, p. 1, PDF p. 3)`. A row gives the first line of the first stanza sung, in the book's
spelling, a literal gloss, the page where the day's piece begins and the image of the scan ("PDF p."); its note
gives the Gospel and the stanzas, with the voices that sing them where they are not the choir. Easter Day, a scene
in madrigal verse ("Grab und Felsen öffnet euch"), and the Visitation, the Magnificat in prose, sing no hymn. Not
loaded: the Bible choruses ("Hosianna dem Sohne David"), the book's own verse and its refrains ("Verleyh uns HErr
Beständigkeit, zu unsrer Seelen Seeligkeit"), and short pieces in verse that are no known hymn's stanzas (New Year's
aria "Sey JEsu mein JEsu", Epiphany 5's "Der Glaube glaubt und thut", St Matthew's "HErr, wenn dein Wort mir wäre
nicht").

Seventy-five rows are named by the lexicon and 33 by the Lutheran Hymn Index's row, as the other lists name these
hymns (*Nun danket alle Gott*, LSB 895; *Ach Gott, wie manches Herzeleid*, KELG 352; Keymann's *Meinen Jesum laß ich
nicht*, TLH 365; Gerhardt's *Gott Vater, sende deinen Geist*, KELG 130; *Kommst du nun, Jesu, vom Himmel herunter*,
KELG 27; and others). Lent 5's hymn for the dying, "HERR JEsu Christ, mein HERR und GOTT, dein Leyden groß, dein
Wunden roth", is named 'probable' by WELS12 629, the death hymn of that first line. Six rows take another list's
spelling (`same_as`): Olearius's *O großer Gott von Macht* and *Ach, was soll ich Sünder machen*; Ludecus's
*Surrexit Christus hodiè Alleluia*, which Easter Tuesday sings in Latin and German, stanza by stanza; Bach's
*Liebster Immanuel, Herzog der Frommen*; and the German that Fiedler's Polish hymnal gives for two of its hymns,
*Meinen Jesum, der sich hat* (Cantate; each stanza ends "meinen JEsum laß ich nicht", but it is not Keymann's) and
*Wenn ich in Angst und Not* (Trinity 15's hymn on Psalm 121; 'probable', since Fiedler gives only these words). One
row is named by the book: Trinity 26's "Der 7. v. aus dem Lied: Warum sind wir doch verliebt" (`original`). The book
names the hymn of five other stanzas sung alone ("aus dem Lied: Es ist das Heyl", "Dieß sind die heiligen Zehn
Gebot", "O GOtt du frommer GOtt", "O JEsu Christ meines Lebens", "JEsu der du meine Seele"), and its stanza numbers
agree with them. Epiphany 5's "Ich bitt O HErr aus Hertzengrund" and "Mein'n Füssen ist dein heilig Wort" (printed 8
and 9) and Trinity 12's "Wer hofft in GOtt u. ihm vertraut" (7) are stanzas of Spengler's *Durch Adams Fall ist ganz
verderbt*, as the Elberfeld hymnal prints them. Thirteen rows, twelve hymns, keep their own first lines: "Der HErr
thut mich ernähren" (Psalm 23, Laetare), "JEsu, Quell verlangter Freuden" (Palm Sunday), "Nur nicht betrübt, so lang
dich JEsus liebt" (Jubilate), "Was für Kumer was für Schmertz" (Exaudi), "JEsu meine Freud u. Wonne" (Trinity 16),
"Welt ade! ich bin dein müde" (Trinity 27), "Allein zu dir, HErr JEsu Christ, setz ich all mein Vertrauen" (St
Matthias; not Schneesing's hymn), "JEsu meine gröste Freude" (St Peter and St Paul), "Wenn ich betracht mein
sündlich Wesen" (St Bartholomew; each stanza ends "ich lasse meinen JEsum nicht"), "Ich hab Ihn dennoch lieb" (the
third day of Christmas), the stanza on the Lord's Prayer "O Vater aller Frommen", in the metre of *Herr Christ, der
einig Gotts Sohn* (Trinity 13 and St Thomas), and Pentecost Tuesday's "Komm GOtt Schöpffer Heiliger Geist, den uns
JEsus selbst verheißt", the *Veni sancte Spiritus* in stanzas of six lines, not Luther's *Komm, Gott Schöpfer*.

**Appendix 8.A.** The cycle is the hymns of one church's music for the year, like Bach's at Leipzig, and its title
calls them "meist üblichen Ewangelischen Kirchen-Liedern": an old German witness, which the table counts (the book's
§8.A.1, among the single orders and schemes). Of the 64 days of the table that it gives a hymn, its hymns are shown
on 19 and lead on 9. Counting it changes the hymns shown on four days: Invocavit gains *Ich ruf zu dir, Herr Jesu
Christ* (11 of 30), the Ascension *Nun freut euch, Gottes Kinder, all* (14 of 33) and Trinity 17 *Wär Gott nicht mit
uns diese Zeit* (11 of 30), and on Christmas Day *Vom Himmel hoch* rises above *Christum wir sollen loben schon* (22
of 37, to 21). It adds a witness on each of those 64 days, so that a hymn needs more witnesses to reach two thirds or
a quarter of the day's: 22 days, not 30, have a hymn with two thirds of their witnesses (New Year, Epiphany 4 and 5,
Oculi, Misericordias Domini, Cantate and Trinity 13 and 15 fall just short), and four hymns stand at just a quarter
(the book's §8.A.4). The figures that §8.A.4 quotes for the lists in other languages change with it (and above,
under each list).

#### Laurenti's Evangelia melodica (1700)

Laurentius Laurenti (1660-1722), cantor and director of music at the cathedral of Bremen, wrote the songs of his
*Evangelia Melodica, Das ist: Geistliche Lieder/ Und Lobgesänge/ Nach dem Sinn Der ordentlichen Sonn- und Fest-Tages
Evangelien* (Bremen: Johann Wessel, 1700; VD17 1:667299H) on the Gospel of each Sunday and feast, "Nach Bekandten
Melodien mit Fleiß eingerichtet", and offered them also "Zu einigen Musicalischen Jahrgängen/ nach neuen Melodien".
The copy is the Göttingen library's, which it digitized (Niedersächsische Staats- und Universitätsbibliothek,
PPN492783985); it is not in the repository, and the scan has no text layer. The book's page is the image's number
less 24.

The songs run from Advent to the 27th Sunday after Trinity, with the feasts in their places in the year: the three
days of Christmas, Easter and Pentecost, New Year, the Epiphany, the Purification, the Annunciation, Maundy Thursday,
Good Friday and the Ascension. St John the Baptist, the Visitation and St Michael follow the Sundays (pp. 359-371). A day has two
songs, the second headed "II.", but Christmas Day has four (the third headed "III. Theil") and Maundy Thursday and
Good Friday one each: 148 songs on 74 days. The songs end with a "Demühtiges Lob- und Dank-Lied/ Zu JEsu im Glauben
gerichtet" (pp. 372-376), "Nun HErr JEsu/ meine Sonne", which is for no day: it is Laurenti's thanks for the book
("Du weist/ was mich angetrieben/ Daß ich dieses Werck geschrieben"). The register of first lines ("Richtige
Verzeichnung derer Lieder"), which ends the book, does not list it. It is loaded on `Thanksgiving`, which the book
does not name, as a 149th row; no other witness has it.

`merge_hymnals.py` loads the 149 songs (`hymn_tables/Laurenti_1700_Evangelia_Melodica.csv`) as the witness
`Laurenti, Evangelia melodica (1700)`, with sources such as `Laurenti, Evangelia melodica (1700) (via its songs on
the Gospels; item 1, p. 1, PDF p. 25)`. A row gives the day as the heading prints it, the first line in the book's
spelling, a literal gloss, the page and the image of the scan ("PDF p."); its note says which of the day's songs it
is. The songs and their pages are the register's, and the day of each page is the scan's table of contents, which
the headings confirm where the days meet (p. 27, the second day of Christmas; p. 71, the Purification; p. 143,
Easter Monday; p. 194, Pentecost Monday; p. 217, Trinity 2). Pentecost Monday's first line is the page's, "Also hat
GOtt die Welt geliebet und geschätzet": the register shortens it to "Also hat GOtt die Welt geliebt", the first line
of other hymns, the Elberfeld hymnal's no. 332 among them. The tunes the songs name are not transcribed.

The songs were written for the book, and none is a hymn of the old witnesses. Some came into later hymnals, the
Elberfeld hymnal (1898) among them, which has seven. Nine rows are named by the Lutheran Hymn Index's row
(`index_ref`), and so take its English title: "Ermuntert euch ihr Frommen" (Trinity 27; TLH 72, *Rejoice, Rejoice,
Believers*), "Ihr armen Sünder kommt zu Hauff" (Trinity 3; KELG 224), and seven hymns of the Wisconsin Synod's
German hymnal of 1912: "Ach GOtt es hat mich gantz verderbt" (Epiphany 3; WELS12 88), "O Mensch/ wie ist dein Hertz
bestellt" (Sexagesima; WELS12 281), "Fließt ihr Augen/ fließt von Thränen" (Quinquagesima; WELS12 156), "Wach auff
mein Hertz die Nacht ist hin" (Easter; WELS12 194), and, 'probable', since the index has only their first lines and
the hymnal's section for them, New Year's "Wer sich im Geist beschneidet" (WELS12 589, among the New Year hymns),
Maundy Thursday's "Hier ist der HErr zu gegen" (WELS12 308, among the sacraments) and Trinity 4's "O himmlische
Barmhertzigkeit" (WELS12 491, under love of the neighbour). Three take the Elberfeld hymnal's spelling (`same_as`):
*Es sind schon die letzten Zeiten* (Advent 2), *Du wesentliches Wort* (the third day of Christmas) and *Komm,
Tröster, komm hernieder* (Exaudi). The other 137 keep their own first lines. One of them, the Purification's "Wie
wird doch so gering" (p. 71), is the German that Fiedler's Polish *Kancyonał* (1880) prints over its no. 131,
*Przecz tak lekce waży*, on its page for the Purification; its first stanza renders Laurenti's line for line. The
workbook groups the two by that first line, and Fiedler's three rows of it, on Trinity 8, 14 and 19, are now
'certain'. So eight of Laurenti's songs share an identity with another witness: seven with the Elberfeld hymnal,
four of them on the same day (Advent 2, Sexagesima, Easter and Trinity 27); two with Fiedler's (*O Mensch, wie ist
dein Herz bestellt*, on Sexagesima there too, and *Wie wird doch so gering*); and *Ermuntert euch, ihr Frommen* also
with four modern lists, which sing it in Advent or on St Lucy's day.

**Appendix 8.A.** Like the Wernigerode book, Laurenti's is old and German, but its songs were written for it, and it
names none of the hymns the old witnesses choose among: the table does not count it (`NEW_SONGS` in
`appendix_8a.py`; the book's §8.A.1). Counted, it would add a witness on 68 of the table's 70 days (not St Mary
Magdalene's or the apostles' days), and change the hymns shown only on the four days whose hymns have just a quarter
of the day's witnesses (the book's §8.A.4): the Sunday after Christmas, Quinquagesima, Palm Sunday and the last
Sundays. Counted together, the two books would add a witness on 69 days and change the same four.

#### The Hermannstadt hymnal (1770)

The hymnal of the Lutheran church of Hermannstadt (Sibiu) in Transylvania, *Das vollständig vermehrte
Herrmannstädtische Gesang-Buch darinnen 694. auserlesene alte und neuere ... Lieder* (Hermannstadt: Samuel Schardi,
1770; VD18 13999729), is read in the copy of the Württembergische Landesbibliothek, which it digitized
(http://digital.wlb-stuttgart.de/purl/kxp1747924962), with Sartorius's *Andachten* of 1768 bound in (above). It is not
in the repository, and its page images were read one by one. The book's page is the image's number less 16. It is
arranged by the articles of faith ("Inhalt der christlichen Lehre in Liedern") and has no list of hymns for the
Sundays. Two parts of it are loaded, as one witness, `Hermannstadt hymnal (1770)`, with sources such as `Hermannstadt
hymnal (1770) (via its hymns under the feasts and seasons; item 1, p. 13, PDF p. 29)`.

**The feasts and seasons** (`hymn_tables/Hermannstadt_1770_Seasonal_Hymns.csv`, 207 rows). The hymns under the
headings that belong to a feast or a season are loaded as that feast's or season's group, as Guldberg's register of
subjects is (above). The hymns and their pages are the register's ("Register über die Gesänge nach dem Alphabet"),
the first page of each heading is the table of contents', and the pages where two headings meet were read on the page.
`day_printed` is the heading:

- `Trinity Sunday`: "Von Gott überhaupt: II. Nach seinen dreyen Personen", nos. 12-19 (pp. 13-19), with the creeds:
  *Wir glauben all an einen Gott*, the Apostles' Creed in prose (no. 17) and the Athanasian Creed (no. 18), whose
  sentence "Wer nun will selig werden" the register lists apart and is no row;
- `St Michael (29 Sept)`: "Von der Schöpfung: b.) der Engel", nos. 21-25 (pp. 22-26);
- `Advent`: "Von Gott dem Sohne: II. Von seiner Person, deren Zeugung und Sendung vom Vater, wie auch Empfängniß,
  Menschwerdung und Ankunft ins Fleisch", nos. 80-90 (pp. 85-93);
- `Christmas season`: "Von der Geburt Christi", nos. 100-118 (pp. 103-115); "Ein Kindelein so löbelich", which the
  register lists apart, is the second part of no. 104, *Der Tag, der ist so freudenreich*, and no row;
- `New Year (Circumcision)`: "Von der Beschneidung Christi", nos. 119-120 (pp. 116-118), with the thanks "Fürs
  erlebte neue Jahr" (pp. 513-516) and the two New Year hymns among the prayers "Um ein gesegnetes Jahr" (no. 494,
  *Nun treten wir ins neue Jahr*, and no. 495, *Hilf, Herr Jesu, laß gelingen*, p. 528);
- `Epiphany`: "Von der Erscheinung Christi", nos. 121-128 (pp. 119-123), with the Magnificat, the Benedictus and the
  Nunc dimittis;
- `Passiontide`: "Vom Leiden und Sterben Jesu Christi", nos. 129-158 (pp. 124-171). No. 156, "Die Historie vom
  Leiden und Sterben JEsu Christi, aus dem Evangelio Sanct Matthäi, kurz gezogen", the Passion in parts (pp.
  157-171), is one row, by its first words, the choir's; the six chorales sung within it, which the register lists,
  are rows of their own, with "Sung within the Passion (no. 156)" in the note;
- `Easter season`: "Vom Stand der Erhöhung: Von der Höllenfahrt und Auferstehung Christi", from no. 159 (pp.
  171-182); `Ascension`: "Von Christi Himmelfahrt und Sitzen zur Rechten Gottes" (pp. 183-186); `Pentecost`: "Von
  Gott dem heiligen Geist" (pp. 189-198);
- `Thanksgiving`: the prayers "Um Regen", "Um Sonnenschein", "Um Gedeyen der Früchte" and "Um gut Erndtwetter" (pp.
  539-543);
- `The Last Sundays`, new to the database: "IV. Vom Stande der Vollendung", the last things, from death and burial to
  eternal life, nos. 609-685 (pp. 634-714), up to the closing hymns
  ("Schlußlieder"). The workbook puts it after `Trinity 25-27`.

**The Passion sermons** (`hymn_tables/Hermannstadt_1770_Passion_Sermons.csv`, 16 rows). The book's "Ordnung der
Lieder, welche zur heiligen Fastenzeit, Montags und Donnerstags, bey denen gewöhnlichen Paßionspredigten pflegen
abgesungen zu werden" (image 10, the "PDF p." of these rows; "p." is the hymn's page) gives one hymn to each sermon,
three of them with an alternative ("Oder:"), for six weeks. The Mondays and Thursdays of the first five are new to the
database, `Monday of Invocavit` to `Thursday of Judica`, and the workbook puts each after its Sunday; the sixth week's
are `Holy Monday`, `Maundy Thursday` ("Gr. D.") and `Good Friday` ("Ch. Fr.").

| Week | Monday | Thursday |
|---|---|---|
| Invocavit | *Lasset uns mit Jesu ziehen* | "Weg, Welt! mit deinen Freuden" |
| Reminiscere | *Jesu, deine tiefe Wunden* (WELS12 175) | "Unveränderliches Wesen", or *Herzliebster Jesu* (KELG 75) |
| Oculi | "Du großer Schmerzensmann" | *Prange, Welt, mit deinem Wissen* (KELG 90) |
| Laetare | "Thränt, ihr Augen! weint, ihr" | *Jesu, meines Lebens Leben* (TLH 151) |
| Judica | *Der am Kreuz ist meine Liebe* (WELS12 440) | *O du Liebe meiner Liebe* (WELS12 149), or *O Haupt voll Blut und Wunden* (WELS12 164) |
| Holy Week | *Seele, mach dich eilend auf* (WELS12 172, 'probable'), or "Als Jesus an des Kreuzes Stamm" | Maundy Thursday, *Hilf Gott, dass mir gelinge*; Good Friday, *Christus, der uns selig macht* |

**Names.** A hymn is named by the lexicon (60 rows), else by the Lutheran Hymn Index's row (60), else by another
list's spelling (`same_as`, 9), else by its own first line as the register gives it (94). Five namings are
'probable': WELS12 172 for "Seele! mach dich eilend auf" (the index has "Seele, mach dich eilig auf"); WELS12 629 for
"Herr Jesu Christ! mein Herr und Gott" and KELG 424 for "O wie selig seyd ihr doch", where the register gives only the
first line and the index the hymn of that first line; Sartorius's spelling for Pentecost's "Komm, Gott Schöpfer heil'ger
Geist! den uns Jesus selbst verheißt", his *Veni sancte Spiritus* in stanzas, not Luther's *Komm, Gott Schöpfer*; and
the German that Fiedler's Polish hymnal gives for "O Ewigkeit! du Freudenwort" (no. 666, "o Freude, die kein Mensch
erhört", Rist's *Donnerwort* turned to joy), since another hymn begins so too. Fiedler's German names "Denket doch, ihr
Menschenkinder" too ('certain'; no. 618, "an den letzten Todestag"). The first-line matches of the resolver were
checked one by one, and these were kept apart: "Als Jesus an des Kreuzes Stamm" (p. 148) from *Da Jesus an dem Kreuze
stund*, which the book prints too (p. 140); "Christus ist erstanden von des" (Easter; KELG 100) from *Christ ist
erstanden*; and "Gott Lob! die Stund ist kommen" (KELG 405) from *Gottes Sohn ist kommen*.

**What it shows.** Its 223 rows give 207 hymns, 116 of them another witness's (126 rows). 47 rows give a hymn that
another witness gives on the same occasion: the old hymns of the feasts and seasons, *Gott der Vater wohn uns bei* on
Trinity Sunday, *Herr Gott, dich loben alle wir* among the angels, *Was fürchtst du, Feind Herodes, sehr* at the
Epiphany, *Christ fuhr gen Himmel* and *Nun freut euch, Gottes Kinder, all* at the Ascension, the Pentecost hymns,
and Good Friday's *Christus, der uns selig macht*. Of its other 91 hymns, 11 are rows of the index that no other
witness gives, and 80 keep their own first lines, most of them later German hymns that the index lacks.

**Appendix 8.A.** It is an old German witness, but a hymnal arranged by doctrine, whose headings are its sections, not
a choice of hymn for a day. The table counts it only on Maundy Thursday and Good Friday, the two days of the table on
which its order for the Passion sermons sets a hymn (`ONLY_ON` in `appendix_8a.py`; the book's §8.A.1); its other
sermons fall on days the table does not have. On Maundy Thursday its *Hilf Gott, dass mir gelinge* has two of the nine
witnesses, with the plan of c. 1700, and is not shown. On Good Friday its *Christus, der uns selig macht* has 8 of 17,
just three fifths of the 13 of *Da Jesus an dem Kreuze stund* (7 of 16 before), and the table now shows it. It stands
on that line: without Thompson's lists it would fall under it again (Magdeburg 1632 gives it), and so it would if
Jesperssøn's gradual, which sings *Da Jesus* after the sermon, were counted (8 of 18, to 14; the book's §8.A.4). The
22 days with a hymn of two thirds of their witnesses are unchanged.

#### The Ulm hymnal (1739)

The *Ulmisches Kirchen-Gesang-Buch, Worinnen Alle In Löbl. Stadt und Landschafft beym öffentlichen GOttes-Dienst
gebräuchliche, Sodann zur Morgen- Tisch- Abend- Sonntags- und andern Andachten dienliche Gesänge oder Lieder enthalten*
(Ulm: Daniel Bartholomäi, 1739), the copy of the Württembergische Landesbibliothek, is `Hymnal Index/Hymnal PDFs for
hotd/Ulm (1739)-1-200.pdf` and `-201-465.pdf`, scans without a text layer. The book's page is the first file's page
less 24, and the second file's page plus 176. Its hymns are numbered within each section ("90.)", "42.)").

Before the hymns comes an "Anweisung der Gesänge, so auf die Sonn-, Fest- und Feyertägliche Evangelia, in der Kirchen
oder zu Haus können gebraucht und gesungen werden" (first file, PDF pp. 15-24). For each Sunday and feast, Advent to
the 27th Sunday after Trinity, with the saints' days, the Sabbath ("Sabbaths-Feyer"), the dedication of a church and
the city's "Regenten-Fest, und folgenden Schwör-Tag", it names a section of the book on most days ("Advents-Lieder.
Pag. 14. seqq."), then ("It.") two hymns by first line and page, three on Quinquagesima and the Regenten-Fest. The
Sunday after New Year has a second pair "von der Tauff Christi", and Trinity 27 a pair for each of its Gospels
(Matthew 17 and 25). `merge_hymnals.py` loads the named hymns, 172 rows on 83 days
(`hymn_tables/Ulm_1739_Anweisung.csv`), as the witness `Ulm hymnal (1739)`, with sources such as `Ulm hymnal (1739)
(via its "Anweisung der Gesänge" on the Gospels; item 1, p. 101, PDF p. 15)`. A row gives the day as the list heads
it, the first line as it prints it, a literal gloss, the page of the hymn and the page of the list ("PDF p."). The
section that a day's list opens with is in the note of its first row, not a row of its own, as Vopelius's "und die
andere Advends-Lieder" are not.

**Days.** The second and third days of Christmas, which the list names by their saints, are `St Stephen (26 Dec)` and
`St John the Evangelist (27 Dec)`, and the "Sabbaths-Feyer" is `Ordinary Sundays`. New to the database are `SS Philip
and James (1 May)`, `SS Simon and Jude (28 Oct)` and `Magistrates' Feast and Oath Day (Ulm)`, the city's
"Regenten-Fest, und folgenden Schwör-Tag".

**Names.** 83 rows are named by the lexicon and 45 by the Lutheran Hymn Index's row, most by their KELG number
(*Befiehl du deine Wege*, KELG 355; *Wer nur den lieben Gott läßt walten*, KELG 382; Rodigast's *Was Gott tut, das ist
wohlgetan*, KELG 376, as p. 335 shows). Four take another list's spelling (`same_as`): the Elberfeld hymnal's *Du, o
schönes Weltgebäude*, and the Hermannstadt hymnal's *Ach wie elend ist unsre Zeit* and *Ach wie betrübt sind fromme
Seelen*. Paul Gerhardt's *Also hat Gott die Welt geliebt* (p. 120, no. 90, to "Ermuntre dich, mein schwacher Geist")
is named by its first two lines (`original`), since three hymns of the index open alike and none is his: the anonymous
hymn of 1791 (KELG 233, TLH 245), Neumeister's (WELS12 95) and an older one from Crüger's *Praxis* (LPC 45). 39 rows
keep their own first lines. The resolver's matches were checked one by one: "O Heiliger Geist, du höchstes Gut" is the
index's *O heil'ger Geist, du höchstes Gut*, not *Herr Jesu Christ, du höchstes Gut*; "Gepreiset seyst du, JEsu
Christ!" (p. 9, no. 11) is a Sunday hymn ("Daß nun der tag erschienen, Der unser werther ruhtag ist"), not Luther's
*Gelobet seist du*; and "O HErr! wer wird sein Wohnung han" is Dachstein's Psalm 15, which the lexicon has beside the
other hymn on that psalm, *Herr, wer wird wohnen in deiner Hütte*. Michael Franck's hymn, which Ulm prints as "Ach wie nichtig! Ach wie flüchtig", groups with the Hermannstadt
hymnal's and Fiedler's, which open alike; Bach's usage, Olearius and Heczko give it as *Ach, wie flüchtig, ach wie
nichtig*, and the workbook keeps the two openings apart.

**What it shows.** Its 172 rows give 111 hymns, 76 of them another witness's, and 65 rows give a hymn that another
witness gives on the same day, most of them with the old German hymnals: the Darmstadt Cantional (34), the Leipzig
*Kirchenandachten* and Vopelius (28 each), Erhardi (27), Stiphelius (25) and Magdeburg 1632 (24). 78 of its hymns
have an English title.

**Appendix 8.A.** It is an old German witness, but its list does not choose the day's hymn: it opens with a section of
the book and names two hymns more, "in church or at home". The table does not count it (`NOT_A_DAYS_HYMN` in
`appendix_8a.py`; the book's §8.A.1). Counted, it would add a witness on 67 of the table's 70 days and change the
hymns shown on nine: Advent 2 and the last Sundays would lose *Ihr lieben Christen, freut euch nun*, the Sunday after
Christmas *Wo Gott der Herr nicht bei uns hält*, Invocavit *Ich ruf zu dir, Herr Jesu Christ* and Oculi *Gott der
Vater wohn uns bei*; Advent 4 would gain *Christ, unser Herr, zum Jordan kam* (8 of 24) and Trinity 3 *Nun freut euch,
lieben Christen gmein* (9 of 30); and Trinity 11 would have *Allein zu dir, Herr Jesu Christ* level with *Aus tiefer
Not* and *Erbarm dich mein* (16 of 33 each), and Trinity 18 *Dies sind die heilgen zehn Gebot* level with *Es ist das
Heil uns kommen her* (15 of 29 each). 21 days, not 22, would have a hymn with two thirds of their witnesses.

#### The Marburg hymnal (1750)

The *Vollständiges Marburger Gesangbuch, Worinnen 615. Geist- und Trostreiche Gesänge, D. Martin Luthers und anderer
bewährter Lehrer, Zur Ubung Der Gottseligkeit, und Beförderung des offentl. Kirchen- und Privat- Hauß Gottesdienstes
enthalten* (Marburg: Joh. Henrich Stock's eldest daughter, the widow Ebersbach, 1750) is read in the copy of the
Universitätsbibliothek Paderborn (shelfmark IPF1099; urn:nbn:de:hbz:466:1-51092; CC BY 4.0), scanned without a text
layer, which is not in this repository. The library's viewer
(<https://digital.ub.uni-paderborn.de/ihd/content/structure/3249234>) gives each hymn's number, author and heading, and
a PDF of each section of the book.

Before the hymns comes a "Verzeichniß derer Psalmen und Gesänge, welche bey denen Sonn- und Festtags Evangelien und
Episteln durchs gantze Jahr können gesungen werden" (images 10-28 of the scan). Its PDF
(<https://digital.ub.uni-paderborn.de/download/pdf/3251265>) opens with the library's title sheet, so the register is
its PDF pp. 2-20. For each Sunday, Advent to the 27th Sunday after Trinity, the register names two to nine hymns, under
no heading, which are the Gospel's, and then one to four "Bey der Epistel". Christmas, Maundy Thursday, Good Friday,
Easter, the Ascension, Pentecost and the saints' days, "die unbewegliche Festtage" (St Andrew to SS Simon and Jude,
with the Conversion of St Paul and the feasts of Mary), have one list of two to four. Each hymn is given by first line
and page. The great feasts, the Annunciation and St Michael open with a section of the book ("Such die
Weynachts-Gesänge. 16", "Such hiervon die Gesänge. 47"). None of the hymns is marked as the day's; all of them "can be
sung". There is no list for the second and third days of the great feasts, nor for St Mark, St Luke or All Saints.
`merge_hymnals.py` loads the hymns, 417 rows on 78 days (`hymn_tables/Marburg_1750_Verzeichniss.csv`), as the witness
`Marburg hymnal (1750)`, with sources such as `Marburg hymnal (1750) (via its register of hymns for the Gospels and
Epistles; item 1, Gospel, p. 8, PDF p. 2)`. A row gives:

- the day as the register heads it;
- the reading: `Gospel`, `Epistle`, or none on a day with one list;
- the first line as printed, without the comma that ends most lines of the register;
- a literal gloss;
- the page of the hymn, and the page of the register's PDF.

The section that a day opens with is in the note of its first row, as in Ulm's list. The days are this database's,
"Esto mihi" being `Quinquagesima (Estomihi)`.

**Pages.** The library's structure of the book links each hymn (its number, author and heading) to its pages, and the
register's pages were checked against it. The authors confirm the hymns: Moller's *Ach Gott, wie manches Herzeleid* is
no. 242, Gerhardt's *Ich erhebe, Herr, zu dir* no. 280, and Johann Franck's Psalm 100, *Alle Welt, was kreucht und
webet*, no. 163. Pages 207, 224, 226 and 245 each hold the end of one hymn and the start of the next, and the register
sends two hymns to each. Two pages are wrong or unreadable, and the notes say so: on Laetare the middle figure of 324
is blotted in this copy, and on Exaudi "O Herre Gott, begnade mich" has p. 259, the page of "O Herre Gott, dein
göttlich Wort"; the hymn is on p. 196, as the register has it for Epiphany 1.

**Names.** 326 rows are named by the lexicon and 42 by the Lutheran Hymn Index's row, for example *Herzliebster Jesu*
(KELG 75), *Ist Gott für mich, so trete* (KELG 366) and Flittner's *Jesu, meines Herzens Freud* (KELG 252). Four rows
take a standard spelling (`original`): *Ach, was soll ich Sünder machen*, as in Olearius and Sartorius, and Nikolaus
Herman's *Verzage nicht, o frommer Christ*, as in Vopelius. Two take another list's spelling (`same_as`): the
Hermannstadt hymnal's *Nun giebt mein Jesus gute Nacht*, and Ludecus's *O reicher Gott im throne mittheil vns deine*.
The book's no. 198 shows the second to be the same hymn ("O Reicher GOtt im throne, Mittheil uns deine gnad"). 43 rows
keep their own first lines.

The page images of the book settled three hymns:
- "Ach GOtt mein HErr, Wo kommts doch her" (no. 275, p. 371, to "O Herre Gott, dein göttlich Wort") is Nicolaus
  Chytraeus's hymn. LPC (no. 78) and the Ulm hymnal open it "Hilf Gott, mein Herr", and both lists give it to
  Epiphany 4.
- "Also hat GOtt die welt geliebt" (no. 191, p. 245, to "Ich ruf zu dir") is the old hymn of Crüger's *Praxis*
  (LPC 45), not Paul Gerhardt's, which Ulm names.
- "Mensch, wilt du hinfort selig seyn" (no. 218) is not Luther's *Mensch, willst du leben seliglich*.

The resolver's matches were checked one by one. Three that it would have made by likeness alone are not made:
- Flittner's *Jesu, meines Herzens Freud* is not *Jesu, meine Freude*.
- Sebald Heyden's Psalm 91, "Wer in dem schutz des höchsten ist" (no. 162), keeps its own first line rather than the
  lexicon's *Wer unter dem Schirm des Höchsten ist*.
- Symphorian Pollio's Magnificat in verse, "Mein seel erhebt den HErren mein" (no. 7), keeps its own first line. The
  register sets it beside the Magnificat itself on the Visitation ("Meine seel erhebt den HErren", no. 97, which is
  the lexicon's *Mein Seel erhebt den Herren*).

**What it shows.** Its 417 rows give 143 hymns, 109 of them another witness's. 238 rows give a hymn that another
witness gives on the same day, most of them with the old German hymnals: the Darmstadt Cantional (96), Vopelius (75),
Magdeburg 1632 and Stiphelius (70 each), Erhardi (69) and the Leipzig *Kirchenandachten* (62). The hymns it names most
are the old core of the Reformation: *Allein zu dir, Herr Jesu Christ* (17 days), *Durch Adams Fall ist ganz verderbt*
(16), *Dies sind die heilgen zehn Gebot* and *Nun lob, mein Seel, den Herren* (15 each), and *Herr Christ, der einig
Gotts Sohn* and *Ich ruf zu dir, Herr Jesu Christ* (14 each). 98 of its hymns have an English title.

**Appendix 8.A.** It is an old German witness, but it was loaded after the appendix was frozen. It is in `LATER` in
`appendix_8a.py` and is not counted. Like Ulm's list, it offers several hymns for a day without making one the
day's hymn.

**The printing of 1805.** The *Vollständiges Marburger Gesangbuch* printed at Marburg and Frankfurt by Heinrich
Ludwig Brönner in 1805 (Munich, archive.org `11288623bsb`) has the same register: all 417 hymns, in the same order,
under the same days and readings, with the same pages where the scan's text gives them. So it is not loaded. The
Frankfurt edition of 1866 (`10593190bsb`) has no such register.

#### The Gotha hymnal (1767)

The *Geistliches neuvermehrtes Gothaisches Gesang-Buch* (Gotha, 1767), in the copy of the Universitäts- und
Landesbibliothek Sachsen-Anhalt (urn:nbn:de:gbv:3:1-226510), is in nine files of 157 scan pages each, `Hymnal
Index/Hymnal PDFs for hotd/Geistliches neuvermehrtes Gothaisches Gesang-Buch (Gotha 1767)-1-157.pdf` to
`-1257-1413.pdf`. The scan has a text layer, but on the register's two columns it is too poor to use, so the register
was read on the page images.

At the end of the book, after its index of first lines, comes a "Verzeichnis, wie die Gesänge, so mit den gewöhnlichen
Fest- und Sonntags-Evangelien und Episteln übereinstimmen, können gesungen werden" (the last file, PDF pp. 142-152;
scan pp. 1398-1408). Its preface, "Zu gedenken", says three things:
- since a Gospel holds more than one matter, as the hymns do, the hymns cannot be fitted to the days exactly;
- so each day's list sets again the hymns that the old Gotha hymnal gave the day;
- each list also gives the chapter of the Gospel and, verse by verse, the sections of the book whose hymns suit it, and
  it names the "Jesuslieder" (pp. 335 ff., 1013 ff.) where they fit.

Each list then ends with the day's song from the book's "Neuer Anhang geistreicher Lieder auf die Sonn- Fest- und
Aposteltage" (pp. 1272 ff.). Most of these are Erdmann Neumeister's, numbered and headed by the day; no. 65, for
Trinity 20, is Benjamin Schmolck's. Of the 549 rows, 437 give hymns of the book's first part (pages below 790), 30 of
its newer part (pp. 794-1271) and 82 of the appendix, which has a song for every day but Maundy Thursday, Good Friday
and the dedication of a church.

The register covers Advent to the 27th Sunday after Trinity, with:
- the three days of Christmas, Easter and Pentecost;
- New Year, Epiphany, the Purification, the Annunciation and the Visitation;
- St John the Baptist and St Michael;
- Maundy Thursday ("und sonst unter der heiligen Communion") and Good Friday;
- the apostles' days and the dedication of a church.

It names one to eleven hymns a day, by first line and page. `merge_hymnals.py` loads them, 549 rows on 85 days
(`hymn_tables/Gotha_1767_Verzeichnis.csv`), as the witness `Gotha hymnal (1767)`, with sources such as `Gotha hymnal
(1767) (via its register of hymns for the Sunday and feast Gospels; item 1, p. 461, PDF p. 142)`. Some days open with
a section of the book ("Hieher gehören alle Weihnachtsgesänge von p. 14. bis 42, und 807 bis 825"); that pointer is
in the note of the day's first row, and a remark after a hymn ("und andere Sterbelieder", "Conf. am 1. Advent") is in
that row's note. The verse-by-verse pointers that close each list ("Luc. 21, 25 sq. vom jüngsten Gericht 763. 1265")
are not loaded, nor "Auf die Aposteltage überhaupt. Siehe pag. 197 bis 199", which names no hymn. The days are this
database's: the second and third days of Christmas are `Christmas (Second Day, 26 Dec)` and `Christmas (Third Day, 27
Dec)`.

**Names.** 359 rows are named by the lexicon and 31 by the Lutheran Hymn Index's row. Eight take their first two lines
(`original`), as the book's index of first lines distinguishes hymns that open alike, and six take another list's
spelling (`same_as`). 145 rows keep their own first lines, most of them the appendix's songs and the newer hymns. The
appendix's songs that open like an older hymn are kept apart from it:
- Neumeister's "Jesu, meine Freude, die" (p. 1275), to the tune of Franck's hymn (p. 337) and after its stanzas;
- his "Meinen Jesum laß ich nicht, der Entschluß soll niemals wanken" (p. 1279), not Keymann's (p. 335);
- his "Wie schön leucht't uns der Morgenstern, den wir im Himmel haben" (p. 1280), not Nicolai's (p. 489);
- "Ich weiß, daß mein Erlöser lebet, er lebt" (p. 1304), not the older hymn of p. 725, which Easter Tuesday's list also
  names;
- "Ich weiß, an wen ich gläube, an Jesum Christum" (p. 1362), not Neumeister's "..., mein Jesus ist des Glaubens Grund"
  (p. 1305; KELG 241);
- "Also hat Gott die Welt geliebt, o Abgrund" (p. 1313), not Gerhardt's "..., das merke, wer es höret" (p. 283), which
  the same day's list names;
- Schmolck's "Schmücke dich, o liebe Seele, salbe dich mit Freudenöle" (p. 1347), not Franck's.

The resolver's matches were checked one by one. "Gott sey gelobet, der allein" (p. 394) is not *Gott sei gelobet und
gebenedeiet*, and "Von Gott soll mich nichts" (p. 1273) is not *Von Gott will ich nicht lassen*. "Die Litaney" is the
lexicon's *Die deutsche Litanei*. "Wenn dich unglück thut greifen" and "Gott ist mein heil, mein hülf" take the Marburg
hymnal's spellings, which keep their own first lines too. "Sollt ich meinem Gott nicht" (p. 392, among the hymns of
praise) is taken, as `probable`, for Gerhardt's *Sollt ich meinem Gott nicht singen* (WELS12 73), not *Sollt ich
meinem Gott nicht trauen*.

**What it shows.** Its 549 rows give 248 hymns, 101 of them another witness's. 272 rows give a hymn that another
witness gives on the same day: the Marburg hymnal most often (132), then the Darmstadt Cantional (100), Stiphelius
(95), Vopelius (90), Ludecus (81) and Magdeburg 1632 (79). The hymns it names most are the old core: *Ich ruf zu dir,
Herr Jesu Christ* (18 days), *Kommt her zu mir, spricht Gottes Sohn* (16), and *Durch Adams Fall*, *Allein zu dir*, *Es
wolle Gott uns gnädig sein* and *Nun freut euch, lieben Christen gmein* (15 each). 96 of its hymns have an English
title.

**Appendix 8.A.** It is an old German witness, but it was loaded after the appendix was frozen. It is in `LATER` in
`appendix_8a.py` and is not counted.

#### The Leipzig hymnal (1767)

*Das privilegirte Vollständige und vermehrte Leipziger Gesangbuch, Darinnen die außerlesensten Lieder, wie solche in
hiesigen und andern Kirchen gebräuchlich, an der Zahl 1015* (Leipzig: Sebastian Heinrich Barnbeck, 1767) is Vopelius's
Leipzig hymnal (1682) "aufs neue verbessert, und durchgehends geändert" by Carl Gottlob Hofmann. The copy is the
Bayerische Staatsbibliothek's (Liturg. 4845), as Google scanned it: `Hymnal Index/Hymnal PDFs for hotd/Das privilegirte
vollständige und vermehrte Leipziger Gesangbuch (Leipzig 1767).pdf`. The scan's text layer served to find hymns in the
book, but the register was read on the page images.

Before the hymns come two registers. The first, "auf die Zahl der Blätter gerichtet", is an index of first lines and
pages. The second, "Zweytes Register, auf die Sonntage gerichtet" (PDF pp. 26-31), names for each Sunday and feast one
to five hymns by their first words, cut short as in an index ("Herr Christ der ein'ge", "Wär Gott nicht mit"), with the
page. It covers Advent to the 27th Sunday after Trinity, with:
- the second and third days of Christmas, Easter and Pentecost;
- the Sunday after Christmas and the Sunday after New Year;
- Candlemas (the Purification), the Annunciation and the Visitation;
- St John the Baptist and St Michael.

Christmas, New Year, Epiphany, Maundy Thursday, Easter, Pentecost and the Reformation festival have only a section of
the book ("Am Christtage. Die Weihnachtslieder 44"; "Am grünen Donnerstage. Communionlieder 202. Paßionslieder 73"), and
so no row. Six days open with a section before their hymns ("Am ersten Advent. Die Adventslieder 36") and four end with
one ("Die Paßionslieder 73" on Quinquagesima and Palm Sunday); the section is in the note of the day's first or last
row.

`merge_hymnals.py` loads the hymns, 247 rows on 68 days (`hymn_tables/Leipzig_1767_Zweytes_Register.csv`), as the
witness `Leipzig hymnal (1767)`, with sources such as `Leipzig hymnal (1767) (via its second register, of hymns for the
Sundays and feasts; item 1, p. 436, PDF p. 26)`. The rows' first lines are the register's, cut short; the first register
gives most of them more fully. Two pages are misprinted, and the notes say so: "Wer wohl auf ist und" (Trinity 14) is
given p. 24, for p. 243, and "Herr Christ der ein'ge Gottes-Sohn" (the Annunciation) p. 79, which has other hymns, for
p. 70. The days are this database's.

**Names.** 125 rows are named by the lexicon and 82 by the Lutheran Hymn Index's row. Twenty rows, twelve hymns, take
another list's spelling (`same_as`):
- the Ulm hymnal's: "Kommt, und laßt euch JEsum lehren", "Du bist ein Mensch, das weist du wohl", "Wer wohl auf ist und
  gesund", "Ach GOtt! erhör mein Seufftzen und" and "Ach treuer GOtt! barmhertzigs Hertz";
- the Marburg hymnal's: "Hast du dann, JEsu, dein angesicht" and "Wie der hirsch in grossem dürsten";
- the Elberfeld hymnal's: "Du, o schönes Weltgebäude" (as in the Ulm list), "Mein Jesu, dem die Seraphinen" and "Du
  weinest vor Jerusalem";
- Sartorius's "Welt ade! ich bin dein müde", and Vopelius's "Ecce quomodo moritur justus", the Latin responsory that
  Good Friday's list names.

One row, Paul Gerhardt's "Also hat Gott die Welt geliebt" (p. 141), takes its first two lines (`original`), as in the
Ulm and Gotha lists. Nineteen rows, sixteen hymns, keep their own shortened first lines.

The resolver's matches were checked one by one. Shortened lines that the lexicon's matching misses were given its hymn
by hand: "Ach Gott thu dich" is *Ach Gott, thu dich erbarmen*, "Herr Jesu Christ ich schrey" *Herr Jesu Christ, ich
schrei zu dir*, and "Nimm von uns Herr du" *Nimm von uns, Herr, du treuer Gott*, not *Nimm von uns, Herr Gott*, which
the first register sets on p. 185. The register's page tells apart hymns that open alike:
- "Jesu meine Freude" (p. 225) is Franck's, not "Jesu, meine Freude, ich und" (p. 221);
- "O Jesu Christ meins" (p. 81) is *O Jesu Christ, mein's Lebens Licht* (KELG 85), and "O Jesu Christ mein schönstes"
  (p. 230) *O Jesu Christ, mein schönstes Licht* (KELG 256).

"Ich bin vergnügt nach" (p. 341) is not *Ich bin vergnügt und halte stille*, and "O Jesu Christe Gottes" (p. 353) is not
*O Jesu Christe, wahres Licht*; both keep their own first lines.

**What it shows.** Its 247 rows give 138 hymns, 113 of them another witness's. 141 rows give a hymn that another witness
gives on the same day: the Gotha hymnal most often (74), then the Marburg hymnal (53), Stiphelius and the Darmstadt
Cantional (48 each), Vopelius (47), Magdeburg 1632 (46) and the Leipzig *Kirchenandachten* of 1694 (45). It shares 41
hymns with Vopelius, whose book it revises. The hymns it names most are *Es ist das Heil uns kommen her* (7 days) and
*Vater unser im Himmelreich* (6), then *Durch Adams Fall*, *Wo Gott der Herr nicht bei uns hält*, Franck's *Du, o
schönes Weltgebäude*, *Treuer Gott, ich muß dir klagen*, *Mein Gott, das Herze bring ich dir* and *Schwing dich auf zu
deinem Gott* (5 each). 105 of its hymns have an English title.

**Appendix 8.A.** It is an old German witness, but it was loaded after the appendix was frozen. It is in `LATER` in
`appendix_8a.py` and is not counted.

#### The Mitau hymnal (1771)

The *Mitauisches Gesangbuch* (Mitau: Johann Friedrich Steffenhagen, the ducal court printer of Courland; 1771) is in five
files, `Hymnal Index/Hymnal PDFs for hotd/Mitauisches (1771) 1-300.pdf` to `Mitauisches (1771) 1201-1338.pdf`. Its
"Ordnung und Inhalt" gives, among the "Sonntags-Lieder" of its second part, "Besondere Evangelien- und Episteln-Lieder
durchs ganze Kirchenjahr" (nos. 144-296). In the book the section is headed "3. Auf die Evangelien und Episteln" (the
first file, PDF pp. 137-267; book pp. 119-249, the PDF page less 18). The scan's text layer is too poor on the two
columns to use, so the songs were found on the page images. Each opens with its number, its tune ("Mel. Wer nur den
lieben G.") and a two-line capital, under the day's heading ("Am 1. Advents Sonntage.") and "Ueber das Evangelium" or
"Ueber die Epistel".

The section covers Advent to the 27th Sunday after Trinity, with:
- the three days of Christmas, Easter and Pentecost;
- the Sunday after Christmas, New Year, the Sunday after New Year and Epiphany;
- the Purification, the Annunciation, Palm Sunday, Good Friday, Ascension and St Michael.

It prints one to four songs on the Gospel (45 days have one and 21 two; Good Friday none) and none to four on the
Epistle (32 days have none). A song with no heading of its own belongs to the reading before it. Some headings name the
reading: two Epistles on Christmas Day (Titus 2 and Isaiah 9), St Stephen's Epistle on its second day, and two Gospels on
the Sunday after New Year (the flight into Egypt and the baptism of Christ). Three days point only to a section of the
book and so have no row: Maundy Thursday ("Siehe die Lieder vom heiligen Abendmahl"), St John the Baptist and the
Visitation ("Siehe die Lieder auf dieses Fest"). Good Friday's Gospel points to the songs on Jesus' death and burial,
which is in the note of the day's row.

`merge_hymnals.py` loads the songs, 153 rows on 71 days (`hymn_tables/Mitau_1771_Gospel_and_Epistle_Songs.csv`), as the
witness `Mitau hymnal (1771)`, with sources such as `Mitau hymnal (1771) (via its songs on the Gospels and Epistles; item
1, Gospel, no. 144, PDF p. 137)`. The rows give the number, the first line and the tune as printed, and a literal English
gloss. The days are this database's.

**Names.** Most of the songs are new, each to an older hymn's tune (27 to "Wer nur den lieben Gott läßt walten"), and 116
rows keep their own first lines. 24 take another list's spelling (`same_as`):
- 19 the Gotha hymnal's, whose appendix songs, most of them Erdmann Neumeister's, Mitau sets on the same days ("Ich habe
  meine lust und freude" on Advent 1, "Zu mitternacht ward ein geschrey" on Trinity 27);
- three the Elberfeld hymnal's and two the Hermannstadt hymnal's.

Eleven are named by the Lutheran Hymn Index's row, among them Neumeister's *Jesus nimmt die Sünder an*, Heinrich Held's
*Komm, o komm, du Geist des Lebens*, Kaspar Neumann's *Jesu, der du Thor und Riegel* and Johann Olearius's *Fürwahr, der
Herr trug selbst*. Two are named by the lexicon. Five older hymns appear in an altered text; each is named as that hymn,
and the note says so:
- Luther's *Christ lag in Todesbanden*, as "Der Herr lag in das grab gestreckt" (no. 211, `probable`), whose stanzas follow
  Luther's;
- Luther's *Komm, Gott Schöpfer, Heiliger Geist*, as "Komm, o Gott Schöpfer, heilger Geist! Mach auch an uns dich
  offenbar!" (no. 233);
- Heermann's *O Jesu Christe, wahres Licht*, as "O Jesu Christ! du wahres Licht! Wie viele kennen dich noch nicht?" (no.
  180);
- Neumark's *Wer nur den lieben Gott läßt walten*, fitted to the wedding at Cana (no. 183);
- Falckner's *Auf, ihr Christen, Christi Glieder*, as "... Seht auf Christum, euer haupt" (no. 274, `probable`).

Songs that only open like an older hymn keep their own first lines. "Liebster Jesu! wir sind hier, Und du bist bey uns
zugegen" (no. 194) is not Clausnitzer's hymn, which the book has as no. 142. "Von Gott soll mich nichts trennen" and
"Erschienen ist die heilsam' gnad" are sung to "Von Gott will ich nicht lassen" and "Erschienen ist der herrlich Tag" but
are not those hymns.

**What it shows.** Its 153 rows give 153 songs, 34 of them another witness's. 33 rows give a song that another witness
gives on the same day: the Gotha hymnal most often (19), then the Elberfeld hymnal (7). 16 of its songs have an English
title.

**Appendix 8.A.** It is an old German witness, but it was loaded after the appendix was frozen. It is in `LATER` in
`appendix_8a.py` and is not counted.

#### The Lauban hymnal (1795)

The *Neues Laubanisches Gesang-Buch zum Gebrauche bey dem öffentlichen Gottesdienste und bey der Hausandacht* (Lauban, in
Upper Lusatia, 1795) is the Universitätsbibliothek Greifswald's copy, which the Digitale Bibliothek Mecklenburg-Vorpommern
shows page by page (PPN1004504306) with no PDF to download; it was read on the page images. Its fourth register, "Das
vierte Register, auf die Evangelia und Episteln an denen Sonn- und Festtagen" (images 50-68 of the scan), lists under each
day, by number, the book's hymns on the Gospel and on the Epistle, in the order of their first words, cut short ("Mit
Ernst, o Menschenk."). The third register, of first lines "nach dem Alphabeth und denen Numern" (images 34-49), settles
the fourth's misprints.

The register covers Advent to the 27th Sunday after Trinity, with:
- Christmas night ("In der Christnacht", here 'Christmas (Midnight)'), whose nine hymns stand under no reading;
- the three days of Christmas, Easter and Pentecost;
- the Sunday after Christmas, New Year, the Sunday after New Year and Epiphany;
- Maundy Thursday and Good Friday, whose hymns are those of the morning service ("Früh; von der Einsetzung des heiligen
  Abendmahls", "Früh; von Christi Tode") and of vespers ("Zur Vesper; von Christi Fußwaschen", "von Christi
  Begräbnisse");
- "Ueber die besondern Festtage": the apostles' days, the Purification, the Annunciation, St John the Baptist, the
  Visitation, St Michael, the Reformation festival and the dedication of the church.

It lists three to twelve hymns on the Gospel (most often six to eight) and two to ten on the Epistle (most often four to
six). Some headings name the reading: two Gospels on the third day of Christmas (John 1, and St John's John 21), Titus 3
on the Sunday after New Year, Matthew 24 on the 27th Sunday after Trinity, Isaiah 11 on the Visitation, Revelation 14 and
2 Thessalonians 2 on the Reformation festival and Revelation 21 on the dedication of the church. The rows' reading gives
it, and the note of its first row quotes the heading. Under the 10th Sunday after Trinity's Epistle the register notes
that the history of the destruction of Jerusalem is read in its stead.

`merge_hymnals.py` loads the register, 981 rows on 87 days (`hymn_tables/Lauban_1795_Vierte_Register.csv`), as the
witness `Lauban hymnal (1795)`, with sources such as `Lauban hymnal (1795) (via its fourth register, of hymns on the
Gospels and Epistles of the Sundays and feasts; item 1, Gospel, no. 16, PDF p. 50)`, where "PDF p." is the image of the
scan. The rows give the number and the first line as printed, and a literal English gloss. The days are this database's.

**Numbers.** The register prints eight numbers wrongly, and the third register gives the right ones: no. 650 for no. 656
("Ihr Christen seyd erwählt"), nos. 35 and 53 swapped on the Sunday after Christmas, and others. The scan cuts off the last
digit of three numbers on Pentecost, and Sexagesima's Gospel prints one hymn twice, which is one row. Each note says so.
One number stays doubtful: the Sunday after New Year's "GOtt Vater, Sohn und" is no. 699, which the third register gives
as "Liebster JEsu, wir sind hier, deinem Worte nachzul." ("GOtt Vater, Sohn u. H. G." is no. 480 there). It keeps its own
first line, and the note says so.

**Names.** The register's 627 numbers are named in five ways:
- 195 by the Lutheran Hymn Index's row, among them Rist's *Hilf, Herr Jesu, laß gelingen*, Schirmer's *O heilger Geist,
  kehr bei uns ein*, Gerhardt's Psalm 1, *Wohl dem Menschen, der nicht wandelt*, and Neumeister's *Jesus nimmt die Sünder
  an*;
- 70 by the lexicon;
- 46 by another list's spelling (`same_as`), most of them the Elberfeld, Hermannstadt and Leipzig (1767) hymnals',
  Leipzig's "Mein Gott sey hoch gepr." on the same day, the Visitation, and Herman's own spelling of his Ascension
  song, "ALs viertzig tag nach Ostern warn" (no. 246, "Als vierzig Tag nach Ost.");
- 59 by the fullest of the forms in which the register prints the first line (`original`), where it prints it in more
  than one ("Mein Ehrenkönig, sey gepr." and "Mein Ehrenkönig, sey gepreißt");
- 257 by their own first lines.

Where the register's line is shared with another hymn, the note tells them apart:
- Cornelius Becker's Psalm 23 (no. 188, "Der HErr ist mein getreuer Hirt, dem ich") keeps its own first line, while
  Wolfgang Meuslin's (no. 189, "... hält mich") is the lexicon's;
- the book has three hymns that open "Ich weiß, daß mein Erlöser lebt" (nos. 223-225), which the lexicon's hymn of that
  first line does not tell apart, so each keeps its own;
- "Ich danke dir, mein GOtt" (no. 7) and "Ich danke dir, mein GOtt, daß" (no. 320) take the third register's fuller lines;
- the Ascension's "Freut euch, ihr Christen" (no. 251) is "Freut euch, ihr Christen alle, der Siegsfürst", not Keymann's
  Christmas hymn (no. 45);
- "Wer nur den lieben GOtt läßt machen" (no. 950) is not Neumark's hymn (no. 951), and "Nun meine Seel' erhebet den
  HErren" (no. 314) is not the German Magnificat (no. 312).

Nos. 232 and 233 open alike ("Lebt Christus, was bin ich") in both registers, and so are one hymn in the workbook.

**What it shows.** Its 981 rows give 626 hymns, 268 of them another witness's. On 183 of its 979 hymn-and-day pairs
another witness gives the same hymn on the same day: the Elberfeld hymnal most often (65), then Vopelius (40) and the
Leipzig hymnal of 1767 (39). 267 of its hymns have an English title.

**Appendix 8.A.** It is an old German witness, but it was loaded after the appendix was frozen. It is in `LATER` in
`appendix_8a.py` and is not counted.

#### The Frankfurt an der Oder hymnal (1590)

Andreas Eichorn's edition of *Geistliche Lieder D. M. Luth. Vnd anderer frommen Christen, nach ordnung der jarzeit, mit
collecten vnd gebeten* (Frankfurt an der Oder, 1590; DKL 1590,04) is the Bayerische Staatsbibliothek's copy (Liturg. 471
a#Beibd.1), digitized as bsb10186064. After its 214 leaves of hymns it has two registers:
- the "Register der Gesenge, so man auff die Sontage vnd Festage singen mag, vnd mit den Euangelien vnd Festen vberein
  kommen" (images 428-439 of the scan);
- an alphabetical register "auff die zahl der Bletter gerichtet" (images 439-447).

Wackernagel's *Bibliographie* (1855) describes the same Sunday register in Eichorn's edition of 1589. The title pages of
the Leipzig edition of 1583 (Johann Beyer) and the Magdeburg edition of 1594 announce "einem sondern Register, was auff
jeden Sontag und Fest zu singen sey". The Bayerische Staatsbibliothek's own Leipzig copy of 1583 is an issue without it.

The register covers Advent to the 27th Sunday after Trinity, with Christmas, New Year, the Innocents, Epiphany, the
Purification, the Annunciation, Mid-Lent ("Mitfasten"), St John the Baptist and the Visitation. The 3rd Sunday after
Epiphany has no heading. It names one to ten hymns for a day, by their first lines and the book's leaves. Five headings
serve more than one day, and their rows take this database's combined days:
- the 3rd and 4th Sundays of Advent ('Advent 3 & 4');
- Septuagesima and Sexagesima ('Septuagesima & Sexagesima');
- "Inuocauit / Reminiscere vnd Oculi" ('Lent 1-3 (Invocavit, Reminiscere, Oculi)');
- the "Paßion Psalmen" of Judica, Palm Sunday and Good Friday ('Lent 5 (Judica), Palm Sunday & Good Friday');
- the 25th to 27th Sundays after Trinity ('Trinity 25-27').

The register's remarks are in the notes, with a gloss:
- on the 3rd and 4th Sundays of Advent the hymns before may be sung too;
- from Christmas to the Purification the Christmas hymns may be sung, "Jedoch ist es gut, das man auff den Sontag vnd in
  der Wochen auch Psalmen singe, die mit den Euangelien vberein kommen";
- on Misericordias Domini the Easter hymns are added, until the Ascension;
- the Innocents take the last stanza of *Der Tag, der ist so freudenreich*, and the Visitation four stanzas of *Als Adam
  im Paradiese*.

**Misprinted leaves.** Eight of the register's leaves disagree with the book's alphabetical register. Each row gives the
alphabetical register's leaf, where the hymn of its first line begins, and the note gives the register's own:
- on four the printed leaf begins no hymn of its own (39 for 93 on the 2nd Sunday after Epiphany, 89 for 83 on the 5th
  after Trinity, 56 for 55 at Pentecost) or falls in the rhymed Litany that the register names just before (208 for 201,
  Luther's German Litany, on Rogate);
- on four it has another hymn, and the day decides for the first line. On Misericordias Domini the register prints 164
  for 146. Leaf 146v has Psalm 23, "Der HErr ist mein trewer Hirt", the hymn of the day's Gospel, John 10:12 ff., "Ich
  bin ein guter hirte" (Sehling 6 prints it in the order of Hoya and Diepholz), which 17 other witnesses sing that day;
  leaf 164 has the end of a hymn on Psalm 2 and "O starcker Gott, HErr Zebaoth". On the 10th, 18th and 24th Sundays
  after Trinity it prints 145 for 155, 129 for 109 and 178 for 173. Those leaves have "Auff dich HERR ist mein trawen",
  "Es sind doch selig alle die" and "Hört auff alles leid, klag vnd", which no witness sings on those days; the hymns of
  the first lines are the ones the related lists sing then: Ludecus (1589), Gesius (1601), the Leipzig *Geistliche
  Lieder* (1605), Helmstedt (1626) and Stiphelius (1607).

The workbook counts the hymns by their first lines, and the misprinted leaves change none of them.

`merge_hymnals.py` loads the register, 185 rows on 55 days (`hymn_tables/Frankfurt_Oder_1590_Register.csv`), as the
witness `Frankfurt an der Oder hymnal (1590)`, with sources such as `Frankfurt an der Oder hymnal (1590) (via its register
of hymns for the Sundays and feasts; item 1, fol. 4, PDF p. 428)`, where "PDF p." is the image of the scan. The rows give
the first line as printed and the leaf. The days are this database's.

**Names.** 176 rows are named by the lexicon, among them "Gott Vater in dem Himelreich" on Rogate, Freder's German
Litany in rhyme ("Die Deutsche Litaney Reymweis in ein Lied gebracht", leaf 207v), which stands there beside
Luther's. "Resonet in laudibus" is named by the Lutheran Hymn Index's row, "Als der
gütige Gott" takes the spelling of Vopelius's list, and "S. Paulus die Corinthier", on Misericordias Domini, the
spelling of its author's book, Herman's *Sontags Evangelia* (1561): "Sanct Paulus die Corinthier". Six rows keep
their own first lines:
- "Ach Christe vnser seligkeit" on New Year;
- "Christus warer Gottes Son" and "Sündiger Mensch schaw wer du" among the Passion psalms;
- "Mit Todes gedancken gehe ich" on the 16th Sunday after Trinity;
- "Aus tieffer not last vns zu Gott", on the 3rd and 19th Sundays after Trinity. It is not Luther's *Aus tiefer Not
  schrei ich zu dir*, which the register also names.

**What it shows.** Its 185 rows give 109 hymns, 106 of them another witness's. On 180 of its 185 hymn-and-day pairs
another witness gives the same hymn on the same day: Ludecus's *Ordo cantionum Germanicarum* (1589) most often (140),
then the Helmstedt hymnal of 1626 (136), Stiphelius (1607, 129), and the Leipzig *Geistliche Lieder* of 1605 and the
Pomeranian Agenda of 1569 (122 each). 97 of its hymns have an English title.

**Appendix 8.A.** It is an old German witness, but it was loaded after the appendix was frozen. It is in `LATER` in
`appendix_8a.py` and is not counted.

#### Herman's Sontags Evangelia (1561)

Nikolaus Herman (died 1561), cantor at Joachimsthal in Bohemia, put the Gospel of each Sunday and feast into a song "for
Christian householders and their children": *Die Sontags Euangelia / vnd von den fürnemsten Festen vber das gantze Jar /
In Gesenge gefasset für Christliche Hausueter vnd jre Kinder* (Wittenberg, 1560, with a preface by Paul Eber; enlarged
1561). The text loaded is Rudolf Wolkan's reprint of the edition of 1561, *Die Sonntags-Evangelia von Nicolaus Herman
(1561)* (Prague, Vienna and Leipzig: F. Tempsky, 1895), from the Stolberg library's copy at Wernigerode, compared with the
Königsberg copy of 1560. The edition of 1561 adds one song, Easter Monday's (Wolkan's no. 37), and closing prayer stanzas
to others. The scan is archive.org's (`diesonntagsevan02hermgoog`); its text layer found the songs, and the headings and
first lines were read on the page images. One page, the 25th Sunday after Trinity's, is blurred in this copy and was read
with the other (`diesonntagsevan00hermgoog`).

Wolkan says the songs were for the home, not the church: Herman left church hymns to more learned men. Some came into
the churches all the same. The 1st Sunday after Trinity's *Es war einmal ein reicher Mann* is in the Mansfeld order, the
Pomeranian Agenda of 1569 and the lists of Keuchenthal (1573), Ludecus (1589) and Gesius (1601), and the Christmas and
Easter songs *Lobt Gott, ihr Christen, allzugleich* and *Erschienen ist der herrlich Tag* are in most of the later
hymnals.

The book has:
- a song on the Gospel of each Sunday, Advent to the 27th Sunday after Trinity. It counts the Sundays after New Year
  ("Am ersten Sontag nach dem newen Jar"), and the rows take the Sundays after Epiphany that their Gospels are;
- songs on the Gospels of the feasts of Christ: Christmas (Luke 2, and a second on John 1), the Sunday after Christmas,
  New Year, the Epiphany, the Innocents (a "Historia"), Maundy Thursday (the foot-washing), Easter, Easter Monday, the
  Ascension, Pentecost, Pentecost Monday and Trinity Sunday;
- more songs for the feasts. For Christmas there are three for the children of Joachimsthal and three more: Herman's
  German of *Nunc angelorum gloria* and *Omnis mundus iocundetur*, and a song on Genesis 3. For Easter there are three:
  *Erschienen ist der herrlich Tag*, written for the girls' school, a song on 1 Corinthians 15 and the German *Victimae
  paschali*. For the Ascension there are three: one to the melody of *Festum nunc celebre*, *Als vierzig Tag nach Ostern
  warn* and the old *Christ fuhr gen Himmel*, "gebessert". Pentecost has a second song;
- the Passion, and a song on the three days of every Christian, the Friday, the Sabbath and Easter Day, after a Latin
  "Argumentum". They stand between Maundy Thursday and Easter Day with no day of their own, and both are loaded on Good
  Friday;
- for the last Sunday after Trinity, a second song on "another text" that some take, the ten virgins (Matthew 25). The
  book's own Gospel for that Sunday is the Beatitudes (Matthew 5);
- the saints' days, the Conversion of St Paul to St Michael:
  - the Purification, St Matthias, the Annunciation, SS Philip and James, SS Peter and Paul, St James, St Lawrence and
    St Matthew;
  - St John the Baptist, with a second song, an evening dance song for maidens, and Mary Magdalene, with a second song;
  - a song of St Dorothea, which Herman made for his daughter. It stands, with no date, between the Purification and St
    Matthias, and is loaded on her day, a day new to the database ('St Dorothea (6 Feb)');
  - the heading of the Conversion of St Paul says that the songs of the Three Kings and the Innocents stand among the
    Gospels.

Its last eight songs are for no day, and are not loaded: the town and its mine, true faith, the office of the keys,
grace before and after meals, the morning and evening blessings, fair weather and rain, and a closing song for
householders. The book's opening prayer, the one-stanza "Inuocatio" *GOtt Vater, Schöpffer aller ding*, is in the note
of Advent 1.

Three headings print a wrong chapter, and the note gives the right one: the 4th Sunday after Trinity's "Luce 16" (Luke
6), the 7th's "Matth. 5" (Mark 8, the four thousand fed) and the 8th's "Matth. 6" (Matthew 7).

`merge_hymnals.py` loads the songs, 94 rows on 76 days (`hymn_tables/Herman_1561_Sontags_Evangelia.csv`), as the witness
`Herman, Die Sontags Evangelia (1561)`, with sources such as `Herman, Die Sontags Evangelia (1561) (via its songs on the
Sunday Gospels and the feasts; item 1, no. 1, PDF p. 36)`, where "no." is Wolkan's number and "PDF p." the page of the
scan. The rows give the heading and the first line as printed, Wolkan's page and a literal English gloss. A note says
where a song is not the day's Gospel song.

**Names.** Four songs are named by the lexicon: *Lobt Gott, ihr Christen, allzugleich*, *Erschienen ist der herrlich
Tag*, *Christ fuhr gen Himmel* and *Es war einmal ein reicher Mann*. "HEut sein die lieben Engelein", Herman's *Nunc
angelorum gloria*, takes the spelling of Vopelius's list, *Heut sind die lieben Engelein*. The book has two first lines
twice, and those songs are named by their first two lines (`original`):
- the 9th Sunday after Trinity's song on the unjust steward, "ES was ein mal ein reicher Man / Dem selben wurd gezeiget
  an", beside the 1st Sunday's on the rich man, which the lexicon names;
- "JHesus zu seinen Jüngern sprach", on the 15th Sunday after Trinity ("... / Niemands zweien Herrn dienen mag") and on
  St Lawrence's day ("... / So mir jemand wil volgen nach").

The other 86 keep their own first lines. Two later lists take Herman's spelling of his songs: the Frankfurt an der Oder
hymnal's "S. Paulus die Corinthier" (*Sanct Paulus die Corinthier*) and the Lauban hymnal's "Als vierzig Tag nach Ost."
(*ALs viertzig tag nach Ostern warn*).

**What it shows.** Its 94 rows give 94 hymns, 7 of them another witness's. On 5 of its 94 hymn-and-day pairs another
witness gives the same hymn on the same day: Schein's *Cantional* (1627) most often (4), then the Leipzig
*Kirchenandachten* (1694), the Darmstadt *Cantional* (1687) and Vopelius (3 each). 4 of its hymns have an English title.

**Appendix 8.A.** It is an old German witness, but a book of songs for the home and school, like the Laurenti and
Wernigerode books, and it was loaded after the appendix was frozen. It is in `LATER` in `appendix_8a.py` and is not
counted.

#### Ringwaldt's Evangelia (1582)

Bartholomaeus Ringwaldt, pastor at Langfeldt in the Neumark, turned the Gospel of each Sunday and feast into a song, as
Herman had twenty years before: *Die Euangelia / Auff alle Sontag vnd Fest / durchs gantze Jar / Neben etlichen
Busspsalmen / in Reim vnd Gesangweise vertiret / angeneme vnd sehr nützlich / zu lesen vnd zu singen* (Frankfurt an der
Oder: Johan Eichorn, 1582). The copy is the Staatsbibliothek zu Berlin's (Hb 1440 s, from the Stolberg library at
Wernigerode; PPN896382192), in two PDFs in the repository
(`Hymnal Index/Hymnal PDFs for hotd/Ringwaldt_1582_pages_001-279.pdf` and `Ringwaldt_1582_pages_280-557.pdf`). They have
no text layer, and the book has no index, no page numbers and no numbers on its songs, so every heading and first line
was found and read on the page images. "PDF p." in the rows counts the two PDFs as one, 1-557: page 280 is the first page
of the second.

The dedication to Abraham von Grüneberg is dated Langfeldt, 28 November 1581. Ringwaldt gives the work as three years'
labour and as his confession, "wie ich meinen einfeltigen Bawern die Euangelia außgeleget". He made it also to answer the
charge that village pastors study nothing. He does not only retell the text but explains it, above all in the prayers he
hung on each Gospel ("in den gebetlein / welche ich an ein jeglich Euangelion gehencket"), which sum it up.

The book has:
- a song on the Gospel of each Sunday, Advent to the 26th Sunday after Trinity, and of the feasts, 91 in all.
  Christmas (Luke 2 and John 1), New Year (two songs on the same Gospel) and Pentecost (Acts 2 and John 14) have two
  each. The saints' days stand in their places among the Sundays: St Stephen, St John and the Innocents, the
  Conversion of St Paul, St Matthias, SS Philip and James, St John the Baptist, SS Peter and Paul, Mary Magdalene, St
  James, St Bartholomew, St Matthew, St Michael, SS Simon and Jude, All Saints, St Catherine, St Andrew, St Nicholas and
  St Thomas, with the Purification, the Annunciation, the Visitation and Corpus Christi. The Passion has songs but no
  Gospel of its own;
- a prayer after nearly every Gospel song, as a rule to the song's tune: 80. Four are a closing stanza with no heading of
  its own. After five of the songs an admonition ("Ein vermanung") stands in the prayer's place;
- 24 other songs:
  - six for Christmas, a second on the Supper, two on the Passion, four for Easter and two for the Ascension;
  - a call to repentance before the Last Day (Advent 2), a song on baptism (the Sunday after New Year, whose Gospel is
    Christ's baptism), two for weddings after Cana's Gospel ("Vom Ehestande" and "nach der Traw"), and one for a mother's
    churching after the Purification's;
  - Psalm 130 (Reminiscere), Psalm 23 (Misericordias Domini) and Psalm 51 (the 11th Sunday after Trinity), and the
    Magnificat, which stands under its own heading inside the Visitation's song.

The Gospels in four-line stanzas may take any tune one likes, Ringwaldt says in a note to the reader, and he names
*Erhalt uns, Herr* and four others. The rest name theirs. Of the 91 Gospel songs 26 are to *Nun freut euch, lieben
Christen gmein*, 22 to *Es ist das Heil uns kommen her*, seven to *Wo Gott der Herr nicht bei uns hält* and five to *Ach
Gott vom Himmel sieh darein*; 11 name no tune. The CSV gives the tune of each (`tune`).

**Days.** The songs of the Supper ("Vom Sacrament des Altars") and of the Passion print no day. They stand between Palm
Sunday and Easter, and are loaded on Maundy Thursday and Good Friday, with a note. The two wedding songs are on
`Wedding`. `Corpus Christi` is new to the database, and Krusemark's "Body and Blood of Christ", the same feast, now takes
that label (`day_labels.py`). Six headings print a wrong chapter, and the note gives the right one: St John the
Evangelist's "Johan. 20" (John 21), the Annunciation's "Luce 2" (Luke 1), Jubilate's "Johan. 20" (John 16), and the 11th,
25th and 26th Sundays after Trinity's "Luce 11", "Matth. 25" and "Matth. 26" (Luke 18, Matthew 24 and 25). The 3rd Sunday
after Epiphany's "Luce 7" is no misprint: the song tells the leper and the centurion as Luke does.

`merge_hymnals.py` loads all of it, 200 rows on 90 days (`hymn_tables/Ringwaldt_1582_Evangelia.csv`, written by
`tools/registers/write_ringwaldt1582.py` from the transcription beside it), as the witness `Ringwaldt, Die Evangelia
(1582)`, with sources such as `Ringwaldt, Die Evangelia (1582) (via his songs on the Gospels of the Sundays and feasts;
item 1, Gospel, Gospel song, PDF p. 20)`. The part tells a Gospel song from a prayer, an admonition and another song.
`hymns.xlsx` takes the 91 Gospel songs, the 24 other songs and three of the prayers, 118 rows. The other 77 prayers and
the five admonitions belong to the song before them and are in `hymns.db` only.

**Names.** Three of the prayers became hymns of later books:
- "O Heilger Geist du höchstes Gut", which stands after Exaudi's prayer: the index's *O Holy Ghost, Thou Gift Divine* (ELH
  26);
- "GOtt heilger Geist hilff vns mit grund", on Trinity Sunday: *O Holy Spirit, Grant Us Grace* (LSB 693);
- "GOtt Vater der du deiner schar", the 7th Sunday after Trinity's prayer for the crops: named as the Hermannstadt hymnal
  (1770) names it, *Gott Vater, der du deiner Schaar*, which has it for the crops too.

Four rows of later lists now take these names too: those of the Coburg, Hermannstadt and Courland hymnals, and the Riga
church handbook's "O HErr GOtt/ der du deiner Schaar" (*probable*). The other 197 keep their own first lines, 12 of them
with the second line as well (`original`), since the first alone would not tell the song. They are not the hymns they
might be taken for:
- "HERr Jesu Christ/ du höchstes gut" (St Stephen) goes on "von dem all gnad entsprisset". It is not his later *Herr Jesu
  Christ, du höchstes Gut, du Brunnquell aller Gnaden*;
- "FRew dich du werde Christenheit" opens two different songs, at Christmas and at Easter, and neither is the old Easter
  song of that opening;
- three prayers open "Wir danken dir, Herr Jesu Christ" and go on otherwise than the known hymns do;
- the Psalm 23 opens with the lines of Meuslin's *Der Herr ist mein getreuer Hirt* and goes its own way from the fifth.

**What it shows.** The 118 rows of the workbook give 118 hymns, and three of them, the prayers above, are another
witness's. No other list in the database has any of his Gospel songs. One hymn-and-day pair is shared: *O Heiliger Geist,
du höchstes Gut* on Exaudi, with the Coburg hymnal (1763) and the Ohio Synod's (1870). So as far as these lists show,
later hymnals took the short prayers of this book, not the long songs that retell the Gospel. Two of the hymns have an
English title.

**Appendix 8.A.** It is an old German witness, but one poet's book of new songs, like Herman's, and it was loaded after the
appendix was frozen. It is in `LATER` in `appendix_8a.py` and is not counted.

#### The Dresden court chapel (c. 1650-80)

The diaries of the Dresden court (*Hofdiarien*) of Elector Johann Georg II (1656-80), with a few from the 1650s, record
the orders of worship of the electoral chapel: each element of the service, with the incipits of the chorales and the
titles of the figural music. Mary E. Frandsen compiles them in *Worship Culture in a Seventeenth-Century Lutheran Court
Chapel: Sacred Music, Chorales, and Liturgical Practices at the Dresden Court, ca. 1650-1680* (JSCM Instrumenta 5,
https://sscm-jscm.org/instrumenta/instrumenta-volume-5/), whose "The Compilation--Complete Liturgical Year" sets out,
for each Sunday and feast, every order the diaries keep, most of them from 1661-62, 1664-67, 1672-73 and 1675-76.
Frandsen merges the years: each place in the service lists its chorales with the years that sang them, and a letter
tells two diaries of one year apart (1662a, 1665a/c). "=KO 1662" marks what the court's church order of 1662 prescribes.
She gives the incipits in modern spelling.

The compilation was read from its text layer by a script, and the days, places and years were checked against the
pages. `hymn_tables/Dresden_Court_1650-80_Chorales.csv` takes the chorales of the morning service (the
*Hauptgottesdienst*) in the places the day chose them, 531 rows:
- the introit: a German chorale, or a Latin hymn such as *Surrexit Christus hodie* at Easter, in place of the Latin
  introit (120 rows);
- after the introit, on the weekdays of Holy Week, Maundy Thursday and Good Friday (16), and the two chorales that open
  the service on the days of penitence, prayer and fasting of 1676 (6);
- after the Epistle, the de tempore hymn of the Saxon order (141);
- after the Gospel, where a chorale stands before the sermon (5);
- the hymn before the sermon (78), often a single stanza: *Der Tag, der ist so freudenreich*, stanza 2, "Ein Kindelein
  so löbelich", from Christmas to Sexagesima, and from 1672 *Herr Jesu Christ, dich zu uns wend* (15 rows);
- after the sermon (165).

The CSV leaves out the hymns of the ordinary (the Kyrie's, the Gloria's and the Creed's, and *Allein zu dir, Herr Jesu
Christ* before the consecration), the German hymns sung between the sections of a figural Kyrie, the stanza after the
blessing, the Latin introits sung as chant (Epiphany's *Ecce advenit Dominator Dominus* and three more), the figural
works (a figural *Surrexit Christus hodie* by Peranda among them), and the early communion services, the vespers and
the occasional services. Frandsen's orders merge the years, so the chorale after a consecration was sung in the years
without communion: those rows stay after the sermon.

**What is loaded.** For now `merge_hymnals.py` loads only the chorale after the Epistle, the de tempore hymn of the Saxon
order (`PARTS` in `merge_hymnals.py`): 141 rows on 79 days, as the witness `Dresden court chapel (c. 1650-80)`. The
other places stay in the CSV and can be added by widening `PARTS`. A source reads `Dresden court chapel (c. 1650-80)
(via Frandsen's compilation of the court diaries' orders of worship, the chorales of the morning service; item 1, after
the Epistle, PDF p. 2)`, where "item" is the CSV's row and "PDF p." the page of the compilation. A row is one of
Frandsen's chorales in one place (`part`). The note gives the place, the years, the stanza where one stanza was sung,
and whether the church order of 1662 prescribes it (17 of the loaded rows; 47 in the CSV). The days of penitence of
1676 (8 December, 18 February and 17 March) go on the Bußtag, with the date in the note; in the CSV the weekday
services of Holy Week go on Holy Monday, Tuesday and Wednesday. In 1650 Mary Magdalene's day was kept as the festival of
thanksgiving for the end of the Thirty Years' War: its chorale after the Epistle was *Ein feste Burg ist unser Gott*,
and the note says so.

**Names.** Of the CSV's 531 rows, 473 are named by the lexicon, 42 by the Lutheran Hymn Index's row, 12 by another
list's spelling and 4 by their own incipits:
- by the index: *Herr Jesu Christ, dich zu uns wend* (*Lord Jesus Christ, Be Present Now*), *Ich heb mein Augen sehnlich
  auf*, *Aus meines Herzens Grunde*, *Des Heiligen Geistes reiche Gnad*, *Ach Herr, mich armen Sünder*, *Wo soll ich
  fliehen hin*, *Du Friedefürst, Herr Jesu Christ* and others. Behm's *Herr Jesu Christ, meins Lebens Licht* takes the row
  that Vopelius's "O Jesu Christ meins Lebens Licht" has, and Weisse's *Christus ist erstanden, von des Todes Banden*
  the Hermannstadt hymnal's. The sermon hymn of Pentecost Tuesday in 1666, *O Heiliger Geist, du höchstes Gut*, is
  *probable*: Frandsen takes the incipit for either Ringwaldt's hymn, which the Dresden hymnal of 1656 prints, or the
  fourth stanza of *Allein Gott in der Höh sei Ehr*, and it is named as Ringwaldt's;
- by another list's spelling (`same_as`): *Surrexit Christus hodie* as Ludecus's, *Als der gütige Gott* as Vopelius's,
  *Ach wie elend ist unsre Zeit* as the Hermannstadt hymnal's, and *Wer in dem Schutz des Höchsten ist* as the Marburg
  hymnal's. The diaries' "Wer in dem Schutz des Höchsten sitzt" (Invocavit, St Michael) is taken for the same psalm
  hymn (*probable*);
- by their own incipits: *Spiritus Sancti gratia* (the second and third days of Pentecost) and *Danket dem Herrn, heut
  und allezeit* (the 7th Sunday after Trinity).

Of the 141 loaded rows, 137 are named by the lexicon, one by the index (*Ich heb mein Augen sehnlich auf*, Oculi) and
three by another list's spelling (*Als der gütige Gott* at the Annunciation, and *Wer in dem Schutz des Höchsten ist*
at Invocavit and St Michael). The lexicon's matching took three incipits for other hymns, and they are kept from it:
*Freut euch, ihr lieben Christen*, *Herr Jesu Christ, dich zu uns wend* and *O Heiliger Geist, du höchstes Gut*. The
Lauban hymnal's no. 269, "Des Heilgen Geistes reiche Gnad", is now named by the index's row as well.

**What it shows.** Its 141 loaded rows give 59 hymns, all of them another witness's. On 106 of its 141 hymn-and-day
pairs another witness gives the same hymn on the same day: Vopelius's Leipzig list (1682) most often (55), then the
Marburg and Gotha hymnals (1750, 1767; 49 each), Stiphelius (1607, 44), and the Annaberg list (1579) and Thompson's
Magdeburg list (1632; 39 each). 57 of its hymns have an English title. *Vater unser im Himmelreich* is the commonest
(12 rows), then *Gelobet seist du, Jesu Christ*, *Ich ruf zu dir, Herr Jesu Christ* and *Erbarm dich mein, o Herre
Gott* (7 each). The chapel's repertoire is small and old: nearly all of its hymns are of the sixteenth century, and of
the seventeenth there are few, such as Heermann's *Wo soll ich fliehen hin*, Behm's hymn and *Herr Jesu Christ, dich zu
uns wend* (all three in the CSV's other places).

**Appendix 8.A.** It is an old German witness, a record of what one chapel sang year by year rather than a book's list,
and it was loaded after the appendix was frozen. It is in `LATER` in `appendix_8a.py` and is not counted.

#### The Marburg hymnal (1702)

The *Marburger Gesangbüchlein* of 1702 is the Bayerische Staatsbibliothek's copy (Liturg. 502), digitized as
bsb10590292. Before its songs it has a "Register und Verzeichnus / was für Psalmen und Gesänge auf die Fest- und
Sonntage / auch sonsten mögen gesungen werden" (images 21-30 of the scan). It goes from the 1st Sunday in Advent to the
26th after Trinity, with Epiphany ("Das Fest der Weisen aus Morgenland"), the Purification ("Das Fest der Opferung
Christi"), the Annunciation and St John the Baptist, and names one to five songs for a day, by first line and page.
Two days name none, and so have no row:
- Christmas: the Christmas songs stand together at the head of the book, and each church is to use and vary them "bis
  auf den Tag Christi Opfferung";
- Quasimodogeniti, which takes "aus den Oster-Gesängen ein oder das ander".

The "Passions-Gesänge" between Palm Sunday and Easter go on Good Friday. Where a day adds "oder andere", the note says
so. Then come the register's rubrics for the service, whose songs for the feasts are taken, with the place (`part`):
- after the Collect and Epistle, before the pastor goes into the pulpit: *Ein Kindelein so löbelich* at Christmas,
  *Christ ist erstanden* three times at Easter, *Christ fuhr gen Himmel* at the Ascension and *Nun bitten wir den
  Heiligen Geist* at Pentecost ("after the Epistle");
- after the sermon, before the blessing: *In dulci jubilo* and *Ein Kind geborn zu Bethlehem* at Christmas, three songs
  after the Easter sermons, *Christ fuhr gen Himmel* at the Ascension and the Gloria of *Komm, Gott Schöpfer, Heiliger
  Geist* at Pentecost ("after the sermon");
- *O Lamm Gottes unschuldig* after the Passion sermons (on 'Lent');
- four songs after the sermon of the prayer day and six at the prayer-day sermons held each month (on the Bußtag).

Not taken are the songs these rubrics give for every Sunday (after the Epistle the Creed, the Lord's Prayer or *Allein
Gott in der Höh sei Ehr*; after the sermon *Danksagen wir alle Gott* and three more, or the doxologies of the psalm
songs), and the rubrics for the catechism and weekday sermons, the daily prayer hours and funerals. The catchword
"Nach" at the foot of image 29 is not taken up on image 30, so a page may be missing from the scan.

**Misprinted pages.** Nine of the register's pages are wrong. Each row gives the page on which its song begins, from
the book and its alphabetical register, and the note gives the register's own: 11 for 117 (the Magnificat, at the
Purification), 188 for 168, 123 for 129, 252 for 268, 354 for 454, 139 for 135, 139 for 137 twice (the Lord's Prayer,
where it ends) and 18 for 81. The workbook counts the hymns by their first lines, and the misprints change none of them.

`merge_hymnals.py` loads the register, 144 rows on 58 days (`hymn_tables/Marburg_1702_Register.csv`), as the witness
`Marburg hymnal (1702)`, with sources such as `Marburg hymnal (1702) (via its register of the psalms and songs for the
feasts and Sundays; item 1, p. 3, PDF p. 21)`, where "PDF p." is the image of the scan.

**Names.** 132 rows are named by the lexicon, seven by the Lutheran Hymn Index's row and one by another list's spelling:
- by the index: *Ach Gott, wie manches Herzeleid*, Keymann's *Freuet euch, ihr Christen alle* (the 3rd Sunday in
  Advent; "Freut euch ihr Christen alle gleich", p. 35), Gerhardt's *Nicht so traurig, nicht so sehr*, Heermann's *Wo
  soll ich fliehen hin*, *Zion klagt mit Angst und Schmerzen* and *Treuer Gott, ich muß dir klagen*, and *Singen wir aus
  Herzensgrund*;
- by another list's spelling (`same_as`): *Verzage nicht, o frommer Christ*, as the Marburg hymnal of 1750 and the
  Elberfeld hymnal spell it.

Two rows take a fuller first line from the book (`original`): "Laß mich, HErr, dein Göttliches Wort", the first of its
church and catechism songs, and "JEsu, wollst uns weisen". Two keep their own first lines: "Lobet den HErrn / lobet den",
Psalm 117 among the table songs, and "Freut euch ihr Christen alle" on the 26th Sunday after Trinity, a song of the
last things, not Keymann's. A few first lines are named by hand:
- "Gebenedeyt sey Gott der HErr", on St John the Baptist's day, is the Benedictus (*Gelobet sei der Herr, der Gott
  Israel*);
- "Die Litania" is *Die deutsche Litanei*;
- "Das Gloria aus dem: Komm Gott" is *Komm, Gott Schöpfer, Heiliger Geist*.

**What it shows.** Its 144 rows give 84 hymns, 80 of them another witness's. On 118 of its 140 hymn-and-day pairs
another witness gives the same hymn on the same day: the Marburg hymnal of 1750 and Erhardi's Frankfurt hymnal (1659)
most often (65 each), then the Darmstadt Cantional (1687) and Stiphelius (1607; 63 each), Vopelius (1682, 62) and the
Helmstedt hymnal (1626, 54). 76 of its hymns have an English title. *Es ist das Heil uns kommen her* and *Allein zu dir,
Herr Jesu Christ* are the commonest (6 rows each). Nearly all its hymns are of the sixteenth century. Of the seventeenth
there are a few: Heermann's three, Gerhardt's, Keymann's and Franck's *Jesu, meine Freude*.

**Appendix 8.A.** It is an old German witness, but it was loaded after the appendix was frozen. It is in `LATER` in
`appendix_8a.py` and is not counted.

#### The Strassburg hymnal (1616)

The Strassburg *Kirchen-Gesangbuch* of 1616 (Paul Ledertz, printed by Anton Bertram, "Für die Kirchen vnd Schulen der
Augspurgischen Confession"; DKL 1616,08) is the Bayerische Staatsbibliothek's copy (2 Liturg. 431 f), digitized as
bsb10496485. Its pages are numbered in roman numerals, and its appendix ("Ein Anhang dieses Kirchen Gesangbuchs")
begins on p. 632 (DCxxxij). At its end are two registers:
- an alphabetical "Register der Psalmen / Geistlichen Liedern vnd Gesäng / so in diesem Kirchenbuch begriffen seind",
  whose numbers give "das folium oder blat ... darinn der Psalm anfahet" (images 676, 679 and 680 of the scan);
- the "Register der Kirchengesäng / Psalmen vnd Geistlichen Liedern / so durchs gantze Jahr auff die Sontags vnd hohe
  Fests Evangelia / ohn gefehr gesungen werden mögen" (images 678 and 675, bound out of order).

The Sunday register goes from Advent to the 27th Sunday after Trinity, with Christmas, New Year, the Ascension,
Pentecost and Trinity Sunday, and names one to nine songs for a day. It has no saints' days, no Epiphany and no Good
Friday. Two headings serve more than one day:
- the four Sundays of Advent ("1.2.3.4. Sontag deß Advents"), on 'Advent';
- "Oculi, Laetare, Judica, Palmarum biß auff Ostern", on this database's combined day 'Lent 3-5 (Oculi, Laetare,
  Judica), Palm Sunday & Holy Week'.

Its cross-references are expanded, 64 rows beside the register's own 115, each with a note:
- "Am Sontag nach dem Newen Jahr / 1. vnd 2. Nach Epiphaniae werden behalten obgesetzte Weyhenachten Gesäng": the nine
  Christmas songs on the Sunday after New Year and on Epiphany 1 and 2;
- "Am Sontag Quasimodogeniti werden obgesetzte Ostergesäng behalten": the eight Easter songs on Quasimodogeniti;
- the headings of Misericordias Domini, Jubilate and Cantate add "Ostergesänge" before the day's own songs: the Easter
  songs on those days too;
- "Am Sontag Exaudi. Obgesetzte Gesänge von der Himmelfahrt Christi": the five Ascension songs on Exaudi.

**Misprinted pages.** Eleven of the Sunday register's pages disagree with the alphabetical register, and the book's
pages bear the alphabetical register out. Each row gives the page on which its song begins, and the note gives the
register's own:
- the Lord's Prayer, printed "Unser Vatter im Himmelreich", on the 3rd Sunday after Epiphany: cccxlviij (348), where
  Psalm 150 begins, for ccclxxxiiij (384);
- *Es ist das Heil uns kommen her* on Septuagesima and the 6th Sunday after Trinity: 424 for 434;
- *Aus tiefer Not schrei ich zu dir* on Jubilate: 427 for 327;
- Luther's German *Veni sancte Spiritus*, "Kom du Tröster heiliger Geist", at Pentecost: lxxxv (85) for cxxxv (135);
- *O Herre Gott, begnade mich* on the 3rd Sunday after Trinity: 228, within the psalm, for 224;
- *An Wasserflüssen Babylon* on the 10th: 436, within *Es ist das Heil*, for 336;
- *Ich ruf zu dir, Herr Jesu Christ* on the 12th: cccclxvj (466) for ccccxlvj (446);
- *Mitten wir im Leben sind* on the 16th: 480 for 481, and *Mit Fried und Freud ich fahr dahin* that day: cccvij (307)
  for xxxvj (36);
- *Allein zu dir, Herr Jesu Christ* on the 22nd: 418 for 450.

The workbook counts the hymns by their first lines, and the misprints change none of them.

`merge_hymnals.py` loads the register, 179 rows on 53 days (`hymn_tables/Strassburg_1616_Register.csv`), as the
witness `Strassburg hymnal (1616)`, with sources such as `Strassburg hymnal (1616) (via its register of the church
songs for the Sunday and feast Gospels; item 1, p. 1, PDF p. 678)`, where "PDF p." is the image of the scan. The rows
give the first line as printed and the page in Arabic numerals.

**Names.** 150 rows are named by the lexicon, seven by the Lutheran Hymn Index's row and 13 by another list's
spelling:
- by the index: *O Gott, du höchster Gnadenhort* (Sexagesima), the Trinity song of the appendix *Gott Vater, Herr, wir
  danken dir*, and Weisse's *Christus ist erstanden, von des Todes Banden*;
- by another list's spelling (`same_as`): *Surrexit Christus hodie* as Ludecus's, Psalm 110, "Der Herr sprach in seim
  höchsten [Thron]", as the Marburg hymnal of 1750's, and Weisse's *Gelobt sei Gott im höchsten Thron* as the Finnish
  *Evankeliumikirja* (2021) names its original.

Nine rows keep their own first lines:
- "Welt schöpffer Herr Gott" (Advent), on p. 632, the first page of the appendix;
- Johannes Zwick's New Year song, "Nun wolle Gott, daß unser Gsang";
- Thomas Blaurer's Easter song, "Christ ist erstanden von dem Tod, erquickt aus aller Angst und Not" (five rows);
- Heinrich Vogtherr's Psalm 73, "Gott ist so gut dem Israel" (the 1st Sunday after Trinity);
- Ludwig Oeler's Psalm 3, "Ach Herr, wie sind meiner Feind so viel" (the 23rd).

Three first lines are named by hand:
- "Jesus Christus unser Heyland" (p. 90) is Luther's Easter hymn, *der den Tod überwand*, not his hymn of the Lord's
  Supper;
- "Kyrie eleyson" (p. 154) is the German Kyrie and Gloria (*Das Kyrie*);
- "Nimb von uns Herre" (p. 419) is the old prayer *Nimm von uns, Herr Gott*, which "mag an statt der Litaney gesungen
  werden".

**What it shows.** Its 179 rows give 71 hymns, 64 of them another witness's. On 116 of its 179 hymn-and-day pairs
another witness gives the same hymn on the same day: Vopelius most often (65), then Ludecus (1589, 52), Stiphelius (50),
the Leipzig *Kirchenandachten* (1694, 43), the Darmstadt Cantional (42) and the Gotha hymnal (1767, 41). 62 of its hymns
have an English title. *Ich ruf zu dir, Herr Jesu Christ* and *Wir glauben all an einen Gott* are the commonest (6 rows
each); each Easter song has five rows, from the expansions. Beside Luther's hymns it sings the songs of the reformers of
Strasbourg and Constance: Greiter's Psalm 51, Dachstein's Psalm 137, Zwick's songs for the Ascension and New Year, and
Blaurer's Easter song. Seven of its hymns are no other witness's: the five of its own first lines and the two Trinity
and Sexagesima songs named by the index.

**Appendix 8.A.** It is an old German witness, but it was loaded after the appendix was frozen. It is in `LATER` in
`appendix_8a.py` and is not counted.

#### The Meiningen hymnal (1683)

The *Geistliches neu-vermehrtes Gesang-Buch D. Martini Lutheri, Und anderer frommen Christen* (Meiningen: Niclaus
Hassert, 1683; VD17 12:121104F) is the Bayerische Staatsbibliothek's copy (Liturg. 761), digitized as bsb10590889.
Before its hymns stands a "Register / Uber die Psalmen und Kirchen-Gesänge / welche mit den Evangelischen und
Epistolischen Texten durch das gantze Jahr überein kommen" (images 35-80 of the scan). For each Sunday and feast, from
Advent to the 27th Sunday after Trinity, it names the hymns on the Gospel and the hymns on the Epistle, up to eighteen
for a reading, with the page of the book. Its feasts are the three days of Christmas, Easter and Pentecost, New Year,
Epiphany, the Purification, Annunciation and Visitation of Mary, St John the Baptist, St Michael, St Mary Magdalene,
the apostles' days and the dedication of the church. It ends with a NOTA: since the hymns on the Epistles mostly suit
the Gospels as well, one may choose the most fitting of them; and the book's newer songs, which the register leaves
out, may be chosen from the chapters of the book.

**How it is loaded.** A row is a hymn on one reading ('Gospel' or 'Epistle' in the row's `reading`; the Visitation and
St Mary Magdalene have two Epistles each, and the reading gives the text). Where the register names a stanza ("Der 3.
Vers. aus dem Gesang: HErr Christ der einig Gottes Sohn ... Laß uns in deiner Liebe"), the row is its hymn's and the
note names the stanza; where it names only the stanza (the seventh of the Lord's Prayer, the 13th of *Vom Himmel
hoch*, "Ach mein Hertzliebes Jesulein", on St Stephen's day), the note says so. Its references are of three kinds:
- to a part of the book ("Die Advents-Lieder 1", "Die Paßions-Lieder 82. und folgend."): no row, the reference in the
  note of the reading's first row. Good Friday and Pentecost have only such references;
- to another day's list: that list's rows again, each noted (24 rows): the Epistle of the 1st Sunday after Trinity on
  the 2nd, the Visitation's Epistle (Romans 12) on the 5th, Easter's list on Easter Monday, the Gospel of
  Quasimodogeniti on St Thomas's day, and the Gospel and Epistle of the 6th Sunday after Epiphany on the 27th after
  Trinity;
- to the same day's other reading ("Wie beym Evangelio"): nothing is added.

**Pages.** The rows give the book's page. The register's misprints are corrected and noted, checked where needed
against the book itself:
- *Mag ich Unglück nicht widerstahn* it puts seven times at p. 450, the page of *Ach bleib bei uns* and *Erhalt uns,
  Herr, bei deinem Wort*; the book has it at p. 550, where the register puts it the other nine times;
- *Herr Gott, dich loben alle wir* on St Michael's day: p. 215, the Te Deum's, for 210; and the Te Deum on St
  Matthias's day: p. 217, that of the next line, *O Herre Gott, dein göttlich Wort*, for 215;
- *Dies sind die heilgen zehn Gebot* on the 4th Sunday after Epiphany: 424 for 224; *Wie schön leuchtet der
  Morgenstern* on the 6th: 482 for 452; *Der Herr ist mein getreuer Hirt* on Misericordias Domini: 586 for 568.
A page hidden in the binding is supplied from the hymn's other days or from the book (noted); two remain partly legible.

`merge_hymnals.py` loads the register, 859 rows on 84 days (`hymn_tables/Meiningen_1683_Register.csv`), as the
witness `Meiningen hymnal (1683)`, with sources such as `Meiningen hymnal (1683) (via its register of the hymns on the
Gospels and Epistles of the Sundays and feasts; item 1, Gospel, p. 247, PDF p. 35)`, where "PDF p." is the image of
the scan.

**Names.** 722 rows are named by the lexicon, 54 by the Lutheran Hymn Index's row, 24 by another list's spelling and
three by a fuller form of the first line; 56 keep their own first lines. Some are named by hand:
- "Allein nach dir Herr Jesu C." (pp. 249, 250) is the register's slip for *Allein zu dir, Herr Jesu Christ*, whose
  stanzas it names there; Selnecker's "Allein nach dir, HErr" is on p. 108 (the 24th Sunday after Trinity, by its own
  first line);
- "Was Gott thut/das ist" at p. 562 is Michael Altenburg's song ("kein einig Mensch ihn tadeln kan"), named by its
  first two lines, not Rodigast's at p. 487;
- "Du O schnödes Weltgebäude" is the register's slip for Franck's *Du, o schönes Weltgebäude* (p. 474);
- "Wo Gott der Herr nicht bey uns wär" (twice) runs together Jonas's and Luther's Psalm 124, both on p. 459; it is
  named, as probable, by its first words, Jonas's;
- "Gelobet seyst du JEsulein" (p. 77) is Rist's song for the Holy Innocents, kept by its own first line;
- "Nimm von uns Herr" (p. 238) is the short litany (*Nimm von uns, Herr Gott*), "Nimm von uns HErr/du" (p. 524)
  *Nimm von uns, Herr, du treuer Gott*; "Kyrie Eleison/HErr erbarm" (p. 194) is the German Kyrie (*Das Kyrie*).

**What it shows.** Its 859 rows give 179 hymns, 144 of them another witness's. On 536 of its 797 hymn-and-day pairs
another witness gives the same hymn on the same day: the Gotha hymnal (1767) most often (308; Saxe-Meiningen was one of
the duchies divided from Ernest the Pious's Saxe-Gotha in 1680), then the Marburg hymnal of 1750 (208), the Reval hymnal
(139), Vopelius (117), Crüger's *Erneuertes Gesangbüchlein* (115) and the Darmstadt Cantional (111). 116 of its hymns
have an English title. It sets the catechism and penitential hymns on many readings: *Ich ruf zu dir, Herr Jesu Christ*
(40 rows), *Allein zu dir, Herr Jesu Christ* (36), *Nun freut euch, lieben Christen gmein* (32) and *Vater unser im
Himmelreich* (31) are the commonest. 35 of its hymns are no other witness's, most of them songs of the book's own
sections and of its appendix: the prayers for rain and sunshine after the litany, the songs of St John the Baptist and
St Michael, the cradle and school songs.

**Appendix 8.A.** It is an old German witness, but it was loaded after the appendix was frozen. It is in `LATER` in
`appendix_8a.py` and is not counted.

#### The Lüneburg hymnal (1694)

The *Lüneburgisches GEsang-Buch: Darinnen über 2000. so wol alte als neue Geistreiche Lieder* (Lüneburg: Johann Stern,
1694; VD17 12:120229H) is the Bayerische Staatsbibliothek's copy (Res/Liturg. 490), digitized as bsb00094299. The
first of its registers, "Das Erste. Auff die Sonn- und Fest-Tage" (images 1276-1282, in two columns), names for each
Sunday and feast, Advent to the 25th-27th Sundays after Trinity, two to twenty hymns by their first words, cut short
("Ach GOtt/wir treten"), with the page of the book ("auff die Zahl der Blätter"). Its feasts are Christmas, New Year,
Epiphany, the Purification, Annunciation and Visitation of Mary, Maundy Thursday, Good Friday, Easter, the Ascension,
Pentecost, Trinity, St John the Baptist and St Michael. Some Sundays share a heading: Septuagesima and Sexagesima,
Invocavit to Oculi, and the 25th to 27th after Trinity (this database's combined days). Its "12. Sonntag nach Trin."
between the 12th and the 14th is the 13th (noted). A reference to a part of the book gives no row, its words in the
note of the day's rows.

`merge_hymnals.py` loads the register, 540 rows on 61 days (`hymn_tables/Lueneburg_1694_Register.csv`), as the witness
`Lüneburg hymnal (1694)`, with sources such as `Lüneburg hymnal (1694) (via its first register, of hymns for the Sundays
and feasts; item 1, p. 81, PDF p. 1276)`.

**Names.** Its short incipits are named where their words and page allow: 195 rows by the lexicon, 70 by the
Lutheran Hymn Index's row, 27 by another list's spelling and 20 by the fuller form of the first line that the register
gives for the same page on another day (`original`, noted). 228 keep their own first lines. Some are named by hand:
"Es sind die heilgen" at p. 1098, where the register gives "Es sind die zeichen" on its other days, is that song
(probable); "Wenn Gott in" at p. 616 is "Wem GOtt in seinem"; "Auß tieffer noht" at pp. 438-439 is the song the
register also gives there as "Auß tieffer noht last", not Luther's psalm (p. 437).

**What it shows.** Its 540 rows give 260 hymns, 123 of them another witness's. On 196 of its 540 hymn-and-day pairs
another witness gives the same hymn on the same day: the Goslar hymnal (1687) most often (87), then the Meiningen
hymnal (85), the Marburg hymnal of 1750 and the Reval hymnal (79 each), the Darmstadt Cantional (78) and the Gotha
hymnal (65). 107 of its hymns have an English title. Unlike the older registers it gives a great many hymns of its own
century, and 137 of its hymns are no other witness's, most of them seventeenth-century songs whose short incipits no
other list shares.

**Appendix 8.A.** It is an old German witness, but it was loaded after the appendix was frozen. It is in `LATER` in
`appendix_8a.py` and is not counted.

#### The Reval hymnal (1673)

The *Neu Eestnisches Gesangbuch, Worinnen die Kirchen-Gesänge Sel. Hn. Lutheri und anderer Gottseligen Männer in die
gewöhnliche Melodeyen und gleiche Reimen verfasset sind* (Reval: Adolph Simon, 1673), the Estonian hymnal of the
church in Estland, is the Internet Archive's scan `NeuEestnischesGesangbuch1673`, whose text layer is unusable, read
on the page images. Its hymns are in Estonian; its registers are in German. The "Son- und Fest-Tags Register.
Verzeichnüß / was für Gesänge auff den Fest- und Sontagen für andern in den Kirchen und zu Hause mögen gesungen
werden" (pages n459-n475 of the scan) names the hymns for:
- the seasons of Advent ("Die Advents Zeit über", on 'Advent') and Lent ("Am Sontage Qvadragesima, und ferner die
  Fastenzeit biß an Ostern", on 'Lent');
- Christmas, New Year, the Sunday after New Year, Epiphany and its Sundays, the pre-Lenten Sundays, Easter ("Auff
  Ostern und biß an Pfingsten", on 'Easter'), the Sundays after Easter, the Ascension, Pentecost, Trinity Sunday and
  each Sunday to the 24th after Trinity, with the 25th to 27th together;
- the Purification, Annunciation and Visitation of Mary, St Michael, and the apostles' days ("Am Tage der H.
  Apostelen", on this database's 'Common of Apostles').

It names most hymns by the first line of their German original ("Nun kom der Heiden Heyland"), thirteen by their own
Estonian first lines ("Nühd kuhltax meil ux röhmus Hehl"), each with the page of the book. The lower half of its first
page is torn away, with the end of Advent and the head of the Christmas songs; the first word of "[Wacht] auff ihr
Christen alle" is supplied from the 1st Sunday after Trinity. The book's "Deutsch Register der Ehstnischen Lieder"
(n476-n486), its alphabetical register of the hymns by German titles, gives the original of most of the hymns the
Sunday register names in Estonian, and they are named by it:
- by the lexicon: "Keon Issa Süddast kandtut" (*Corde natus ex parentis*, p. 144), "Christe sa Engli/Pöhidekit Auwo"
  (*Vita sanctorum decus angelorum*, p. 207), "Nühdt pöhitax ux röhmus Aigk" (*Beata nobis gaudia*, p. 222), "Och Pöha
  Waim meil tulle kaas" (*Komm, Gott Schöpfer*, "Derselbe Gesang auff andere Ahrt", p. 219) and "Sa ollet kolm nink
  ainus kaas" (*Der du bist drei in Einigkeit*, "Ein Anders", p. 226);
- by the Lutheran Hymn Index's row: "Nühd kuhltax meil ux röhmus Hehl" (*Vox clara ecce intonat*, p. 124);
- by the original's title: "Kus Christus tulli JEMa pehl" (*In natali Domini*, p. 160) and "Nühdt Christ lex Taiwa
  Auwo ka" (*Ascendit Christus hodie*, p. 213).
Five keep their Estonian first lines, the German register giving no original: an Advent song ("Advents-Lied", p. 119),
"Tulle doch Taiwast armas Jesu jelle" (p. 125), a song on the name of Jesus for New Year (p. 156), a song on marriage
for the 2nd Sunday after Epiphany ("Vom Ehestande ein Lied/ Joh. 2.", p. 62) and one for the apostles' days (p. 257).
The Estonian rows' `original_language` is Estonian, and their literal English glosses the Estonian.

**Pages.** The German register also supplies the pages that the Sunday register misprints or loses at the page's
edge, each noted, and the book's Estonian register one more (p. 125). The misprints: *Erbarm dich mein, o Herre Gott*
on the 3rd Sunday after Trinity, 259 for 359; *Ach Gott, vom Himmel sieh darein* on the 10th and the 20th, 275 and 365
for 265; *Aus tiefer Not* on the 22nd, 354 for 364; *Allein zu dir, Herr Jesu Christ* on the 18th, 28 for 27; and
*Christ, unser Herr, zum Jordan kam*, "20.23" twice for 26 and 23 (two versions, "Ein Anders"). Where the book has two
Estonian versions of one German hymn, the page cites both ("101, 103").

`merge_hymnals.py` loads the register, 338 rows on 55 days (`hymn_tables/Reval_1673_Register.csv`), as the witness
`Reval hymnal (1673)`, with sources such as `Reval hymnal (1673) (via its register of hymns for the Sundays and feasts;
item 1, p. 119, PDF p. 459)`, where "PDF p." is the scan's page n.

**The reprint of 1702.** The Tallinn hymnal *Ma-Kele Laulo-Ramat* (Christoph Brendeken, 1702; the University of Tartu's
EEVA, text 1096, images 31362-31370) has the same register again: from Advent to Sexagesima and at Easter, where the two
were compared, its songs and their order are the same, with one more in Advent. It is not loaded. It prints whole the
head of the Christmas songs, which is torn away in the scan of 1673.

**Names.** 283 rows are named by the lexicon, 14 by the Lutheran Hymn Index's row, 13 by another list's spelling and
two by the original's title; 26 keep their own first lines. "Herr Gott dich loben wir" on St Michael's day is *Herr
Gott, dich loben alle wir*, as the German register names p. 242 (the Te Deum is p. 383); "Christ ist erstanden/von des
Todes" (p. 205) is Weisse's *Christus ist erstanden, von des Todes Banden*, as the Strassburg hymnal's; "Wo Gott der
Herr nicht bey uns" at p. 246, in the songs of St Michael, and at p. 270 are two versions of Jonas's psalm.

**What it shows.** Its 338 rows give 123 hymns, 103 of them another witness's. On 243 of its 334 hymn-and-day pairs
another witness gives the same hymn on the same day: the Meiningen hymnal most often (139), then the Gotha hymnal
(1767, 117), Stiphelius (109), Ludecus and Vopelius (102 each) and the Darmstadt Cantional (94). 94 of its hymns have
an English title. *Nun freut euch, lieben Christen gmein*, *Allein zu dir, Herr Jesu Christ* and *Nun lob, mein Seel,
den Herren* (11 rows each) are the commonest. Its choices are those of the old German core, sung in Estonian, with a
few Latin hymns in Estonian dress; 20 of its hymns are no other witness's.

**Appendix 8.A.** It was loaded after the appendix was frozen. It is in `LATER` in `appendix_8a.py` and is not
counted.

#### Crüger's Erneuertes Gesangbüchlein (1662)

*Johan Crügers Erneuertes Gesangbüchlein* (Frankfurt am Main: Christoph Wust, 1662) is the Bayerische Staatsbibliothek's copy (Cas A 1532), digitized as bsb11924038. Its
"Fest- und Sonntags-Register der Gesänge / so mit den Fest- und Sonntäglichen Evangelien überein kommen" (images
30-39) names for each Sunday and feast one to six hymns, with the page of the book. Its feasts are the Purification,
Annunciation and Visitation of Mary, Maundy Thursday, Good Friday, the Ascension, Pentecost, Trinity, St John the
Baptist and St Michael; the 3rd and 4th Sundays of Advent share a heading, as do the 25th to 27th after Trinity (this
database's combined days). A day whose entry only refers to a part of the book (the 1st and 2nd Sundays of Advent,
Christmas, New Year, Epiphany and Easter) has no row; such a reference beside named hymns is in the note of the day's
rows.

**Pages.** Where the binding hides a page number, the row takes the page the register gives the hymn on its other days
(noted); 13 rows have no page. Two misprints are corrected (noted): *Es ist das Heil uns kommen her* on the 13th
Sunday after Trinity, 209 for 109, and "Nicht so traurig" on the 15th, 448 for 437.

`merge_hymnals.py` loads the register, 232 rows on 59 days (`hymn_tables/Cruger_1662_Register.csv`), as the witness
`Crüger, Erneuertes Gesangbüchlein (1662)`, with sources such as `Crüger, Erneuertes Gesangbüchlein (1662) (via its
register of hymns on the Gospels of the feasts and Sundays; item 1, p. 113, PDF p. 30)`.

**Names.** 145 rows are named by the lexicon, 44 by the Lutheran Hymn Index's row, 18 by another list's spelling and
six by a fuller form of the first line; 19 keep their own first lines. "Lob sey dem allerhöchsten" is *Lob sei dem
allmächtigen Gott*, as the Hermannstadt hymnal names it, and "Gott Vater in dem Himmelreich" the German Litany in
rhyme, which the register names after "Die Litania".

**What it shows.** Its 232 rows give 123 hymns, 107 of them another witness's. On 180 of its 232 hymn-and-day pairs
another witness gives the same hymn on the same day: the Meiningen hymnal most often (115), then the Marburg hymnal of
1750 (85), the Darmstadt Cantional (81), the Gotha hymnal (1767, 72), the Reval hymnal (70), Stiphelius (69) and
Vopelius (68). 86 of its hymns have an English title. *Ich ruf zu dir, Herr Jesu Christ* (8 rows) and *Erbarm dich
mein, o Herre Gott* (7) are the commonest. 16 of its hymns are no other witness's, most of them psalms and songs of its
own century (Gerhardt's "Alle Welt, was freucht und lebet", "Mein Geschrey und meine Thräne").

**Appendix 8.A.** It is an old German witness, but it was loaded after the appendix was frozen. It is in `LATER` in
`appendix_8a.py` and is not counted.

#### The Wagner hymnal (1697), vol. 3

*Andächtiger Seelen geistliches Brand- und Gantz-Opfer / Das ist: vollständiges Gesangbuch / In acht unterschiedlichen
Theilen* (Leipzig: Andreas Zeidler, 1697) is the eight-volume collection, about 4,700 hymns, that Bach owned (his estate
lists "Wagneri Leipziger Gesang Buch 8. Bände"). It is called the "Wagner hymnal" after the Leipzig citizen Paul Wagner
(1617-1697), whose collection of hymn texts it is thought to draw on; his name is nowhere in the books. The Bayerische
Staatsbibliothek's copy is digitized,
a volume to a scan (bsb11288488-96); the third, bsb11288491, holds "Evangeliums- und Epistel-lieder auf ieden Sonn-
Fest- und Aposteltag gerichtet", then songs of Jesus, of the church and the Sabbath, and the psalms. Its first part
(pp. 1-293, images 7-299) gives a new song on the Gospel of each Sunday and feast, from Advent to the 27th Sunday after
Trinity, with the feasts of Mary, St John the Baptist, St Michael and the apostles, St Mark and the Invention of the
Cross; and, after it, one on the Epistle ("Uber die Epistel am ..."), or, on the second days of Christmas, Easter and
Pentecost, Maundy Thursday, Good Friday, the Ascension, Trinity Sunday and the saints' days, one on the Vesper lesson
("zur Vesper"). Easter Tuesday, Pentecost Tuesday, St Mark and the Invention of the Cross have only the Gospel song.
The `reading` column says which: 85 Gospel songs, 59 Epistle songs and 22 Vesper-lesson songs. Each song has a heading
of its theme and its tune, which are not loaded.

The book heads the Septuagesima and Sexagesima songs "Am 7. (8.) Sonntage nach dem Fest der Erscheinung Christi";
their Gospels (the labourers in the vineyard, the sower) and Epistles (1 Cor. 9, 2 Cor. 11-12) are those of the
two Sundays, and the rows are put on them (noted).

**First lines.** The headings and first lines are read from the scan's text, checked against the page images and the
first-line index of the whole set at bach-cantatas.com (several of whose pages are off by a few, and which reads
"getreuer Gott" for the book's "Wo ist so ein getreuer Hirt", noted). The spelling is that index's (commas for the
book's virgules, "Gott" and "Herr" for "GOtt" and "HErr"). Where two songs begin alike, the second line is added.

`merge_hymnals.py` loads them, 166 rows on 85 days (`hymn_tables/Wagner_1697_Register.csv`), as the witness
`Wagner hymnal (Leipzig, 1697)`, with sources such as `Wagner hymnal (Leipzig, 1697) (via its third volume's songs on
the Gospels and Epistles; item 1, Gospel, p. 1, PDF p. 7)`.

**Names.** None of the songs is in the lexicon or the Lutheran Hymn Index; each keeps its own first line, with a literal
English gloss.

**What it shows.** Like Laurenti's book and the Wernigerode book, it is a book of new songs on the readings, not a
choice among the church's hymns. Three of its 166 songs are another witness's: "Gott sey gelobt, der seine Gnad" (on the
Christmas Epistle), which the Mitau hymnal (1771) gives on Christmas too; "Ach! stirbt dann so mein allerliebstes Leben?"
(Good Friday), which the Leipzig hymnal (1767) gives on that day too; and "Ach Herr und Gott, du höchstes Gut", in the
Lauban hymnal (1795). None has an English title.

**Appendix 8.A.** It is an old German witness, but it was loaded after the appendix was frozen. It is in `LATER` in
`appendix_8a.py` and is not counted.

#### Kingo's Kirke-Psalme-Bog (1699)

*Den forordnede Kirke-Psalme-Bog* is the hymnal that Thomas Kingo made by royal order for the churches of Denmark and
Norway (Odense, 1699). The Royal Danish Library's scan (KB e-mat 110408020896.pdf, 415 images, without a text layer) is
of a reprint "Nøiagtig aftrykt efter Udgaven af 1778" (Copenhagen, 1833). After the *Almindelige Psalmer* sung on all
Sundays and feasts, its psalms for the Sundays and feasts (pp. 24-181) set out each day's singing: for the Høymesse, the
hymn "for Prædiken, strax efter at Epistelen er læst for Alteret" (before the sermon, at once after the Epistle is read
at the altar), the verse sung "naar Præsten gaaer paa Prædikestolen", and the closing hymn after the blessing ("Til
Beslutning"); for the Aftensang, an entrance hymn and a closing hymn. Alternatives follow "Eller". A hymn printed
elsewhere in the book is referred to by its first words and page (the pages of the 1778 edition, a page or two off this
printing's). New Year, the Thanksgiving Feast and Good Friday add a hymn "strax efter Prædiken"; Easter and Pentecost
one at the offering. The General Prayer Day ("den extraordinaire almindelige Bede-Dag", between the 3rd and 4th
Sundays after Easter) has its own services, early, high mass with the litany, noon and evening. The 27th Sunday after
Trinity refers to the 6th after Epiphany ("See tilforn"), whose rows it repeats (noted). The Thanksgiving Feast is
Denmark's of 11 February (this database's day "Thanksgiving").

**Places.** Every place is in the CSV's `part` column (474 rows on 77 days): after the Epistle 92, pulpit 89, closing
93, Aftensang entrance 94 and closing 92, and the few others. As for the Dresden court chapel, only the hymn after the
Epistle is loaded for now (`PARTS` in `merge_hymnals.py`): it is the Danish hymn of the day, in the place of the Saxon
*de tempore* hymn. The other places can be loaded later.

`merge_hymnals.py` loads 92 rows on 76 days (`hymn_tables/Kingo_1699_Kirke_Psalme_Bog.csv`), as the witness
`Kingo, Den forordnede Kirke-Psalme-Bog (1699)`, with sources such as `Kingo, Den forordnede Kirke-Psalme-Bog (1699)
(via its psalms for the Sundays and feasts; item 1, after the Epistle, p. 25, PDF p. 32)`.

**Names.** The book is in Danish. A hymn that translates a German or Latin one of the lexicon is named by it, with the
original in the `original` column (35 of the loaded rows; *Af Høyheden oprunden er* is *Wie schön leuchtet der
Morgenstern*, *Vil Gud vor HErre ey med os staae* *Wo Gott der Herr nicht bei uns hält*); "Guds Søn er kommen af
himmelen ned" (*Es ist das Heil uns kommen her*), "Vi Christum love hver og een" (*Christum wir sollen loben schon*)
and "Hvad kan os komme til for nød" are probable. Otherwise a Danish hymn is named by the Lutheran Hymn Index's row,
most of them in the Synod's hymnals of 1870 and 1903 (22), or as another list names it (3: "Vaagner op, I Christne
alle" is *Wacht auf, ihr Christen alle*, and "O! Gud vor Fader i evighed" the hymn on the Creed of Jesperssøn's
*Graduale*), else by its own first line (32). The first lines are read from the page images and checked against the book's alphabetical "Register paa de Psalmer" (p. 215, PDF p. 222),
which corrected four readings ("Af dybeste nød lader os til Gud", a hymn of its own, not *Af dybsens nød raaber jeg*).

**What it shows.** Its 92 rows give 73 hymns, 34 of them another witness's. On 38 of its 92 hymn-and-day pairs another
witness gives the same hymn on the same day: the Meiningen hymnal most often (21), then the Marburg hymnal of 1750
(20), the Gotha hymnal (19) and the Darmstadt Cantional (18). *Wie schön leuchtet der Morgenstern* (4 rows), "Fra
mennesken haver jeg vendt min hu", *Wo Gott der Herr nicht bei uns hält* and *Durch Adams Fall ist ganz verderbt* (3
each) are the commonest. 26 of its hymns have an English title.

**Appendix 8.A.** It was loaded after the appendix was frozen. It is in `LATER` in `appendix_8a.py` and is not counted.

#### The Dresden hymnal (1726)

*Das Privilegirte Ordentliche und Vermehrte Dreßdnische Gesang-Buch* (Dresden and Leipzig, 1726) is the hymnal of the
Saxon capital's churches. The copy of the Francke Foundations, Halle, is digitized (digital.francke-halle.de; VD18
13184466). After its thirty-eight parts and an appendix come three registers: the first of the songs "nach dem ABC auf
die Zahl der Blätter gerichtet", the second, "Das andere Register, Welches die Lieder anzeiget, die an ieden Sonn- und
Fest-Tagen können gesungen werden" (the scan's pages [657]-[662]), and the third of subjects. The second names two to
five songs for each Sunday and feast, by first line, cut short, and the book's page: with Christmas Eve, the three days
of Christmas, Easter and Pentecost, Holy Saturday ("Am Oster-Abend"), the feasts of Mary, St John the Baptist, St Mary
Magdalene, St Michael and the Reformation, and at the end the council election ("Bey der Raths-Wahl") and weddings
("Bey Braut-Messen"), new to the database as `Council Election (Ratswahl)` and `Wedding`. On Good Friday it names the
songs "bey denen Gottesdiensten Nachmittag" (at the afternoon services), Latin among them (*Turbabor, sed non*, *Ecce
quomodo moritur justus*). Four notes give the seasons' parts of the book: before Christmas the songs of the
Incarnation, from Christmas to the Purification those of the birth of Christ, all Lent the Passion songs, and Easter
songs until the Ascension.

**Parts of the book.** Many days add a part of the book ("Vom Jüngsten Gericht 574", "Von der Busse 170"), which is in
the note of the day's rows; New Year, Epiphany, Estomihi, Pentecost and St John the Baptist have only such references
and no row.

**Songs named together.** Seven lines of the register name two to four songs that begin alike, by their pages:
"Der HErr ist mein getreuer 305. 310" on Misericordias is Becker's *Der Herr ist mein getreuer Hirt, dem ich mich ganz
vertraue* and Meuslin's *Der Herr ist mein getreuer Hirt, hält mich in seiner Hute*, and "Wohl dem, der 318. 332. 419.
427" at weddings four songs. Each such song is a row of its own, its first line as the first register gives it
(noted). The first register also corrects three misprinted pages (*Durch Adams Fall* 189 for 198, *Wie schön leuchtet*
245 for 243, *Der Tod hat zwar verschlungen* 126 for 120; noted) and tells which song a short line means: "Nun freut
euch 201" on Ascension Day is *Nun freut euch, lieben Christen gmein*, in the part on justification, not the Ascension
hymn *Nun freut euch, Gottes Kinder all* (p. 131), and "Solt ich meinen GOtt 475" is "... nicht singen".

`merge_hymnals.py` loads 246 rows on 75 days (`hymn_tables/Dresden_1726_Register.csv`), as the witness `Dresden
hymnal (1726)`, with sources such as `Dresden hymnal (1726) (via its second register, of the songs that may be sung on
each Sunday and feast; item 1, p. 3, PDF p. 657)`.

**Names.** 66 rows are named by the lexicon, 86 by the Lutheran Hymn Index's row (four of them probably), 42 by another
list's spelling, 9 by a fuller form of the first line (*Herr, aller Weisheit Quell und Grund*, Gerhardt's *Was Gott
gefällt, mein frommes Kind*), and 43 keep their own first line, with a literal English gloss.

**What it shows.** Its 246 rows give 182 hymns, 138 of them another witness's. On 120 of its 246 hymn-and-day pairs
another witness gives the same hymn on the same day: the Leipzig hymnal (1767) most often (85), then the Meiningen
hymnal (35), Crüger and the Gotha hymnal (28 each), the Lauban hymnal (27) and the Marburg hymnal of 1750 (24). *Jesu,
der du meine Seele* (4 rows) is the commonest. 104 of its hymns have an English title. Like the other registers of its
kind it offers songs that "können gesungen werden", not a hymn of the day.

**Appendix 8.A.** It is an old German witness, but it was loaded after the appendix was frozen. It is in `LATER` in
`appendix_8a.py` and is not counted.

#### The Nürnberg hymnal (1713)

*Singender Mund eines glaubigen Christen, Das ist: Vollständiges Gesang-Buch* (Nürnberg: Endter, 1713) is in the
Staats- und Stadtbibliothek Augsburg (Th Lt E 421; VD18 1052763X-003), digitized by the Bayerische Staatsbibliothek
(MDZ bsb11288840). Before its songs it prints an "Anweisung / Wie die Mit denen Sonn- und Fest-Täglichen Evangelien
übereinstimmende Lieder vor- und nach jeder Predigt sowol in der Kirch als zu Haus abgesungen werden können" (canvases
13-24): two or three songs for each Sunday and feast, by first line and the book's page, to be sung before and after
the sermon, in church or at home; it does not say which is sung where. After the Sundays come "die Fest und Apostel
Täge", from St Andrew to SS Simon and Jude, with the second days of Christmas ("oder am Tag Stephani"), Easter and
Pentecost in their places in the calendar; so the second day of Easter has three songs there, where its place among the
Sundays only refers to the Easter songs (noted). There is no St Michael.

**Parts of the book.** A reference to a part ("Die Advents-Gesänge 30 ec.", and the following) is in the note of the
day's rows; Good Friday, Easter, the Purification and the Annunciation have only such references and no row.

**Reading.** The scan's OCR sets the page numbers apart from their lines; its word boxes were put back into the printed
lines, and every doubtful reading was checked on the page images. Two songs that begin "Was GOtt thut" are told apart
by the register itself ("Was GOtt thut ec. es bleibt", p. 335, and "... kein einig", p. 389).

`merge_hymnals.py` loads 216 rows on 76 days (`hymn_tables/Nuernberg_1713_Anweisung.csv`), as the witness `Nürnberg
hymnal (1713)`, with sources such as `Nürnberg hymnal (1713) (via its instruction on the songs to be sung before and
after the sermon on each Sunday and feast; item 1, p. 222, PDF p. 13)`.

**Names.** 89 rows are named by the lexicon, 74 by the Lutheran Hymn Index's row, 4 by another list's spelling, 5 by a
fuller form of the first line, and 44 keep their own first line, with a literal English gloss.

**What it shows.** Its 216 rows give 124 hymns, 97 of them another witness's. On 134 of its 216 hymn-and-day pairs
another witness gives the same hymn on the same day: the Altdorf hymnal (1752) most often (90; below), then the
Meiningen hymnal (56), the Gotha hymnal (37), the Leipzig hymnal (1767, 33), the Marburg hymnal of 1750 (31) and Crüger
(27). *Jesu, der du meine Seele* and *Herr Christ, der einig Gotts Sohn* (6 rows each) are the commonest. 79 of its
hymns have an English title.

**Appendix 8.A.** It is an old German witness, but it was loaded after the appendix was frozen. It is in `LATER` in
`appendix_8a.py` and is not counted.

#### The Altdorf hymnal (1752)

*Altdorffische neu-eingerichtete Lieder-Tafel oder vollständiges Gesang-Buch* (Altdorf: Meyer, 1752), the hymnal of
Nürnberg's university town, is in the Staats- und Stadtbibliothek Augsburg (VD18 1243938X-001; MDZ bsb11288825). Its
"Register / über die Sonn- und Fest-Tage des gantzen Jahrs" (canvases 25-29) names two or three songs for each Sunday
from the 3rd in Advent to the 27th after Trinity, and for St Andrew, St Thomas and St Matthias, by first line and the
book's page, some with "seq." (and the following; noted). The great feasts and the other saints' days only refer to
parts of the book ("Besiehe die Apostel-Lieder pag. 66"), and have no row; nor have the 1st and 2nd Sundays in Advent,
Estomihi and Ash Wednesday. It is read and named as the Nürnberg list is.

`merge_hymnals.py` loads 145 rows on 54 days (`hymn_tables/Altdorf_1752_Register.csv`), as the witness `Altdorf
hymnal (1752)`, with sources such as `Altdorf hymnal (1752) (via its register of the Sundays and feasts; item 1, p. 64,
PDF p. 25)`.

**Names.** 57 rows are named by the lexicon, 51 by the Lutheran Hymn Index's row, 6 by another list's spelling, 2 by a
fuller form of the first line, and 29 keep their own first line, with a literal English gloss.

**What it shows.** Its 145 rows give 100 hymns, 83 of them another witness's. On 105 of its 145 hymn-and-day pairs
another witness gives the same hymn on the same day, the Nürnberg hymnal (1713) on 90 of them: much of the register is
the Nürnberg one's, the same songs on the same Sundays. Then come the Meiningen hymnal (37), the Gotha hymnal (30), the
Leipzig hymnal (1767, 25), the Marburg hymnal of 1750 (23) and Crüger (22). *Herr Christ, der einig Gotts Sohn* and
*Von Gott will ich nicht lassen* (5 rows each) are the commonest. 68 of its hymns have an English title.

**Appendix 8.A.** It is an old German witness, but it was loaded after the appendix was frozen. It is in `LATER` in
`appendix_8a.py` and is not counted.

#### The Weißenfels hymnal (1750)

*Weißenfelsisches Gesang-Buch* (Weißenfels: Richter, 1750), with a preface by Ernst Gottfried Brehme, is in the Staats-
und Stadtbibliothek Augsburg (Th Lt E 115; VD18 12439355-001), digitized by the Bayerische Staatsbibliothek (MDZ
bsb11288531). The book is numbered by columns, two to a page (1504 of them). After its alphabetical register it prints
a "Register derer Lieder über die Sonn- und Festtagsevangelia" and a "Register der Gesänge auf die Aposteltage"
(canvases 791-812). For each Sunday and feast from Advent to the 27th Sunday after Trinity, with the three days of
Christmas, Easter and Pentecost, the Purification, the Annunciation, the Visitation, St John the Baptist and St
Michael, then ten apostles' days and the Reformation feast, it gives the day's Gospel, names parts of the book ("Vom
Gebet, Creutz und Trostlieder 705. 879. 979"), and then, "Insonderh." (in particular), three to five songs, by first
line and column.

**Two early services.** "An diesem Sonntage wird nach hiesiger Gewohnheit früh allezeit das Fest der Taufe Christi
gefeyert": Weißenfels kept the Baptism of Christ at the early service of the Sunday after New Year, and the register
gives its songs; on Palm Sunday "wird allhier frühe vom heiligen Abendmahle gehandelt", with songs of the Lord's Supper.
Both are rows of their Sunday, with a note.

**Parts of the book.** The register's lines before "Insonderh." are parts of the book; their words are in the note of
the day's rows. Every day has songs.

**Reading.** The scan's OCR keeps the register's single column well; every doubtful reading was checked on the page
images. One line names "Der Herr ist mein getreuer Hirt" with two columns (Trinity 3): the two songs that begin so,
Meuslin's (col. 546, "..., hält") and Cornelius Becker's (col. 547, "..., dem"), each a row. Three columns are misprints
that the book's alphabetical register corrects (noted): "Wo Gott der Herr nicht bey uns hält" on Epiphany 5 (col. 421
for 412), "Wir liegen hier zu deinen Füßen" on Trinity 3 (col. 218, inside an Easter song, for 496), and "Kommt her zu
mir, spricht Gottes" on Trinity 13 (col. 1265, where the song of hell "Kommt her, ihr Menschenkinder" begins, for 1047;
Christ's call to follow him suits the Gospel of the Samaritan better).

`merge_hymnals.py` loads 340 rows on 85 days (`hymn_tables/Weissenfels_1750_Register.csv`), as the witness `Weißenfels
hymnal (1750)`, with sources such as `Weißenfels hymnal (1750) (via its registers of the songs on the Gospels of the
Sundays and feasts, and for the apostles' days; item 1, col. 15, PDF p. 792)` ("col." for this book's columns).

**Names.** 163 rows are named by the lexicon, 89 by the Lutheran Hymn Index's row, 9 by another list's spelling, 3 by a
fuller form of the first line, and 76 keep their own first line, with a literal English gloss. *So wahr ich lebe,
spricht dein Gott* is Heermann's hymn (the index's row, not the lexicon's older song).

**What it shows.** Its 340 rows give 192 hymns, 135 of them another witness's. On 204 of its 340 hymn-and-day pairs
another witness gives the same hymn on the same day: the Meiningen hymnal most often (103), then the Gotha hymnal (85),
the Marburg hymnal of 1750 (49), Crüger and Vopelius (47 each) and the Lüneburg hymnal (45). *Nun freut euch, lieben
Christen gmein* (12 rows) and *Kommt her zu mir, spricht Gottes Sohn* (10) are the commonest. 120 of its hymns have an
English title.

**Appendix 8.A.** It is an old German witness, but it was loaded after the appendix was frozen. It is in `LATER` in
`appendix_8a.py` and is not counted.

#### The Greiz hymnal (1766)

*Geistreiches Greizisches vermehrtes Gesang-Buch* (Greiz: Sieghart, 1766) is in the Staats- und Stadtbibliothek
Augsburg (Th Lt E 140; VD18 11980850-005; MDZ bsb11288561). Its second register, "Das II. Register derer Lieder, so mit
denen Sonn- und Festtags-Evangelien überein stimmen" (canvases 954-959, in two columns), names parts of the book and one
to six songs for each Sunday and feast from Advent to the 27th Sunday after Trinity, with the Purification, the
Annunciation, St John the Baptist, the Visitation and St Michael, by first line and the book's page. The numbers are
pages, though the book also numbers its songs: p. 348 carries song no. 319, in the part "Vom Christl. Leben und
Wandel" that the register puts at 331.

**Parts of the book.** A reference to a part ("Vom Creuz und Leiden 476") is in the note of the day's rows; New Year,
Pentecost and the 26th and 27th Sundays after Trinity have only such references and no row. Palm Sunday refers to two
other days' lists ("Die Lieder am 1. S. des Adv. und am Sonnt. Quinqua."): their songs are its rows, once each (noted).

**Reading.** The OCR runs the two columns together; split at the gutter, it was read column by column and every
doubtful reading checked on the page images. The first lines that the register leaves unclear were read in the book
itself: its "Befiehl dem Herren deine" (p. 525) is Andreas Kritzelmann's "Befiehl dem HErren deine Wege, betrübtes
Herz!", not Gerhardt's *Befiehl du deine Wege*, and its "Ach wachet, wachet auf" (p. 378) is "Ach! wachet, wachet auf!
es sind die lezten Zeiten", not *Wachet auf, ruft uns die Stimme* (both noted). On Trinity 11 the register prints p.
364 for "Es spricht der Unweisen", the page of "Zweyerley bitt ich von dir"; it gives p. 164 on the song's other days
(corrected, noted).

`merge_hymnals.py` loads 214 rows on 64 days (`hymn_tables/Greiz_1766_Register.csv`), as the witness `Greiz hymnal
(1766)`, with sources such as `Greiz hymnal (1766) (via its second register, of the songs that agree with the Gospels of
the Sundays and feasts; item 1, p. 32, PDF p. 954)`.

**Names.** 125 rows are named by the lexicon, 56 by the Lutheran Hymn Index's row, 15 by another list's spelling, 17 by
a fuller form of the first line, and one keeps its own first line, with a literal English gloss.

**What it shows.** Its 214 rows give 110 hymns, 92 of them another witness's. On 145 of its 214 hymn-and-day pairs
another witness gives the same hymn on the same day: the Meiningen hymnal most often (90), then the Gotha hymnal (81),
the Marburg hymnal of 1750 (48), the Weißenfels hymnal (44), the Darmstadt Cantional (40) and Vopelius (37). *Nun freut
euch, lieben Christen gmein* (9 rows) and *Herr Christ, der einig Gotts Sohn* (8) are the commonest. 80 of its hymns
have an English title.

**Appendix 8.A.** It is an old German witness, but it was loaded after the appendix was frozen. It is in `LATER` in
`appendix_8a.py` and is not counted.

#### The Gera hymnal (1725)

*Geist-reiches neu-vermehrtes Gerauisches Gesang-Buch* (Gera: Gottfried Winter, 1725), compiled by Johann Avenarius,
superintendent of the counts Reuss of the younger line, is in the Bayerische Staatsbibliothek (Liturg. 27; VD18
14387484-001; MDZ bsb10589565, whose catalogue reads the title "Berauisches"). After the register of its chapters it
prints a "Register derer Lieder, welche sich auf die Sonn- und Fest-Tags-Evangelia und Episteln schicken" (canvases
748-752, in two columns): for each Sunday and feast from Advent to the 24th Sunday after Trinity, with the three days
of Christmas, the Purification, the Annunciation, the Visitation, St John the Baptist and St Michael, then "Auf die
Apostel-Tage", ten apostles' days and the dedication of the church ("Am Tage der Kirchweyh"), one to four songs by first
line and the book's page. Several are songs of the book's part "Besondere Sonn- und Fest-Tags Lieder, so auf die
verordneten Evangelia und Episteln gerichtet" (p. 646 ff.), some of them songs that the Wagner hymnal of 1697 also has.

**Parts of the book.** The register sets parts of the book among the songs ("Die Advents-Lieder 79"); they are in the
note of the day's rows. New Year, Maundy Thursday and St John the Baptist have only such references and no row, nor
have the 25th to 27th Sundays after Trinity, for which "können die Lieder gesungen werden" of death, of the
resurrection of the dead, of the last judgment, of heaven and of hell. The lists for Easter and Pentecost are for
their holy days ("Auf die heiligen Oster-Feyer-Tage", "Auf die H. Pfingst-Tage"; noted).

**Reading.** The OCR of the two small columns is poor; the register was read on the page images. Two pages are
misprints that the book's alphabetical register corrects (noted): "Verzage nicht du Häufflein" on the second day of
Christmas (p. 406, the page of "Wohl mir JEsus meine", for 466) and "Es ist das Heyl uns komm." on Trinity 18 (p. 291,
the page of "Vater unser im Himmelreich", for 358).

`merge_hymnals.py` loads 156 rows on 75 days (`hymn_tables/Gera_1725_Register.csv`), as the witness `Gera hymnal
(1725)`, with sources such as `Gera hymnal (1725) (via its register of the songs that suit the Gospels and Epistles of
the Sundays and feasts; item 1, p. 649, PDF p. 748)`.

**Names.** 93 rows are named by the lexicon, 33 by the Lutheran Hymn Index's row, 15 by another list's spelling (among
them Wagner's spellings of the songs the two books share), and 15 keep their own first line, with a literal English
gloss.

**What it shows.** Its 156 rows give 96 hymns, 89 of them another witness's. On 126 of its 156 hymn-and-day pairs
another witness gives the same hymn on the same day: the Meiningen hymnal most often (71), then the Gotha hymnal (46),
the Marburg hymnal of 1750 (44), the Greiz hymnal (35), the Weißenfels hymnal (34) and the Leipzig hymnal (1767, 31).
*Nun freut euch, lieben Christen gmein*, *Wie schön leuchtet der Morgenstern* and *Kommt her zu mir, spricht Gottes
Sohn* (6 rows each) are the commonest. 65 of its hymns have an English title.

**Appendix 8.A.** It is an old German witness, but it was loaded after the appendix was frozen. It is in `LATER` in
`appendix_8a.py` and is not counted.

#### The Nördlingen hymnal (1746)

*Nördlingisches Gesang-Buch: oder: Singendes Haus- und Kirchen-Paradieß* ([Nördlingen]: Weysenhaus, 1746), first
compiled by Daniel Haack (1628-1702) and here in its seventeenth edition, is in the Bayerische Staatsbibliothek (Liturg.
505 g; VD18 14825465-001; MDZ bsb10590304). Its "Register derer Gesänge, so mit den Sonn- Fest- und Feyrtäglichen
Evangelien und Episteln übereinkommen" (canvases 12-46) names, for each Sunday from Advent to the 26th Sunday after
Trinity, songs on the Gospel and songs on the Epistle, about seven of each (at most fourteen), by first line and the
book's page. The feasts and apostles' days and the second and third days of Christmas, Easter and Pentecost follow the
Sundays, each with a list on the Gospel only.

**Parts of the book.** The register names parts of the book among the songs ("Oster-Ges. 145"); they are in the note of
the day's rows, and Easter Day, which has only such references, has no row. A list that refers to another ("Wie an dem
12. Sonntag", "Wie auch die Ges. am 7. Sontag", or an Epistle list that refers to the day's Gospel) has that list's
songs, once each (noted).

**Reading.** Read from the scan's OCR and checked on the page images; pages lost at the edge of the scan or misread were
taken from the song's other entries and from the book's alphabetical register. Five pages are the register's misprints,
corrected from its other entries and the alphabetical register (noted): on Trinity 17, for instance, it gives "GOtt Lob
der Ruhe-Tag" p. 254, the page of "Nun sieh, wie fein und lieblich", for 264. "Ach! wachet auf, ihr faule" (p. 548), as
both registers begin it, is probably *Wachet auf, ihr faulen Christen* (named so as probable, noted), and "Kommt und
laßt uns" is the book's "Kommt, und laßt euch JEsum lehren" (p. 445; noted).

`merge_hymnals.py` loads 910 rows on 77 days (`hymn_tables/Noerdlingen_1746_Register.csv`), as the witness `Nördlingen
hymnal (1746)`, with sources such as `Nördlingen hymnal (1746) (via its register of the songs that agree with the
Gospels and Epistles of the Sundays, feasts and holy days; item 1, Gospel, p. 1, PDF p. 12)`.

**Names.** 354 rows are named by the lexicon, 305 by the Lutheran Hymn Index's row, 87 by another list's spelling, 35 by
a fuller form of the first line, and 129 keep their own first line, with a literal English gloss.

**What it shows.** Its 910 rows give 247 hymns, 209 of them another witness's. On 586 of its 875 hymn-and-day pairs
another witness gives the same hymn on the same day: the Hildburghausen hymnal most often (334), then the Meiningen
hymnal (187), the Striegau hymnal (164), the Nürnberg hymnal of 1778 (139), the Schweinfurt hymnal (136) and the Marburg
hymnal of 1750 (130). *Herr Christ, der einig Gotts Sohn* (25 rows) and *Ich ruf zu dir, Herr Jesu Christ* (22) are the
commonest. 145 of its hymns have an English title.

**Appendix 8.A.** It is an old German witness, but it was loaded after the appendix was frozen. It is in `LATER` in
`appendix_8a.py` and is not counted.

#### The Hildburghausen hymnal (1761)

*Hildburghäusisches Gesang-Buch: oder Sammlung alter und neuer geistreicher Lieder* (Hildburghausen: Hanisch, 1761),
edited by Siegmund Basch with a preface "von der Stimme des Herzens im Singen", is in the Bayerische Staatsbibliothek
(Liturg. 1363 t; VD18 14706776-001; MDZ bsb10592163). Its "Register über die Gesänge, so mit den Sonn- und
Fest-Tags-Evangelien und Episteln übereinkommen" and its "Fest- und Aposteltags-Register" (canvases 18-36, in two
columns) name, for each Sunday from Advent to the 27th Sunday after Trinity and for the great feasts, hymns on the
Gospel and hymns on the Epistle, about ten of each (at most thirty), and for the apostles' and Marian days, St John the
Evangelist, the church dedication, the Reformation feast and the harvest festival, most of them on the Gospel alone. The
register cites the hymns by their first words and the book's hymn number ("no." of these rows), not by page.

**Parts of the book.** A part of the book ("Die Lieder von der Busse 347. sq.") is in the note of the day's rows; St
Mary Magdalene has only such a reference and no row. A list that refers to another day's ("Die Lieder vom 1. Sonntag des
Advents und Esto Mihi", "Die Lieder des Evang. und Epist. am 12. Sonntag nach Trinit.") has that list's hymns (noted); a
reference that names a Sunday but not its Gospel or Epistle ("Die Lieder am 25. u. 26. Sonntag nach Trinitatis") is
taken as the list under which it stands (noted).

**Reading.** The OCR runs the two columns together; split at the gutter, it was read column by column and checked on the
page images, and one line it lost ("Wachet auf, ihr faulen", no. 633) was read on the image. Where the register's first
words would fit two hymns, the note gives the words after from the book's alphabetical register ("Register nach der Zahl
der Lieder", canvases 726-746). Six numbers are the register's misprints, corrected from the alphabetical register and
its other entries (noted): on Easter Day, for instance, it gives "JEsus ist das schönste Licht" no. 342, the number of
"Mein Vater, zeuge mich", for 432.

`merge_hymnals.py` loads 1,664 rows on 88 days (`hymn_tables/Hildburghausen_1761_Register.csv`), as the witness
`Hildburghausen hymnal (1761)`, with sources such as `Hildburghausen hymnal (1761) (via its registers of the hymns that
agree with the Gospels and Epistles of the Sundays and feasts, and of the feasts and apostles' days; item 1, Gospel, no.
619, PDF p. 18)`.

**Names.** 546 rows are named by the lexicon, 540 by the Lutheran Hymn Index's row, 141 by another list's spelling, 42
by a fuller form of the first line, and 395 keep their own first words, with a literal English gloss.

**What it shows.** Its 1,664 rows give 433 hymns, 292 of them another witness's. On 785 of its 1,599 hymn-and-day pairs
another witness gives the same hymn on the same day: the Nördlingen hymnal most often (334), then the Meiningen hymnal
(294), the Striegau hymnal (234), the Schweinfurt hymnal (216), the Schleusingen hymnal (180) and the Gotha hymnal
(153). *Ich ruf zu dir, Herr Jesu Christ* (31 rows) and *Nun freut euch, lieben Christen gmein* (25) are the commonest.
213 of its hymns have an English title.

**Appendix 8.A.** It is an old German witness, but it was loaded after the appendix was frozen. It is in `LATER` in
`appendix_8a.py` and is not counted.

#### The Schweinfurt hymnal (1717)

*Seelen-erquickendes Harpffen-Spiel: das ist: Schweinfurthisches neu-aufgelegtes Gesangbuch* (Schweinfurt: Morich, 1717)
is in the Bayerische Staatsbibliothek (Liturg. 1366 y; VD18 14707632-001; MDZ bsb10592299). Its "andere Register auf die
Sonn- und Fest-Tage" (canvases 15-40) names, for the Epistle and the Gospel of each Sunday and feast from Advent to the
27th Sunday after Trinity, with the apostles' and Marian days and the church dedication, the parts of the book ("Titel")
that suit it and songs by first line and the book's page: one to five on the Epistle and, more of them, one to thirteen
on the Gospel.

**Parts of the book.** The parts ("Suche den 17. Tit. vom Wort GOttes, 299") are in the note of the day's rows. Advent
1, Christmas Day, Easter Day and Tuesday and Pentecost have only such references and no row. Where the register singles
out a song of a part it names ("sonderlich"), the row notes it. A day that refers to another's list ("Die Lieder am
vorhergehenden 25. Trinit", "Suche den vorigen Sonntag") has that list's songs (noted).

**Reading.** Read from the scan's OCR without the gutter and checked on the page images, against the book's first
register (its parts) and its alphabetical register ("Das dritte Register", canvases 41-63). Five pages are the
register's misprints (noted): on Trinity 9 it gives "Ach GOtt, vom Himmel sieh darein" p. 390, the page of "JEsu, der Du
meine Seele", for 300; on Trinity 21 it gives "Ich hab mein Sach GOtt heimgestellt" p. 283, where the alphabetical
register has two songs of that first line, on pp. 883 and 573, and the row takes p. 883, which differs by one figure.
"Kommt und laßt uns JEsum lehren" is the book's "Kommt, und laßt euch JEsum lehren" (noted).

`merge_hymnals.py` loads 628 rows on 79 days (`hymn_tables/Schweinfurt_1717_Register.csv`), as the witness `Schweinfurt
hymnal (1717)`, with sources such as `Schweinfurt hymnal (1717) (via its second register, on the Sundays and feasts;
item 1, Epistle, p. 275, PDF p. 15)`.

**Names.** 350 rows are named by the lexicon, 142 by the Lutheran Hymn Index's row, 46 by another list's spelling, 9 by
a fuller form of the first line, and 81 keep their own first line, with a literal English gloss.

**What it shows.** Its 628 rows give 191 hymns, 163 of them another witness's. On 395 of its 610 hymn-and-day pairs
another witness gives the same hymn on the same day: the Hildburghausen hymnal most often (216), then the Meiningen
hymnal (211), the Striegau hymnal (138), the Nördlingen hymnal (136), the Schleusingen hymnal (126) and the Gotha hymnal
(121). *Herr Christ, der einig Gotts Sohn* (23 rows) and *Allein zu dir, Herr Jesu Christ* (17) are the commonest. 121
of its hymns have an English title.

**Appendix 8.A.** It is an old German witness, but it was loaded after the appendix was frozen. It is in `LATER` in
`appendix_8a.py` and is not counted.

#### The Frankfurt am Main hymnal (1748)

*Franckfurtisches Kirchen-Gesang-Buch von 500 alten und neuen bewährten geistlichen Gesängen* (Frankfurt am Main: Möller
and others, 1748), chosen from the city's complete hymnal for use in church, is in the Staats- und Stadtbibliothek
Augsburg (Th Lt E 309; VD18 12459089-001; MDZ bsb11288738). Its "Register derer Gesänge, Wie sie sich Zu denen Sonn- und
Fest-Tags-Evangelien schicken" (canvases 54-68) names six songs on the Gospel of each Sunday and feast, by the book's
number ("Num.") and page ("Blat."); the rows give both, and their sources cite the number. One list a day, on the
Gospel, so the rows have no reading, as the Gotha hymnal's have none.

**Parts of the book.** The great feasts (Advent 1, Christmas, Epiphany, Easter, the Ascension, Pentecost and Trinity)
and the 26th Sunday after Trinity refer only to parts of the book ("Die Advents-Gesänge siehe p. 14. biß 36.") and have
no row. A day that refers to another day's songs ("Siehe die Gesänge am XIII. Sonntage nach Trinitatis") has them
(noted).

**Reading.** Read from the scan's OCR and checked on the page images; numbers and pages were checked against the book's
register by rubrics (canvases 21-47). Nine numbers or pages are the register's misprints, corrected from its other
entries and the register by rubrics (noted): on Lätare, for instance, it gives "Warum betrübst du dich mein" and "Warum
solt ich mich dann grämen" nos. 410 and 411 for 409 and 410, and the days that refer to Lätare's list carry the
correction too.

`merge_hymnals.py` loads 335 rows on 56 days (`hymn_tables/Frankfurt_1748_Register.csv`), as the witness `Frankfurt am
Main hymnal (1748)`, with sources such as `Frankfurt am Main hymnal (1748) (via its register of the songs that suit the
Gospels of the Sundays and feasts; item 1, no. 385, PDF p. 54)`.

**Names.** 107 rows are named by the lexicon, 116 by the Lutheran Hymn Index's row, 41 by another list's spelling, 6 by
a fuller form of the first line, and 65 keep their own first line, with a literal English gloss.

**What it shows.** Its 335 rows give 186 hymns, 143 of them another witness's. On 190 of its 335 hymn-and-day pairs
another witness gives the same hymn on the same day: the Hildburghausen hymnal most often (91), then the Nördlingen
hymnal (69), the Striegau hymnal (65), the Meiningen hymnal (62), the Schweinfurt hymnal (58) and the Marburg hymnal of
1750 (47). *Befiehl du deine Wege* and *Durch Adams Fall ist ganz verderbt* (7 rows each) are the commonest. 105 of its
hymns have an English title.

**Appendix 8.A.** It is an old German witness, but it was loaded after the appendix was frozen. It is in `LATER` in
`appendix_8a.py` and is not counted.

#### The Schleusingen hymnal (1768)

*Geistliche Herzens-Music oder vermehrtes Schleusingisches Gesang-Buch* (Schleusingen: Müller, 1768), with 725 psalms
and songs and the church collects, is in the Staats- und Stadtbibliothek Augsburg (Th Lt E 281; VD18 12439614-001; MDZ
bsb11288705). Its "Sonn- und Festtags-Register" (canvases 13-30) names, under the Gospel and the Epistle of each Sunday
and feast from Advent to the 24th Sunday after Trinity, with the apostles' and Marian days, parts of the book, one to
six songs by first line and page, and single stanzas ("Vers."), also by first line and page.

**Parts of the book.** The parts ("Von der Rechtfertigung 210") are in the note of the day's rows. Epiphany 3 and SS
Simon and Jude have only parts and no row, as have the 25th to 27th Sundays after Trinity, on which "können sowohl bey
denen Evangelien als Episteln die Lieder gesungen werden von Krankheit, Tod, Sterben ..." (p. 553 ff.). Easter and
Pentecost have one list for their holy days (noted), and Maundy Thursday and Good Friday one list each, not divided by
Gospel and Epistle. An Epistle list that refers to the Gospel's ("Wie beym Evangelio") has its songs (noted).

**Stanzas.** A stanza is a row named as the hymn it belongs to, with the note 'A single stanza of "..."' (42 rows): the
hymn was found from the stanza's page in the body of the book.

**Reading.** Read from the scan's OCR and checked on the page images; pages lost or misread were taken from the song's
other entries and the book's alphabetical register ("Register derer Lieder, auf die Zahl der Blätter gerichtet",
canvases 701-719). Thirteen pages are the register's misprints, corrected from it (noted): on Trinity 1, for instance,
it gives "Allein zu dir HErr JEsu Christ" p. 320, the page of "Weltlich Ehr und zeitlich Gut", for 192.

`merge_hymnals.py` loads 354 rows on 76 days (`hymn_tables/Schleusingen_1768_Register.csv`), as the witness
`Schleusingen hymnal (1768)`, with sources such as `Schleusingen hymnal (1768) (via its register of the Sundays and
feasts; item 1, Gospel, p. 214, PDF p. 13)`.

**Names.** 288 rows are named by the lexicon, 32 by the Lutheran Hymn Index's row, 13 by another list's spelling, 3 by a
fuller form of the first line, and 18 keep their own first line, with a literal English gloss.

**What it shows.** Its 354 rows give 108 hymns, 99 of them another witness's. On 301 of its 327 hymn-and-day pairs
another witness gives the same hymn on the same day: the Meiningen hymnal most often (244), then the Hildburghausen
hymnal (180), the Schweinfurt hymnal (126), the Gotha hymnal (94), the Marburg hymnal of 1750 (89) and the Nördlingen
hymnal (87). *Ich ruf zu dir, Herr Jesu Christ* (22 rows) and *Herr Christ, der einig Gotts Sohn* (21) are the
commonest. 77 of its hymns have an English title.

**Appendix 8.A.** It is an old German witness, but it was loaded after the appendix was frozen. It is in `LATER` in
`appendix_8a.py` and is not counted.

#### The Striegau hymnal (1749)

*Herzens-Music oder Schlesisches Gesang-Buch* (Striegau, 1749), a Silesian hymnal, is in the Bayerische Staatsbibliothek
(Liturg. 575; VD18 14480522-001; MDZ bsb10590512). Its "Register der Gesänge, welche an den Sonn- und Fest-Tagen füglich
können gesungen werden" (canvases 1059-1077) gives one list for each Sunday and feast, not divided by Gospel and
Epistle, from Advent to the 27th Sunday after Trinity, with the feasts and apostles' days in the order of the year: one
to 22 songs (about eight) by first line and the book's page, two of which may share a page.

**Parts of the book.** The parts the register names ("Die Lieder von der H. Dreyfaltigkeit 10") are in the note of the
day's rows; Good Friday, which names only the Passion songs and those of Christ's burial, has no row. Advent 4 adds
"Auch die Lieder, am 1. Advents-Sonntage", whose songs are its rows (noted).

**Reading.** Read from the scan's OCR and checked on the page images; pages lost or misread were taken from the song's
other entries and the book's alphabetical register (canvases 1078-1104). Four pages are the register's misprints,
corrected from the alphabetical register (noted): on Trinity 7, for instance, it gives "Lobet den HErren, denn er ist"
p. 716, the page of "Lobet GOtt unsern HErren", for 187. Where the register prints first lines too short to tell two
hymns apart, they were read in the book itself (noted): its "Lieber GOtt wenn werd ich sterben" is the hymn on p. 635,
"Liebster GOtt, wenn werd ich sterben"; its "Der HErr hat alles wohl gemacht" is p. 699's, which goes on "das zeigt des
Himmels Pracht"; and of the three hymns "Der HErr ist mein getreuer Hirt" on pp. 66-67, the register's p. 66 is the
lexicon's, which it gives once in full ("..., hält"), and its p. 67 is Cornelius Becker's "..., dem ich mich ganz
vertraue", which keeps its own first line.

`merge_hymnals.py` loads 646 rows on 83 days (`hymn_tables/Striegau_1749_Register.csv`), as the witness `Striegau hymnal
(1749)`, with sources such as `Striegau hymnal (1749) (via its register of the songs that may fitly be sung on the
Sundays and feasts; item 1, p. 323, PDF p. 1059)`.

**Names.** 359 rows are named by the lexicon, 164 by the Lutheran Hymn Index's row, 45 by another list's spelling, 14 by
a fuller form of the first line, and 64 keep their own first line, with a literal English gloss.

**What it shows.** Its 646 rows give 209 hymns, 181 of them another witness's. On 427 of its 646 hymn-and-day pairs
another witness gives the same hymn on the same day: the Hildburghausen hymnal most often (234), then the Meiningen
hymnal (184), the Nördlingen hymnal (164), the Gotha hymnal (141), the Schweinfurt hymnal (138) and the Marburg hymnal
of 1750 (119). *Ich ruf zu dir, Herr Jesu Christ* (19 rows) and *Nun freut euch, lieben Christen gmein* (16) are the
commonest. 136 of its hymns have an English title.

**Appendix 8.A.** It is an old German witness, but it was loaded after the appendix was frozen. It is in `LATER` in
`appendix_8a.py` and is not counted.

#### The Nürnberg hymnal (1778)

*Nürnbergisches allgemeines Gesang-Buch zum öffentlichen und Privat-Gottesdienst in der Stadt und auf dem Lande*
(Nürnberg: Endter, 1778), compiled "auf Oberherrlichen Befehl" (the library's record names Andreas Rehberger as its
probable editor), is in the Bayerische Staatsbibliothek (Liturg. 1365 i; VD18 14825473-001; MDZ bsb10592239); its
reprint of 1784 (MDZ bsb00069242) has the same register. The "Register der Gesänge, so auf die Sonn- und Fest-Täge ...
mit den Haupt-Lehren der Evangelien und Episteln übereinstimmend, können gebraucht werden" (canvases 573-594) names, for
each Sunday and feast from Advent to the 27th Sunday after Trinity, with Ash Wednesday, Maundy Thursday, Good Friday and
the apostles' and Marian days, two to nine songs on the Gospel and three to five on the Epistle, by first line and the
book's page. Many are songs new to the hymnals of the century.

**Parts of the book.** Easter Day and Pentecost refer only to the book's Easter and Pentecost songs ("Siehe die
Oster-Lieder p. 163. bis 175.") and have no row; other references to parts are in the note of the day's rows ("Die
Neujahr-Lieder stehen von p. 78. bis 89. Sonst sind vielleicht auch folgende Lieder dem Evangelio gemäß"). On Palm
Sunday it adds songs "Da oft vom Heil. Abendmahl geprediget wird", which have no reading (noted).

**Reading.** Read from the scan's OCR and checked on the page images. Two pages are the register's misprints, corrected
from its other entries and the book's alphabetical register (noted): on Trinity 18 it gives "Ach bleib bey uns, HErr
JEsu Christ" p. 378 for 278, and on the third day of Christmas "HErr, aller Weißheit Quell und" p. 378 for 372.

`merge_hymnals.py` loads 526 rows on 79 days (`hymn_tables/Nuernberg_1778_Register.csv`), as the witness `Nürnberg
hymnal (1778)`, with sources such as `Nürnberg hymnal (1778) (via its register of the songs that agree with the chief
teachings of the Gospels and Epistles of the Sundays and feasts; item 1, Gospel, p. 52, PDF p. 573)`.

**Names.** 128 rows are named by the lexicon, 189 by the Lutheran Hymn Index's row, 45 by another list's spelling, 6 by
a fuller form of the first line, and 158 keep their own first line, with a literal English gloss.

**What it shows.** Its 526 rows give 269 hymns, 195 of them another witness's. On 250 of its 526 hymn-and-day pairs
another witness gives the same hymn on the same day: the Nördlingen hymnal most often (139), then the Hildburghausen
hymnal (94), the Nürnberg hymnal of 1713 (88), the Meiningen hymnal (56), the Schweinfurt hymnal (54) and the Striegau
hymnal (51). Rist's "JEsu, der du meine Seele" (8 rows), "O treuer Heiland, JEsu Christ" and *Nun lob, mein Seel, den
Herren* (7 each) are the commonest. 136 of its hymns have an English title.

**Appendix 8.A.** It is an old German witness, but it was loaded after the appendix was frozen. It is in `LATER` in
`appendix_8a.py` and is not counted.

#### The Freylinghausen hymnal (1705)

Johann Anastasius Freylinghausen's *Geist-reiches Gesang-Buch, Den Kern Alter und Neuer Lieder ... in sich haltend*
(Halle: Waysenhaus, 1705), the hymnal of Halle Pietism, is in the Bayerische Staatsbibliothek (Liturg. 1374 o; VD18
14660121-001; MDZ bsb10592575). Its "II. Register Der Gesänge / so mit den Sonn- und Feyertags Evangelien und Episteln
übereinkommen" (canvases 1220-1257) names, for the Gospel and the Epistle of each Sunday and feast from Advent to the
27th Sunday after Trinity, with the apostles' and Marian days and the church dedication, about seven songs each (one to
fifteen), by first line and the book's page.

**Parts of the book and other days.** The parts of the book it names ("Die Advents Lieder. pag. 1. seqq") are in the
note of the day's rows. A list that only refers to another day's ("Siehe die Lieder über das Evangelium am ...") has
that day's songs, 97 rows (noted). The Sunday after New Year has two lists on the Gospel, on Matthew 2:13-23 (the flight
into Egypt) and Matthew 3:13-17 (the Baptism of Christ) (noted). The Ascension's one list for both readings, and the
songs of Christ's burial that Good Friday adds, have no reading. Beside the Epistle of Advent 4 the register also prints
p. 2048, with no first line (noted).

**Reading.** The pages are checked against the book's alphabetical register and its body. Five are the register's
misprints, corrected (noted): it gives *O Herre Gott, dein göttlich Wort* p. 331 for 321 on Advent 3 and Oculi, and
*Durch Adams Fall ist ganz verderbt* p. 318 for 381 on Epiphany 6.

`merge_hymnals.py` loads 1,098 rows on 86 days (`hymn_tables/Freylinghausen_1705_Register.csv`), as the witness
`Freylinghausen hymnal (1705)`, with sources such as `Freylinghausen hymnal (1705) (via its second register, of the
songs that agree with the Gospels and Epistles of the Sundays and feasts; item 1, Gospel, p. 798, PDF p. 1220)`.

**Names.** 361 rows are named by the lexicon, 319 by the Lutheran Hymn Index's row, 125 by another list's spelling, 25
by a fuller form of the first line, and 268 keep their own first line, with a literal English gloss. Two names were
corrected when the Magdeburg hymnal of 1817, which prints the songs in full, was read: *Hilff GOtt, wie gehts doch jetzo
zu* is not *Hilf Gott, wie geht das immer zu*, and *Du bist ja, JEsu, meine freude* is not *Jesu, meine Freude*.

**What it shows.** Its 1,098 rows give 350 hymns, 270 of them another witness's. On 792 of its 1,043 hymn-and-day pairs
another witness gives the same hymn on the same day: the Hildburghausen hymnal most often (546), then the Cithara
Sanctorum of 1737 (340), the Nördlingen hymnal (332), the Coburg hymnal (307), the Altenburg hymnal (227) and the
Meiningen hymnal (201). *Vater unser im Himmelreich* (23 rows), *Herr Christ, der einig Gotts Sohn* (17) and *Wie schön
leuchtet der Morgenstern* (16) are the commonest. 169 of its hymns have an English title.

**Appendix 8.A.** It is an old German witness, but it was loaded after the appendix was frozen. It is in `LATER` in
`appendix_8a.py` and is not counted.

#### The Coburg hymnal (1763)

The *Coburgisches Gesang-Buch* (Coburg: Findeisen, 1763), "Auch mit einem Register Ueber die Sonn- und
Feyertags-Evangelien und Episteln", is in the Bayerische Staatsbibliothek (Liturg. 1362 k; VD18 14706326-001; MDZ
bsb10592107). Its "Register der Gesänge und Psalmen, so mit den Sonn- und Feyertags Evangelien und Episteln
übereinkommen" (canvases 15-37) names, for the Gospel and the Epistle of each Sunday and feast from Advent to the 27th
Sunday after Trinity, with the apostles' and Marian days, about seven songs on the Gospel and five on the Epistle, each
by a word or two of its first line and the book's page.

**Parts of the book, other days and the pulpit.** The parts of the book it names ("Die Advents-Lieder von pag. 1. bis
21") are in the note of the day's rows. A list that refers to another day's has that day's songs, 78 rows (noted).
Maundy Thursday and Good Friday have one list, whose rows have no reading. On 13 feasts (Advent 1, Christmas, New Year,
Epiphany, the Purification, the Annunciation, Easter, the Ascension, Pentecost, Trinity Sunday, St John the Baptist, the
Visitation and Michaelmas) it names a song "Auf der Canzel", for the pulpit, whose row has no reading (noted).

**Reading.** The register cuts its first lines so short that each is read at its page in the book's alphabetical
register and its body; 17 songs it names only by their pages ("It. 310. 312. 313. 315.") are the songs that begin there
(noted). 36 pages are the register's misprints, corrected (noted): on Advent 3 it gives "Von GOtt will ich nicht lassen"
p. 946 for 646, and on Epiphany 1 "Was frag ich nach der Welt" p. 919, where the alphabetical register has 939, for 929.
For the pulpit song of Pentecost it prints no page; the song is on p. 230 (noted).

`merge_hymnals.py` loads 918 rows on 85 days (`hymn_tables/Coburg_1763_Register.csv`), as the witness `Coburg hymnal
(1763)`, with sources such as `Coburg hymnal (1763) (via its register of the songs and psalms that agree with the
Gospels and Epistles of the Sundays and feasts; item 1, Gospel, p. 494, PDF p. 15)`.

**Names.** 414 rows are named by the lexicon, 214 by the Lutheran Hymn Index's row, 89 by another list's spelling, 21 by
a fuller form of the first line, and 180 keep their own first line, with a literal English gloss.

**What it shows.** Its 918 rows give 298 hymns, 242 of them another witness's. On 543 of its 865 hymn-and-day pairs
another witness gives the same hymn on the same day: the Freylinghausen hymnal most often (307), then the Hildburghausen
hymnal (301), the Nördlingen hymnal (247), the Meiningen hymnal (223), the Altenburg hymnal (201) and the Striegau
hymnal (172). *Herr Christ, der einig Gotts Sohn* (22 rows), *Kommt her zu mir, spricht Gottes Sohn* (17) and *Ich ruf
zu dir, Herr Jesu Christ* (16) are the commonest. 155 of its hymns have an English title.

**Appendix 8.A.** It is an old German witness, but it was loaded after the appendix was frozen. It is in `LATER` in
`appendix_8a.py` and is not counted.

#### The Altenburg hymnal (1760)

The *Geistliches Neu-vermehrtes Altenburgisches Gesang- und Gebet-Buch* (Altenburg: Richter, 1760), with a preface by
Carl Andreas Redel, general superintendent at Altenburg, is in the Bayerische Staatsbibliothek (Liturg. 1361 i; VD18
14825236-001; MDZ bsb10592071); it numbers its columns, not its pages. Its "Lieder-Register nach den Sonn- und Festtags
Episteln und Evangelien" (canvases 28-44) names, for the Epistle and the Gospel of each Sunday and feast from Advent to
the 27th Sunday after Trinity, with the Marian days, Michaelmas, the Reformation feast, one list for the apostles' days,
the church dedication and weddings ("Bey Braut-Messen"), about six songs on the Epistle and eight on the Gospel, by
first line and column, and at the end of the day single stanzas ("vers."). Before the 1st Sunday in Advent it gives
songs "Bey Anfang und Ende des Kirchen-Jahres", which are on Advent 1 with no reading (noted).

**Stanzas and joint lists.** The 111 single stanzas are named as the hymn they belong to ("The fifth stanza of "Wir
Christenleut" (col. 52)") and have no reading. On some feasts the register names the Epistle and the Gospel together and
gives one list (noted), whose rows have no reading either.

**Reading.** Ten columns are the register's misprints, corrected from the body (noted): on Trinity 5 it gives "Gewagt in
JEsu Namen" col. 269 for 1269, and on Christmas Day "Eröffnet die Thüren" col. 11, among the Advent songs, for 31. Where
its first line is not the song's ("Wie glücklich lebt die böse" for "Wie glücklich lebt die Christenheit", col. 1064),
the song in the column is meant (noted).

`merge_hymnals.py` loads 1,158 rows on 78 days (`hymn_tables/Altenburg_1760_Register.csv`), as the witness `Altenburg
hymnal (1760)`, with sources such as `Altenburg hymnal (1760) (via its register of the songs on the Epistles and Gospels
of the Sundays and feasts; item 1, col. 4, PDF p. 28)`.

**Names.** 377 rows are named by the lexicon, 307 by the Lutheran Hymn Index's row, 128 by another list's spelling, 224
by a fuller form of the first line, which the register cuts short, and 122 keep their own first line, with a literal
English gloss.

**What it shows.** Its 1,158 rows give 524 hymns, 363 of them another witness's. On 614 of its 1,125 hymn-and-day pairs
another witness gives the same hymn on the same day: the Hildburghausen hymnal most often (252), then the Freylinghausen
hymnal (227), the Coburg hymnal (201), the Meiningen hymnal (176), the Nördlingen hymnal (174) and the Silesian hymnal
(159). *Ich ruf zu dir, Herr Jesu Christ* (23 rows), *Nun freut euch, lieben Christen gmein* (16), *O Gott, du frommer
Gott* and *Vater unser im Himmelreich* (14 each) are the commonest. 255 of its hymns have an English title.

**Appendix 8.A.** It is an old German witness, but it was loaded after the appendix was frozen. It is in `LATER` in
`appendix_8a.py` and is not counted.

#### The Braunschweig hymnal (1754)

The *Vollständiges Braunschweigisches Gesang-Buch* (Braunschweig: Meyer, 1754) is in the Staats- und Stadtbibliothek
Augsburg (Th Lt E 122; VD18 12256943-003; MDZ bsb11288540). Its second register, "Auf die Sonn- und Fest-Tage, wie man
die Gesänge auf die gewöhnliche Evangelia durchs ganze Jahr richten kan" (canvases 35-41), names, for the Gospel of each
Sunday and feast from Advent to the 25th-27th Sundays after Trinity (one list), with the Marian days, St John the
Baptist and Michaelmas, one to ten songs (about six) by first line and the book's page, and after them the parts of the
book that may be sung too ("samt andern Liedern vom jüngsten Gerichte 585"), which are in the note of the day's rows.
The second and third days of Christmas have a list on the Gospel of the feast and one on the saint's (Luke 2 and Matthew
23, John 1 and John 21), and Quinquagesima one on the blind man (Luke 18) and one on the Baptism of Christ (Matthew 3)
(noted).

**Days with no row.** The Annunciation names only a part of the book and has no row; the 7th Sunday after Trinity only
refers to the lists of Laetare and of the 3rd Sunday after Trinity, and has no row of its own. At Michaelmas the
register adds a song for the thanksgiving for the harvest ("Weil an diesem Feste an einigen Orten für den von GOtt
verliehenen Segen im Felde gedanket wird"), which is on the Harvest Festival with no reading (noted).

**Reading.** Ten pages are the register's misprints, corrected from the book's first register and its body (noted): on
Advent 3 and the Sunday after New Year it gives "Sey getreu bis an das ende" p. 272, where the song ends, for 270.

`merge_hymnals.py` loads 393 rows on 71 days (`hymn_tables/Braunschweig_1754_Register.csv`), as the witness
`Braunschweig hymnal (1754)`, with sources such as `Braunschweig hymnal (1754) (via its second register, of the songs on
the Gospels of the Sundays and feasts; item 1, Gospel, p. 41, PDF p. 35)`.

**Names.** 159 rows are named by the lexicon, 86 by the Lutheran Hymn Index's row, 59 by another list's spelling, 31 by
a fuller form of the first line, and 58 keep their own first line, with a literal English gloss.

**What it shows.** Its 393 rows give 250 hymns, 188 of them another witness's. On 241 of its 393 hymn-and-day pairs
another witness gives the same hymn on the same day: the Lüneburg hymnal most often (121), then the Striegau hymnal
(92), the Meiningen hymnal (91), the Nördlingen hymnal (90), the Hildburghausen hymnal (87) and the Coburg hymnal (86).
No hymn stands out: *Nun freut euch, lieben Christen gmein*, *Es ist das Heil uns kommen her* and *Ach Gott, vom Himmel
sieh darein* have six rows each. 128 of its hymns have an English title.

**Appendix 8.A.** It is an old German witness, but it was loaded after the appendix was frozen. It is in `LATER` in
`appendix_8a.py` and is not counted.

#### The Brieg hymnal (1763)

The *Briegisches neu-auserlesen Evangelisches Gesang-Buch* (Brieg: Tramp, 1763), a Silesian hymnal, is in the Staats-
und Stadtbibliothek Augsburg (Th Lt E 133; VD18 11987723-004; MDZ bsb11288554). "Das andere Register auf die Sonn- und
Festtage" (canvases 728-740) gives one list for each Sunday and feast from Advent to the 27th Sunday after Trinity, with
the apostles' and Marian days and weddings, not divided by Gospel and Epistle: the parts of the book that fit the day
("Die Advents-Lieder insgemein 46"), which are in the note of the day's rows; the songs, by their first lines cut short
and the book's page; and at the end of the day single stanzas ("v. N."); five to 18 rows a day.

**Stanzas.** The 182 single stanzas are named as the hymn they belong to ("The fourth stanza of "Ich ruff zu dir, HErr
JEsu Christ" (p. 395)").

**Reading.** Read from the scan's OCR and checked on the page images; every page is checked against the book's first
register and its body. 37 pages are the register's misprints, corrected (noted): on Advent 4 it gives "Christ unser HErr
zum" p. 259, where "Aus tieffer noth schrey ich zu dir" begins, for 249.

`merge_hymnals.py` loads 936 rows on 87 days (`hymn_tables/Brieg_1763_Register.csv`), as the witness `Brieg hymnal
(1763)`, with sources such as `Brieg hymnal (1763) (via its second register, on the Sundays and feasts; item 1, p. 51,
PDF p. 728)`.

**Names.** 404 rows are named by the lexicon, 293 by the Lutheran Hymn Index's row, 154 by another list's spelling, 7 by
a fuller form of the first line, and 78 keep their own first line, with a literal English gloss.

**What it shows.** Its 936 rows give 338 hymns, 288 of them another witness's. On 766 of its 931 hymn-and-day pairs
another witness gives the same hymn on the same day: the Silesian hymnal of 1787 most often (410), then the Striegau
hymnal (314), the Hildburghausen hymnal (272), the Freylinghausen hymnal (199), the Nördlingen hymnal (172) and the
Meiningen hymnal (167). *Jesu, meine Freude* (21 rows), *Ich ruf zu dir, Herr Jesu Christ* (20) and "Ach GOtt, wie
manches Herzeleid" (18) are the commonest. 187 of its hymns have an English title.

**Appendix 8.A.** It is an old German witness, but it was loaded after the appendix was frozen. It is in `LATER` in
`appendix_8a.py` and is not counted.

#### The Silesian hymnal (1787)

The *Allgemeines und Vollständiges Evangelisches Gesang-Buch für die Königl. Preuß. Schlesis. Lande* (Breslau: Korn,
1787), "also eingerichtet, daß es in allen evangelis. Gemeinden zu gebrauchen ist", with a preface by Johann Friedrich
Burg, is in the Bayerische Staatsbibliothek (Liturg. 505 x; VD18 14706431; MDZ bsb10590338). Its "Register auf die Sonn-
und Fest-Tags-Evangelien und Episteln" (canvases 1200-1214) names, for the Gospel and the Epistle of each Sunday and
feast from Advent to the 27th Sunday after Trinity, with the apostles' and Marian days (most of them one list, with no
reading) and weddings, the parts of the book, which are in the note of the day's rows; about eight songs on the Gospel
and three on the Epistle, by first line and page; and single stanzas ("Aus dem Liede: ... v. 9").

**Stanzas.** The 222 single stanzas are named as the hymn the register names ("The fourth stanza of "Ich ruf zu dir,
Herr Jesu Christ" (p. 855)").

**Reading.** Read from the scan's OCR, its misreadings put right, and checked on the page images. Every page is checked
against the book's register of its songs, and where they disagree against its body and the register's image; 17 pages
are the register's misprints, corrected (noted): on Easter 5 it gives "Kein größrer Trost kan seyn" p. 472 for 471. Two
songs begin "Also hat Gott die Welt geliebt", nos. 756 and 757 on pp. 447 and 448; the three rows that give p. 448 keep
their own first line.

`merge_hymnals.py` loads 879 rows on 87 days (`hymn_tables/Silesia_1787_Register.csv`), as the witness `Silesian hymnal
(1787)`, with sources such as `Silesian hymnal (1787) (via its register of the songs on the Gospels and Epistles of the
Sundays and feasts; item 1, Gospel, p. 721, PDF p. 1200)`.

**Names.** 417 rows are named by the lexicon, 261 by the Lutheran Hymn Index's row, 144 by another list's spelling, 14 by
a fuller form of the first line, and 43 keep their own first line, with a literal English gloss.

**What it shows.** Its 879 rows give 266 hymns, 234 of them another witness's. On 668 of its 869 hymn-and-day pairs
another witness gives the same hymn on the same day: the Brieg hymnal most often (410), then the Hildburghausen hymnal
(243), the Striegau hymnal (241), the Freylinghausen hymnal (181), the Meiningen hymnal (176) and the Nördlingen hymnal
(166); the three Silesian hymnals, of Striegau, Brieg and Breslau, share much of their choice. *Ich ruf zu dir, Herr
Jesu Christ* (24 rows), *Durch Adams Fall ist ganz verderbt* (22) and *Herr Christ, der einig Gotts Sohn* (20) are the
commonest. 153 of its hymns have an English title.

**Burg's hymnal, and Löhe's.** This is the hymnal of Johann Friedrich Burg, whose first preface it keeps, in a later
printing. Löhe used a printing of 1757 as a help for his list (*Seven Lutheran lists of 1812-1885*, below). No scan
of that one was found, but the printings of 1751 and 1761 on either side of it are at archive.org (`10592282bsb`,
`11288549bsb`), both by Korn at Breslau. Where the scan's text can be read, the register of 1761 has nearly the same
hymns as that of 1787: on Trinity 18, 11 of the 12 loaded here; on Trinity 19, 20 and 22, 10 of 11 each. So Löhe's
Burg was, as far as these printings show, this list.

**Appendix 8.A.** It is an old German witness, but it was loaded after the appendix was frozen. It is in `LATER` in
`appendix_8a.py` and is not counted.

#### The Cithara Sanctorum (1737)

Juraj Tranovský's *Cithara Sanctorum* (first printed at Levoča in 1636), the Czech hymnal of the Slovak Lutherans (*The
Slovak lists (Ruščin)*, above), in its edition of Leipzig, 1737, is in the Franckesche Stiftungen at Halle (VD18
10750436-001). Its first register, "I. Regstřjk ... podle Ewangelium, Epištoly a Katechysmu" (PDF pp. 1535-1549 of the
Stiftungen's scan of the whole book), names, for the Gospel and the Epistle of each Sunday and feast of the whole year,
from Advent to the 27th Sunday after Trinity, with the apostles', Marian and other saints' days, psalms ("Žalm"), sung
prayers and praises by topic ("Modl."), and about four songs on the Gospel and three on the Epistle, by first line, in
the Brethren orthography, and the song's number in the hymnal. The psalms and prayers are in the note of the day's rows.
The register of the Levoča edition of 1674 in Ruščin's table covers only the Sundays after Trinity.

**Numbers and lines.** 25 songs the register names only by their numbers, under a label ("swátečnj", the feast's song);
their first lines are taken from the hymnal itself (noted). Holy Innocents names only psalms and the prayers and songs
of St Stephen's day ("M. a P. Gako na den s. Štěpána"), and has no row. The second Sunday after Epiphany is printed
without its number (noted).

**Reading.** Read by eye from the page images (`tools/registers/cith1737_draft.txt`). 21 rows carry numbers that the
register misprints, corrected from the body of the hymnal (noted); it swaps, for one, "Dobrá noc marné radosti" and
"Dobrá noc marnosti", nos. 770 and 771.

`merge_hymnals.py` loads 601 rows on 89 days (`hymn_tables/Cithara_1737_Register.csv`), as the witness `Cithara
Sanctorum (Leipzig, 1737)`, with sources such as `Cithara Sanctorum (Leipzig, 1737) (via its first register, of the
psalms and songs for the Gospels and Epistles of the Sundays and feasts; item 1, Gospel, no. 13, PDF p. 1535)`.

**Names.** A song is named by its number, not by its Czech line. The hymnal's own register of the German songs it
translates ("Register, Was für teutsche Lieder unter folgenden Numern befindlich",
`tools/registers/cith1737_german.txt`) gives a number's German (or Latin) original: 187 rows are named by the lexicon,
130 by the Lutheran Hymn Index's row, 136 as the other lists name the German song, and 18 by its first line (one a
French song). Of the Czech songs, 42 rows are named as the Levoča register of 1674 in Ruščin's table names the same
line, 86 by the song's fullest first line, and 2 keep the register's line, with a literal English gloss.

**What it shows.** Its 601 rows give 304 hymns, 223 of them another witness's. On 446 of its 601 hymn-and-day pairs
another witness gives the same hymn on the same day: the Freylinghausen hymnal most often (340, more than half of its
pairs), then the Hildburghausen hymnal (250), the Nördlingen hymnal (148), the Coburg hymnal (129), the Altenburg hymnal
(103) and the Silesian hymnal (100). *Kommt her zu mir, spricht Gottes Sohn* ("Taktoť wolá sám Syn Božj", 10 rows),
"Swatý Gežu prawdě swatosti" (TLHy's "Holy Jesus! Fountain Streaming"), *Es ist das Heil uns kommen her* and *Nun freut
euch, lieben Christen gmein* (9 each) are the commonest. 111 of its hymns have an English title.

**Appendix 8.A.** It is an old witness, in Czech, loaded after the appendix was frozen. It is in `LATER` in
`appendix_8a.py` and is not counted.

#### The Swedish hymnal (1695)

*Then Swenska Psalm-Boken*, the hymnal of the Swedish church as revised in 1695 at the king's order, is read in the
printing with the melodies, finished at Stockholm in 1697 (Burchardi Tryckeri, Joh. Jacob Genath f.): Gothenburg
University Library, GUPEA 2077/62592, on archive.org as `koralpsalmboken-1697-swedish-gupea-2077-62592`. The book also
holds the Epistles and Gospels of the year. Between the Epistle and the Gospel of each Sunday and feast it prints in
small type the day's psalms, each by its first words and the page it stands on (printed pp. 842-1017, leaves
n872-n1047 of the scan). The Swedish Mass that follows them has the psalm in the same place: "Sedan Epistelen, Psalmen, Evangelium,
Troon och en wers til predikan" (p. 1025), after the Epistle the psalm, the Gospel, the Creed, and a verse before the
sermon. So this is the Swedish church's list of the gradual hymn.

**Days.** 74 of the 87 days have three psalms, ten have two, two have four, and the prayer days six. The second to fourth
days of Christmas are labelled by their saints, as elsewhere. The hymnal gives Easter and Pentecost a fourth day too: new
to the database are `Easter Wednesday` and `Pentecost Wednesday`. The Gospel of the Sunday after New Year is that of
Christ's baptism (noted). The 7th Sunday after Trinity keeps the Transfiguration ("Om Christi Förklaring"), and its
psalms are the `Transfiguration`'s; the Sunday's own Epistle and Gospel stand beside it without psalms (noted). The
psalms of the two prayer days are under `Rogation days`.

**Reading.** Read by eye from the page images. The number of each psalm is the hymnal's own (it has 413), found at the
page the list gives; `tools/registers/README.md` names the files.

`merge_hymnals.py` loads 256 rows on 87 days (`hymn_tables/Swedish_1695_Psalms_of_the_Day.csv`), as the witness `Swedish
hymnal (1695)`, with sources such as `Swedish hymnal (1695) (via its psalms between the Epistle and the Gospel of each
Sunday and feast; item 1, no. 218, PDF p. 873)`, where the PDF page is the scan's leaf number and one.

**Names.** The originals are those that Lars Högmarck names in his *Psalmopoeographia* (Stockholm: Horrn, 1736;
archive.org, `psalmopoeographia1736hogmarck`), which goes through all 413 psalms and tells the author and the source of
each. A name is `certain` where he gives the original without reserve, and `probable` where he has a reserve or only
sets the two side by side. By his account 171 rows have a German original, 22 a Latin and 8 a Danish one, and 55 are
of Swedish origin. 150 rows are named by the lexicon, 5 by the Lutheran Hymn Index's row, 31 as another witness names the
hymn, and 65 by the original itself. Five rows keep their Swedish line: nos. 22, 57, 61 and 208, whose German originals
Högmarck could not find or thought very unlike.

**What it shows.** Its 256 rows give 116 hymns, 111 of them another witness's. On 231 of its 256 hymn-and-day pairs
another witness gives the same hymn on the same day: the Finnish handbook of 1694 most often (212), then the Riga
handbook (134), the Finnish handbooks of 1614 and 1669 (64 each) and 1629 (60), the Meiningen hymnal (57) and the Striegau
hymnal (43). *Nun freut euch, lieben Christen gmein* (9 days), *Herr Christ, der einig Gotts Sohn* and the sequence
*Laetabundus* (7 each), *O Gott, verleih mir deine Gnad* and *Wälsignat ware JEsu Namn* (6 each) are the commonest. 67 of
its hymns have an English title.

- *One list with the Finnish.* On the 75 days that both have, 212 of the hymnal's 220 hymns are in the Finnish handbook
  of 1694 on the same day; 46 days are wholly alike, and none is without a common hymn. (Some of the Finnish hymns were
  identified by their place in this list, so the agreement is partly presumed.)
- *The first psalm is the old gradual hymn.* The Finnish handbook of 1614 gives most days one hymn. On 55 of the 63 days
  it shares with the Swedish list, that hymn is the first of the Swedish three; in the handbook of 1694 the first hymn
  is the same on 74 of 75 days.
- *Songs on the Gospels.* The hymnal has a group of psalms on certain Sunday Gospels ("Öfwer några Söndags Evangelier",
  nos. 202-214). They stand on those Sundays: the labourers in the vineyard on Septuagesima (202), the rich man and
  Lazarus on Trinity 1 (204), the great supper on Trinity 2 and again at the wedding feast on Trinity 20 (205), the lost
  sheep on Trinity 3 (206), the unforgiving servant on Trinity 22 (212), the ten virgins on Trinity 27 (214).
- *The sequences keep their place.* In Swedish verse *Laetabundus* is the first psalm on seven days from Christmas to
  the Purification, *Victimae paschali laudes* on the four days of Easter and the Sunday after, and *Sancti Spiritus
  adsit* at Pentecost. Högmarck explains at no. 126 that a *sequentia* is the song that follows the Epistle.

The hymnal has a second register, of further songs for the Sundays and feasts (leaves n1194-n1202, about 500 entries).
It is not loaded.

**Appendix 8.A.** It is an old witness, in Swedish, loaded after the appendix was frozen. It is in `LATER` in
`appendix_8a.py` and is not counted.

#### The Riga church handbook (1708)

*Hand-Buch, Worinnen verfasset ist, welcher gestalt Der Gottes-Dienst mit Christlichen Ceremonien und Kirchen-Gebräuchen
in unseren Schwedischen Versammlungen gehalten und verrichtet werden soll* (Riga: Georg Matthias Nöller, 1708) is the
Swedish church handbook of 1693 in German: Göttingen, SUB, DD2002 A 412 (PPN882065254). Darius Petkūnas calls that
handbook the official agenda of Livonia in the eighteenth century: it was allowed there in 1696, Charles XII ordered it
for all the Livonian congregations in 1707, and it stayed in use after Swedish rule had ended ([*Acta Historica
Tallinnensia* 28/1 (2022), p. 88](https://kirj.ee/wp-content/plugins/kirj/pub/Acta-1-2022-85-103_20220512073750.pdf)).

After the collect, it says, the Epistle of the day is read or sung (p. 44). Then follows a list, "Psalmen und
Lobgesänge aus der Heil. Schrifft genommen/ an denen Sonn- Fest- Heiligen- und grossen Beth-Tagen zu singen/ oder andere/
dergleichen in denen Gesang-Büchern zu finden" (psalms and songs of praise taken from Holy Scripture, to be sung on the
Sundays, feasts, saints' days and great days of prayer, or others of the kind that are found in the hymnals; pp. 44-57,
images 72-85 of the scan). It names the songs by first line alone.

**Days.** 61 of the 80 days have three songs. One heading holds all the songs of a great feast: nine at Christmas, seven
at Easter, ten at Pentecost. Holy Week and the days of prayer have six each, and the days of public thanksgiving, fasting
and prayer 16. *O Herre Gott, dein göttlich Wort* is for all the apostles' and saints' days (`Common of Apostles`), and
each has two or three songs of its own. `Baptism of Christ (Octave of Epiphany)` stands between New Year and Epiphany, and the 7th Sunday after Trinity keeps the
`Transfiguration`. The 6th Sunday after Epiphany has the songs of the 27th after Trinity, to which the list refers.

**Reading.** Read by eye from the page images; `tools/registers/README.md` names the files. One word printed twice, at
Judica, is noted in its row.

`merge_hymnals.py` loads 266 rows on 80 days (`hymn_tables/Riga_1708_Handbook_Songs.csv`), as the witness `Riga church
handbook (1708)`, with sources such as `Riga church handbook (1708) (via its psalms and songs after the Epistle for the
Sundays, feasts and prayer days; item 1, PDF p. 72)`, where the PDF page is the image of the scan.

**Names.** 167 rows are named by the lexicon, 19 by the Lutheran Hymn Index's row, 39 as another witness names the song,
and one by its Latin original. 40 rows, with 20 songs that no other witness names, keep their own first line, among them
*Der grosse Tag des HErren*, *Wir sagen dir/ HErr JEsu Christ* and *Heb hoch des HErren Herrligkeit*.

**What it shows.** Its 266 rows give 119 hymns, 99 of them another witness's. On 195 of its 266 hymn-and-day pairs
another witness gives the same hymn on the same day: the Finnish handbook of 1694 most often (157), then the Swedish
hymnal (134), the Meiningen hymnal (65), the Reval hymnal (53), and the Coburg hymnal and the Marburg hymnal of 1750 (51
each). *Nun freut euch, lieben Christen gmein* (8 days), *Allein zu dir, Herr Jesu Christ* and *Herr Christ, der einig
Gotts Sohn* (7 each), *O Gott, verleih mir deine Gnad* and *Jesus ist der schönste Nam'* (6 each) are the commonest. 77 of
its hymns have an English title.

It is the Swedish list in German, song by song. Where the Swedish psalm has a German original, that stands here on the
same day. Where it has none, or one less known, another German song takes its place, and as a rule the same one each time:

| Swedish psalm | Song of the Riga list | Days in both lists |
|---|---|---|
| *Wälsignat ware JEsu Namn* (140) | *Jesus ist der schönste Nam'* | Advent 3, New Year, Epiphany 3, Palm Sunday, Trinity 12, 21 |
| *Medan man lefwer i werlden säll* (380) | *Der grosse Tag des HErren* | Advent 2, Trinity 1, 16, 26 |
| *Gudh Fader wilje wij prisa* (237) | *O HErr/ dich thun wir ruffen an* | Easter 2, Trinity 8, 25 |
| *Then som wil en Christen heta* (2) | *Mensch, willst du leben seliglich* | Trinity 4, 11, 18 |
| *Lofwa Gudh, min siäl* (87) | *Heb hoch des HErren Herrligkeit* | Trinity 21, St John the Baptist, St Michael |
| *Beklage aff all min sinde* (248) | *O Vater der Barmherzigkeit* | Lent 2, Exaudi, Trinity 11 |
| *Erzürn dich nicht, o frommer Christ* (48) | *Befiehl du deine Wege* | Septuagesima, Trinity 15, All Saints |
| *Laetabundus* (126) | *Lobt Gott, ihr Christen, allzugleich* | Christmas, New Year, Epiphany, Purification |

On the 75 days that both have, 134 of its 237 songs are the Swedish hymnal's own, 14 days are wholly alike, and only New
Year and St Bartholomew have no song in common.

**The songs from the pulpit.** Before every sermon the congregation sings *Komm Heiliger Geist, erfül* or *Nun bitten wir
den Heiligen Geist*, or another fitting verse; at the great feasts the song on the pulpit is *Ein Kindelein so löbelich*
at Christmas, *Christ lag in Todes-Banden* at Easter, *Komm GOtt Schöpffer Heiliger Geist* at Pentecost and *GOTT der
Vater wohn uns bey* on Trinity Sunday (pp. 61-62). They are not in the list and are not loaded.

**The Latvian and Estonian handbooks.** The same handbook was printed in Latvian (*Rohkas-Grahmata*, Riga: Nöller, 1708;
National Library of Latvia, gramatas.lndb.lv, 1285162; the list on pp. 44-63) and in Estonian (*Kässi-Ramat*, Tallinn:
Brendeken, 1699; National Library of Estonia, DIGAR, `nlib-digar:119213`; the list on pp. 53-69). Their lists follow the
same days with about 260 and 240 songs. In some places they translate the Swedish psalm where the German book has another
song: *Medan man lefwer i werlden säll* is *Mehs kamehr wehl scheh dsihwojam* in Latvian and *Ni kaua Ilmas ellame weel*
in Estonian. They are not loaded, so that one list is not counted three times.

**Appendix 8.A.** It is an old witness, loaded after the appendix was frozen. It is in `LATER` in `appendix_8a.py` and is
not counted.

#### The Riga hymnal and Mancelius's Latvian hymnal (1643)

In 1643 Gerhard Schröder of Riga printed two hymnals with one list of songs for the Sundays and feasts. Both head it
"Verzeichniß der Gesänge/ so auff die Fest vnd Sontägliche Evangelien durchs gantze Jahr sich schicken zu singen": the
songs that suit the Gospels of the feasts and Sundays through the whole year.

- *Vollständiges Rigisches Gesangbüchlein* is the city's German hymnal: Göttingen, SUB, 8 H E RIT I, 12936 [3]
  (PPN786644508), in the public domain. The list is on images 527-546 of the scan, and the alphabetical register follows it
  (images 547-559).
- *Lettische Geistliche Lieder vnd Psalmen/ Collecten vnd Gebete*, "for the second time revised, corrected and
  enlarged", is the Latvian hymnal of Georg Mancelius, court preacher of Courland. It is read in the transcription of the
  University of Latvia's corpus of early written Latvian ([senie.korpuss.lv](https://senie.korpuss.lv/), `Manc1643_LGL`),
  which has no page images. The list is on pp. 405B-411B. It calls the songs by the German titles that stand over them in
  the book.

Neither list says where in the service its songs belong.

**Days.** Both go from Advent to the 27th Sunday after Trinity, with the Purification, the Annunciation, St John the Baptist,
the Visitation and St Michael. Riga has one to twelve songs to a day, commonly five to nine, Mancelius one to eight,
commonly three to six. Before the songs many days name a part of the book ("Die Oster Gesänge. Item:"), which is kept in the
note of the day's rows and is not counted as a song. A day that names only such a part has no row: in the Riga list
Christmas, New Year and Good Friday, in Mancelius's Christmas, the Sunday after Christmas, Maundy Thursday to Easter
Tuesday, Pentecost and its third day, and the 25th and 26th Sundays after Trinity. Mancelius's has no heading for Laetare
and Judica.

A day that calls for the songs named on another day is written out, with a note: the 3rd and 4th Sundays of Advent have the
songs of the 1st in both lists (six rows each), and in the Riga list Easter Monday and Tuesday have those of Easter Day (four
rows).

**Reading.** The Riga list was read by eye from the page images. Its pages were compared with the hymnal's alphabetical
register, and Mancelius's with his. Four misprinted pages are corrected, each with a note: in the Riga list *Erhalt uns,
Herr, bei deinem Wort* on Trinity Sunday, 212 for 312, *Von Gott will ich nicht lassen* on the 7th Sunday after Trinity,
292 for 202, and *Keinen hat Gott verlassen* on the 24th, 371 for 271; in Mancelius's *Herr Gott, dich loben wir* on the
1st Sunday of Advent, 93 for 98. He gives *Wenn wir in höchsten Nöten sein* no page on the 12th Sunday after Trinity, and
p. 124 is supplied. His book numbers p. 121 "120" a second time, so his list cites the two songs that begin there now
under one number, now under the other, as it prints them. `tools/registers/README.md` names the files.

`merge_hymnals.py` loads 433 rows on 68 days (`hymn_tables/Riga_1643_Register.csv`) as the witness `Riga hymnal (1643)`,
with sources such as `Riga hymnal (1643) (via its list of the songs that suit the Gospels of the feasts and Sundays; item
1, p. 153, PDF p. 527)`, where the PDF page is the image of the scan; and 216 rows on 58 days
(`hymn_tables/Mancelius_1643_Register.csv`) as `Mancelius's Latvian hymnal (1643)`, with the book's page alone. The notes of
Mancelius's rows give the first line of the Latvian song.

**Names.** Of the Riga rows 293 are named by the lexicon, 23 by the Lutheran Hymn Index's row and 54 as another witness names
the song. 63 rows, with 32 songs, take the song's first line as the hymnal prints it on its page; four of the names are
`probable`. Of Mancelius's rows 179 are named by the lexicon, 9 by the index and 15 by another witness, and 13 (six songs)
as in the Riga hymnal. *Da Christ sein Jünger hett gespeist*, on Maundy Thursday, is Herman's song on the washing of the
feet. *Einen Tröster thet er senden*, at Pentecost, is the last two stanzas of *Hilf Gott, dass mir's gelinge* (noted).

**What it shows.** The Riga hymnal's 433 rows give 137 hymns, 105 of them a witness's other than Mancelius. On 277 of its
431 hymn-and-day pairs such a witness gives the same hymn on the same day: the Meiningen hymnal most often (137), then the
Reval hymnal (133), the Gotha hymnal and the Striegau hymnal (107 each), the Hildburghausen hymnal (97) and the Coburg
hymnal (94). *Allein zu dir, Herr Jesu Christ* (17 days), *Nun freut euch, lieben Christen gmein* (15), and *Herr Gott, dich
loben wir*, *Es ist das Heil uns kommen her* and *Durch Adams Fall ist ganz verderbt* (12 each) are the commonest. 82 of its
hymns have an English title.

Mancelius's 216 rows give 69 hymns, 63 of them a witness's other than the Riga hymnal, and on 178 of its 215 pairs such a
witness has the same hymn on the same day: the Reval hymnal most often (115), then the Meiningen hymnal (100) and the
Striegau hymnal (85). *Nun freut euch, lieben Christen gmein* (9 days) and *Allein zu dir, Herr Jesu Christ* (8) are the
commonest. 56 of its hymns have an English title.

- *One list in two languages.* 197 of Mancelius's 215 pairs are in the Riga list on the same day, and on 43 of his 58 days
  every song he names is there. Only one of his 69 hymns is not in the Riga list at all: *Christe, du bist der helle Tag*,
  on Oculi.
- *He leaves out what his book does not have.* Of the 69 songs that only the Riga list names, 56 do not stand in his
  hymnal under their German titles. The 13 that do include *Nun bitten wir den Heiligen Geist* and *Christum wir sollen
  loben schon*, which stand in the parts of the book that his list calls for as a whole.
- *The songs of Riga's reformer.* The Riga hymnal gives Andreas Knöpken three psalms that no other witness has: *Preiß
  mein Seel GOtt deinen HErren* (Psalm 146), *Sihe wie gantz lieblich vnd fein* (Psalm 133) and *Da es wol gieng, mein
  Hertz vnd Sinn* (Psalm 125). Both lists name them, Mancelius's in Latvian.
- *Not the handbook's list.* The German handbook printed at Riga in 1708 follows the Swedish hymnal. It shares 52 pairs with
  the Riga hymnal and 40 with Mancelius.

**Appendix 8.A.** Both are old witnesses, loaded after the appendix was frozen. They are in `LATER` in `appendix_8a.py` and
are not counted.

#### Five hymnals of the Baltic lands (1706-1796)

After the lists of 1643, 1673 and 1708 come five hymnals of the 18th century: one in German, two in Estonian and two in
Latvian. Each has, beside its alphabetical register, a register of the songs for the Sundays and feasts.

- *Reval 1706.* *Vollständiges Revalisches Gesang-Buch*, the German hymnal of Reval (Tallinn): Göttingen, SUB,
  PPN660949512, images 1227-1236. "Das II. Register/ So einem frommen Kinde GOttes insonderheit vor- oder nach Erklärung
  der Episteln und Evangelien/ zu weiterm nachsinnen derselben zu schönen Meditationibus und erwündschten
  Seelen-Vergnügungen gute Anleitung giebet": a guide for the devout to songs before or after the exposition of the
  Epistles and Gospels.
- *Tallinn 1721.* *Eesti-Ma Kele Koddo- ning Kirko-Ramat*, in Estonian: National Library of Estonia, DIGAR,
  `nlib-digar:111522`, images 179-186. The scan lacks the leaf from Invocavit to Easter Day, which is read in a second
  copy, `nlib-digar:100522`, images 328-329 ("copy 2" in the sources). "II. Register öppetab, Missuggused Laulud igga
  Pühhapäwal ning Pühhide Aial tullewad laulda": it teaches which songs are to be sung every Sunday and at the feasts.
- *Riga 1764.* *Latwiska Dseesmu Grahmata* (Riga: Frölich), in Latvian: National Library of Latvia, gramatas.lndb.lv,
  1284834, images 776-830, with the German first lines on the left page and the Latvian on the right. "Register über die
  Gesänge, so sich in diesem Gesangbuche auf alle Sonn- und Feyertags-Evangelien, so wohl zu Hause, als in der Kirchen,
  durchs gantze Jahr zu singen schicken".
- *Tartu 1783.* *Tarto-Ma Kele Laulu-Ramat*, in the Estonian of Tartu (Dorpat): DIGAR, `nlib-digar:102325`, pp. 311-324
  (images 315-328). "Register ehk Juhhataja. temma näütap neid Laulu, kumma eggaütte Pühha päiwä ni Ewangeliummi kui
  Epistli päle sündiwa": it shows the songs that suit each holy day, on the Gospel as well as on the Epistle.
- *Courland 1796.* *Kursemmes jauna un pilniga Dseesmu-Grahmata*, fifth edition (Mitau: Steffenhagen), the Latvian
  hymnal of Courland: gramatas.lndb.lv, 1286629, pp. 663-672 (images 667-676). "Sawads dseesmu-rahditais ko swehtkôs ir
  swehdeenâs, pa wissu gads-kahrtu mahjâs, kà Deewa-nammâ, klahjahs dseedaht": what is fitting to sing on the feasts and
  Sundays through the whole year, at home and in God's house.

None says where in the service its songs belong. Riga's and Courland's are for the home as well as the church.

**Days.** All five go from Advent to the 27th Sunday after Trinity, with the Purification, St John the Baptist, the
Visitation and St Michael.

| Hymnal | Rows | Days | Songs to a day | Readings |
|---|---:|---:|---|---|
| Reval 1706 | 401 | 68 | 1 to 19, mostly eight or fewer | the Epistle (202 rows) and the Gospel (186), apart; 13 rows with neither |
| Tallinn 1721 | 318 | 71 | 1 to 7, commonly four or five | none |
| Riga 1764 | 742 | 74 | 5 to 15, commonly eight to twelve | the Gospel only |
| Tartu 1783 | 808 | 74 | 1 to 17, commonly nine to thirteen | the Gospel (432 rows) and the Epistle (329), apart; 29 rows on both, 18 with neither |
| Courland 1796 | 695 | 74 | 3 to 15 | none |

A day that names only a part of the book has no row: the Ascension in Reval, and Christmas, Palm Sunday and Easter Day
in Tallinn. Elsewhere such a part is kept in the notes of the day's rows. Reval has one list for the last three Sundays
after Trinity (`Trinity 25-27`), and neither the Annunciation nor the second and third days of Easter. Tartu has Holy
Week in place of Good Friday. Songs that the list takes from another day are written out with a
note: Reval's 4th Sunday of Advent has the Gospel songs of the 3rd, and Tallinn's 27th Sunday after Trinity the songs of
Epiphany 6. In Tartu the Epistle of the third day of Christmas and of the 27th Sunday after Trinity says "the same songs"
(*Nesamma Laulu*) as on the Gospel, so those rows are given to both.

**Numbers and pages in Reval 1706.** The list calls a song by its first words and page, or only by the number that it
bears in the book. Page and number are different things there: No. 115 stands on p. 114, and No. 958 on p. 968. The songs
behind the numbers, 112 of them, were read on the song pages. A run of numbers, such as "No. 635. biß 699", is a whole part of the
book (the songs of God's Word and the Church), and it gives no row. The `number` column is filled where the list prints a
number.

**Misprints.** Wrong pages and numbers are corrected, each with a note: four pages and eleven numbers in Reval, two pages in
Tallinn, seven in Tartu, and those of fourteen rows in Riga and fifteen in Courland. Pages were checked against the
books' own registers and the song pages. Reval's numbers were checked against its third register, by subject, whose groups of
numbers the Sunday list repeats. On the 22nd Sunday after Trinity, for example, the list prints 441, which is *Christ lag
in Todesbanden*; the group "Himmels-Verlangen" (longing for heaven) has 841, *Bin ich allein ein Fremdling*.

`merge_hymnals.py` loads the five as `Reval hymnal (1706)`, `Tallinn hymnal (1721)`, `Riga hymnal (1764)`, `Tartu hymnal
(1783)` and `Courland hymnal (1796)`, from `hymn_tables/Reval_1706_Register.csv`, `Tallinn_1721_Register.csv` and so on,
with sources such as `Riga hymnal (1764) (via its register of songs on the Sunday and feast Gospels; item 1, p. 308, PDF p.
776)`, where the PDF page is the image of the scan. `tools/registers/README.md` names the files they are made from.

**Names.** The Estonian and Latvian songs are named by their German originals, which the hymnals give in a register of
German first lines or over the songs. Each row's note gives the German line.

| Hymnal | By the lexicon | By the Lutheran Hymn Index | As another witness names it | By the original's first line |
|---|---:|---:|---:|---:|
| Reval 1706 | 47 | 67 | 125 | 162 |
| Tallinn 1721 | 209 | 78 | 26 | 5 |
| Riga 1764 | 387 | 171 | 150 | 34 |
| Tartu 1783 | 295 | 330 | 158 | 25 |
| Courland 1796 | 320 | 186 | 104 | 85 |

Some songs have no German original. Eight in the Courland hymnal and six in Riga's, five of them the same, are Latvian
poems, mostly marked "C. F." for Christoph Fürecker, as *Kungs Jesus Krist, ne warru mist* and *Deews, mihļais Tehws, mans
radditais*. Five in Tartu are Estonian, among them *Tulge risti innimisse*, on the Beatitudes. They are named by their own first lines.

**What it shows.** The other witnesses counted here are those loaded before these five.

| Hymnal | Hymns | Known from another witness | Hymn-and-day pairs | Shared with another witness | Most often with | With an English title |
|---|---:|---:|---:|---:|---|---:|
| Reval 1706 | 167 | 103 | 398 | 69 | Altenburg (23), Meiningen (20), Coburg (18) | 53 |
| Tallinn 1721 | 124 | 120 | 318 | 292 | Freylinghausen (169), Hildburghausen (157), Coburg (129) | 103 |
| Riga 1764 | 225 | 183 | 742 | 494 | Riga 1643 (241), Meiningen (188), Striegau (165) | 133 |
| Tartu 1783 | 172 | 161 | 794 | 484 | Hildburghausen (266), Freylinghausen (216), Nördlingen (171) | 123 |
| Courland 1796 | 215 | 175 | 695 | 447 | Riga 1643 (208), Meiningen (170), Striegau (156) | 124 |

- *One Latvian list for a century and a half.* The Latvian list of 1764 keeps 241 of the 431 pairs of Riga's German list of
  1643, and 154 of the 215 in Mancelius's Latvian list of that year. On 24 of Mancelius's 58 days every song he names is
  still there. The Courland list of 1796 is the same list again: 611 of its 695 pairs are Riga's, and on 29 days all of
  them.
- *What Courland adds.* Its 84 other pairs bring in *Befiehl du deine Wege* (8 days), *Erleucht mich, Herr, mein Licht* and
  *Groß ist, Herr, deine Güte* (5 each), and Klopstock's *Auferstehn, ja auferstehn wirst du*.
- *The Estonian lists turn to newer German models.* Tallinn's list of 1721 shares 169 of its 318 pairs with Freylinghausen's
  Halle hymnal of 1705, but 100 with the Estonian list of 1673. Tartu's of 1783 shares 98 pairs with Tallinn's, and most with
  Hildburghausen's of 1761. The Tallinn hymnals of 1729 and 1735 have a longer form of the list of 1721; they are not loaded.
- *Reval's German list stands alone.* Only 69 of its 398 pairs are in another witness, and 61 of its 167 hymns are in none,
  as *Merck auff mein hertz hör fleißig* and *Auff dancke mein gemüthe* (7 days each). It names few of the old church songs one by
  one: it calls for them as parts of the book.

**Appendix 8.A.** All five are old witnesses, loaded after the appendix was frozen. They are in `LATER` in `appendix_8a.py`
and are not counted.

#### Guðbrandur's Vísnabók (1612)

Guðbrandur Þorláksson's *Vísnabók* (*Ein Ny Wiisna Bok*, Hólar, 1612), the bishop of Hólar's book of
spiritual verse, is `Hymnal Index/Hymnal PDFs for hotd/Guðbrands (1612).pdf` (the Internet Archive's scan,
without a text layer). Its first part, "Sunnudaga Gudspiöll/j Psalma snuen Aared vm kring/med ymsu Psalma og
Hymna Lage" (the Sunday Gospels turned into psalms the year round, to various psalm and hymn tunes; PDF pp.
13-81, the book's pp. 1-69), gives a psalm on the Gospel of each Sunday and feast from Advent to the 27th
Sunday after Trinity: with Christmas night ("A Jolanottena", Luke 2) and Christmas Day ("annad Euangelium",
John 1), the second and third days of Christmas (St Stephen's and St John's Gospels), the Innocents, the
Sunday after Christmas, New Year and Epiphany, the Purification, the Annunciation, St John the Baptist, the
Visitation, St Michael and All Saints, Maundy Thursday and Good Friday ("Psalmur af Pijnunne Herrans
Christi"), and the second and third days of Easter and of Pentecost. Each heading names the psalm's tune
("Med Lag/...", "Med Ton/...", "Med Hymna lag"), and a short *Vísan* (or *Nokkrar Vísur*) follows the psalm.
It was read on the page images: 75 rows on 75 days (`hymn_tables/Visnabok_1612_Gospel_Psalms.csv`), loaded
by `merge_hymnals.py` as the witness `Guðbrandur, Vísnabók (1612)`, with sources such as `Guðbrandur,
Vísnabók (1612) (via its psalms on the Sunday Gospels; item 1, p. 1, PDF p. 13)`; the book's page is the PDF
page less 12. The *Vísur* are not loaded.

Each row gives the first line as printed, to the first virgule, with the printer's contractions written out
(*þm̄* "þeim", *hm̄* "hönum", *sm̄* "sem"), a literal English gloss, and in the note the tune the heading
names (where it says "Med sama Lag", the tune of the psalm before). The psalms are Icelandic paraphrases of
the Gospels, and each keeps its own first line: none is, by its first line, a hymn of the other witnesses,
though some begin as a German Gospel hymn of the same day does, from the same verse (Epiphany's "Þa Barned
Jesus bored var j Betlehem" and *Als Jesus geboren war*; Epiphany 2's "Þad so til bar ad Brudkaup var" and
*Am dritten Tag ein Hochzeit war*). Some of the tunes are German
hymns' in Icelandic: "Ouinnanleg Borg er vor Gud" (*Ein feste Burg*) on Trinity Sunday, "Fader vor sem a
Himnum ert" (*Vater unser*) and "Vere nu Gud oss ecke hia" (*Wär Gott nicht mit uns diese Zeit*). Two psalms
are on other Gospels than the German orders give: Quinquagesima's ("Sunnudagen j Föstu jnngang") is on
Matthew 3, Christ's baptism, and is printed before Sexagesima's; the 27th Sunday after Trinity's is on
Matthew 17, the Transfiguration. Palm Sunday's tune line was not read with certainty, and the row says so.

**Appendix 8.A.** It is an old witness in another language than German, which the table does not count
(`ICELANDIC`, with the three editions of the *Graduale*, in `OTHER_LANGUAGES` of `appendix_8a.py`). Since
none of its psalms is another witness's hymn, counting it alone would only add a witness to each of its
days, which changes the hymns shown only on the four days whose hymns have just a quarter of the day's
witnesses since Sartorius's list was counted (the book's §8.A.4): the Sunday after Christmas,
Quinquagesima, Palm Sunday and the last Sundays (before, it changed no day; before Olearius's list was
counted, it would have left Lent 5 with no hymn). What the four Icelandic books would change together is under *The Icelandic Graduale*, below.

#### The church order of Riga (1592)

The church order of Riga of 1592 is the seventh edition (Riga: Nicolaus Mollyn, 1592) of Johann Briesmann's
*Kurtze Ordnung des Kirchendiensts, samt einer Vorrede von Ceremonien* (1530), which the book cites from
Sehling 5. Sehling (5, p. 9) counts the editions. The first already had a hymnal after the order. The second
(Rostock, 1537) added introits with music. The third (Lübeck, 1548/49) added "many Latin and German introits,
sequences and responsories" and new songs. The fourth (1559) and fifth (1567) added more songs and antiphons,
and the sixth (Lübeck, 1574) and seventh (Riga, 1592) "contain no further additions". The Riga edition thus
gives the order and its hymnal as they stood in 1567. It is `Hymnal Index/Hymnal PDFs for hotd/Riga KO 1592/`
(two files, of 80 and 81 pages, without a text layer). Each page of the scan is a two-page spread, 161 in all,
and the book is numbered by leaves. Its text is Low German, with the High German of the order of 1530 and the
Latin of the chants.

The copy (its stamps are those of the library of the Latvian Academy of Sciences, ZA FB R 2063) has lost its
first sixteen leaves. Handwritten leaves take their
place (spreads 1-2): a copy of the title, "Korte Ordeninge des Kerckendenstes, Sampt einer Vörrede van Ceremonien
... Mit etliken Psalmen unde Göttliken Loffgesengen, de yn Christliker Versamelinge tho Riga gesungen werden.
Ghedrückt tho Riga in Lieffland bey Nicolaus Mollyn. 1592", and notes that the clergy's preface ("Posteritati.
Nos Pastores etc.") and the order ("Kurtze Ordenung etc.") are "wie in der hochteutschen Ausgabe". The printed
text begins at fol. 17r (spread 3), "Von Gefessen vnd anderer zubehörung", Sehling 5, p. 17. It is the 1530
order word for word: the rubric on the minister's vestments, "Der Kleidung halben des Dieners" (fol. 17v),
is on the same page of Sehling. The copy also lacks fols. 114-121: spread 99 shows fol. 113v and a blank page,
and spread 100 fol. 122. Its register ("Dat Register", spreads 141-145) lists the pieces alphabetically by leaf.

**What overlaps with Sehling.** Sehling 5 prints the order of 1530 alone (pp. 11-17), not its hymnal (the
"Gesangbuch ... welches hier nicht abgedruckt wird", p. 9), nor the later editions' additions. The order
names hymns in one place, the Mass (p. 16): after the Epistle an Alleluia "gereimet auf den deutschen
psalmen", such as *Frölich woll wir Haleluia singen*, and on the feasts German songs: at Christmas *Danck sag
wir nu dem herrn Got*, to the notes of *Grates nunc omnes*, at Easter *Christ lag in Todesbanden*, at
Pentecost *Kom Gott Schepper Heiliger Geist*. That page is on the leaves this copy lacks, so the witness
takes these four from Sehling (`hymn_tables/Riga_1530_Mass_Rubric.csv`, sources such as `Riga church order
(1592) (via the Mass of the order of 1530 it reprints; item 1, Sehling 5, p. 16)`): *Fröhlich wolln wir
Halleluja singen* on `Ordinary Sundays` (new to the database, which Appendix 8.A does not count; the order
gives it as an example, "als"), *Danksagen wir alle Gott* (its "Danck sag wir nu dem herrn got", the German
of *Grates nunc omnes*) at Christmas, *Christ lag in Todesbanden* at Easter and *Komm, Gott Schöpfer,
Heiliger Geist* at Pentecost. hymns.db has no other rows from the Riga order: Sehling's layer is the twelve
orders that carry a table of hymns, and Sehling prints the order without its hymnal, so the rows of the
hymnal below repeat nothing in it.

**What is loaded.** "Hyr na volgen nu etlike Psalmen vnd andere Geistlike senge, de na gelegenheit der tydt
gesungen werden" (fol. 107r): the songs the hymnal prints for the seasons. Its first section, "Gesenge vp
Wynachten" (fols. 107r-113v), has ten songs: *Dies est laetitiae* and its Low German *De dach de ys so
frouwden rick*, *Ein Kindelin so lauelick*, Luther's *Gelauet systu Jhesu Christ*, *Vam Hemmel hoch* and
*Vam Hemmel quam der Engel schar*, *In dulci iubilo*, *Puer natus in Bethlehem*, *Omnis mundus iucundetur*
and *Resonet in laudibus*. They are loaded on the season (`Christmas season`). The sections that followed
are on the lost leaves, but the register gives the hymns that stood there, by leaf. Those whose season is
plain from the hymn are loaded on it, from the register (the row's PDF page is the register's spread):
*Magnum nomen Domini* (fol. 114), on the leaf after *Resonet in laudibus*, on `Christmas season`; *Christ is
erstanden* (116), *Christ lach in Dodes Banden* and *Jesus Christus*, which the register marks "vp Ostern"
(117), on `Easter season`; and *Christ vur vp tho Hemmel* (119) on `Ascension`. The register's other
entries for those leaves are not: *Godt dem Vader sy Loff* (114), *Wol dem de in Gades Früchten steit*
(115), *Ach wy armen Minschen* (116), *Jesus Christus war Gades Sön* (119), and the catechism hymns
*Dith sint de hilligen Tein* (119), *Dörch Adams Vall* and *Minsche wiltu leuen salichlich* (121).

Not loaded: the chants of the Mass (fols. 24-76), its introits, Kyrie, Gloria and Credo, and the sequences
it prints with their music for Christmas (*Grates nunc omnes*, with the Low German *Danck seggen wy nu all*),
Palm Sunday (*Gloria laus et honor*), Easter (*Victimae paschali laudes*, then *Cum rex gloriae*), the
Ascension (*Summi triumphum*), Pentecost (*Sancti Spiritus adsit*, *Veni sancte Spiritus*) and Trinity Sunday
(*Benedicta semper sancta sit Trinitas*), which are the Mass's proper, not chief hymns. Also not loaded: the
Matins and Vespers, with their hymns for the seasons (fols. 97r-106r: *Nu kum der Heiden Heilant* "im
Aduent" and the rest), and the catechism hymns, psalms and burial songs after fol. 119.

The rows are in `hymn_tables/Riga_1592_Seasonal_Songs.csv`, loaded by `merge_hymnals.py` as the witness
`Riga church order (1592)`, with sources such as `Riga church order (1592) (via its songs for the seasons;
item 1, fol. 107r, PDF p. 92)`. The PDF page is the spread's number in the whole scan; the second file's
spreads are 81-161. Each row gives the first line as printed (the register's form for the lost leaves), a
literal English gloss and the hymn. Eleven rows are named by the lexicon; four keep their own first lines:
*Dies est laetitiae* (as in Vopelius's list), *Omnis mundus iucundetur*, *Resonet in laudibus* and *Magnum
nomen Domini*.

**Appendix 8.A.** It is an old German witness, which the table counts (the book's §8.A.1, among the single
orders and schemes). Its seasons count for the feasts at their heads, and a witness counts once for a day (its *Christ lag in
Todesbanden* is both in the rubric and among its Easter hymns). Christmas Day gains a witness, and its
songs raise *Gelobet seist du* (30 of 35), *Vom Himmel hoch* (21), *Der Tag, der ist so freudenreich* (20)
and *Vom Himmel kam der Engel Schar* (19) by one each. Easter Day gains one: *Christ lag in Todesbanden* has
26 of 33, *Christ ist erstanden* 23 and *Jesus Christus, unser Heiland* 21, and *Erstanden ist der heilige
Christ* (15), which Vopelius had added, falls below three fifths of the leading hymn and is no longer shown.
The Ascension gains one: *Christ fuhr gen Himmel* has 22 of 31, and *Nun freut euch, Gottes Kinder, all* (13)
falls below the line. Pentecost gains one: its *Komm, Gott Schöpfer, Heiliger Geist* (17 of 31) is now
shown, beside *Komm, Heiliger Geist, Herre Gott* and *Nun bitten wir den Heiligen Geist* (27 each). The
table has 133 rows, one fewer than before. Without Thompson's lists, Easter Day and the Ascension would show
their lesser hymns again.

#### The full scheme of Hof (1592)

The *Ordo ecclesiasticus in Hof* of Enoch Widmann (Sehling 11, IV.20, pp. 407-477) names a song for nearly every place
of every service of the year. Until this list was made the database had only 58 rows of it, the Latin office hymn for
the eve of the Sunday, as `parse_latin.py` read them from the corpus's text; twelve of those had a wrong day or hymn
(days called *Dominica 5* or *In vigilia sancti*, *Veni creator Spiritus* on the Ascension instead of Pentecost, and
*Vespertina oratio*, which is a versicle). `Hof_1592_Ordo.csv` replaces them with **1,082 rows on 127 days**: 91
Sundays, feasts, seasons and general headings, and the 36 mornings of a six-week round of early services. The order's
lists stand in two columns, which the text of the corpus runs together; pp. 412-414 and 432-451 were read on
Heidelberg's page images, the rest in Sehling's text. The transcription is `tools/registers/hof1592_draft.txt`, and
`write_hof1592.py` names the songs.

**The place in the service.** `part` keys every row to the service and to the place in it, and the source string gives
it (*... item 647, Mass, after the Epistle, p. 446*):

| Service | Rows | Places |
|---|---:|---|
| Mass (pp. 424-426, 432-450) | 330 | introit 77, Kyrie 8, in place of the Gloria 8, **after the Epistle 99**, in place of the Creed 1, Creed 1, before the sermon 17, after the sermon 81, in place of the Sanctus and Agnus 11, during Communion 17, end of the Communion 7, at the start 3 |
| Vespers | 232 | at the start 28, hymn 87, before the sermon 113, after the sermon 2, in place of the Magnificat 1, before a baptism 1 |
| Wednesday sermon; Friday sermon | 178; 173 | at the start, Creed, before the sermon (83; 82), after the sermon (91; 87), before a baptism |
| Vespers on the eve, in Latin (pp. 411-424) | 88 | hymn |
| Latin Vespers after the feast; Matins; evening office of Holy Week | 2; 6; 9 | hymn; after the sermon, close; after the second lesson, after the sermon |
| Weekday service at eight (pp. 454-455) | 17 | a canticle of the season before the first lesson; at the start, after either lesson |
| Weekday early service (pp. 450-451) | 36 | one song a morning, Monday to Saturday, for six weeks (*Early service, week 1, Monday*) |
| Procession (Pentecost Monday, Church Dedication); wedding | 8; 3 | on the way; before and after the joining of the couple |

The Wednesday and Friday of a Sunday's row are those of the week that it begins. 39 of the rows are marked *festival
music*: songs of the choir's settings in parts (pp. 456-470), of which only the songs are taken, not the masses,
motets and psalms. The general rules for all Sundays and weekdays are on *Ordinary Sundays*, *Wednesdays and Fridays*
and *Wedding*, and the weekday canticles on their seasons.

**How it is read.** `choice` is *or* where the order leaves a choice (*oder*) and *and* where two songs are sung
together, often one choir in Latin and the other in German; each song has its row, and the Latin and the German of one
hymn have one each. Where the order sends back to another day ("as on Christmas") that day's songs are written out,
and the note says so. The 77 German introits are prose, not hymns: they are loaded because they have a place in the
service, and are named with *(Introitus)*. That of Trinity 16-21, *Erbarm dich mein, o Herre Gott, dann ich ruf*, is
Psalm 86 (*Miserere mei, Domine*), not Hegenwalt's hymn. A stanza sung alone is named by its hymn: *Sei lob und ehr
mit hohem preis*, which closes so many of the sermons, is the stanza of praise near the end of *Es ist das Heil uns
kommen her* (the order says that it was very often sung alone, "the stanzas before it left out", p. 426), *Gen himel zu
dem Vater mein* is the ninth of *Nun freut euch*, *Behüt uns heut, o treuer Gott* probably a line of Luther's German Te
Deum. *Vater unser, der du bist in dem himel* is the short Our Father of Valentin Gruser of Hof (p. 427), not Luther's
hymn. 190 songs in all, 175 without the introits.

**What it leaves out.** Antiphons, responsories, versicles, psalms, the masses and motets, and chants named only by
their kind (*Kyrie paschale*); and the baptismal songs of pp. 430-431, which the order gives as the custom of former
times.

**In the workbook** Hof has its hymn after the Epistle, as Naumburg, Nördlingen, Pirna and Anhalt have
(`WORKBOOK_PARTS`): 97 rows on 73 days, 49 hymns. (The Mass's other row in that place, *Gott Vater, der du deine
Sonn*, is for rain or fair weather in case of need, and one is the choir's.) The rest is in hymns.db alone. The office
hymns that the workbook had before are thus no longer in it.

**What it shows.** 63 of the 97 rows give a hymn that another witness gives on the same day, most often Vopelius (28),
the Meiningen hymnal (27), Ludecus and Löhe (25 each). It has the common hymn on the Purification (*Mit Fried und
Freud*), Easter (*Christ lag in Todesbanden*), Rogate (*Vater unser im Himmelreich*) and Trinity 8 (*Ach Gott, vom
Himmel*); ten hymns are in no other witness, among them those of the high feasts: *Da Christus zu Jerusalem uf ostern*
(Maundy Thursday), *Christus, der uns mit seinem blut* (Good Friday), *Als vierzig tag erschienen* (Ascension) and
*Als zehen tag erschienen* (Pentecost). In Advent *Durch Adams Fall* or *Ich ruf zu dir* (Advent 1 and 3) alternates
with *Hilf Gott, wie ist der Menschen Not* or *Aus tiefer Not* (Advent 2 and 4). On Septuagesima the order sets *Herr
Gott, dein namen rufen wir*, "or in its place" *Ach Gott, vom Himmel*, because that hymn is unknown to the common man,
"and he only hears the tune" (p. 436). The table of plain song is written out, it says, so that it can be used when
public mourning leaves no room for music in parts (p. 450).

**Appendix 8.A** counted Hof before this list was loaded. As the appendix is not to be changed for now, it keeps the
58 rows it was computed from, wrong ones included, in `appendix_8a_hof_1592.json`; `appendix_8a.py` reads that file in
place of the new rows. When the appendix is taken up again, the file can go.

#### Heczko's Kancjonał (1914)

Jerzy Heczko's *Kancjonał czyli Śpiewnik dla chrześcijan ewangelickich*, "zatwierdzony przez Synod walny
ewangelicki augsb. wyzn." (approved by the general synod of the Augsburg Confession), was first published
at Cieszyn in 1865 for the Polish Lutherans of Austrian Silesia; its preface of January 1865 says that it
was made so that their Polish services need no longer sing Czech hymns. `Hymnal Index/Hymnal PDFs for
hotd/Heczko 1865 (1914 reprint).pdf` is the Książnica Cieszyńska's scan (KD I 03656) of the sixteenth
edition ("Wydanie szesnaste", Cieszyn: Towarzystwo Ewangelickie, [1914?]), with a text layer; its hymns
are numbered 1-776.

Its table "Wybór pieśni na niedzielę i święta podług ewangelij i lekcyj" (PDF pp. 691-693), a choice of
hymns for the Sundays and holy days by the Gospels and the lessons, gives for each of 72 days five hymn
numbers under "E." (*ewangelja*, the Gospel) and five under "L." (*lekcja*, the Epistle); Easter Day has
six for its Epistle and the second Sunday after Easter six for its Gospel: 722 references to 519 hymns.
The days run from Advent 1 to Trinity 27, with St Stephen's day, the Sundays after Christmas and after
the New Year, the New Year, the Epiphany, the Purification, the Annunciation, Maundy Thursday, Good
Friday, Easter and Pentecost Monday, the Ascension, St Peter and St Paul, the Reformation, the harvest
festival (*Święto żniwowe*, labelled `Thanksgiving`) and the day of repentance (*Dzień pokutny*), which is
new to the database as `Day of Repentance (Bußtag)`. The book does not say where in the service the hymns
are sung. `merge_hymnals.py` loads the 722 references as one witness, `Heczko, Kancjonał (1914)`, with
sources such as `Heczko, Kancjonał (1914) (via its hymns for the Gospels and Epistles; item 2, Gospel,
no. 100, PDF p. 691)`.

`hymn_tables/Heczko_1914_Sunday_Hymns.csv` has a row for each reference: the day as the table prints it,
the reading, the number, the PDF page of the table and of the hymn, the first line, the note printed at the
foot of the hymn, a literal English gloss, the original, its language and how sure the identification is,
the day's label, the lexicon's hymn, the original's row in the Lutheran Hymn Index (`index_ref`) and that
row's title, the title of the same hymn in a Czech list of the database where that, not an original, names
it (`same_as`), and a note. The book's note names the author, with his years, and the language the hymn comes
from: "N." German, "Cz." Czech, "Or." or "Oryg." a Polish original ("dawny", old), "Staropolska" old
Polish, "Przekł. z łac." translated from the Latin. It is given as printed, except that the birth year is
always "u." (*urodzony*), which the book prints "u." or "ur.", and the dagger is restored; no. 503 (Psalm
121) has none. Its dates are as printed, misprints and all (Neander "u. 1610" for 1650; Zofia Oleśnicka
"około r. 1506" for c. 1556).

The first lines are the hymns' own, read in the body of the book from its text layer, against the book's
register of first lines (PDF pp. 694-704) and, where the two disagree, against the page images. The text
layer drops each hymn's large initial ("ak pięknie jest" for "Jak pięknie jest"), which the register
restores, and misses the numbers of some hymns, which were found by their first lines. Where two of the
hymns begin alike the first line runs on into the second or third line of the verse (nos. 422 and 521,
*Usłysz prośby moje*; nos. 506 and 507, *Ufam Bogu w mem nieszczęściu*; nos. 511 and 603, *Wszystko
dobre, co Bóg czyni!*).

**Originals.** 137 of the 519 hymns are identified, 117 certainly and 20 probably: 114 from the German,
19 from the Czech and two from the Latin (*Conditor alme siderum*, *Veni creator Spiritus*), and two as
hymns of a Czech list. Most of the German are known by the note, which names the German author, and the
text, which follows the German line for line: Luther's (*Gelobet seist du*, *Christ lag in Todesbanden*,
*Es spricht der Unweisen Mund wohl*, and his German Te Deum, *Herr Gott, dich loben wir*), and Gerhardt's,
Heermann's, Rist's, Neumark's, Rodigast's and others'. A hymn is named by the lexicon (63 rows), else by
the index's row for its original (81), else by the original's first line (45), else by the title of the
same hymn in a Czech list (3, `same_as`). *Wer weiß, wie nahe mir mein Ende* is named by the index's row
for TLH 598, as for Landstad. Rodigast's *Was Gott tut, das ist wohlgetan* (no. 511) and Schmolck's
harvest hymn of the same opening (no. 603) are two hymns, as the index has them. Two are identified by
Fiedler's *Kancyonał* (1880), whose register of the hymns translated from the German gives them (see
*Fiedler's Kancyonał (1880)*): Schade's *Boże! tobie serca mego* (no. 441) is *Mein Gott, das Herze bring
ich dir* (LPC 44), and *Wesoło śpiewajmy* (no. 121), which the note has from the Czech, is probably
*Menschenkind, merk eben*. The other hymns from the
Czech, the Polish originals and most of the eighteenth- and nineteenth-century German hymns (Gellert's,
Diterich's, Schmolck's) are not identified, and are named by their Polish first lines.

**The Czech lists.** The hymns from the Czech, whose Polish keeps the Czech nearly word for word, were
set beside the Czech lists of the database: the two Slovak lists of Ruščin's table (the *Cithara
Sanctorum*'s register of 1674 and the manuscript B III-107) and Závorka's Rubryka. 19 of them are the
hymns of those lists, and are named by the Czech first line as the list prints it, so that they group:
*O Boże mój miłościwy* is the Cithara's *Ó Bože můj milostivý*, both on Trinity 1; Tranovský's
*Litościwy jest miły Syn Boży* (no. 464), whom the notes call Jerzy Trzanowski, is the Cithara's
*Lítostivý jest milý*; Silván's *Słuszna to pamiętać zawsze o tem* (no. 698) is *Slušíť na to každý čas*,
the Rubryka's and the Cithara's hymn for Trinity 1. Two more are the same hymns as the Cithara's though
their notes give them another source, Beust's Latin (no. 343, *O królu niebieskiej sławy*) and a Polish
original (no. 348, *Przebudźmyż się, chrześcijanie*), and are named by its title (`same_as`). *Tak nas
woła sam Syn Boży* (no. 398) is the Cithara's *Taktoť volá sám Syn Boží*, which the Slovak list takes for
Grünwald's *Kommt her zu mir*, and is named so too. Heczko's hymns in turn settle three of the Slovak
lists': *Má duše se nespouštěj* (the Cithara on Trinity 5 and 15, B III-107 on Trinity 15) is Helmbold's
*Von Gott will ich nicht lassen*, whose Polish, *Ma dusza się nie puści*, follows the Czech line and comes
with Helmbold's name, on Trinity 15; *V tebeť sem ó můj Bože* (Trinity 17) is now taken as probably, not
possibly, Reusner's *In dich hab ich gehoffet*, which Heczko's Polish opens the same way, *W tobiem ufał,
o mój Boże*, "o mój Boże" and all; and *Zachovej nás při svém* (Trinity 4) is only possibly Luther's *Erhalt uns*, since Heczko's no.
301, from the Czech, is another hymn of that opening (*Zachowaj nas przy swem słowie, Które nas do wiary
zowie*), and the Cithara has Tranovský's *Erhalt uns* as *Chraň nás Pane při svém slovu*. Two aliases in
`export_xlsx.py` join the Slovak lists' two spellings of one Czech line (*Odvrať ó Bože hněv svůj*,
*Probuďmež se křestiané*). So 33 of Heczko's hymns, in 51 references, are hymns of the Czech lists, three
on the same Sunday: *Ó Bože můj milostivý* on Trinity 1, *Von Gott will ich nicht lassen* on Trinity 15
and Tranovský's Psalm 32, *Aj blahoslavený, kterémuž*, on Trinity 22.

**What it shows.** Heczko's choice is a nineteenth-century one: 154 of its 519 hymns are hymns that
another witness has, in 222 of its 722 references, and only 27 references, on 20 days, give a hymn that an
old witness gives on the same day, the three of the Slovak lists above among them, and *Nun komm, der
Heiden Heiland* on Advent 2, *Vom Himmel hoch* and *Vom
Himmel kam der Engel Schar* at Christmas, *Christ ist erstanden* at Easter, *Komm, Heiliger Geist, Herre
Gott* and *Nun bitten wir den Heiligen Geist* on Pentecost Monday, *Allein Gott in der Höh sei Ehr* and the
German Te Deum on Trinity Sunday, *Aus tiefer Not* on Trinity 11 and *Ein feste Burg* at the Reformation.
It shares 23 references on the same day with the Elberfeld hymnal of 1898. It is a modern witness
(`MODERN`), which the table of Appendix 8.A does not count.

#### Fiedler's Kancyonał (1880)

The Polish Lutheran hymnal of Prussian Silesia, *Kancyonał zawierający w sobie Pieśni Chrześciańskie stare i
nowe, z Przydatkiem Modlitew, także z Summaryuszem Katechizmowym i rejestrami potrzebnemi* ("nowo przejrzane,
poprawione i pomnożone wydanie"), printed at Brzeg (Brieg) in 1880 by leave and under the supervision of the
consistory of the province of Silesia, is the revision that Robert Fiedler, pastor of Międzybórz, prefaced on 8
March 1859. `Hymnal Index/Hymnal PDFs for hotd/Fiedler 1880.pdf` (846 pages) has a text layer read from the
Fraktur, garbled but for most of the digits. The book numbers its hymns, but its three registers give pages:
the first, of the Polish first lines (PDF pp. 785-800); the second, of the hymns translated from the German,
by their German first lines (pp. 801-811); and the third, "Rejestr Pieśni na Niedziele i Święta" (pp.
811-844), the hymns for the Sundays and feasts.

The third register gives for each Sunday and feast its Gospel and its Epistle, and under each reading the
hymns that suit it, grouped under themes drawn from the reading ("O pokucie", on repentance), by first line
and page, sometimes with the stanzas to sing ("w. 6"). With them it refers to whole sections ("Pieśni na gody
85 f.", the Christmas hymns from p. 85 on; "O kościele 379", the hymns on the church) and to the supplement
("Zob. dodatek 733"); for the great feasts it gives little else, so that Christmas Day, Easter Day and the
Ascension have one hymn each and Good Friday none. The days run from Advent 1 to Trinity 27, with the second
and third days of Christmas, the Sundays after Christmas and after the New Year, the New Year, the
Epiphany, Maundy Thursday, Good Friday, the second and third days of Easter and Pentecost, the end of the
church year, the holy days (St Andrew to SS Simon and Jude, with the Purification, the Annunciation, the
Visitation, St John the Baptist and St Michael), the dedication of a church, the harvest festival (*Święto
Żniwowe*, labelled `Thanksgiving`, as Heczko's *Święto żniwowe* is), the day of repentance, the
Reformation and the commemoration of the dead; and, last, hymns for ordinations, a bad harvest, war, peace,
and the beginning and end of the service.

`merge_hymnals.py` loads the 615 hymns that the register names by first line, on 80 days, as one witness,
`Fiedler, Kancyonał (1880)`, with sources such as `Fiedler, Kancyonał (1880) (via its register of hymns for
the Sundays and feasts; item 2, Epistle, p. 579, PDF p. 811)`. Not loaded: the references to sections and
pages, which name no hymn; the references to another day's list ("Jako na Niedz. 3.", "Patrz na Ew. Niedz.
12."), except Easter Tuesday's "Też same", the same as Easter Monday's, whose two hymns are loaded on that
day too; and the occasional services. Most of the Apostles' days (St Andrew, St Thomas, the Conversion of
St Paul, St Matthias, SS Philip and James, St Peter and St Paul, St James, St Bartholomew, St Matthew)
therefore have no rows, since their lists are references only. Two days are new to the database: `End of
the church year` ("Przy skończeniu Roku kościelnego może się śpiewać", six hymns of thanksgiving) and
`Commemoration of the dead` ("Na pamiątkę Zmarłych").

`hymn_tables/Fiedler_1880_Sunday_Hymns.csv` has a row for each: the day as the register prints it, the
reading (Gospel, Epistle, or both where a feast gives one list), the page as the register prints it, the PDF
page of the register, the first line, a literal English gloss, the original, its language and how sure the
identification is, the day's label, the lexicon's hymn, the index row and its title, `same_as`, and a note:
the stanzas, a page the register misprints, the second readings of St Stephen's day and of the sixth Sunday
after the Epiphany, and the German that the second register gives for a hymn named otherwise.

**First lines and pages.** The third register shortens the first lines ("Kto mówi że B. m.") and spells
them variously ("Nakochańszy" and "Najkochańszy", "Pomnicie" and "Pomnijcie"); each row gives the hymn's
first line as the first register prints it, the contractions written out, so that a hymn has one form. A
row keeps the page the third register prints, which is often a page within the hymn where the stanzas to be
sung are (*Tak nas woła sam Syn Boży*, p. 289, stanza 6, of the hymn on p. 288). The book's "4" is a broken
sort that prints like a "1" with a hook: the third register's 571, 241, 471, 410, 219 and 281 are 574, 244,
474, 440, 249 and 284, as the first lines and the other registers show, and are read so. Nine pages are
misprints, and the note gives the hymn's own: 209 and 219 for *O śmierci gdzież już bodziec* (220), 274
for *Cześć Najwyższemu* (275), 374 for *Błogosławiony człek* (274), 506 for *Jezu, słońce żywota* (576),
573 for *Najkochańszy Boże* (578), 624 for *Ach, Boże, z nieba wejrzyj k'nam* (626), 630 for
*Okamgnieniami Bóg nasz mierzy* (639) and 642 for *W tobie, ufam, o moj Panie* (645); twice the register
gives no page. Its "Lament. 2", "3" and "4" are the book's *Lamentacye*, nos. 165-167 (pp. 196, 199,
202; no. 167 is the Reproaches, "Ludu moj"), named by their first lines; its "Lament. 6" on Judica is
at p. 205, which has the last stanzas of no. 167, and is taken for it.

**Originals.** The second register makes the identifications. Of the 262 hymns, 171 are named by more
than their own first lines: 40 by the lexicon, 55 by the index's row for the original, 61 by the German
original's first line and 15 as Heczko's Kancjonał names the same hymn (`same_as`); 91 keep their Polish
first lines. A hymn takes the German that the second register gives for its page, 'certain' where the
first lines agree word for word (*Potężnym grodem jest nam Bóg*, *Ein feste Burg ist unser Gott*; *Zdaj na
Pana swe drogi*, *Befiehl du deine Wege*), 'probable' where they agree in sense, or where the page has two
hymns and the sense decides. No. 131, *Przecz tak lekce waży* (*Wie wird doch so gering*), is 'certain': its
first stanza renders Laurenti's song for the Purification (1700) line for line. The second register is not proof of translation: it pairs Kochanowski's Psalm
91, *Kto się w opiekę poda* (p. 320), with *Wer in den Schutz des Höchsten*, and gives German hymns for
some that Heczko's Kancjonał has as Polish originals (*Wiem dobrze w kogo uwierzyłem*) or ascribes to
Polish authors (Jan Malina's *Teraz, gdy dokonywa* and *Na woli Pańskiej spolegam*). So a hymn that
Heczko's Kancjonał also has is named as Heczko's is, unless the second register's German is a hymn of the
lexicon or the index; the note then gives the German. Two of Heczko's hymns have such a German: *Wesoło
śpiewajmy*, which the register gives as *Menschenkind, merk eben* and Heczko has from the Czech, and
Schade's *Boże, tobie serca mego*, *Mein Gott, das Herze bring ich dir* (LPC 44); both books' rows are
named by these. Two hymns that share a German first line in the second
register (*Ich danke dir, mein Gott*, pp. 57 and 617) keep their Polish ones, and *Wszystko dobrze, co Bóg
czyni* is named by *Was Gott tut, das ist wohlgetan* alone, since Rodigast's and Schmolck's hymns share
that line. *Ciebie Boga znamy, Panem* opens as the Te Deum does ("te Dominum confitemur") and is named so,
probably; the workbook joins it with Luther's German Te Deum.

**What it shows.** 122 of its 262 hymns are hymns that another witness has, in 301 of its 615 references,
and 33 references, on 21 days, give a hymn that a witness counted in Appendix 8.A gives on the same day. Most are old
hymns on the Sundays after Trinity where the old lists have them: *Es ist das Heil uns kommen her* on
Trinity 6 (24 old witnesses) and Trinity 13 (19), *Ach Gott, vom Himmel sieh darein* on Trinity 8 (24),
*Allein zu dir, Herr Jesu Christ* on Trinity 11 (15), *Ich ruf zu dir, Herr Jesu Christ* on Trinity 21
(14), *Durch Adams Fall ist ganz verderbt* on Trinity 12 (11) and Trinity 13 (8) and *Kommt her zu mir,
spricht Gottes Sohn* on Trinity 1 (8); with *Herr Christ, der einig Gotts Sohn* on Advent 3 (12), *Es
spricht der Unweisen Mund wohl* on Sexagesima (9) and *Mit Fried und Freud ich fahr dahin* at the
Purification (25). It has 69 hymns in common with Heczko's Kancjonał, but only 12 references give the
same hymn on the same day as Heczko's choice, and 19 the same as the Elberfeld hymnal of 1898's. It is a
modern witness (`MODERN`), which the table of Appendix 8.A does not count.

#### Jesperssøn's Graduale (1573)

*Gradual. En almindelig Sangbog*, which Frederik II "haffuer ladet Ordinere oc tilsammen scriffue paa Latine
oc Danske / at bruge i Kirckerne / til des ydermere endrectighed vdi Sang oc Ceremonier / effter
Ordinantzens lydelse", made by Niels Jesperssøn, superintendent of Funen (Copenhagen: Laurentz Benedicht,
1573), is the gradual of the Danish church after the Reformation. `Hymnal Index/Hymnal PDFs for
hotd/Jespersson 1573.pdf` (488 pages, scans without a text layer) is the facsimile that Dansk Organist- og
Kantor Samfund af 1905 published with Erik Abrahamsen (Copenhagen: J. H. Schultz, 1935); its PDF page is the
book's page plus 20. Its register (PDF pp. 481-487) lists the feasts, the Danish hymns ("Danske Psalmer"),
the introits, the Alleluias, the sequences and the responsories, by page.

For each Sunday and feast it prints the Latin introit and Alleluia with their notes, and under the first day
of a season the whole order of the Mass: a Danish introit ("Introitus dansk") before the Latin one, the
Danish Kyrie, the Gloria hymn *Alleniste Gud i Himmerig*, the Alleluia and the sequence ("Sequentz"), the
Creed hymn *Wi tro alle sammen paa en Gud*, the songs from the pulpit, the offertory ("Huor som skeer Offer
..."), and the songs at the communion and after the blessing. The country churches sing a Danish Alleluia
("Haleluia Danske paa Landsbyerne") where the towns sing the Latin, and on the great feasts the villages
keep Vespers too. The other days have their Latin introit and Alleluia and a rubric that keeps the season's
order: "Paa de andre Aduent Søndager skal allting lige maade holdis som her tilforn sagt er / Vndertagne
Søndags Introitus oc Haleluia" (p. 24); from St Stephen's day, "Her effter indtil Kyndelmisse dag" (p. 83);
in Lent, "paa disse efterfølgende Søndage / lige som paa denne Søndag Inuocauit" (p. 150); from the second
day of Easter, "paa vor Herris Himmelfards dag / oc alle Søndage mellom Paaske oc Pindze dag" (p. 220); and
from the first Sunday after Trinity, "her fra oc til Aduenten / vden ny Introitus oc Offer sang / der settis
paa nogre aff Søndagerne eller Festerne" (p. 293). The Sundays after Trinity take a new Danish introit and
offertory every four Sundays: Trinity Sunday's introit, with Pentecost's *Kom hellig Aand O Herre Gud* as
the offertory "ind til Dominicam quintam", St John the Baptist's from the fifth Sunday "til Dominicam
Nonam", then the
ninth's, the thirteenth's, the seventeenth's (All Saints' too) and the twenty-first's, which are sung with
Trinity 23's Latin introit "sidste til Aduent Søndag / huor som i nogre Aar flere Søndage indfalde" (p.
425).

`merge_hymnals.py` loads the Danish hymns of these orders, 333 rows on 75 days, as one witness,
`Jesperssøn, Graduale (1573)`, with sources such as `Jesperssøn, Graduale (1573) (via its order of the Mass
for the Sundays and feasts; item 1, Danish introit, p. 1, PDF p. 21)`, which name the part of the Mass:
Danish introit, Danish Alleluia, sequence, after the sequence, before the text, before the Passion, after
the sermon, offertory, at communion, after the blessing, at Vespers. An order is loaded on each day it is
kept, as Vopelius's list for Easter Day "as also" the four Sundays after it is: the Advent order on the four
Sundays of Advent; St Stephen's on the days to the third Sunday after the Epiphany; the Lenten order on the
Sundays of Lent and Palm Sunday; Easter Monday's on the Sundays after Easter, the Ascension and Exaudi; and
on each Sunday after Trinity the sequence, the song after the blessing, and the introit and offertory of
its four Sundays. The days are the year's, Advent 1 to Trinity 27, with Christmas, St Stephen, St John,
New Year and the Sunday after it, the Epiphany, the Purification, the Annunciation, Maundy Thursday, Good
Friday, the second and third days of Easter and Pentecost, the Ascension, Trinity Sunday, St John the
Baptist, the Visitation, St Michael and All Saints; none is new to the database.

Not loaded: the hymns of every Mass — the Danish Kyrie, *Alleniste Gud i Himmerig*, *Wi tro alle sammen
paa en Gud*, the stanza *Ære være Gud Fader i Himmerig* (of *Nu er oss Gud miskundelig*) after the sermon,
the Sanctus *Dig være loff oc priss* (the Christmas trope *Tibi laus*), the communion hymns *O Guds lam
vskyldig*, *Jesus Christus er vor salighed* and *Gud være loffuit*, and the closing *Forlæ oss met fred
naadelig* and *Beholt oss Herre ved dit Ord*; the Latin chants, among them the sequences, *Resonet in
laudibus* and the Te Deum, sung with or instead of the Danish that is loaded; and the services of its last
part, for the Wednesday prayer days ("Om odens dags Bede dage", with *O Herre Gud benaade mig*, *Fader vor
vdi Himmerig* and the Danish litany), the bridal Mass and the clergy's calends ("Preste Calent"), and the
responsories.

`hymn_tables/Jespersson_1573_Graduale_Hymns.csv` has a row for each: the day's heading as the book prints
it, the day, the part of the Mass, the page where the hymn is printed and its PDF page, the first line as
the book prints it, a literal English gloss, the original, its language and how sure the identification
is, the lexicon's hymn, `same_as`, and a note that quotes, with its page, the rubric that gives the hymn the
day, and says what the hymn is.

**The workbook.** `hymns.xlsx`, and so Appendix 8.A, takes only two parts of the order: the Danish Alleluia
of the country churches (Epiphany 4 to Maundy Thursday, the Purification and the Visitation) and the songs
from the pulpit, before the text and after the sermon (the Christmas songs from Christmas Day to
Candlemas, *Christ stod op aff Døde* from Easter to Exaudi, the first stanza of *Nu bede wi den hellig
Aand* at Pentecost, *Jesus oppaa Kaarssit stod* on Good Friday and the Danish Te Deum on St Michael's
day), with Good Friday's *Nu bede wi den hellig Aand*, sung before the priest goes up to read the Passion:
51 rows on 38 days, eight hymns (`JESPERSSON_PARTS` in `export_xlsx.py`). `hymns.db` keeps the whole
order.

**Originals.** Of its 48 hymns, 34 are named by more than their first lines. 30 are hymns of the lexicon:
25 German hymns of Luther and his contemporaries in Danish, among them *Herr Christ, der einig Gotts Sohn*,
*Nun bitten wir den Heiligen Geist*, *Ein feste Burg* and *Es spricht der Unweisen Mund wohl*; *Guds Søn er
kommen aff Himmelen ned* is *Es ist das Heil uns kommen her* and *Gud Fader oc Søn oc Hellig Aand* is *Nun
freut euch, lieben Christen gmein*, each with a first stanza of its own and the rest the German's stanza
for stanza; *Fra Menniskien haffuer ieg vend min hu*, on Psalm 25, is *Von allen Menschen abgewandt*,
probably, by its first line. Five are the Danish of Latin pieces: the sequences *Grates nunc omnes* and
*Victimae paschali laudes*, *Puer natus in Bethlehem*, the antiphon *Veni Sancte Spiritus, reple* (the
lexicon's *Komm, Heiliger Geist, erfüll die Herzen deiner Gläubigen*) and the Te Deum. *All den gantske
Christenhed*, sung "Lige saa paa Danske / vnder de samme Noder" after *Resonet in laudibus*, has the Latin's
refrain and is named by it, probably, as Riga's row is; *O Jesu Christ som Mandom tog* is Olavus Petri's
Swedish *O Jesu Christ, som mandom tog*, probably, as the Finnish Evankeliumikirja names it. Two are named
as Landstad's list and the *Psalmebog for Kirke og Hjem* name the same old Danish songs (`same_as`): *Den
signede dag er oss beteed* and *Det hellige Kaarss vor Herre selff bar*. Fourteen keep their Danish first
lines, among them the Christmas introit *Nu er fød oss Jesus Christ*, the village Alleluias on Psalm 117,
*Haleluia det bør oss altid siunge* and *Loffuer Gud i Hedninger alle*, *Wi arme Adams børn alle*, the
Lenten verses sung between the stanzas of *Nu bede wi den hellig Aand*, the Easter song *Ærens Konning / O
Christe*, a Regina caeli made Christ's, and the Ten Commandments, *Gud Fader vdi Himmerig*.

**What it shows.** In the workbook, six of its eight hymns are hymns that another witness has, in 36 of its
51 references, and 16 references, on 14 days, give a hymn that an old German witness gives on the same day:
*Gelobet seist du, Jesu Christ* (30 old witnesses) and *Ein Kindelein so löbelich* (8) at Christmas, *Da Jesus
an dem Kreuze stund* on Good Friday (13), *Christ ist erstanden* at Easter (23), *Nun bitten wir den Heiligen
Geist* at Pentecost (27) and the Te Deum on St Michael's day (5); and on the Sundays after Christmas and
Easter the feast's songs, which one or two old witnesses keep there too. The two village Alleluias, on Psalm
117, are its own. It shares 10 references with Vopelius's Kirchen-Ordnung, 2 with Landstad's list and 1 with
Guldberg's hymnal. In `hymns.db`, where its whole order is, 34 of its 48 hymns are other witnesses', and its
standing sequence, *Nun bitten wir*, is in 53 of its 333 rows.

**Appendix 8.A.** It is an old witness in another language than German, which the table does not count
(`DANISH`, with Guldberg's hymnal, in `OTHER_LANGUAGES` of `appendix_8a.py`); like the workbook, the table
takes only its Danish Alleluia and its songs from the pulpit. Counted alone, it would change seven days:
Easter Monday would have *Christ ist erstanden*, its Easter song from the pulpit, as a hymn of the
witnesses (3 of 5, with Bach's usage and Sartorius's list), in place of the assigned hymns; Quasimodogeniti
would gain it too (3 of 11), level with *Christ lag in Todesbanden*; on Christmas Day *Vom Himmel kam der
Engel Schar* would fall below the line (19 of 38); the Sunday after Christmas, Quinquagesima and Palm
Sunday would lose their hymns on the line (the book's §8.A.4); and on Good Friday *Christus, der uns selig
macht* would fall below three fifths of *Da Jesus an dem Kreuze stund*, its song after the sermon (8 of 18, to
14). On Pentecost it would bring *Nun bitten wir
den Heiligen Geist* level with *Komm, Heiliger Geist, Herre Gott* (28 of 34 each); counted with Guldberg's
hymnal, Pentecost would have *Nun bitten wir* at its head by 29 of 35. Counted with the Finnish, Slovak,
Czech and Hungarian lists, it would also drop *Es spricht der Unweisen Mund wohl* on Sexagesima (9 of 37).

#### The Icelandic Graduale (1594, 1607, 1691)

The *Graduale* ("Grallari"), *Ein Almenneleg Messusöngs Bok*, is the Mass book of the Icelandic church, its
chants and hymns with music, which Guðbrandur Þorláksson, bishop of Hólar, issued at Hólar in 1594 ("af H.
Gudbrand Thorlakssyne"). It was printed again at Hólar in 1607 ("Þrentad ad nyiu a Holum j Hiallta Dal"),
and in later editions, the sixth at Skálholt in 1691 ("Editio VI. Þrykt j Skalhollte af Jone Snorrasyne").
The three are `Hymnal Index/Hymnal PDFs for hotd/Hólar 1594/`, `Hólar 1607/` and `Skálholt 1691/`, each in
two files, scans without a text layer read on the page images; the Hólar books are unpaged, and Skálholt's
book page is its PDF page less 31. `merge_hymnals.py` loads them as three witnesses, `Graduale (Hólar,
1594)`, `Graduale (Hólar, 1607)` and `Graduale (Skálholt, 1691)`, from
`hymn_tables/Holar_1594_Graduale_Hymns.csv`, `Holar_1607_Graduale_Hymns.csv` and
`Skalholt_1691_Graduale_Hymns.csv` (written by the editor's script from the transcription), with sources
such as `Graduale (Hólar, 1594) (via its Masses for the Sundays and feasts; item 1, Alleluia hymn, PDF p.
32)` and `Graduale (Skálholt, 1691) (via its Masses for the Sundays and feasts; item 1, Alleluia hymn, p. 4,
PDF p. 35)`.

**What is loaded.** The book gives the great feasts (Christmas, Easter, Pentecost, Trinity Sunday) a Latin
Mass and, "where the Mass is not sung in Latin", a Mass in Icelandic; the other Sundays it gives their
Latin introit and alleluia with music and an Icelandic order: an opening hymn for the introit ("Introitus j
Modurmale"), the Kyrie and Gloria, a hymn for the Alleluia ("Haleluia"), a sequence ("Sequentian"), the
Creed, verses before and after the sermon, and hymns at the communion and after the blessing. The hymn for
the Alleluia and the sequence are loaded, each named in its row's source (`Alleluia hymn`, `Sequence`), and
the sequence the Latin Mass prints at Christmas (*Grates nunc omnes*), Easter (*Victimae paschali laudes*,
with "Christur reis upp", *Christ ist erstanden*, between its verses), Pentecost (*Veni sancte Spiritus*)
and Trinity Sunday (*Benedicta semper sancta sit Trinitas*), `Sequence (Latin Mass)`: 97 rows in 1594 (69,
24 and 4), 99 in 1607 (68, 27, 4) and 114 in 1691 (70, 40, 4). The workbook takes all three parts. Not
loaded: the opening hymns, the hymns of the Ordinary, the communion and closing hymns, the Latin introits
and alleluias, and the Litany. Each row's `day_printed` is the heading under which the book gives the hymn
or the rule, where it was read; the note quotes the rule and its PDF page.

**The rules.** As in Jesperssøn's Graduale, a season's hymns are printed under its first day and kept by
rules, and each day has what the rules give it:
- Advent: the Alleluia hymn *Glediest j Drottne aller kristner Menn* ("Haleluia sem syngiast skal Um Jola
  føstu tymann", on Philippians 4) on the four Sundays; the sequence *Nu bidium vier heilagan Anda* (*Nun
  bitten wir den Heiligen Geist*) on the first, and in 1607 and 1691, whose rules give the others the first
  Sunday's order ("Og so skal syngia alla Sunnudaga sem nu er til giort"), on all four.
- Christmas: *Eitt Sueinbarn fædt oss sannliga er* and the sequence *Nu vilium vier aller þacka Gude* (*Grates
  nunc omnes*) on the three days of Christmas, New Year, the Sunday after it, the Epiphany, its Sundays
  "Intil Kindelmessu" and the Purification, "so sem annan Dag Jola". The Sunday after Christmas has only its
  Latin introit and alleluia in 1594 and 1607; 1594's "Haleluia i Modurmale um allan Joltyma" gives it the
  Alleluia hymn, and 1691 gives it the second day's whole order.
- Epiphany 4-6: "Kyrie/ Gloria/ Haleluia/ Credo ... allt so sem Dominica prima Adventus": the Advent
  Alleluia, and no sequence.
- Lent: "Haleluia um alla Føstu", *Drottenn Gud gior ei vid oss epter Syndum vorum*, the Icelandic of the
  Lenten tract *Domine non secundum peccata nostra*, Quinquagesima to Palm Sunday, with no sequence.
  Septuagesima and Sexagesima, the Annunciation and Maundy Thursday name none.
- Easter: *Haleluia sætlega syngium vier* and the sequence *Paska Lamb vier heilagt høfum* (*Victimae
  paschali laudes*) on Easter Day, the second and third days ("allur saungur ... sem a Paskadagenn"), the
  Sundays to Ascension, Ascension Day ("allt so sem annan Dag Paska") and the Sunday after.
- Pentecost: in 1594 and 1607 the day has only the Latin Mass, with *Veni sancte Spiritus*; the second and
  third days take the Advent Alleluia ("So sem Dom. j adventu") and the sequence *Kom Gud helge Ande hier*,
  the Icelandic of *Veni sancte Spiritus*. 1691 gives the day a Mass in Icelandic too, whose Alleluia hymn,
  *Haleluia allt Folk nu a*, is on Psalm 117, as Jesperssøn's village Alleluias are; the second and third
  days keep it.
- Trinity Sunday: *Heyr þu hin Sæla Blessada Dyrdarfulla Þrenning*, the Icelandic of the Latin Mass's
  alleluia *O beata, benedicta, gloriosa Trinitas*, and the sequence *O þu gøfugliga Þrenning*, which follows
  *O adoranda Trinitas, o veneranda unitas* clause by clause ('probable').
- After Trinity: *Heyr þu hin sæla* "so framveigis til Dominica x", and from the 10th Sunday *Haleluia
  sætlega syngium vier* "so sem a Paskadagen og so framvegis jnn til Adventu", to the 27th. In 1594 and 1607
  these Sundays have no sequence. In 1691 the first three have *O þu gøfuglega Þrenning* ("Haleluia/ Heyr þu
  hin sæla. Seqventian/ O þu gøfuglega Þrenning"), the next three "allur annar Saungur ... sem fyrsta
  Sunnudag epter Trinitatis", and the seventh to ninth, whose heading names only their own introit and
  closing hymn, are taken to keep it until the 10th, where the new Alleluia hymn is named without one.
- Saints' days kept "sem fyrerfarande Sunnudag" take what every Sunday they can follow has: St John the
  Baptist (after Trinity Sunday to the 5th Sunday) *Heyr þu hin sæla*, with 1691's sequence; the Visitation
  the same (1594 and 1607 name it outright); St Michael and All Saints *Haleluia sætlega syngium vier*.

**The blocks.** It is the opening hymns, not the Alleluia hymns, that go in blocks after Trinity, and in
threes in all three editions: Trinity 1-3 *Gud vor Fader vertu oss hia* ("Dominica Prima post Trinitates
... Allt til Dominicam quartam", until the fourth), 4-6 *Lifande Gud þu lit þar a*, 7-9 *Kiært Lof Gudz
Kristne alltijd*, 10-12 *Heimele vort og Husen med*, 13-15 *Konung David*, 16-18 *Til þijn Heilage Herra
Gud*, and so on; 1691 names its blocks in its headings ("Þann I. II. og III. Sunnudag epter Trinitatis").
The Alleluia hymn changes only at Trinity Sunday and at the 10th Sunday.

**Originals.** The three editions have twelve hymns. Four are the lexicon's (*Nun bitten wir den Heiligen
Geist*, *Grates nunc omnes*, *Victimae paschali laudes*, *Veni sancte Spiritus*), in Icelandic or in Latin;
three are named by the Latin they translate (*Domine non secundum peccata nostra*, *O beata, benedicta,
gloriosa Trinitas*, *O adoranda Trinitas*); five keep their first lines, the Alleluia hymns of Advent,
Christmas, Easter and 1691's Pentecost and the Latin *Benedicta semper sancta sit Trinitas*. Where a later
edition spells a first line otherwise ("christner", "Sveinbarn"), the first edition's names it (`same_as`).

**What it shows.** Its sequences are Jesperssøn's: day by day, *Nun bitten wir* in Advent, *Grates nunc
omnes* from Christmas to the Purification and *Victimae paschali laudes* from Easter to the Sunday after
Ascension are the sequences of the Danish gradual on the same days (20 of the 24 Icelandic sequence rows of
1594, 24 of the 40 of 1691). Its Alleluia hymns are its own: none is another witness's hymn. In the
workbook, its sequences agree with old German witnesses only at Christmas (*Grates nunc omnes*, one),
Easter (*Victimae paschali laudes*, three) and Pentecost (*Veni sancte Spiritus*, three).

**Appendix 8.A.** They are old witnesses in another language than German, which the table does not count
(`ICELANDIC`, with the *Vísnabók*, in `OTHER_LANGUAGES` of `appendix_8a.py`). The four Icelandic books
together would change eleven days. Quasimodogeniti would have *Victimae paschali laudes* alone (4 of 14),
*Christ lag in Todesbanden* and *Haleluia sætlega syngium vier* falling under a quarter (3 each); Easter
Monday would have these two (3 of 8 each) in place of the assigned hymns, and Pentecost Monday *Veni sancte
Spiritus* (3 of 9); the Sunday after New Year would gain *Grates nunc omnes* and *Eitt Sueinbarn fædt oss
sannliga er* (3 of 8 each), beside *Wo Gott der Herr* (4). Elsewhere they only add witnesses: *Wo Gott der
Herr* would fall below the line on the Sunday after Christmas (3 of 15), *Allein zu dir, Herr Jesu Christ* on
Epiphany 3 (6 of 26), *Nun freut euch, lieben Christen gmein* on Palm Sunday, *Kommt her zu mir, spricht
Gottes Sohn* on Trinity 1 (8 of 33), and *Ihr lieben Christen, freut euch nun* on the last Sundays (7 of
32); Quinquagesima's *Durch Adams Fall* (5 of 24) would be under a quarter, shown as the editor's
assignment; and on Lent 5 *Wo Gott der Herr* (6 of 26) would be under a quarter too, and the day without a
hymn. Counted with the other five groups, they would also drop *Es ist gewisslich an der Zeit* on Advent 2,
*Hilf Gott, wie geht das immer zu* on the Sunday after Christmas (4 of 18), *Es ist das Heil uns kommen her*
on Trinity 11, *Ich ruf zu dir, Herr Jesu Christ* on Trinity 19, *Allein zu dir* and *Herr Jesu Christ, wahr
Mensch und Gott* on Trinity 24 and *Es wird schier der letzte Tag herkommen* on the last Sundays, and give
Easter Monday *Christ ist erstanden* beside the graduals' two (3 of 11 each).

#### The Finnish Evankeliumikirja (2021)

The Gospel book of the Evangelical Lutheran Church of Finland, *Evankeliumikirja* (Kirkkokäsikirja II;
approved 1999, the revised edition approved 2021; "Hymnal Index/Hymnal PDFs for hotd/Finland 2021.pdf",
794 pages with a text layer), gives each Sunday and holy day its readings, prayers and hymns. The hymns are
recommendations ("Virsisuositukset"), by number in the church's hymnal of 1986 (*Virsikirja*), in three
groups: "A", the opening hymns (*alkuvirsi*); "Pv", the hymns of the day (*päivän virsi*), the chief
hymn after the readings; and "Lisäksi", further hymns, most of them from the supplement of 2016. Only the
hymns of the day are loaded: 302 on 79 days, two to five a day, 266 hymns. A few are prescribed with their
stanzas ("151:8–11"); the book then prints the first line of the first stanza sung, and the row gives the
hymn's own first line and notes the stanzas. The eves and weekdays (Christmas Eve, New Year's Eve, the
eve of Pentecost, the weekdays of Holy Week and of Easter week) have no hymn of the day and are not loaded.

The Sundays after Pentecost are counted from Pentecost, so that the 2nd is `Trinity 1`, as LBW's are. The
Apostles' day, the Transfiguration and the Reformation take the places of the 6th, 8th and 22nd Sundays
after Pentecost, and are `St Peter and St Paul (29 June)`, `Transfiguration` and `Reformation (31 Oct)`;
the second Sunday before Advent, the Sunday of watching (the wise and foolish virgins), is `Trinity 27`,
and the last, Judgment Sunday (Christ the King), `Trinity 26`, as the Church of Ingria's are. The 1st
Sunday after the Epiphany, the Baptism of Christ, is `Baptism of Christ (Octave of Epiphany)`; Christmas
night and morning are `Christmas (Midnight)` and `Christmas (Dawn)`; Easter night is `Easter Vigil`.
Three days are new to the database: `Creation Sunday`, `Family Sunday` and `Independence Day (Finland, 6
Dec)`. `merge_hymnals.py` loads the 302 as one witness, `Finnish Evankeliumikirja (2021)`, with sources
such as `Finnish Evankeliumikirja (2021) (via its hymns of the day; item 1, no. 3, PDF p. 15)`.

**Originals.** What each hymn is comes from the church's own account of its hymns at virsikirja.fi, whose
page for each hymn gives its original's first line ("Virren tarina") and its author, translators and
revisers; the pages of the 266 hymns were read in December 2026. A hymn is named by the lexicon where its
original is one of the lexicon's German or Latin hymns (36 rows: Luther's, Gerhardt's *Wie soll ich dich
empfangen*, the *Victimae paschali laudes*, the *Vexilla regis*), else by the index's row for its original
(35: German hymns the lexicon lacks, such as Schmolck's *Hosianna! Davids Sohn* and Tersteegen's *Gott ist
gegenwärtig*, and English ones, such as *How sweet the name of Jesus sounds* and *For all the saints*), else
by its original's first line (129: Swedish, Danish, Norwegian, Estonian, Hungarian, Dutch, Icelandic,
Greek, Latin and German hymns that neither has). The other 102 rows are Finnish hymns, named by their own
first lines, with those whose original the site gives as an older Finnish text. The lexicon's matching of
titles was checked by hand: Schmolck's *Wachet auf, ihr faulen Christen* (no. 150) is not *Wachet auf, ruft
uns die Stimme*, Aquinas's *Pange lingua gloriosi corporis mysterium* (no. 221) is not the lexicon's *Pange
lingua*, which is Fortunatus's, and Schmolck's *Was Gott tut, das ist wohlgetan* (no. 387) is TLH 571's,
not Rodigast's. Three are probable: no. 107, which joins two Latin hymns (*Jesu nostra redemptio* and
*Ascendit Christus hodie*); no. 446, Grundtvig's Danish of *Nun bitten wir* (hymn 113); and no. 477, whose
first stanzas are Lobwasser's and the rest *Mag ich Unglück nicht widerstahn*. It is a modern witness
(`MODERN`), which the table of Appendix 8.A does not count.

#### The Lutheran Hymnary (1913)

*The Lutheran Hymnary* (Minneapolis: Augsburg Publishing House, 1913), published by authority of the
three Norwegian Lutheran synods in America, is in the Lutheran Hymn Index already (`TLHy`; the scan is
`Hymnal Index/Hymnary Tables and PDFs/TLHy/TLHy.pdf`). Its section "The Church Year" (nos. 157-517)
gathers its hymns under the Sundays and holy days, as Landstad's book does: each right-hand page is
headed by its day ("Fourth Sunday in Advent"), and a hymn that opens a day on a left-hand page, whose head
is "The Church Year", names the day in its own heading. The text layer has lost most of these small
headings, so the days were read from the page heads in the images, page by page. `merge_hymnals.py`
loads them as one witness, `The Lutheran Hymnary (1913)`: 361 hymns on 65 days and the season of
Lent, from Advent 1 to the twenty-sixth Sunday after Trinity, with Christmas Eve, New Year's Eve, the Sunday after New Year, Holy
Thursday and All Saints' Day, which stands between Trinity 21 and 22 as in Landstad
(`TLHy_1913_Church_Year_Hymns.csv`). The book does not say which of a day's hymns is to be the hymn of
the day; a day has from one hymn (New Year's Eve) to twenty-two (Christmas). Its general hymns for "Lent
and Passion Week" (nos. 296-309), between Palm Sunday and Holy Thursday, are loaded on the season, `Lent`,
as the seasonal hymns of other lists are (Advent, Lent, Christmas season and so on).

Each hymn is its own row of the index, by its TLHy number, and is named by it, by the lexicon where the
row is one of its hymns (38 rows; TLHy 334 is Weisse's *Christus ist erstanden*, not the Leise, below). The first line is the index's (`tlhy_index`), and the original is
given where the index's table of TLHy originals confirms it (111 rows). The page is the hymn's first, or
the range of pages it begins in where it begins within a page. Notes:

- The index puts TLHy 384 on two rows, both of Gerhardt's *Ich singe dir mit Herz und Mund*; it is taken
  as that of TLH 569.
- The page heads leave open whether no. 336 closes Easter or opens the first Sunday after Easter, whose
  head stands over its last stanza; it is taken as Easter, since its heading names no day, as that of
  every other hymn that opens a day on a left-hand page does.

It is a modern witness, and Appendix 8.A does not count it.

#### The Church Book (1868)

The General Council's *Church Book, for the Use of Evangelical Lutheran Congregations* (1868) is in the Lutheran
Hymn Index already (`CBUELC`, from Hymnary.org's table of its music edition of 1872). The scan in the repository,
`Hymnal Index/Hymnary Tables and PDFs/CBUELC/Church_Book_for_the_Use_of_Evangelical_Lutheran_Congregations.pdf`,
is a printing of 1900 (Philadelphia: General Council Publication Board; copyright 1891), whose hymns open with a
"Table of Hymns for Sundays, Festivals, and other Occasions" (PDF pp. 7-8, the book's pp. 446-447). It gives each
day its hymns by number, with ranges ("113-116", "123-4"): from five (Corner-stone Laying) to fifty-three (Holy
Week), eleven to thirty-five on a Sunday, and no chief hymn among them. It was read on the page images: the scan's
text has the numbers right, but it gives the lists from the eighth Sunday after Trinity on to the Sunday before,
and runs the Harvest Festival's line into the Reformation's. `merge_hymnals.py` loads it, each range hymn by hymn
and a number given twice for one day once, as the witness `Church Book (1868)`: 1,283 rows on 73 days
(`CBUELC_1868_Table_of_Hymns.csv`). A row gives the day as the table prints it, the hymn's number and first line,
and the page of the table.

**Days.** The table's days are this database's: Whitsunday is `Pentecost`, Easter Eve `Holy Saturday`, "Apostles'
and Saints' Days" `Common of Apostles`, the Day of Humiliation `Day of Repentance (Bußtag)`, Church Consecration
`Church Dedication` and Burials `Burial`. New to the database are `Ash Wednesday & Lent`, its one list for both,
which the workbook puts with Ash Wednesday; `Harvest Festival`, which the table keeps apart from Thanksgiving;
`Missions` (its Mission Services); and `Laying of a Corner-stone`.

**Names.** Each hymn is named by its row of the index, by its CBUELC number (lettered `a` for the 16 hymns the
music edition prints twice, to two tunes), and by the lexicon where the row is one of its hymns. The printing of 1900
ends with 62 "Additional Hymns" (589-650), which the enlarged book added (the translations of Joseph A. Seiss among
them are dated 1890) and Hymnary.org's table of the music edition of 1872 lacks; the index's CBUELC column now has
them too, from the scan's index of first lines and, for the numbers it lost, the hymn pages (the Hymn Index's
README, step 24). The table cites 51 of them, in 126 rows. Most are on the rows of the same texts in later books of
the General Council's line, the Common Service Book (CSB) and the Common Service Book with Hymnal (TBW'07), and in
others: *Beautiful Saviour! King of Creation!* (616) is LSB 537's row, *The Church's one foundation* (628) LSB
644's, and the composite *The Royal Standard forward goes* (606), which the book heads *Vexilla Regis prodeunt*, LSB
455's, where CSB has the same text. 597, Seiss's *All praise, Lord Jesus Christ, to Thee*, headed *Gelobet seist Du,
Jesu Christ*, is on the row of Luther's Christmas hymn, and so named by the lexicon; 622, *In my grief I now draw
near*, the "Second Part" of Neumeister's *Jesus nimmt die Sünder an*, is on the row of its first part, 621 (LSB
609); and 610, Haweis's *The happy morn is come!*, and 646, *O God, Thy grace and blessing give*, are rows of their
own. In all, 1,221 rows are named by the index's row and 62 by the lexicon (21 hymns: *Wie schön leuchtet der
Morgenstern*, *Veni sancte Spiritus*, *Aus tiefer Not schrei ich zu dir* and others).

**What it shows.** Its 1,283 rows give 528 hymns of the workbook, every one with an English title, and 286 of them
another witness's. 156 rows give a hymn that another witness gives on the same day, most of them with *The Lutheran
Hymnary* (64), the New Mitre Hymnal (24), *Common Praise* (23), Reuning (16), Wordsworth's *The Holy Year* (15) and
the Elberfeld hymnal (15).

It is a modern witness (`MODERN`), and Appendix 8.A does not count it. Like Landstad's book, the Elberfeld hymnal
and the other lists that give a day several hymns, it names no hymn of the day, and the workbook counts each of
its hymns as it counts a chief hymn.

**Other printings.** The table was printed in two forms, and the other printings are not loaded. Those of 1891,
1892, 1893 and 1901 (archive.org `churchbookforus00gene`, `churchbookforus00coungoog`, `churchbook00gene`,
`churchbookforusegene`) have the table loaded here: the text of the scan of 1893 gives 1,282 of its 1,283 numbers.
Those of 1868, 1869 and 1876 (`churchboose00gene`, `churchbook69gene`, `churchbforu00gne`) have its first form,
without the additional hymns 589-650, which are 126 of the loaded rows, on 38 days. On the 62 days whose lines can
be read in those scans, 990 of the other 1,030 numbers are there already; the scans misread some of the last 40, and
the enlarged table may have added others.

#### Seven Lutheran lists of 1812-1885

These lists are from the 19th century: two from the Henkels in Virginia, one from Ohio, one from Denmark, and three
from Germany (a pastor's lectionary, a village's custom, and a pastor's proposals). Each row is keyed to the Gospel or
the Epistle where the source tells which, and to its place in the service where the source gives one.

- *Henkel 1812.* Paul Henkel, *Das neu eingerichtete Gesang-Buch* (2nd edition, New Market, Virginia: Ambrosius Henkel
  und Co., 1812; preface and first edition of 1810): archive.org `dasneueingericht00henk`. Nos. 8-103 stand under the
  Sundays and feasts, each heading naming the day's Gospel and Epistle. They are set "nach dem Inhalt der so genannten
  Evangelien", says the preface, though no one is bound to preach on the Gospels. So they are keyed `Gospel`; only
  Easter's no. 56, which paraphrases the Epistle, is keyed `Epistle`. The scan's text is poor, and the first lines
  were read on the page images.
- *Henkel 1838.* His *Church Hymn Book*, 2nd edition, enlarged by his son Ambrose for the Tennessee Synod (New Market:
  Solomon Henkel, 1838): `churchhymnbook00henk`. Nos. 17-308 are "for the Gospels and Epistles throughout the
  ecclesiastical year", two or more to each text, so that each row has its reading. The first edition, of 1816
  (`churchhymnbookco00henk`), has an earlier and shorter list, about one hymn to each of 57 Gospels and 50 Epistles.
  It is not loaded; nor is a further edition of 1857 (`churco00henk`).
- *Danish 1855.* *Psalmebog til Kirke- og Huus-Andagt*, read in the 81st printing (Copenhagen: Vajsenhuset, 1893),
  `psalmebogtilkir00folkgoog`. Its "Fortegnelse over Høimesse-Psalmer" (pp. X-XII) names one psalm for the High Mass
  of each Sunday and feast. The list gives no reading; the `part` is `High Mass`.
- *Löhe 1861.* Wilhelm Löhe, *Die Episteln und Evangelien des Kirchenjahres, sammt Collecten und Verzeichniß passender
  Psalmen und Lieder* (Nürnberg: U. E. Sebald, 1861), a lectionary for the altar: `10524512bsb`. After each day's
  Gospel come psalms and hymns. The hymns for the Epistle are divided from those for the Gospel "durch einen kleinen
  Querstrich", and the rows are keyed by it. None of the hymns, he says, is his own choice: he wanted a table "nach
  dem Geschmack der früheren lutherischen Kirche", and took it chiefly from old books, among them a Nürnberg
  lectionary and Philipp Hahn's *Kirchenbuch* (Magdeburg, 1692). Newer tables, such as that of Burg's hymnal (he had
  the printing of 1757), helped him only a few times.
- *Ohio 1870.* The Ohio Synod's *Gesang-Buch für Gemeinden des Evangelisch-Lutherischen Bekenntnisses* (Columbus:
  Schulze und Gassmann, 1870), `gesangbuchfrgem00unkngoog`. Its "Liederverzeichniß zu den Perikopen" (pp. 607-608)
  gives, mostly, three hymns for the Epistle and three for the Gospel, by number. Six Sundays have a second Epistle, a
  second Gospel or both, with three hymns more to each.
- *Altenhausen, c. 1870.* Th. Plügge, "Liturgische und gottesdienstliche Einrichtungen in einem magdeburgischen Dorfe
  um die Mitte des vorigen Jahrhunderts", *Siona* 27 (1902), pp. 9-10 and 98-99 (`siona-27`). Plügge was organist
  there from 1870 to 1875, and writes from memory. Pastor and cantor kept to the same hymns from year to year.
- *Kern 1885.* F. Kern of Altdorf near Nürnberg, "Vorschläge bezüglich der in den Hauptgottesdiensten der Sonn- und
  Festtage des Kirchenjahres zu singenden Lieder", *Siona* 10 (1885), pp. 55-64 and 71-80 (Munich, `bsb11648779`). For
  the Gospel and for the Epistle he proposes an opening hymn, a chief hymn (*Hauptlied*) that suits the sermon's text,
  and closing stanzas, by number in the Bavarian hymnal of 1854.

| List | Rows | Days | Hymns to a day | Gospel | Epistle | Other |
|---|---:|---:|---|---:|---:|---|
| Henkel 1812 | 96 | 65 | mostly one | 95 | 1 | |
| Henkel 1838 | 292 | 67 | 4 to 10, mostly 4 | 158 | 134 | |
| Danish 1855 | 67 | 67 | one | | | 67 without a reading |
| Löhe 1861 | 549 | 97 | 2 to 9 | 271 | 196 | 82 without a reading |
| Ohio 1870 | 456 | 72 | 6, 9 or 12 | 225 | 231 | |
| Altenhausen, c. 1870 | 82 | 32 | 1 to 11 | | | 82 without a reading |
| Kern 1885 | 580 | 74 | 3 to 16 | 233 | 199 | 148 for both |

**Places in the service.** Two of the lists give them.

| Place | Kern | Altenhausen |
|---|---:|---:|
| Opening hymn | 166 | 28 |
| Chief hymn | 169 | 40 |
| Chief and closing hymn (one hymn, its last stanzas sung at the end) | 140 | |
| Opening or chief hymn (Kern: opening, chief or closing) | 5 | 7 |
| Closing stanzas or closing hymn | 98 | 1 |
| After the sermon; before the rite of confirmation | 2 | |
| Vespers and the afternoon service | | 6 |

`hymns.db` has every place. `hymns.xlsx` takes only the chief hymns: 314 of Kern's rows and 47 of Altenhausen's
(`WORKBOOK_PARTS` in `merge_hymnals.py`). In Altenhausen the service closed as a rule with the last stanza of the
chief hymn, and the text of the sermon had no part in the choice, so no row has a reading.

**Days.** New to the database are `Confirmation` and `King's Birthday and Name Day (Bavaria)`, from Kern, and
`Epiphany season`, from Altenhausen, for the hymns that Plügge can no longer give to a Sunday. Its other hymns of that
kind are under `Trinity season`. A hymn sung on every Sunday of a season is on each of them, with a note. Where Löhe
refers to another day ("Siehe Pfingstabend"), that day's hymns are written out with a note and no reading. A day of
his without the rule also has none; on Sexagesima and Palm Sunday a gap stands in its place. His Holy Monday, Holy
Tuesday and Good Friday name only parts of a hymnal ("Passionslieder") and have no row. Ohio's list sends church
dedication, harvest, the Reformation and mission feasts to the hymnal's own sections.

`merge_hymnals.py` loads them as `Henkel, Gesang-Buch (1812)`, `Henkel, Church Hymn Book (1838)`, `Psalmebog til
Kirke- og Huus-Andagt (1855)`, `Löhe, Episteln und Evangelien (1861)`, `Ohio Synod hymnal (1870)`, `Altenhausen (c.
1870)` and `Kern, Siona (1885)`, with sources such as `Kern, Siona (1885) (via his hymns for the chief services; item
1, Gospel, opening hymn, no. 44, PDF p. 62)`. The CSVs are `Henkel_1812_Gesangbuch.csv`,
`Henkel_1838_Church_Hymn_Book.csv`, `Danish_1855_High_Mass_Psalms.csv`, `Loehe_1861_Episteln_Evangelien.csv` (with a
column of its psalms besides), `Ohio_1870_Pericope_Hymns.csv`, `Altenhausen_1870_Village_Hymns.csv` and
`Kern_1885_Service_Hymns.csv`. The PDF page is that of archive.org's PDF, one more than the number in the address of
the page image (`…/page/n61`). For Kern it is the number of the image in Munich's viewer, four more than the page of
the journal.

**Names.** One table names the hymns of all seven (`tools/registers/names_1800s.txt`). Where an earlier list has a
hymn under a name of its own, the row takes that name, so that the lists group together.

| List | By the lexicon | By the Lutheran Hymn Index | As another witness names it | By the first line |
|---|---:|---:|---:|---:|
| Henkel 1812 | 8 | 27 | 23 | 38 |
| Henkel 1838 | 0 | 59 | 8 | 225 |
| Danish 1855 | 5 | 11 | 43 | 8 |
| Löhe 1861 | 487 | 42 | 12 | 8 |
| Ohio 1870 | 86 | 214 | 93 | 63 |
| Altenhausen, c. 1870 | 32 | 41 | 9 | 0 |
| Kern 1885 | 116 | 320 | 71 | 73 |

Kern's no. 107 on Good Friday, "Es ist vollbracht", could be any of several hymns and keeps its first line: no scan of
the Bavarian hymnal of 1854 was found to settle it. On the 27th Sunday after Trinity he prints no. 559 twice, the
second time perhaps for another number (noted). Löhe's "bittten" (Trinity 10) is corrected with a note.

**What it shows.** The other witnesses counted here are those loaded before these seven, except where one of the seven
is named.

| List | Hymns | Known from another witness | Hymn-and-day pairs | Shared with another witness | Most often with | Hymns with an English title |
|---|---:|---:|---:|---:|---|---:|
| Henkel 1812 | 95 | 56 | 96 | 46 | Altenburg (16), Lauban (13), Elberfeld (11) | 39 |
| Henkel 1838 | 292 | 39 | 292 | 17 | the Church Book (8), *The Lutheran Hymnary* and Cotterill (5 each) | 67 |
| Danish 1855 | 66 | 58 | 67 | 46 | *Psalmebog for Kirke og Hjem* (35), Landstad (25), the Icelandic hymnal (12) | 12 |
| Löhe 1861 | 150 | 145 | 549 | 445 | Meiningen (303), Gotha (203), Hildburghausen (154) | 129 |
| Ohio 1870 | 262 | 210 | 455 | 220 | Hildburghausen (69), Freylinghausen (65), Altenburg (63) | 176 |
| Altenhausen, c. 1870 | 66 | 66 | 82 | 49 | Altenburg, Lauban and Kern (17 each), Elberfeld (15) | 56 |
| Kern 1885 | 254 | 193 | 518 | 213 | Elberfeld (55), Hildburghausen (54), Altenburg (46) | 176 |

- *Löhe brings back the 17th century.* More than half his pairs, 303 of 549, are Meiningen's of 1683. His commonest
  hymns are the Reformation's: *Vater unser im Himmelreich* (17 days), *Ich ruf zu dir, Herr Jesu Christ* (16), *Nun
  freut euch, lieben Christen gmein* and *Kommt her zu mir, spricht Gottes Sohn* (15 each).
- *Henkel's hymns are mostly his own books'.* 253 of the 292 English hymns are in no other witness, and 39 of the 95
  German ones.
- *The Danish High Mass psalm holds on.* 35 of the 67 are still among the hymns that *Psalmebog for Kirke og Hjem*
  gives for the same day in 1905.
- *Kern and the Ohio Synod* choose from the whole of the hymnal, chorale and later hymn alike, and share 36 pairs with
  each other.

**Philipp Hahn's Kirchenbuch.** The hymn table that Löhe drew on is not found. Hahn (1558-1616) was preacher at the
cathedral of Magdeburg. His *KirchenBuch* came out in 1615; Berlin's scan of that edition (PPN609542028) has nine
tracts and, by the library's table of contents, no list of hymns. The *Neu verbessert- und vollständiges Kirchenbuch*
of 1692 (Magdeburg: Lüderwald, its fifth printing), which Löhe names, is in the library of the cathedral chapter at
Brandenburg, by its printed catalogue; no scan was found. Löhe's list is thus the nearest thing to it in this
database.

**Appendix 8.A.** They are modern witnesses, loaded after the appendix was frozen. They are in `LATER` in
`appendix_8a.py` and are not counted.

#### Six longer registers of 1800-1897

These six hymnals name many hymns for each day, from a handful to some ninety. Three are hymnals of
19th-century churches, Norwegian, Swedish and German (Reuß). The other three, Lüneburg 1800, Görlitz 1807 and Magdeburg
1817, are older hymnals still in print: their choice is the 18th century's, in 19th-century use. Each row is keyed to the Gospel or the Epistle where the source
tells which, and to its place in the service where the source gives one.

- *Norwegian Synod 1870.* *Psalmebog, udgiven af Synoden for den norske evangelisk-lutherske Kirke i Amerika*, read in
  the "second, unchanged edition" (Decorah, Iowa: Synodens Forlag, 1890), archive.org `psalmebog01amergoog`. It is the
  book whose numbers the Lutheran Hymn Index gives as SSB'70. Its register names hymns for each Sunday and feast by
  number. Those that stand first are for the High Mass (`High Mass`); a second group stands under the heading "Aftensang"
  (`evensong`). Lists for Lent, confirmation, weddings, churching, ordination, church dedication, missions, harvest and
  burial follow, with no service named. No reading is given.
- *Reuß 1897.* *Gesangbuch für die Fürstlich Reuß-Plauischen Lande Älterer Linie*, 20th edition (Greiz, 1897),
  `11814992bsb`. Its "Verzeichnis der Evangelien und Episteln der Sonn- und Festtage mit dazu passenden Liedern und
  Liederversen" (pp. XXI-XXXI) gives hymns, and single stanzas of hymns, for each Gospel and each Epistle, by number.
- *Görlitz 1807.* *Das vermehrte Görlitzische Gesang-Buch* (Görlitz, 1807), `10593352bsb`: "Anweisung, was für Lieder
  sich auf die Sonn- und Fest-Tage schicken" (PDF pp. 1016-1029), by number. "Die vor dem Sternlein stehenden Lieder
  gehören zum Evangelio, die darauf folgenden aber zur Epistel": the hymns before the asterisk belong to the Gospel,
  those after it to the Epistle.
- *Magdeburg 1817.* The Magdeburg hymnal (Faber, 1817; preface by Johann Julius Struve), `10593231bsb`: "Register der
  Gesänge so mit den Sonn- und Festtags-Evangelien und Episteln übereinkommen" (PDF pp. 23-38). It lists five to twelve
  hymns for the Gospel and as many for the Epistle, in alphabetical order, by first line and page.
- *Lüneburg 1800.* The Lüneburg hymnal, 12th edition (Lüneburg: Stern, 1800), `10590273bsb`: "Verzeichniß einiger
  Lieder zu den Sonn- und Festtags-Evangelien und Episteln" (PDF pp. 683-698). For each lesson it names six to fifteen
  hymns with their openings (`with opening`), then a row of further numbers (`number only`). The printing of 1770
  (`11288569bsb`) has the same register. The Lüneburg hymnal of 1694, loaded above, is an older book with another
  list: 42 of its 540 hymn-and-day pairs are still here.
- *Swedish 1819.* *Svenska Psalm-Boken af år 1819*, Wallin's hymnal, in an American printing (Chicago: Engberg-Holmberg,
  copyright 1884, title page 1892), `svenskapsalmbok00kyrkgoog`: "Uppgift på psalmer lämpade efter kyrkoårets
  högmessotexter" (pp. XVI-XXIV), by number. For each Sunday and feast it has three lists, one for each High Mass text:
  the old Gospel ("Gamla texten"; `old Gospel`), and the lessons of the first and the second series of new texts (`new
  texts, first year`, `new texts, second year`). The CSV gives each row's lesson (column `lesson`).

| List | Rows | Days | Hymns to a day | Gospel | Epistle | Other |
|---|---:|---:|---|---:|---:|---|
| Norwegian Synod 1870 | 439 | 77 | 2 to 24, mostly 4 to 6 | | | 245 High Mass, 122 evensong, 72 no service |
| Reuß 1897 | 1,502 | 78 | 3 to 39 | 760 | 643 | 99 without a reading |
| Görlitz 1807 | 528 | 74 | 2 to 12 | 273 | 244 | 11 without a reading |
| Magdeburg 1817 | 1,074 | 74 | 10 to 20 | 552 | 512 | 10 without a reading |
| Lüneburg 1800 | 1,518 | 72 | 4 to 46 | 814 | 671 | 33 without a reading |
| Swedish 1819 | 4,367 | 70 | 20 to 93, for the old Gospel 14 to 35 | 4,343 | 24 | |

**No chief hymn.** None of the six marks one hymn as the day's first. The Swedish numbers and Magdeburg's first lines
stand in order, so that even the first place says nothing.

**What the workbook takes.** `hymns.db` has every row. `hymns.xlsx` leaves out the Norwegian book's evensong hymns (317
of its 439 rows remain) and the hymns for the Swedish new texts (1,729 of 4,367 remain), by `WORKBOOK_PARTS` in
`merge_hymnals.py`. The new texts are lessons of their own, not those of the historic year, and in the
workbook, which goes by the day alone, their hymns would seem to be chosen for the day's old Gospel.

**Days.** New to the database are `Churching of Women` and `Ordination` (Norwegian) and `Hail Day (Hagelfeier)`
(Lüneburg). Reuß and Magdeburg give Good Friday one list, without a reading, and Lüneburg gives it none. Harvest, the
Reformation feast, New Year's Eve, the day of repentance, the hail day and weddings, where a book has them, have no
reading either, nor has Lüneburg's Palm Sunday for its morning lesson. In the Swedish book the old text of Palm Sunday is
1 Cor. 11, on the Supper, so its hymns are keyed `Epistle`; Good Friday has one list, and Maundy Thursday none. Reuß also
closes with five stanzas "after the sermon" for any day (nos. 124, 332, 488, 531 and
873), which are not loaded.

**Parts of the books.** Where a register adds whole sections of the hymnal ("und andere Advents-Gesänge", "Nos. 1-20"),
they are in the note of the day's rows and are not written out. The same holds where the Norwegian book sends one
occasion to another day's list.

**Reading.** The registers were read from the page images. Misprints are corrected with a note. In the Swedish list three
numbers are damaged in the scan and given as probable (114 on Trinity Sunday, 364 on the Transfiguration, 430 on All
Saints), and three are misprints: 174 for 164 on Trinity 2, 133 for 183 on Trinity 6, and 397 on Trinity 22, a prayer in
time of drought. For that last one 307, *Si, huru godt och ljufligt är* ("how good and pleasant it is for brethren to
dwell together"), suits the Gospel of the unforgiving servant best; 297 and 327 are possible too. Misprinted lessons are
noted: Reuß's Luke 14 for 24 on Easter Monday, Magdeburg's Matthew 2 for 21 on Advent 1, and five of the Swedish ones.
A number printed twice for one lesson is one row.

`merge_hymnals.py` loads them as `Norwegian Synod Psalmebog (1870)`, `Reuß hymnal (1897)`, `Görlitz hymnal (1807)`,
`Magdeburg hymnal (1817)`, `Lüneburg hymnal (1800)` and `Swedish Psalmbok (1819)`, with sources such as `Swedish Psalmbok
(1819) (via its list of psalms for the High Mass texts of the church year; item 1, Gospel, old Gospel, no. 1, PDF p.
23)`. The CSVs are `Norwegian_Synod_1870_Psalmebog.csv`, `Reuss_1897_Verzeichnis.csv`, `Goerlitz_1807_Anweisung.csv`,
`Magdeburg_1817_Register.csv`, `Lueneburg_1800_Register.csv` and `Swedish_1819_Psalmbok_Register.csv`. The PDF page is
that of archive.org's PDF.

**Names.** The first line of every hymn is the hymnal's own. Single stanzas are named as the hymn they belong to (195
rows, in Reuß). A hymn that the book rewrote but gives to its old author is named as the old hymn, with a note. The
authors of the Swedish hymns are those that a printing of 1885 names (Rock Island: Lutheran Augustana Book Concern,
archive.org `densvenskapsalmb0000jhth`); where a hymn from the German keeps its own Swedish line, the note gives them.

| List | By the lexicon | By the Lutheran Hymn Index | As another witness names it | By a fuller first line or the original | By the first line |
|---|---:|---:|---:|---:|---:|
| Norwegian Synod 1870 | 52 | 262 | 125 | 0 | 0 |
| Reuß 1897 | 96 | 433 | 207 | 1 | 765 |
| Görlitz 1807 | 59 | 208 | 180 | 1 | 80 |
| Magdeburg 1817 | 191 | 351 | 347 | 26 | 159 |
| Lüneburg 1800 | 108 | 299 | 322 | 22 | 767 |
| Swedish 1819 | 700 | 667 | 405 | 31 | 2,564 |

**What it shows.** All the rows are counted here, not only the workbook's, against the witnesses loaded before these six.

| List | Hymns | Known from another witness | Hymn-and-day pairs | Shared with another witness | Most often with | Hymns with an English title |
|---|---:|---:|---:|---:|---|---:|
| Norwegian Synod 1870 | 419 | 258 | 439 | 181 | Landstad (104), *The Lutheran Hymnary* (45), *Psalmebog for Kirke og Hjem* (34) | 137 |
| Reuß 1897 | 522 | 237 | 1,485 | 325 | Hildburghausen (112), the Silesian hymnal (82), Nördlingen (76) | 174 |
| Görlitz 1807 | 233 | 186 | 527 | 199 | Hildburghausen (96), Freylinghausen (65), Nördlingen (51) | 117 |
| Magdeburg 1817 | 541 | 439 | 1,066 | 649 | Freylinghausen (322), Hildburghausen (279), Altenburg (180) | 231 |
| Lüneburg 1800 | 569 | 257 | 1,495 | 304 | Hildburghausen (95), Nördlingen (85), Tartu (75) | 136 |
| Swedish 1819 | 399 | 107 | 3,313 | 413 | Hildburghausen (107), Striegau (101), Brieg (99) | 100 |

- *Magdeburg is the old register nearest to Freylinghausen's.* Three pairs in ten are also in his list of 1705, and six
  in ten are in some earlier list. In Reuß and Lüneburg only one in five is: more than half of their hymns
  are in no earlier list.
- *Reuß and Lüneburg go together.* They share 126 hymns and 100 pairs, more than either shares with Magdeburg or Görlitz.
- *The Norwegian Synod and Landstad draw on one stock.* 104 of the 439 pairs are also in Landstad's, the
  hymnal of the church in Norway.
- *Wallin's book broke with the hymnal of 1695.* Of the 256 pairs of the Swedish list of 1695, 35 are among the hymns for
  the old Gospel here, and 41 of its 116 hymns are in the whole list.
- *What five of the six have in common* on one day is *Ein feste Burg ist unser Gott* on Lent 1.

**Appendix 8.A.** They were loaded after the appendix was frozen. They are in `LATER` in `appendix_8a.py` and are not
counted.

#### Eight lists of the twentieth and twenty-first centuries

Three hymnals and handbooks of the early 20th century in America and Sweden, a Swedish proposal of 1938, and four official or
college lists in use today. All were read in December 2026. Each row is keyed to the Epistle or the Gospel, or to its place in
the service, where the source gives one.

- *Ohio Synod 1908.* *Evangelical Lutheran Hymnal* (Columbus: Lutheran Book Concern, 1908), archive.org `evanuthe00evan`,
  pp. 103–104 of its indices (PDF pp. 613–614): "Hymns for the Epistles" and "Hymns for the Gospels", five of each for 58
  days, by number. It is the English book of the synod whose German list of 1870 is loaded above.
- *Common Service Book.* *Common Service Book of the Lutheran Church* (Philadelphia, 1918), archive.org
  `commonserviceb00unknuoft`, pp. 630–631 (PDF pp. 946–947): Table IX, "Table of Hymns for Sundays and Festivals of the
  Church Year", by number, with ranges of the book, taken hymn by hymn as the Church Book's are (615 rows, with a note).
  Long dashes part a day's numbers into groups, which seem to follow the propers from the Introit to the Gospel; the book
  does not say so, and the rows do not either.
- *Swedish Gospel book 1921.* The Gospel book that the king confirmed in 1921, *Evangelier och epistlar*, in a printing of the
  hymnal of 1932, read in Project Runeberg's proofread text (runeberg.org/psalmbok/1932, pages e9–e328). A hymn stands
  after each text of the High Mass: the old Gospel's, and those of the two series of new texts (`old Gospel`, `new texts,
  first year`, `new texts, second year`; the column `lesson` has the passage). Lent 3 to 5 have a Passion text as well. A
  footnote may give another hymn from the *New Psalms* of 1921, which is its own row, with a note. The hymns set within the
  Passion history (pp. e329–e351) are not loaded.
- *Swedish proposal 1938.* The handbook committee's proposal in *Statens offentliga utredningar* 1938:2 (lagen.nu/sou/1938:2),
  pp. 85–91 (scan pp. 96–102): a hymn for the entrance and one for the gradual on each of 74 days, by number in the hymnal of
  1937 and, in the note, in Wallin's of 1819 or the *New Psalms*. The gradual is the place of the old chief hymn.
- *ELH chief hymns.* "Suggested Chief Hymns for ELH", a page of Bethany Lutheran College's chapel
  (chapel.blc.edu/comm/gargy/gargy1/chiefhymns.html): one hymn for each Sunday and feast, two on four days, by title; the
  numbers are the *Evangelical Lutheran Hymnary*'s.
- *Lutheran Service Book.* LCMS Worship's official Hymn of the Day list for *Lutheran Service Book* (2006), for the one-year
  and the three-year lectionaries (`one-year`, `three-year`, `one-year and three-year`; the note has the series, A, B or C). The
  Sundays of the three-year lectionary's green season are `Proper 3` to `Proper 29`. Two misprinted headings, "Proper (5C)" and
  "Proper (15A)", are read as 5 and 15.
- *LCMS suggestions 2024-25.* LCMS Worship's hymn suggestions for the one-year lectionary from Advent 2024 (files.lcms.org), by
  their places in the service: entrance, hymn of the day, distribution, closing. An asterisk in the list marks a hymn of the
  day that is not the official list's; the note says so. The psalm, the Litany and the Athanasian Creed, named in a hymn's
  place on three days, are left out. Of the yearly lists only this one is loaded.
- *EKD 2018.* The *Ordnung gottesdienstlicher Texte und Lieder* of the Evangelical Church in Germany and its unions, in force since
  Advent 2018: two hymns of the week for each Sunday and holy day, read in the *Amtsblatt der VELKD* VII/32, pp. 570–578, as
  the Nordkirche's synod printed it. The numbers are the *Evangelisches Gesangbuch*'s (EG) or those of three newer song books.
  The Sundays before Lent are counted back from it ("5. So. vor der Passionszeit" is Epiphany 5), and the last three of the
  year are Trinity 25 to 27.

| List | Rows | Days | Hymns a day | In the workbook |
|---|---:|---:|---|---|
| Ohio Synod 1908 | 581 | 58 | 10 | all: 290 for the Epistle, 291 for the Gospel |
| Common Service Book 1918 | 1,579 | 68 | 5 to 35; Holy Week 110, Lent 102 | all |
| Swedish Gospel book 1921 | 273 | 74 | 2 to 7 | 103, the old Gospel's |
| Swedish proposal 1938 | 149 | 74 | 2 | 74, the graduals |
| ELH chief hymns | 70 | 66 | 1, on four days 2 | all |
| Lutheran Service Book | 226 | 148 | 1 to 4 | 128, the one-year lectionary's |
| LCMS 2024-25 | 400 | 68 | mostly 6 | 71, the hymns of the day |
| EKD 2018 | 214 | 105 | 2 | all |

**The official list replaces a copy.** The Hymn of the Day conflation table gave *Lutheran Service Book* forty hymns. The
official list has every one of them on the same day, and so `parse_hotd_selnecker.py` no longer takes them from the table
(`OWN_LIST`). The witness keeps its name, and it is still one witness.

**Misprints.** Ohio 1908 prints 593 for the Gospel of Trinity 12, but the book ends at 516. It is read as 493, "There is an
eye that never sleeps", with its "ear that never shuts", for the Gospel of the deaf man; 503, "Love divine", is the other
possibility. The Swedish footnote that gives "N. Ps. 528" on the Transfiguration means 523. The ELH page's "Christ Jesus lay is
death's strong bands" is corrected to "in".

`merge_hymnals.py` loads them as `Ohio Synod Evangelical Lutheran Hymnal (1908)`, `Common Service Book (1918)`, `Swedish Gospel
book (1921)`, `Swedish handbook proposal (1938)`, `ELH chief hymns (Bethany Lutheran College)`, `Lutheran Service Book (2006)`,
`LCMS hymn suggestions (2024-25)` and `EKD hymns of the week (2018)`, with sources such as `EKD hymns of the week (2018) (via the
Ordnung gottesdienstlicher Texte und Lieder; item 1, first hymn, no. EG 4, PDF p. 30)`. The CSVs are named in `LISTS`. The ELH
list and the Swedish Gospel book were read as text on the web (`WEB`): their sources give the number, and the web edition's
page where it has pages. New days are the Propers, `St Timothy (24 Jan)`, `St Joseph (19 March)`, `St James of Jerusalem (23
Oct)`, `Christian Education`, `Remembrance of the victims of National Socialism (27 Jan)` and `Remembrance of the November
pogroms (9 Nov)`.

**Names.** A hymn cited by the number of an English hymnal is named by that number's row in the Lutheran Hymn Index, and so are
all of the five American lists. In the Swedish and German lists the first lines are the source's own.

| List | By the lexicon | By the Lutheran Hymn Index | As another witness names it | By the original | By the first line |
|---|---:|---:|---:|---:|---:|
| Ohio Synod 1908 | 57 | 524 | 0 | 0 | 0 |
| Common Service Book 1918 | 69 | 1,510 | 0 | 0 | 0 |
| Swedish Gospel book 1921 | 45 | 48 | 25 | 4 | 151 |
| Swedish proposal 1938 | 28 | 29 | 12 | 1 | 79 |
| ELH chief hymns | 48 | 22 | 0 | 0 | 0 |
| Lutheran Service Book | 85 | 141 | 0 | 0 | 0 |
| LCMS 2024-25 | 115 | 285 | 0 | 0 | 0 |
| EKD 2018 | 38 | 58 | 6 | 0 | 112 |

**What it shows.** All the rows are counted here, not only the workbook's, against the Lutheran witnesses loaded before these
eight.

| List | Hymns | Known from another witness | Hymn-and-day pairs | Shared with another witness | Most often with |
|---|---:|---:|---:|---:|---|
| Ohio Synod 1908 | 282 | 188 | 580 | 165 | the *Church Book* (71), the Ohio Synod's German hymnal (52), Altenburg (37) |
| Common Service Book 1918 | 463 | 331 | 1,576 | 373 | the *Church Book* (244), *The Lutheran Hymnary* (74), Reuning (23) |
| Swedish Gospel book 1921 | 218 | 200 | 266 | 137 | the Swedish *Psalmbok* (114), Löhe (17), Altenburg (17) |
| Swedish proposal 1938 | 132 | 112 | 149 | 87 | the Swedish *Psalmbok* (68), the Swedish hymnal of 1695 (11), Finland 2021 (11) |
| ELH chief hymns | 70 | 70 | 70 | 67 | Reuning (49), Zion (47), Gehrke (47) |
| Lutheran Service Book | 168 | 145 | 226 | 106 | Stuckwisch (75), the LCMS selections of 2016-17 (73), Reuning (56) |
| LCMS 2024-25 | 246 | 201 | 395 | 198 | Reuning (80), Stuckwisch (54), the LCMS selections of 2016-17 (53) |
| EKD 2018 | 177 | 83 | 214 | 55 | the SELK hymnal (23), Reuning (22), Zion (18) |

- *The old chief hymns today.* Appendix 8.A shows the hymns that the old sources share on each day. ELH's list has one of
  them on 19 of the 63 days that both cover, the official LSB list for the one-year lectionary on 12 of 68, and the EKD's
  two hymns on 13 of 67. The Swedish graduals of 1938 have one on 2 of 65 days.
- *What today's lists agree on.* ELH, LSB (one-year), the LCMS of 2024-25 and the EKD give the same hymn on ten days, and nine of the
  ten are old German chief hymns: *Nun komm, der Heiden Heiland* on Advent 1, *Gelobet seist du* at Christmas, *Wie schön
  leuchtet* at the Epiphany, *Es ist das Heil* on Septuagesima, *Ein feste Burg* on Invocavit, *Jesu, meine Freude* on
  Laetare, *Christ lag in Todesbanden* at Easter, *Vater unser* on Rogate and *Wachet auf* on the last Sunday; the tenth is
  "O come, O come, Emmanuel" on Advent 4.
- *The LCMS's yearly suggestions follow its own list on two days in three:* 48 of the 71 hymns of the day of 2024-25 are the
  official ones.
- *The* Common Service Book *is not the* Church Book *again.* 244 of its 1,576 pairs stand in the older table of the same church
  body.
- *Sweden kept Wallin's choice.* 114 of the 266 pairs of 1921 are among the psalms his hymnal lists for the text, and 49 of the
  74 graduals of 1938 are the hymn that the Gospel book sets after the old Gospel. Only 9 pairs of the old Gospel's hymns
  and 8 of the graduals go back to the list of 1695.

**Appendix 8.A.** *Lutheran Service Book* was already among the witnesses of 1800 onward that the appendix leaves out. The other
seven were loaded after it was frozen. They are in `LATER` in `appendix_8a.py` and are not counted.

### Lists of other churches

A few lists of the Church of England and the churches in communion with it are loaded for comparison, by
`merge_anglican.py`, which runs after `merge_hymnals.py`. They are not Lutheran, and are flagged so:
`traditions.py`, run last, writes the tradition of every witness (`Lutheran`, `Anglican` or `Moravian`)
into the table `witness_traditions` of hymns.db, from its list `NOT_LUTHERAN`; `export_xlsx.py` shows it in
the Witnesses sheet's column Tradition, and puts "[Anglican]" after the witness's name in Compare by day
and the Matrix; and `appendix_8a.py` counts no witness that is not Lutheran, whatever its date.

```sql
SELECT t.tradition, COUNT(*) FROM hymn_prescriptions p
JOIN witness_traditions t ON p.source LIKE t.witness || ' (via%' GROUP BY t.tradition;
```

- **Heber**, *Hymns, written and adapted to the weekly church service of the year* (New York, 1827;
  downloaded from the Internet Archive): the hymns that Reginald Heber, later bishop of Calcutta, wrote or
  chose for each Sunday and holy day of the Book of Common Prayer, one to four a day, read in the body of
  the book against its contents: 86 hymns, 89 rows on 65 days (`Heber_1827_Weekly_Hymns.csv`). A hymn
  headed for two days ("Sunday after Christmas, or Circumcision"; "Ash Wednesday, or first Sunday in Lent";
  "Ascension day and Sunday after") is loaded on both. "Lord of mercy and of might" is printed twice, for
  the Sunday after Christmas and for Quinquagesima. The hymns for other occasions at the end of the book
  (a day of public thanksgiving, times of distress, a funeral, morning and evening) are not loaded.
- **Wordsworth**, *The Holy Year* (new edition, 1864): the hymns that its "Calendar of Hymns for Sundays,
  Holydays, and other Occasions" (pp. xxxi–xxxiv) gives each Sunday and holy day, by page: Christopher
  Wordsworth's own hymns (nos. 1–106), and those of its Supplement (nos. 122 ff.), from other collections:
  146 hymns, 151 rows on 87 days (`Wordsworth_1864_Holy_Year.csv`). The calendar's pages are turned into
  the hymns that begin on them; the book's index of first lines is misnumbered from about no. 78, so the
  first lines are read in the body. Advent Sunday takes the calendar's three entries for it, "The first
  Advent", "The second Advent" and "First and second Advent compared"; the occasions that are not days
  (morning, evening, the sacraments, ember weeks, harvest) are not loaded. St Mark, St Barnabas and St Luke
  are new to the database (`St Mark (25 April)`, `St Barnabas (11 June)`, `St Luke (18 Oct)`); St Peter's
  day is `St Peter and St Paul (29 June)`.
- ***A Selection of Psalms and Hymns for every Sunday and principal festival throughout the year***, for
  the congregations of the Diocese of Quebec (Toronto, 1834; the Internet Archive's copy): its "General
  Index" (pp. 211–218, read from the page images) gives each Sunday and festival three psalms of the New
  Version and one hymn, three on Christmas Day and two at Easter and Whitsun; the hymns are loaded, 57
  hymns, 64 rows on 60 days (`Quebec_1834_Psalms_and_Hymns.csv`), the psalms not. The "2d Sunday (also
  Circumcision)" is loaded on `Christmas 2` and `New Year (Circumcision)`. Its revision for the dioceses of
  Quebec and Toronto, *A Selection of Psalms, Hymns and Anthems* (1842; cihm_42387), gives every day the
  same hymn, by the same number, and is not a witness of its own.
- ***The New Mitre Hymnal*** (1875): "An arrangement of hymns for every Sunday throughout the year,
  exclusive of morning, evening, and sacramental hymns" (p. viii), four or more hymns to a day, of which the
  first two are those the book prints for that Sunday ("the plan of adapting two hymns to each Sunday"):
  152 hymns, 256 rows on 57 days (`New_Mitre_Hymnal_1875.csv`). The table and the book's index of first
  lines were read from the page images, since the text layer of this book with music is unusable.
- ***Common Praise; Psalms, Hymns, and Spiritual Songs, for use in the Church of England*** (London: Church
  of England Book Society; the twelfth edition, 1893, whose preface to the first edition is dated July
  1879): its tables "Hymns appropriate for particular Sundays" (PDF pp. 22–23),
  which "may afford some assistance to Clergymen in selecting suitable hymns for the Sundays throughout the
  year", seven hymns by number for each Sunday and for Christmas Day, the Epiphany, Ash Wednesday, Good
  Friday and Ascension Day: 406 hymns, 427 rows on 61 days (`Common_Praise_1893_Sunday_Hymns.csv`; the
  Internet Archive's `commonpraisepsal00unknuoft`). Hymns for the Holy Communion and for seasons such as
  harvest, it says, "could not be included in a general table". The first lines are read
  from the page images of the index of first lines and checked against the hymns themselves in the text
  layer of the body, which also gives the numbers that the scan of two index pages cuts off. The book
  numbers its metrical psalms (1–150) apart from its hymns; the table names hymns only. On the
  twenty-fifth Sunday after Trinity the last digit of the third number is damaged in the scan, and is
  read as 665 (noted in the row).
- ***The English Hymnal*** (1906): its table "Hymns arranged for Sundays and Holy Days" (book pp. 913–923;
  the indexes on IMSLP) gives each day hymns for Mattins, the Holy Communion, Evensong and the procession.
  Of the Holy Communion's, sung "(1) before the Gospel; (2) at the Offertory; (3) at the Communion; (4)
  after the Blessing", the first is loaded: the hymn between the Epistle and the Gospel, where the Lutheran
  orders sing theirs, and where the book often sets the medieval sequence (*Salus aeterna* in Advent,
  *Laetabundus* at Christmas, *Victimae paschali laudes* at Easter, *Veni sancte Spiritus* at Whitsun): 61
  days, 36 hymns (`English_Hymnal_1906_Gospel_Hymns.csv`). The "Last Sunday after the Epiphany" is
  `Epiphany 6`, and the "Last Sunday after Trinity" `Trinity 27`; the days of saints (but Michaelmas and
  All Saints) and the patronal festival have no hymn of their own and are not loaded.
- ***A Selection of Psalms and Hymns, adapted in portions, for every Sunday and festival of the Church of
  England***, "by a Layman" (London: C. and J. Rivington, 1829; `A_selection_of_Psalms_and_hymns_adapted.pdf`
  in `Hymnal Index/Hymnal PDFs for hotd`, a Google scan): for each Sunday and holy day a metrical psalm and
  a hymn for the morning and the same for the evening. The morning hymn is taken as the day's chief hymn,
  from the editor's transcription (`A_selection_of_Psalms_and_hymns_adapted_hotd.csv`): 58 hymns, 58 rows
  on 58 days (`Layman_1829_Morning_Hymns.csv`). Each first line is found in the text layer of the body,
  which gives its page (the book's page is the PDF's less 25); the book's index of first lines, at the
  end, is not used. The appendix of hymns for other occasions (the king and the people, a charitable
  purpose, charity-school children, seasons of distress or scarcity) is not loaded. Three of the morning
  hymns paraphrase canticles of the Prayer Book: the Te Deum, in two parts, on Sexagesima and
  Quinquagesima (named by the lexicon's *Te Deum laudamus*, on LW 8's row); "Thou, God, all glory,
  honour, pow'r", the *Dignus est Agnus*, on the third Sunday in Lent; and "To God be glory, peace on
  earth", the Gloria in excelsis, on the fourth. The index has a hymn of that first line (ELH 21), but
  the line is the Gloria's own opening, which any paraphrase of it may share, so the row is not taken.
  The "Last Sunday after Trinity" is `Trinity 27`, as in the English Hymnal.
- ***Church Hymns; or, Hymns for the Sundays, Festivals and other Seasons of the Ecclesiastical Year, as
  observed in the Church of England***, compiled by Henry Stretton, perpetual curate of Hixon (London:
  Francis and John Rivington, 1850; `Church_hymns_or_Hymns_for_the_Sundays_fe.pdf`, a Google scan): one
  to three hymns for each Sunday and holy day, from the editor's transcription
  (`Church_hymns_or_Hymns_for_the_Sundays_fe_hotd.csv`). A rubric lets a day's hymns serve for the days
  after it ("Either of the two hymns next preceding will serve for the second hymn until Christmas Eve"),
  and the transcription gives them on those days too: 113 hymns, 195 rows on 93 days
  (`Stretton_1850_Church_Hymns.csv`). The pages are the book's; the scan repeats pp. 44–45 (PDF pp.
  81–82) and garbles PDF pp. 73–74, so the book's page is the PDF's less 25, then 27, then 29. Not loaded:
  the hymns for Evensong (Christmas, Palm Sunday, Good Friday, Easter, the first and third Sundays after
  Easter, Ascension Day, Whitsunday and Trinity Sunday), for the eve of the Ascension and for the holy days
  of our Lord in general, and those for occasions (confirmation, ordination, the national days of
  humiliation and of thanksgiving, the laying of a church's first stone, its consecration, church
  building, missions at home and abroad, church schools). The Monday, Tuesday and Wednesday of Holy Week
  are new to the database (`Holy Monday`, `Holy Tuesday`, `Holy Wednesday`; `export_xlsx.py` sorts them
  after `Holy Week`), and so, for this list, are St Mark, St Barnabas and St Luke, which Wordsworth's
  list also has. The book heads many of its second hymns with their Latin titles (*Creator alme
  siderum*, *Vexilla regis*), many of them hymns of the Roman and Paris breviaries.
- **Douglas**, "Notes on the New Hymnal", second series (I–LIV), in the weekly *The Living Church*
  (Milwaukee), 3 December 1921 to 16 December 1922 (each issue at
  `d7u3dh9x9blzp.cloudfront.net/<year>/<m>.<d>.<year>.pdf`): Winfred Douglas, musical editor of the
  Episcopal Church's Hymnal of 1916 ("the New Hymnal"), suggests for the Holy Communion of each Sunday
  and holy day, a week or so ahead, an Introit, a Sequence, an Offertory, a Communion and a Final hymn,
  by number in that hymnal and first line, often with a second choice ("or"). The Sequence, sung between
  the Epistle and the Gospel, as the English Hymnal's first hymn is, is loaded with his alternatives
  (20): 106 rows on 82 days from 53 issues (`Douglas_1921_22_Sequence_Hymns.csv`). They are read in the
  issues' text layers; the doubtful ones (Septuagesima, Ash Wednesday, the Annunciation, the ninth,
  thirteenth, sixteenth and twenty-third Sundays after Trinity, St Michael, the Third Sunday in Advent
  and a few others) on the page images. The series begins at Christmas 1921 (its first note gives the
  hymns of the Midnight Mass, its third those of the early and the late Eucharist) and reaches the Fourth
  Sunday in Advent 1922, so its Advent is that of 1922; the note of 16 December 1922 then gives the
  Midnight Mass of 1921 again, which is not loaded twice. There is no note for Whitsunday (the issue of
  27 May 1922 has none, nor has that of 10 December 1921), and Good Friday has hymns for the Three Hours,
  not for a Communion. The Sixth Sunday after the Epiphany has two lists, "at the close of the
  Epiphany-tide" (`Epiphany 6`) and for its service at the close of Trinity-tide (not loaded); the
  Twenty-first Sunday after Trinity has two, on the Epistle and on the Gospel (both loaded); the
  Twenty-fourth Sunday after Trinity and "the Sunday next before Advent" (`Trinity 27`, as the English
  Hymnal's last Sunday) each have their own. Of the 95 first lines, 80 are rows of the Lutheran Hymn
  Index (two 'probable', the index's hymnals altering the first words: "Come, pure hearts, in sweetest
  measures" is TLH 282, "For thy dear saints, O Lord" TLH 468), one is the lexicon's *Veni sancte
  Spiritus* (Caswall's "Come, thou Holy Spirit, come"), and 14 English hymns the index lacks keep their
  own first lines. Samuel Longfellow's "Holy Spirit, truth divine" (LBW 257, SBH 130, ELW 398), which the
  index had kept on the row of Andrew Reed's "Holy Ghost, with light divine" (LSB 496, TLH 234), now has
  a row of its own (`Hymnal Index/README.md`), and Douglas's two rows of it take it, as does the SBH Hymn
  of the Week's Trinity 13.
- **Ken**, *Hymns for all the Festivals of the Year*, first printed in his *Works* (1721), read in the
  edition *Bishop Ken's Christian Year, or Hymns and Poems for the Holy Days and Festivals of the Church*
  (London: Pickering, 1868; `Hymnal Index/Hymnal PDFs for hotd/Ken (1721).pdf`): Thomas Ken, bishop of Bath
  and Wells, wrote a poem for each Sunday and holy day of the Prayer Book year, Advent Sunday to the 25th
  Sunday after Trinity and the saints' days, many with a title (*Days Numbered*, *Judgment*) and a text from
  the day's Epistle or Gospel. They are devotional verse, not hymns for congregational singing, and are loaded
  as a historical witness: one row to each day, 91 in all (`Ken_1721_Festival_Hymns.csv`), by first line (long
  s made s); the morning, evening and midnight hymns that open the book, and the poems for the occasional
  offices (Baptism to Matrimony), are not loaded. The days and their pages are the contents' (pp. ix-xii; PDF
  page = page + 16); where the binding cuts a page number off, the poem was found by its opening, whose
  first word the edition prints in capitals, and every first line was read on the page image (St John's
  Day's "Faith, hope, and tear" is as printed, where the sense asks "fear"). None is a row of the Lutheran
  Hymn Index, and all keep their own first lines. Monday, Tuesday and Wednesday before Easter are
  `Holy Monday`, `Holy Tuesday`, `Holy Wednesday`, as in Stretton's list.
- **Woodd**, *A New Metrical Version of the Psalms of David; with an Appendix of Select Psalms and Hymns*
  (new edition, 1821; `Hymnal Index/Hymnal PDFs for hotd/Woodd (1794_1821).pdf`), first printed in 1794 as
  *The Psalms of David, and other portions of the Sacred Scriptures*: Basil Woodd's Part I is a metrical
  psalter, Psalms 1-150; Part II, "Select Psalms and Hymns, according to the Sundays, Holidays, &c.
  throughout the year" (pp. 162-277), gives each Sunday and holy day of the Prayer Book year, Advent Sunday
  to the 25th Sunday after Trinity and the saints' days, one hymn or more (Easter Day has six), each under a
  text of Scripture: "where the subject of the day is determinate, the selection is made accordingly: in
  other cases it is generally adapted to the Epistle and Gospel for the day" (contents). At the head of each
  day it names a psalm of Part I (*Psalm xiv.*) and at the foot cites others (*Psalm xcv—ciii—cxiii.*): these
  are the day's metrical psalms, the introits, and are not loaded, nor are the hymns for the offices that
  follow (Holy Communion to Public Worship, pp. 278-319) and the Appendix. 116 hymns on 90 days
  (`Woodd_1821_Sunday_Hymns.csv`), by first line read on the page images; the book prints no authors. The
  pages are the book's own, as its contents and index give them; the new edition sets two old pages on one
  at places ("175 & 176") and keeps the old numbers, so each row gives the PDF page too. Passion Week (pp.
  196-199) has a hymn for each of Monday to Thursday before Easter (`Holy Monday`, `Holy Tuesday`,
  `Holy Wednesday`, `Maundy Thursday`), and p. 212 is headed Tuesday in Easter Week, though the contents
  name Easter Monday only. Three of the hymns paraphrase a psalm, as their headings give (Epiphany 4,
  Psalm 149; Trinity 7, Psalm 8; Trinity 9, Psalm 132.7-9); they stand as the day's hymn, apart from the
  psalms cited for it, and are kept. Of the 116 first lines, 41 are rows of the Lutheran Hymn Index, five of
  them 'probable' where Woodd alters the index's opening ("My helper God! I bless His name" for "Our
  Helper, God! we bless Thy Name!", "My blest Redeemer and my Lord" for Watts's "My dear Redeemer", "Prostrate,
  blest Saviour, at Thy feet" for Stennett's "Prostrate, dear Jesus", "Mighty God, while angels praise Thee"
  for Robinson's "... bless Thee", and Wednesday before Easter's "Arise, my soul: with wonder see", Watts's
  "When I survey the wondrous cross" under a new opening stanza, LSB 425); two are the lexicon's *Veni
  creator Spiritus* (Cosin's "Come, Holy Ghost, our souls inspire", "extracted from the Ordination Office",
  and the New Version's "Come, Holy Ghost, Creator, come"); and 73 keep their own first lines. Easter Day's
  "Christ the Lord is ris'n to-day" is Wesley's (LSB 469's row), as its stanza "King of glory! soul of
  bliss" shows, not the Easter sequence of the same opening; Easter 3's "Glory to God on high! Let earth
  and skies reply" is ALH 597, and Trinity Sunday's "Glory to God on high, The God of love and pow'r" is
  another hymn, which keeps its own first line.
- **Wither**, *The Hymnes and Songs of the Church* (London, 1623; `Hymnal Index/Hymnal PDFs for hotd/George
  Wither (1623).pdf`): George Wither's hymnal, with tunes by Orlando Gibbons, which James I ordered annexed to
  every metrical psalter. Its first part (songs 1-44) is the canticles and other scripture songs, with the
  creeds and the Veni Creator; its second, "Spirituall Songs, appropriated to those Times, in which are
  commemorated the principall Mysteries of Christian Religion", gives a song to each feast, Advent to Trinity
  Sunday (45-59, two at Christmas), and to each saint's day of the Prayer Book, St Andrew to All Saints
  (61-79), each after a short prose preface on the day. Of the songs "fitted for other Solemnities"
  (80-90), those of the church year are loaded with them: Rogation week (80, `Rogation days`), St
  George's day (81, `St George (23 April)`, new to the database) and the Ember weeks (84, `Ember weeks`,
  new; the song begins on p. 59, the table giving p. 58, where its preface begins). These 37 are loaded,
  one row each (`Wither_1623_Hymnes_and_Songs.csv`), by number and first line read on the page images (the
  songs are in black letter, which the PDF's text layer cannot read; long s made s, and u/v and i/j as
  printed); the song for every Sunday (60) and those for other occasions (public deliverances, the
  Communion, weather, plenty, peace, victory, sickness, the King) are not.
  The song for the first day of Lent is `Ash Wednesday`, for Thursday before Easter `Maundy Thursday`. None
  is a row of the Lutheran Hymn Index: the Easter song, "This is the Day the Lord hath made", is Wither's
  own, not Watts's of the same opening, and all keep their own first lines.
- **Lowrie**, "A Yearly Table of Hymns", in *The Living Church Annual and Churchman's Almanac* for 1917
  (Milwaukee: The Young Churchman Company), pp. 56–60
  (`Hymnal Index/Hymnal PDFs for hotd/The_Living_Church_Annual_and_Churchman_s.pdf`): Walter Lowrie,
  rector of St Paul's Church in Rome, prints the table of hymns he and his choirmaster had used there for
  years (dated Rome, October 1915), chosen above all for familiarity. Its "Hymns for the Church Year"
  (p. 60, PDF p. 71) gives each Sunday and holy day five hymns for the morning service (Pro., Int., B.S.,
  A.S., Rec.: processional, introit, before sermon, after sermon, recessional) and five for the evening,
  by number in the Church Hymnal of 1892 ("the 679 hymns of our Church Hymnal"); his essay calls the
  services Morning and Evening Prayer. The morning hymn before the sermon (`B.S.`) is loaded: 66 rows on
  66 days (`Lowrie_1917_Yearly_Table_of_Hymns.csv`; New Year's Eve has evening hymns only, and ditto
  marks in the day column are written out). Outside the festivals and seasons the table applies his
  "Table of Ninety Hymns for General Use" (p. 59), six columns of fifteen hymns whose horizontal lines
  each furnish a service, so the 66 days have only 27 hymns, and the fifteen of its Before Sermon column
  come round again through the Trinity season. The numbers are resolved to first lines by the index of
  Hutchins's *Church Hymnal* (1915), which keeps the numbers of 1892 (archive.org `lrevi00hutc`), and
  the fifteen general hymns are checked against p. 59. 25 of the 27 are rows of the Lutheran Hymn Index
  (Dryden's "Creator Spirit, by whose aid" takes LSB 500's own row); "O gracious God, in whom I live"
  (338) and "Eternal God! we look to Thee" (435) keep their own first lines. Sunday before Advent is
  `Trinity 27`, as in the other lists.
- **The Hymnal 1940** of the Protestant Episcopal Church in the U.S.A. (`Hymnal Index/Hymnal PDFs for
  hotd/THPEC1940/`: its appendix, pp. 804–806, as three page images from Google Books, HOTD1-3.png): the
  "Liturgical Index. Hymns Suggested for the Services of the Church Year" gives each Sunday and holy day
  hymns for Morning and Evening Prayer (opening, general, closing) and for the Holy Communion (opening,
  Sequence, general, Communion, in place of the *Gloria in excelsis*, closing). "Sequence hymns have been
  suggested for the place of the ancient Gradual and Sequence in the Holy Communion": the Sequence hymn is
  loaded, 87 rows on 86 days (`Hymnal_1940_Sequence_Hymns.csv`; Easter Day has two lines, 97 and 90, and
  Easter Even none), Advent to the Sunday next before Advent (`Trinity 27`, as in the other lists), with
  the Ember Days (`Ember weeks`), Christmas Eve, the saints' days, the Transfiguration and Thanksgiving
  Day. The table's marks of stanzas (*St. 1, 2, 5*; *O St. 1*, the first omitted) are in the notes. The
  numbers are resolved to first lines by Hymnary.org's table of the book (THPEC1940-1.html ... -9.html),
  and each row's source gives the book's page and the image, not a PDF page (`no. 8, p. 804,
  HOTD1.png`). Of the 87 rows, 71 name the hymn: four by the lexicon (*Victimae paschali laudes*, *Veni
  sancte Spiritus*, *Ein feste Burg*, *Wie schön leuchtet der Morgenstern*), 65 by the Lutheran Hymn
  Index's row, among them the Latin hymns' (*Verbum supernum prodiens*, TL 312a; *Christe, sanctorum decus
  angelorum*, LH 80, as in Stretton's list; *Aeterna Christi munera*, LH 85; *Rector potens*, LH 7; *Lauda
  Sion*, ELH 321's row), and two by their originals' titles (*Puer nobis nascitur*; St Francis's
  *Altissimu, onnipotente bon Signore*, "Most High, omnipotent, good Lord"). Three are 'probable': "He is
  risen, he is risen!" (HCH 171, whose tune Hymnary's table of HCH leaves unnamed), Mant's altered "For
  thy dear saints, O Lord" (TLH 468) and "Come, pure hearts, in sweetest measures" (TLH 282, as in
  Douglas's list). "O bless the Lord, my soul!" (293) is Montgomery's Psalm 103, not Watts's of the same
  opening (the project owner's check), on the row of ELH 369 and TLHy 65. 16 keep their own first lines ("Book of books, our
  people's strength", "Behold a Sower! from afar", "City not made with hands", ...).
- **The Book of Common Praise**, the hymnal of the Church of England in Canada (revised edition, 1938;
  `Hymnal Index/Hymnal PDFs for hotd/TBOC1938/TBOC (1938).pdf`): its table of hymns for the Sundays and
  holy days (pp. 780–786, PDF pp. 1592–1598), printed sideways, gives each day hymns for the morning
  service (opening, general, of the season, "Praise (Sequence)", offertory, Communion, closing) and for
  the evening (opening, general, of the season, praise, at the collection, closing), with an office hymn,
  hymns for the young, for missions and service, an evangelistic hymn and an anthem. The Sequence is
  loaded: 90 rows on 80 days (`Book_of_Common_Praise_1938_Sequence_Hymns.csv`), read from the page images,
  since the text layer cannot read the turned table: Advent to the Sunday next before Advent (`Trinity
  27`), with the saints' days, the Ember Days of the four seasons (`Ember weeks`), Holy Week, the
  Rogation days, the Transfiguration, the Dedication (`Church Dedication`), a row for the feasts of the
  Virgin (`Feasts of the Virgin Mary`; the Purification has its own), one for the Apostles or Evangelists
  (`Common of Apostles`) and one for "Memorials or Remembrance Day" (`Remembrance Day (11 Nov)`, new to
  the database). Where a cell gives two numbers both are loaded, the second noted (Advent III and IV,
  Christmas, Good Friday, Trinity Sunday, All Saints); Lent IV's second is on the line of "Mothering
  Sunday". "New Year or Sunday after", beside the Circumcision's own row, is `Sunday after New Year`. The
  numbers are resolved by Hymnary.org's table of the book (TBOC1.html ... TBOC14.html), which lists some
  hymns only under one tune's letter (60a, 61b). Of the 90 rows, 80 name the hymn: seven by the lexicon
  (*Veni sancte Spiritus*, as in Douglas's list, *Corde natus ex parentis*, *O filii et filiae*), 73 by
  the Lutheran Hymn Index's row, among them Tersteegen's *Gott ist gegenwärtig* in another translation
  ("God reveals his presence", the row of LSB 907) and Weisse's *Christus ist erstanden* in Winkworth's
  "Christ the Lord is risen again" (TLH 190's row, not the Leise's: see `NOT_ITS_ORIGINAL`, below). Ten
  keep their own first lines: "Lord of the lands, beneath thy bending skies" (to O CANADA), "O Praise ye
  the Lord!" (neither of the index's two hymns of that opening), "Come, ye faithful, raise the anthem"
  (not "... the strain"), and others.
- **Songs of Praise**, enlarged edition (London: Oxford University Press, 1931), Percy Dearmer's, Ralph Vaughan
  Williams's and Martin Shaw's hymnal of the Church of England (`Hymnal Index/Hymnal PDFs for hotd/SOP1931/`:
  pp. 853–868 as sixteen page images of the archive.org copy, HOTD1-16.png): its "Hymns arranged for Sundays
  and other days throughout the year" gives each day a subject ("Preparation for the Kingdom"; from Trinity I a
  sequence of special subjects, "The Kingdom of God and its Instruments" to "The Christian's Strength") and
  hymns for Mattins (M.), the Communion (C.), a recessional (R.), a doxology (D.) and Evensong (E.), with
  alternatives; the marks (G), (E) and (L) tie a hymn to the day's Gospel, Epistle or a lesson. The hymn
  marked (G) is loaded: 51 rows on 48 days (`Songs_of_Praise_1931_Gospel_Hymns.csv`), Advent Sunday to the
  Last Sunday after Trinity (`Trinity 27`), three of them among a day's "Alternatives" (Epiphany VI, Trinity I
  and Trinity XV). The great days mark none and are not in the list: Christmas Day and the Sunday after, the
  Epiphany with Epiphany I, Quinquagesima (only an Epistle hymn, "Gracious Spirit, Holy Ghost (E)"), Ash
  Wednesday, Palm Sunday, Holy Week, Easter Day, Ascension Day, Whitsunday, Trinity Sunday and the saints'
  days. Mothering Sunday is Lent IV, Little Easter Day (Low Sunday) Easter I, Shepherd Sunday Easter II and
  Rogation Sunday Easter V. The numbers are resolved to first lines by Hymnary.org's table of the book
  (SOP1.html ... SOP7.html); 575, which the table lacks, is Hosmer's "Made lowly wise, we pray no more", and
  633, which the list cites as "Ring out the grief", Tennyson's *In Memoriam* CVI from its third stanza (the
  table gives the poem's opening). 20 of the 51 rows are rows of the Lutheran Hymn Index (Bowie's "Lord
  Christ, when first thou cam'st to men" 'probable', as LBW 421 prints it modernized); the other 31 keep
  their own first lines, among them Whittier's "All as God wills, who wisely heeds", Bunyan's "He that is down
  needs fear no fall", Blake's "To Mercy, Pity, Peace and Love" and Bridges's "Happy are they, they that love
  God". "Sing praise to God who spoke through man" (Trinity VIII) is the hymn of the Hymnal 1940's Sequence
  on Trinity XIII, and the two group.
- ***The Sarum Hymnal*** (Salisbury: Brown and Co. and W. P. Aylward; London: Simpkin, Marshall, and Co., 1868;
  `Hymnal Index/Hymnal PDFs for hotd/Sarum Hymnal/Sarum Hymnal.pdf`, a Google scan of Princeton's copy with no
  text layer), edited by Earl Nelson, J. R. Woodford and E. A. Dayman and dedicated to Walter Kerr Hamilton,
  bishop of Salisbury. Its Kalendar (PDF pp. 14–16, unpaged) gives each Sunday and holy day hymns by number
  under "Before Service or Processional", "After Third Collect", "Introits before Communion Service" (the
  Introit psalms of Edward VI's Prayer Book, and hymns), "Evensong" and "General". The preface calls the first
  of its kinds "the hymn or hymns more especially suited to the teaching of the Epistle and Gospel, and of the
  Morning Lessons": those "After Third Collect", at Morning Prayer, where the Prayer Book has its anthem. They
  are loaded, one or two to a day: 93 hymns, 115 rows on 87 days (`Sarum_Hymnal_1868_Third_Collect_Hymns.csv`),
  Advent Sunday to the twenty-fifth Sunday after Trinity, with each day of Holy Week (its Monday to Wednesday,
  as in Stretton's list), the Monday and Tuesday of Easter and Whitsun weeks, and the saints' days. New
  Year's Eve, the Conversion of St Paul, St Philip and St James, and St Simon and St Jude have nothing in the
  column. The Kalendar is read from the page images, and its numbers are resolved to first lines by
  Hymnary.org's table of the book (`SH1.html` ... `SH4.html`), with the book's "Saviour" for the table's
  "Savior". As printed, St Barnabas takes Easter V's hymn, "Jesus, Name of wondrous love", St Peter Trinity V's,
  "Creator of the rolling flood", St Mark "Bread of heaven, on thee we feed", and Holy Saturday Lent III's
  "Christian, dost thou see them" beside "Resting from his work today". The book's "Index of Translated
  Hymns" (PDF pp. 17–18) gives the Latin, Greek or German of 24 of the 93 (*Instantis Adventum Dei*, *Salve,
  caput cruentatum*, *Adesto Sancta Trinitas*, the Greek of Neale's "Christian, dost thou see them",
  Scheffler's *Ich will Dich lieben*, *Wem in Leidenstagen*), which the rows give as the original; its *Τὸ
  μέγα μυστήριον* has the number of Faber's English "O come and mourn with me awhile" (129), and is
  probably 124's, "O the mystery, passing wonder", but neither row takes it. Of the 93 hymns, 48 are rows of
  the Lutheran Hymn Index: two by the rows the index marks with their originals ("The King's bright banners
  forward go", the *Vexilla regis* of LSB 455 and of the lexicon, and "Of that glorious Body broken",
  Aquinas's *Pange lingua* of LSB 630, as Stretton's "Speak, O tongue! the Body broken" is), and Kirke
  White's "Oft in sorrow, oft in woe", which the book opens "Oft in danger, oft in woe", 'probable'. "All
  praise to thee, O Lord" and "O Lord of health and life" are the rows that *The Lutheran Hymnary* (1913)
  gives the same Sundays, Epiphany II and III. Twelve more are named by their originals (*Rerum creator
  omnium* and *Supreme motor cordium* as in Stretton's list, whose *Templi sacratas*, cut short, an alias in
  `export_xlsx.py` now takes for the Sarum Hymnal's *Templi sacratas pande*), and 33 keep their own first
  lines. Two are named by Greek originals, which `export_xlsx.norm` reduced to nothing, so that the two
  grouped as one; it now keeps Greek letters, as it keeps Cyrillic, and no other row changes.

The first lines of these two lists are the editor's, checked against the text layer; five slips are
mended from the page: "behold form far" ("Sons of men, behold from far") and "Sina's brow" in the
Layman's book, and "Holy Love toward", "Here has Thou" and "Now the hours" ("Holy Love towards her foes",
"Here hast Thou, Lord, Thy children set", "Now the hour is drawing near") in Stretton's. A Latin title
is spelt as Julian's *Dictionary* spells it, the editor's slips mended (*Conditor* for "Creator alme
siderum", *Dies irae* for "Dier Irae", *gaudia*, *erant*, *aulae*).

Their rows give the English first lines. A hymn is named by the lexicon where it translates one of its
hymns (Cosin's *Come, Holy Ghost, our souls inspire*, Drummond's *O merciful Creator, hear*, Neale's
*Come, thou holy Paraclete*), else by the Lutheran Hymn Index's title for its row, else by its original's
title, else by its own first line. An English hymn that is in the index is its row's hymn, 'certain'
where the first lines agree word for word and 'probable' where a word differs ("Lo, He comes, in clouds
descending"); one that translates a Latin hymn takes the index's row for that hymn where the index has one
(Drummond's *To Thee, O Christ, Thy Father's light* is TLH 257's *Tibi, Christe, splendor Patris*),
else the Latin's title (*Salus aeterna*, *Laetabundus*, *Sponsa Christi*). Dryden's *Creator Spirit, by
whose aid* keeps the index's own row (LSB 500), not the *Veni creator Spiritus*'s, in Heber's, Wordsworth's
and Stretton's lists alike.

Stretton's Latin titles name his hymns so: by the index's row for the Latin hymn where it has one (*Dies
irae*, TLH 607; *Splendor paternae gloriae*, ELH 487; *Christe, sanctorum decus angelorum*, LH 80; Thomas
Aquinas's *Pange lingua gloriosi corporis mysterium*, LSB 630; Prudentius's *O sola magnarum urbium*, LW
76, whose row the index does not mark with its Latin, found through Douglas's list), else by the lexicon
(*Conditor alme siderum*, *A solis ortus cardine*, *Audi benigne conditor*, *Vexilla regis prodeunt*,
*Veni creator Spiritus*, *Beata nobis gaudia*), else by the Latin title (*Quicumque Christum quaeritis*,
*Supreme motor cordium* and twenty-eight more). Several are the recasts of the Roman Breviary of 1632,
and are taken for the hymns they recast, as 'probable': *Crudelis Herodes* for Sedulius's *Hostis Herodes
impie* (the lexicon's), *Ad regis agni dapes* for *Ad coenam agni providi* (LSB 633), *Te splendor et
virtus Patris* for *Tibi, Christe, splendor Patris* (TLH 257), *Quem terra, pontus, sidera* for
Fortunatus's *Quem terra, pontus, aethera* (LH 79) and *Coelestis urbs Jerusalem* for *Urbs beata
Jerusalem* (SBH 245a). *Aurora coelum purpurat*, the recast of *Aurora lucis rutilat*, keeps its own
title, since neither the lexicon nor the index has the older hymn. Two fixes came with these lists. The
index records the Latin of Thomas's hymn (LSB 630) only as far as it opens like Fortunatus's *Pange
lingua gloriosi*, so `index_rows.hymn` took the row for the lexicon's hymn; `NOT_ITS_ORIGINAL` now keeps
it apart (*Hymn identity across languages*, below). And `resolve.py` had read the B of *Beata nobis
gaudia* as a stray OCR siglum, which it strips from the front of a title; it now takes for one only a
lower-case b before a space or a capital. Neither fix changes a row that was in `hymns.db` before.

**Seven older lists, 1709–1860.** Added in December 2026: books that give the Sundays and holy days their metrical
psalms, as the parish churches sang before hymns were common, and the first that order psalms and hymns by the places
of the service. Their transcriptions (the days and what each names, and the first lines) are in
`tools/registers/anglican/`, whose `write_lists.py` writes the seven CSVs. A psalm is named by the first line sung, with
the psalm and its verses as its number: two portions of one psalm, or the Old Version (Sternhold and Hopkins) and the
New (Tate and Brady) of the same verses, are different texts, and stand as two hymns.

- ***The Parish-Clerk's Guide: or, the Singing Psalms used in the Parish-Churches suited to the Feasts and Fasts of the
  Church of England***, by B[enjamin] P[ayne] (London, 1709), "Psalms suited for the Feasts and Fasts of the Church, &c."
  (pp. 44–45): 71 rows on 14 days (`Parish_Clerks_Guide_1709_Feasts_and_Fasts.csv`), Christmas, Ash Wednesday, Palm
  Sunday, Good Friday, Easter, the Ascension, Whitsun, Trinity Sunday, All Saints and Michaelmas, and four state days.
  The Guide names a psalm and its verses and prints no words; the first lines are those of the first verse named, in *The
  Whole Book of Psalms* of 1705 and Playford's of 1713. Four of the portions are the songs that the Old Version prints
  beside the psalms (Zachariah's, Simeon's, the Apostles' Creed, Athanasius's Creed). Easter's "178" is an error for 118,
  as the verses show. Ash Wednesday's note, "that the Penitential Psalms are proper throughout all the Time of Lent", is
  in its row. The 43 "Short Portions of the Psalms for Sundays, &c. which may be Sung between the First and Second
  Service" (pp. 46–47) are for any Sunday, and are not loaded.
- **Smart**, "Hymns and Spiritual Songs for the Fasts and Festivals of the Church of England", in *A Translation of the
  Psalms of David* (London, 1765), pp. 159–183: Christopher Smart's 35 hymns, one to each day, on 34 days of the database
  (`Smart_1765_Fasts_and_Festivals.csv`): New Year and the Circumcision have one each, and both are the first of January.
  They run from New Year to the Holy Innocents, with the saints' days, the three state days and the accession of George III
  (25 October). Songs of Praise (1931) sings one of them, "Awake, arise, lift up thy voice", which Smart gives Easter; the
  others are no other list's.
- **Romaine**, *An Essay on Psalmody* (London, 1775): William Romaine's "Collection out of the Book of Psalms, suited to
  every Sunday in the Year" gives each Sunday, the great feasts and the days after them two psalms for the morning and one
  for the afternoon: 182 rows on 68 days (`Romaine_1775_Psalms.csv`), read on the page images. The words are the Old
  Version altered, with some portions of the Scottish Psalter of 1650 (Psalms 19, 46, 121 and 133) and of the New Version
  (Psalm 107). Under 111 of the psalms he prints a note on what the psalm says and how it fits the day; they are in the
  CSV's column `comment` in full, in hymns.db's table `comments`, and, for the morning psalms (83 of them), in the
  Anglican workbook. The column `use` tells the first and second psalm
  of the morning from the afternoon's; he names no place in the service. Wednesday in Easter week and in Whitsun week have psalms too.
- **Drummond and Miller**, *Select Portions of the New Version of Psalms, for every Sunday throughout the Year; with the
  principal Festivals and Fasts* (10th edition, London, 1798; first edition, 1790): George Hay Drummond chose the words and
  Edward Miller, the organist of Doncaster, the tunes. Each Sunday has two psalms for the morning and one for the evening; the
  morning's are loaded, with the one psalm of Ash Wednesday, the Ascension, 29 May, 5 November and 30 January: 117 rows on
  61 days (`Drummond_Miller_1798_Morning_Psalms.csv`), 70 portions. It adds that when there are two Sundays between
  Christmas and the Epiphany the psalms of the sixth Sunday after the Epiphany are to be used. Lent I's heading prints v. 8
  of Psalm 34 for v. 1, as the words show; the row is corrected, with a note.
- **Woodd**, *The Psalms of David, and other Portions of the Sacred Scriptures, selected from various Authors, and adapted
  to the Service of the Church of England* (3rd edition, London: Watts and Bridgewater, 1800; first edition, 1794): its
  "Arrangement of Select Psalms and Hymns, According to the Sundays, &c. throughout the Year" gives each Sunday and chief
  holy day one to four psalms or hymns by page: 124 rows on 60 days (`Woodd_1800_Sunday_Hymns.csv`), 105 hymns, 17 of the
  rows psalms of his metrical psalter. It was compared with the edition of 1821, loaded before: they are two lists. Only eight
  entries are the same hymn on the same day (Advent I and III, Lent V, Christmas, Easter, Easter V, Whitsun and Trinity XIII, two
  of them with an altered opening), and 26 of its 105 hymns are anywhere in the list of 1821. So both are witnesses.
  Where several hymns begin on the page named, the one that fits the day's Epistle or Gospel is taken, and the note names the
  others.
- **Horne**, *A Manual of Parochial Psalmody; comprising select portions from the Old and New Versions of the Psalms,
  together with Hymns, for the principal Festivals, etc. of the Church of England* (London: T. Cadell, 1829), by Thomas
  Hartwell Horne: its "Arrangement of Psalms and Hymns" (pp. xxi–xxviii) gives each Sunday and chief holy day a psalm or
  hymn for each of five places: 317 rows on 64 days (`Horne_1829_Psalms_and_Hymns.csv`), 189 texts, with the passage of the
  day (the Epistle, the Gospel, a lesson or the Collect) that 143 of them refer to, in the column `refers_to`. The preface
  (pp. xvii–xviii) names the places: in the morning "after the third collect"; at the end of Morning Prayer and before the
  Communion Service (the Introit, from the first Prayer Book of Edward VI); after the Communion Service and before the
  sermon; in the evening after the third collect and before the sermon. The hymn **before the morning sermon** follows the
  Epistle, the Gospel and the Creed, and is the nearest of the five to the chief hymn: the workbooks take it alone, 66 rows on
  60 days (the Mondays and Tuesdays of Easter and Whitsun weeks have an Introit only). Three Introits that the table misprints are
  corrected by the edition of 1852, with notes.
- **Rorison**, *Hymns adapted to the Church Services throughout the Christian Year, with a selection of metrical psalms* (2nd
  edition, London: Simpkin, Marshall, 1860; first edition, 1850–51), by George Rorison of the Scottish Episcopal Church: its "Table of
  Approximate Use throughout the Year" gives each Sunday, the chief holy days and the "Other Days" (the saints' days in
  common, `Saints' days (common)`) four numbers for the morning and three for the evening: 455 rows on 65 days
  (`Rorison_1860_Church_Services.csv`), 268 texts. The preface plans seven singings each Sunday, "after the Third Collect,
  before the Communion Service, and before and after Sermon"; that gives the morning its four places, and the evening's
  three (after the third collect, before and after the sermon) are inferred from it. The workbooks take the hymn before the
  morning sermon, 65 rows. The book names an author or a source for most of its hymns, and its Breviary hymns are named by
  their Latin where that is plain (*Conditor alme siderum*, *Supreme motor cordium*, *Tristes erant apostoli*, *Aeterne rex
  altissime*, *Jam sol recedit igneus*).

New to the database with them are the state days, whose services the Prayer Book carried until 1859: `King Charles the
Martyr (30 Jan)`, `Restoration of Charles II (29 May)` and `Gunpowder Plot (5 Nov)`, with the `Accession of George III (25
Oct)` and the `Fire of London (2 Sept)`.

Of their 1,301 rows, 323 are named by the index's row, eight by the lexicon and four by their Latin original. An index row whose title opens as one of these
psalms does, but is another text, is not taken: the New Version's "The heavens declare thy glory, Lord" is not Watts's (*The
Lutheran Hymnary* 8), nor its "Lord, hear the voice of my complaint" ELH 255. Such a psalm takes a second line into its name. Where
the lists print one text in several ways ("Erect your heads, eternal gates", which Horne prints "Lift up your heads"), the
column `named_as` gives the spelling that all of them take. "Father of mercies, hear!", which the New Mitre Hymnal gives
without a source, is Rorison's from St Gregory in the Roman Breviary, and all three lists' rows are now *Audi benigne
conditor*, 'probable'.

**What they show.** The psalm books stand almost alone. In the workbook only 9 of the Guide's 65 texts, 8 of Romaine's 124 and
12 of Drummond and Miller's 70 are any other list's. The later books come near the hymnals: 54 of Woodd's 105 hymns, 30 of
the 57 that Horne sets before the morning sermon and 40 of Rorison's 61 are other lists' too, and on 26 days Rorison's is
another list's hymn for the same day, most often Heber's (11) or the Church Book's (10).

**Twelve books of 1829–1883.** Added in December 2026: English and Canadian hymnals that name hymns for the Sundays
and holy days, from one to eight a day, read from the scans of the Internet Archive. Their transcriptions are in
`tools/registers/anglican/`, whose `write_lists_1829_1883.py` names the hymns and writes the twelve CSVs. hymns.db has
every hymn that a table names, with its place in the service in the source's `use` where the book gives one. The
workbooks take the day's or the morning's hymns alone where a book marks them (`WORKBOOK_USES` in
`merge_anglican.py`), and everything where it marks none. "Workbook" below is that number.

- **Cotterill**, *A Selection of Psalms and Hymns for Public and Private Use, adapted to the Festivals of the Church
  of England*, by Thomas Cotterill (Blackwell, 1829): its "Index of Psalms and Hymns, applicable to the Lessons,
  Collects, Gospels, or Epistles, of every Sunday throughout the Year" (pp. 269–270): 149 rows on 60 days
  (`Cotterill_1829_Psalms_and_Hymns.csv`), 128 texts; workbook, all. The index gives pages, and on many pages two
  pieces begin. The one whose words suit the day's lessons, collect, Epistle or Gospel is taken, or both where both
  suit or neither clearly does; the note on these 70 rows says which.
- **Alford**, *Psalms and Hymns, adapted to the Sundays and Holydays throughout the Year* (London: Rivington, 1844),
  by Henry Alford, then vicar of Wymeswold: its contents (pp. v–xiv) give each Sunday and holy day one or two pieces,
  mostly a hymn and a psalm: 144 rows on 86 days (`Alford_1844_Psalms_and_Hymns.csv`), 90 hymns in Roman figures and
  54 psalms; workbook, all.
- **Woodford**, *Hymns, arranged for the Sundays and Holy-days of the Church of England* (London: Masters; Bristol:
  Ridler, 1855), by James Russell Woodford (the archive's catalogue has "J. R. West" for his initials): two hymns for
  the morning and two for the evening of each Sunday and holy day, and one for Ember Week, "instead of the ordinary
  Hymns for the Sunday": 363 rows on 94 days (`Woodford_1855_Hymns.csv`), 96 texts, many of them translations from the
  Latin; workbook, 182. Hymn 54 is on pp. 60–61, which the only scan lacks, and the book has no index of first lines.
  Its rows are left out: the morning of Epiphany 6, Easter 2 and 3 and Trinity 6 and 21, and the evening of Easter 4
  and 5 and Trinity 11, 16 and 22. The Wednesday before Easter prints 39, an Easter hymn, for 29.
- ***A Church Hymn Book***, compiled by three clergymen (1855; printed at the Operative Jewish Converts' Institution,
  Bethnal Green): its "Hymns Proper for Sundays and Holy Days" give a Sunday four hymns, the chief holy days as many,
  and the others one or two: 249 rows on 74 days (`Church_Hymn_Book_1855.csv`), 189 texts; workbook, all. The scan
  lacks the pages of nos. 2–4 and 63–65, whose first lines are from the index.
- **Darling**, *Hymns for the Church of England* (London: Longman, 1860), edited by Thomas Darling: four hymns or so
  to each Sunday and holy day: 389 rows on 94 days (`Darling_1860_Hymns.csv`), 127 texts. He says that "when only one
  hymn is required for any day, the first hymn may be considered as the one most appropriate for the day"; the
  workbooks take that one, 94 rows (`First hymn`; the others are `Further hymn`). His hymns for the Ember and Rogation
  days are included; those for the vigils, for the forty days of Lent and for Fridays are not.
- ***A Manual of Psalmody***, edited by B. P. Carlyle (2nd edition, London: Haddon, 1861), for the parish of Cam in
  Gloucestershire: its "Calendar Index" gives two psalms or hymns to each of a Sunday's three services, and to each
  holy day one list for its two: 498 rows on 94 days (`Manual_of_Psalmody_1861.csv`), 231 texts; workbook, the 112 of
  the Sunday mornings and the 162 of the holy days, which name no service.
- ***A Church Hymn Book for the use of Congregations of the United Church of England and Ireland*** (3rd edition,
  Toronto: Rowsell, 1863), sanctioned by the Bishops of Toronto and Ontario: 226 rows on 63 days
  (`Toronto_1863_Church_Hymn_Book.csv`), 132 texts; workbook, the 122 of the morning. To Trinity Sunday it names two
  hymns for each service, sometimes with an alternative. After it the table names mostly one for each, and its note
  would have the first of the morning and the second of the evening come from its general hymns (nos. 180–200); the
  table's own is therefore the second of the morning and the first of the evening. "Sunday before Advent" is `Trinity
  27`.
- **Mercer**, *The Church Psalter and Hymn Book*, rearranged edition (London: Nisbet, 1864), by William Mercer, with
  John Goss for the music: its table "Hymns proper for Sundays and Holy Days" gives each Sunday and chief holy day
  three hymns for the morning and three for the evening, some with alternatives: 441 rows on 60 days
  (`Mercer_1864_Church_Psalter.csv`), 340 texts, several of them from the German; workbook, the 222 of the morning.
  The saints' days stand only as headings among the hymns, and are not included.
- **Green**, *A Book of Church Hymns* (1865), by W. E. Green: the hymns stand under their days: 257 rows on 97 days
  (`Green_1865_Church_Hymns.csv`), 256 texts, with the Latin first line over those translated from it. His note: "One
  or more of the Hymns for the several Sundays and Holy-Days will generally serve for the Week-days following." Only
  the first three carry a time, for morning, any hour and evening throughout Advent; the workbooks leave out the
  evening's. The hymn for Monday and Tuesday in Whitsun week stands on both days.
- **Alford**, *The Year of Praise* (London: Strahan, 1867), when he was dean of Canterbury: four hymns to each Sunday
  and chief holy day and one to each other holy day: 265 rows on 90 days (`Alford_1867_Year_of_Praise.csv`), 265
  texts. The first of the four, says the preface, "in every case is chosen with a view to the principal subject of the
  day, and is intended to serve as an Introit, i.e., to be sung when the clergy go up to the Lord's Table for the
  Communion Service"; the workbooks take it, and the one hymn of the other days, 90 rows.
- ***The Hymnal Companion to the Book of Common Prayer***, edited by Edward Henry Bickersteth, with tunes (London:
  Sampson Low, 1877): its tables (pp. xxii–xxiv) "may afford some assistance to the Clergy in selecting suitable
  hymns": eight to each Sunday and great day, four or so to the others, 624 rows on 94 days
  (`Hymnal_Companion_1877.csv`), 456 texts; workbook, all. No place is named, though the first is often one of the
  morning hymns (1–12) and the last one of the evening's (13–32). The fourth number of Quinquagesima, 373, has a
  damaged figure in the scan, as its note says.
- ***The Westminster Abbey Hymn-Book***, edited by John Troutbeck (London: Novello, 1883): the hymns under each Sunday
  from Advent to Trinity Sunday, mostly four, and under the holy days: 187 rows on 66 days
  (`Westminster_Abbey_Hymn_Book_1883.csv`), 187 texts; workbook, all. The preface says that "four hymns at least have
  been assigned to each Sunday throughout the year", but the hundred general hymns (292–391) that must serve the
  Sundays after Trinity stand under Praise, Prayer, Faith, Hope and Love, and nothing says which belong to which
  Sunday; so those Sundays have no rows. Its "End of the Year" is `New Year's Eve (31 Dec)` and its "Beginning of the
  Year" `New Year (Circumcision)`.

Of these books only the days of the church's calendar are taken: Sundays, holy days, the Ember and Rogation days, the
Transfiguration, and the dedication of a church where Woodford lists it among his holy days. Their hymns for harvest,
missions, thanksgiving, humiliation, ordinations, the Queen's accession, the sacraments and burial are not. Green's
`Ascension Eve` is new to the database. Where a table gives a choice ("a or b") each is a row, with a note.

Of their 3,792 rows, 2,155 are named by the index's row, 38 by the lexicon and 193 by the Latin, Greek or German
original. The originals are those that Green and Westminster print with their hymns, or that John Julian's *Dictionary
of Hymnology* gives for the translation: *Vos ante Christi tempora*, *Jam desinant suspiria*. The older lists gain
four from them: Wordsworth's "First of Martyrs, he whose name" is *O qui tuo, dux martyrum* and his "Lo! from the
desert home" *Nunc suis tandem novus e latebris*, the New Mitre Hymnal's "Let all on earth with songs rejoice"
*Exultet orbis gaudiis* and the Book of Common Praise's "In the Lord's atoning grief" *In passione Domini*. The New
Mitre Hymnal's "See the leaves around us falling", which had been given the index's "The Leaves Around Me Falling",
another text, has its own name again. Hymns with one opening and two texts are kept apart by a second line, as the
seven lists' are: "Arm of the Lord, awake" is Shrubsole's (TBW07 269) in Mercer's no. 478 and Wesley's in his 457,
"Behold the Lamb of God" is three hymns, and "Jerusalem! Jerusalem!" is Heber's, not "Jerusalem, my happy home".

**What they show.** The workbook of the Anglican lists now has 6,156 entries and 2,576 hymns, 1,749 of them in one
list only. The great days gather round a few hymns: "Hark! the herald angels sing" is Christmas's in 23 of the 39
lists, "Jesus Christ is risen to-day" Easter's in 21, *Veni creator Spiritus* Whitsunday's and "Holy, holy, holy" Trinity
Sunday's in 16 each, "Hail the day that sees him rise" Ascension's in 15, and "Ride on, ride on in majesty" Palm Sunday's
in 13. An ordinary Sunday rarely comes near that: the most is eleven lists, for Milman's "O help us, Lord! each hour of
need" on Lent II, then ten, for "Hark the glad sound" on Advent I, and eight, for "The angel comes, he comes to reap" on
Epiphany 5; after Trinity Sunday no Sunday has a hymn that more than seven lists share ("Soldiers of Christ, arise" on
Trinity 21). The Introit that Alford sets in 1867 is on 30 of its 90 days a hymn
he gave the day in 1844, and on 26 one that Green prints there. The Toronto book is the least its own (7 of the 87
hymns of its mornings are in no other list), and Darling the most (55 of his 82).

**Three lists of 1908–2021.** Added in December 2026, two hymnals' tables of the early 20th century and a web index of today.
Their transcriptions are in `tools/registers/anglican/`, whose `write_lists_1908_2021.py` names the hymns by the rules and tables of
the twelve and writes the three CSVs.

- ***The Book of Common Praise***, being the Hymn Book of the Church of England in Canada (Toronto: Oxford University Press, 1908;
  archive.org `cihm_84021`, pp. xvii–xviii): "Hymns for Sundays and Holy Days", eight to ten hymns for each of 54 Sundays, by
  number, without places in the service, and two to four more a day "suggested as Solos or Anthems for small choirs" (use `Solo or
  anthem`): 650 rows (`Book_of_Common_Praise_1908.csv`); workbook, 535, without the solos. The heading says that the
  list, "if adhered to", "will help to introduce new hymns and prevent too frequent repetition". For the saints' days and holy days it sends
  the reader to the table of contents, so they have no rows. It is not the source of the edition of 1938: 6 of that list's
  90 Sequence hymns stand here on the same day.
- ***The Living Church Annual*** for 1914 (Milwaukee: The Young Churchman Co.; archive.org `livingchurchannu1914unse`, pp. 96–97):
  "A Table of Hymns for 1914", four hymns for the morning and four for the evening of 78 Sundays and holy days, by number in
  the Hymnal of 1892: 624 rows (`Living_Church_Annual_1914.csv`); workbook, the 312 of the morning. The first lines are that
  hymnal's, from its index and texts. The table is made for one year: All Saints' Day, a Sunday in 1914, stands in place of Trinity 21,
  and the Sunday after Christmas in place of St John's. The hymns printed for 18 October as "19th Sunday after Trinity" are
  hymns for saints, among them no. 172, "What thanks and praise to Thee we owe", the hymnal's for St Luke, whose day it
  was. They stand on `St Luke (18 Oct)`, with a note. It is not Lowrie's table in the Annual for 1917: 7 of his 66 hymns
  stand here on the same day.
- ***The 1662 Book of Common Prayer: International Edition*** (InterVarsity Press, 2021), its "Liturgical Index of Hymns" on the
  publisher's site (`liturgical-index-hymns.pdf`): "one hymn that is suitable for each of the Prayer Book propers". Only the
  Epistle's and the Gospel's hymns are taken, not those of the lessons at Morning and Evening Prayer: 52 rows on 26 days
  (`BCP_1662_International_Index.csv`), by title; workbook, all; the note has the passage. The index is unfinished ("this table
  will, when complete, ...") and stops at the fifth Sunday in Lent. It asks the reader to "contact IVP for permission to
  reproduce": the database gives its choices, not its text, but permission should be asked before the list is reprinted.

Of their 1,326 rows, 1,003 are named by the index's row, 32 by the lexicon and 24 by the Latin or Greek original, some of them as
the Canadian book's own notes name it ("Giver of the perfect gift", *Summi largitor praemii*).

No Moravian list is loaded. The Moravian hymnal for Greenland, *Tuksiautit attuagækset illageennut innuit
nunænnetunnut* (Gnadau, 1818), is arranged by subject, like the German *Brüdergesangbuch*, and has no
table of hymns for the days; `traditions.py` has the tradition `Moravian` for one that has.

**A workbook of the Anglican lists alone.** `hymn_tables/export_anglican_xlsx.py` writes
`Anglican_Hymn_Lists.xlsx`, the thirty-nine lists without the Lutheran ones, for readers of those lists; it
reads `hymns.db` and the lists' CSVs and leaves `hymns.xlsx` alone. Its days are named as the Book of
Common Prayer (1662) names them, where it has them, and run in its order (the three holy days after
Christmas Day after it, the saints' days from St Andrew, then the days that are not of the calendar);
`Trinity 27` is "The Sunday next before Advent", the lists' last Sunday after Trinity. Its sheets are By
day (each hymn of a day, the lists that give it, and its first lines as they print them), a Matrix with
the printed first lines, All entries (with each book's own heading for the day, the place in the service,
the number and page, the author, the original, what the book itself says of the choice (Romaine's notes, and the
passage that Horne names) and the CSV's note) and Lists (each book and what is taken from it). Of the books that name
places in the service it takes what `hymns.xlsx` takes (`WORKBOOK_USES` in `merge_anglican.py`). Hymns are named as in `hymns.xlsx`, but the Te Deum keeps its Latin title, which the whole
workbook folds into Luther's German Te Deum. The counts are formulas, recalculated before the file is
committed, so that a viewer that does not compute formulas shows them.

## Schema

### `hymn_prescriptions` — the main table

One row per (occasion, hymn) pair, in liturgical order.

| Column | Notes |
|---|---|
| `occasion` | Sunday, feast or occasion, normalised to English labels (`Trinity 12`, `Lent 1 (Invocavit)`, `Week 2, Freydag (Introitus)`) |
| `original_title` | The hymn title **as printed in that source** — not normalised. Early-modern spelling and Low German are preserved as-is. |
| `literal_english` | Word-for-word rendering of that incipit |
| `common_english` | The hymn's English title: its title in the Lutheran Hymn Index where the hymn is there, otherwise the title of a translation or a canticle's English name; `NULL` where there is none — see below |
| `source` | Sehling volume, order and page range |

### `hymns` — the lexicon

One row per distinct hymn (223: 200 German, 23 Latin), from the Sehling
orders and the hymnal and compilation sources alike. `canonical_title`
is the modern standard spelling; this is what joins the printed variants
together. Hymns that a source names only in a form the lexicon does not
know are not in this table (see *Hymn identity across languages* below).

### `hymn_prescriptions_by_hymn` — view

Ranks hymns by how often they are prescribed, with the number of orders
using each and the number of distinct printed spellings. Does the
`attestations` join correctly (see below).

### `attestations` — printed spelling → canonical hymn

566 rows. The corpus prints the same hymn many different ways
(`Nu kum der heiden heiland` / `Nun kom der heiden heiland` /
`Nun komm der heyden`), and this table records every one of them against
its canonical identity. Useful if you want to search the corpus text for
a hymn and need all its spellings.

### `editorial_assignments` — hymns assigned to days the witnesses leave open

Four rows: the hymn the editor of the corpus assigns to Quinquagesima
(*Durch Adams Fall ist ganz verderbt*), Easter Monday (*Ach bleib bei uns,
Herr Jesu Christ* and *Christ ist erstanden*) and Pentecost Monday (*Komm,
Heiliger Geist, Herre Gott*). On the two Mondays no hymn has three old
witnesses. On Quinquagesima the old witnesses are divided, and no hymn had a
quarter of them until Vopelius's Leipzig *Kirchen-Ordnung* (1682) was
counted: *Durch Adams Fall*, the hymn assigned, now has five of nineteen,
and Appendix 8.A gives the day the witnesses' hymn, the same; the assignment
stays in the table but is not shown there. The assignments come from
`hymn_tables/editorial.py`. They are **not
prescriptions**: they are not in `hymn_prescriptions` and are never counted
as witnesses. The workbook's Compare by day sheet flags them "Assigned".
Maundy Thursday had an assignment too, Luther's Communion hymn, until
Thompson's lists of Annaberg 1579 and Magdeburg 1632 gave it the third and
fourth old witnesses for that hymn, after Carpzov and Selnecker.
Quasimodogeniti had one too, *O filii et filiae*, the usual choice of the
modern lists, until Vopelius gave the day the hymns of Easter and *Christ lag
in Todesbanden* three old witnesses of eight (Weissenfels 1578, Annaberg
1579, Vopelius); it was then withdrawn.

### `comments` — what a book says of its choice

One row per prescription whose book comments on it: `source`, as in `hymn_prescriptions`, and `comment`. 111 rows, William
Romaine's notes on his psalms (*An Essay on Psalmody*, 1775; *Lists of other churches*, above).

### `translation_candidates` — where each English title comes from

One row per English title: the row of the Lutheran Hymn Index it was
taken from, or Matthew Carver's translation, and the rival titles of seven
hymns. See below.

## Joining prescriptions to hymns: use both keys

`hymn_prescriptions` deliberately holds the printed title, not the
canonical one, so getting from a prescription to its hymn means going
through `attestations`. That table is keyed on **`(printed_title, source)`**,
because the same spelling can occur in more than one order. Joining on
`printed_title` alone fans out and silently inflates every count:

```sql
-- WRONG: reports 84 prescriptions of O lux beata Trinitas; the real figure is 27
SELECT h.canonical_title, COUNT(*) FROM hymn_prescriptions p
JOIN attestations a ON a.printed_title = p.original_title
JOIN hymns h ON h.canonical_title = a.canonical_title
GROUP BY h.canonical_title;

-- RIGHT: join on the full key
SELECT h.canonical_title, COUNT(*) FROM hymn_prescriptions p
JOIN attestations a ON a.printed_title = p.original_title AND a.source = p.source
JOIN hymns h ON h.canonical_title = a.canonical_title
GROUP BY h.canonical_title;
```

The correct join is 1:1 — it returns exactly 769 rows, one for each
prescription from the Sehling orders but Hof's, which are the rows `attestations`
covers (Hof's printed lines and their hymns are in `Hof_1592_Ordo.csv`). If a
`SUM` over your grouping doesn't come to 769, the join is
wrong. The `hymn_prescriptions_by_hymn` view does this correctly
and is the easier path.

## Hymn identity across languages

The hymnal and compilation sources cite a hymn in five ways: by its German
incipit (Liliencron's hymnals, Ludecus), by a Low German or Latin form, by
an English title only (Selnecker's own account and the Hymn of the Day
table, with Carpzov, Bach and the modern lists; the Augustana Supplement's
first lines are found through the same texts' numbers in other hymnals), by
an English title and its
number in a hymnal (Krusemark's lists, *Te Laudamus*, *Lutheran Book of
Worship*, the SBH's Hymn of the Week), or by a German incipit
and an English title (Liliencron's concordance). One hymn has one identity
in all of them:

- **`lexicon.py`** matches printed German, Low German and Latin incipits to
  a canonical title. It covers the hymns of the Sehling orders and the
  hymns of the hymnal sources. Without the latter, a hymn named only by
  the hymnals either stayed unresolved, so that its German and English
  citations were counted as different hymns, or was fuzzy-matched to the
  nearest Sehling hymn.
- **`bridge.py`** maps an English title to its German hymn: first through
  its own table of English titles (`EN_ALIAS`), then through the English
  column of Liliencron's concordance.
- **`index_rows.py`** reads a hymnal number: the number's row in the
  Lutheran Hymn Index, and the lexicon's hymn on that row (the one
  `index_titles.INDEX` matches to it, else the one the row's German or Latin
  original resolves to, if the original is that hymn's whole incipit, word
  for word, punctuation aside). Each word may be spelt otherwise, but none
  may be wanting: a likeness of the letters alone had taken Martin Behm's
  *O heilige Dreifaltigkeit* (TLH 541) and *O heiligste Dreifaltigkeit*
  (KELG 149) for *O Licht, heilige Dreifaltigkeit*, and the
  *Herr, unser Gott, dich loben wir* of WELS12 for Luther's *Herr Gott, dich
  loben wir*. A row whose original, as the index records it, is not its
  hymn takes no hymn of the lexicon (`NOT_ITS_ORIGINAL`, which names each row
  by a hymnal number on it, as a row's id moves when rows are added): the
  index records Samuel Medley's English *I Know That My Redeemer Lives* (TLH
  200, LBW 352, LSB 461) as a translation of *Ich weiß, daß mein Erlöser
  lebt*, the opening of the older German hymn of the Magdeburg list of 1632,
  and the German of Tobias Clausnitzer's *We All Believe in One True God,
  Father* (TLH 252, LSB 953), his hymn on the Apostles' Creed, only as far as
  it opens like Luther's creed hymn, and the Latin of Thomas Aquinas's
  *Now, My Tongue, the Mystery Telling* (LSB 630) only as far as it opens
  like Fortunatus's *Pange lingua gloriosi*, and Michael Weisse's Easter hymn of the
  Bohemian Brethren (1531), *Christus ist erstanden, von des Todes Banden*, in Catherine
  Winkworth's *Christ the Lord Is Risen Again* (TLH 190, TLHy 334), resolved to the Easter
  Leise, *Christ ist erstanden*, until the Book of Common Praise's list (1938) showed it. No
  list in `hymns.db` cites Medley's row; Reuning's Reformation hymn and the Augustana
  Supplement's Trinity Sunday and Trinity 19 cite Clausnitzer's, Stretton's Anglican list
  cites Thomas's, and the Lutheran Hymnary's Easter and the Book of Common Praise's Jubilate
  cite Weisse's, none of them counted in Appendix 8.A.
  `export_xlsx.py` names *Te Laudamus*'s, LBW's, the SBH list's, the
  Augustana Supplement's and Krusemark's rows so. A row the
  lexicon lacks is named by the index's title for it, and is not then taken
  for a lexicon hymn of a like title. Krusemark's "Praise the Almighty, my soul,
  adore Him" (LSB 797) showed one such error: a title alias of
  `export_xlsx.py` had made Herrnschmidt's *Lobe den Herren, o meine Seele*
  into Gramann's *Nun lob, mein Seel, den Herren*. The alias now joins only
  the titles of Herrnschmidt's hymn.
- **One English title names two hymns.** *If God Had Not Been on Our Side*
  is Luther's *Wär Gott nicht mit uns diese Zeit* as a hymnal's title (TLH
  267, TL 246), and so in the modern lists and in Krusemark's, who gives the
  number (`EN_ALIAS`). Liliencron's English column gives the title to
  Jonas's *Wo Gott der Herr nicht bei uns hält*, and the Hymn of the Day
  table and Selnecker's account use it in that sense for their old
  witnesses. Liliencron's German shows this for Selnecker on Exaudi,
  Krusemark's Walther's Hymnal 438 for Carpzov on Exaudi, and Selnecker
  offers both on Trinity 5 ("Were God Not with Us at This Time" or "If God
  Had Not Been on Our Side"). An English-only row of a historical witness
  (`parse_hotd_selnecker.HISTORICAL`) therefore takes the title in
  Liliencron's sense (`bridge.RENDERED`). Earlier builds read it as Jonas's
  hymn everywhere but in TL, Krusemark's TLH 267 included, and so gave
  Jonas's hymn to Bach, Stiller and the plan of c. 1700 on Epiphany 4.
- **Different titles of one hymn are joined.** *O filii et filiae* (Jean
  Tisserand) is cited in English as "O Sons and Daughters of the King" and
  "Ye Sons and Daughters of the King"; both are one hymn.
- **Hymns with the same or a similar opening are kept apart:**
  - Eber's *Herr Gott, dich loben alle wir*, on the angels, is not the German
    Te Deum *Herr Gott, dich loben wir*.
  - Luther's Easter hymn *Jesus Christus, unser Heiland, der den Tod
    überwand* is not his Communion hymn *Jesus Christus, unser Heiland, der
    von uns den Gotteszorn wandt*. A source that prints only the opening
    words for an Easter occasion means the Easter hymn
    (`resolve.by_occasion`). This applies to Pommern, Hohenlohe, Weissenfels
    and Mansfeld.
  - *Als Jesus Christus, Gottes Sohn* is not *Jesus Christus, wahrer
    Gottes Sohn*.
  - *Als Jesus Christus, unser Herr*, which Nördlingen 1579 gives for Palm
    Sunday, is not Luther's Communion hymn, whose opening words it contains.
  - Mansfeld's *Nimm von uns, Herr Gott* is not Martin Moller's *Nimm von
    uns, Herr, du treuer Gott* (1584), which Goslar 1687 and Leipzig 1694
    give for Trinity 10. Moller's hymn is later than Mansfeld's order.
  - *Mag ich dem Tod nicht widerstahn* is not *Mag ich Unglück nicht
    widerstahn*.
  - The Pentecost antiphon *Komm, Heiliger Geist, erfüll die Herzen deiner
    Gläubigen* is not Luther's *Komm, Heiliger Geist, Herre Gott*, which
    grew out of it. Ludecus and Antwerp 1567 give both.

Because the identity of a hymn decides the deduplication key, a witness
that cites the same hymn on the same day in German and in English is
counted once. Selnecker, cited in German by Liliencron and in English in
his own account, is the main case.

## Where `common_english` comes from

**136 of the 230 hymns take the title of the Lutheran Hymn Index.** The
folder `Hymnal Index` holds the index: `hymnal.db` has a row for every
hymn of 34 English Lutheran hymnals and supplements (with Walther's German
hymnal and its English translation, and *Liber Hymnorum*), and its README
explains the tables. Each hymn of this lexicon was matched to its row by
the German or Latin original that the index records, and every match was
checked by hand. The matches are listed in `hymn_tables/index_titles.py`
(`INDEX`), each by a hymnal number on the row (`LSB 656`), since a row's id
in `hymnal.db` is its row number in the spreadsheet and changes as rows are
added. `index_titles.py` also makes the title: the row's master title (as a rule
*Lutheran Service Book*'s, else *The Lutheran Hymnal*'s, else the
*Evangelical Lutheran Hymnary*'s), with the commas of the first hymnal
title of the same words where the index leaves them out, in title case.
`lexicon.py` puts these titles in `common_english`, over whatever title it
gave before. A German version of a Latin hymn takes the Latin hymn's row
where the index has no row for the German. One title is shortened: the
index calls Luther's Creed hymn *We All Believe in One True God, Maker*,
to tell it from Clausnitzer's, and `common_english` gives it as the
hymnals do.

**50 hymns carry the title of Matthew Carver's translation.** Of the
index titles, 19 are Carver's, from *Walther's Hymnal* (Concordia, 2012),
which he translated, or *Liber Hymnorum* (2016), for hymns that no older
English book has. For 31 hymns that the index lacks, `common_english`
gives the title of Carver's translation on his blog *Hymnoglypt*
(matthaeusglyptes.blogspot.com). 21 of these titles are as Krusemark prints
them with the reference "HG" (his pp. 95–96 name Carver as the translator),
each matched to its German hymn by Ludecus's entries and those of
Krusemark's Thompson column for the same day. The other ten were found by
reading all of Hymnoglypt's posts (2,064 of them, in December 2026) against
the hymns that had no English title: the title is the first line of the
translation, and each post was checked against the hymn's text, author or
day (*Als Jesus geboren war*, *Capitan, Herre Gott Vater mein*, *Der
Heiligen Leben*, *Herr, wer wird wohnen in deiner Hütte*, Hans Sachs's
Psalm 15, *In Gott gelaub ich*, *Jesu, nun sei gepreiset*, *O Jesu Christ,
dein Nam, der ist*, *Sei gegrüßt, Jesu*, Heyden's *Als Jesus Christus,
unser Herr*; and *Herr Gott, der du erforschest mich*, of which Carver
translates Denicke's shorter reworking, a probable match). They are listed
in `hymn_tables/lexicon.py` (`CARVER`), the ten through
`hymn_tables/English_Titles.csv`, which gives the posts (see [English
titles in the workbook](#english-titles-in-the-workbook)).

**25 other hymns keep the English title their sources give them**, or the
English name of a canticle or creed (*The Litany*, *Athanasian Creed*).

**38 hymns have no `common_english` at all** (three of them are group
rubrics such as "the Christmas hymns"). These are hymns that never entered
the English-language tradition — mostly Low German psalm paraphrases and
local compositions — and that neither the index nor *Hymnoglypt* has in
English: among them *Weltlich Ehr und zeitlich Gut*, *Erstanden ist der
heilige Christ*, *Ach Gott, thu dich erbarmen*, *Mag ich dem Tod nicht
widerstahn* and *Zweierlei bitt ich von dir*.
`NULL` there means "no English title exists", not "not yet filled in".
Don't backfill it with a translation of your own; that's what
`literal_english` is for.

Every title has a row in `translation_candidates` whose `status` names
its source: `hymnal_index (LSB 656)`, a hymnal number on the hymn's row of
`hymnal.db`, followed by
`; matthew_carver_translation (…)` where the title is Carver's, or
`matthew_carver_translation (Hymnoglypt)`. Seven hymns also keep the rival
titles the lexicon once weighed, with `chosen = 0` and `status =
'alternative'`; the index settles the choice between them.

```sql
SELECT canonical_title, candidate, chosen, status FROM translation_candidates
ORDER BY canonical_title, chosen DESC;
```

Two corrections, as examples of the kind of error this guards against:
`Wo Gott der Herr nicht bei uns hält` (Jonas) and `Wär Gott nicht mit uns
diese Zeit` (Luther) are **two different** Psalm 124 paraphrases, and were
briefly given the same English title. They carry the index's distinct ones,
*If God Were Not upon Our Side* and *If God Had Not Been on Our Side*. And
the English version of Liliencron's concordance gives Johann Hermann's
`Jesu, nun sei gepreiset` the title *Now Greet the Swiftly Changing Year*,
which is Jaroslav Vajda's translation of a Slovak New Year hymn (LSB 896).
`lexicon.py` (`NOT_EN`) keeps that title out; the hymn takes the title of
Carver's translation on *Hymnoglypt*, *Jesus! To Thee Be Praises*.

## English titles in the workbook

The sheets Compare by day and All prescriptions of `hymns.xlsx` give every
hymn the English title known for it, not only the hymns of the lexicon.
`hymn_tables/english_titles.py` sets the rules, in this order:

1. the lexicon's `common_english` (above);
2. `hymn_tables/English_Titles.csv`, which names the hymn as the workbook
   does (its *Hymn (comparable)*) and gives either
   - its row of the Lutheran Hymn Index (`index_ref`, a hymnal number on the
     row), where the index records the hymn's German, Danish or Latin
     original, or the Norwegian Synod's hymnal prints its text: the row's
     title. Where the number is one of *Liber Hymnorum* (`LH 108`), the title
     is that book's for its translation of the Latin, since the index puts
     some Latin songs on the row of their German version (*Dies est
     laetitiae* on that of *Der Tag, der ist so freudenreich*); or
   - a post of *Hymnoglypt* (`url`): the first line of Carver's
     translation, in title case.

   Each row says whether the identification is certain (the same first line
   and text) or probable (the same first line, where another hymn of it could
   be meant, or a reworked form), and its note says why. A row whose hymn is
   in the lexicon gives the lexicon its title instead (above). The table has
   139 rows: 64 index rows and 75 posts, 115 certain and 24 probable. Seven of
   the index rows are Swedish hymns in the Augustana Synod's translations,
   whose originals the index does not record;
3. the hymn's own title, where it is English: the title of an index row that
   an English hymnal prints, or that the index has titled with an English
   translation found elsewhere (Other English Title: the Hymnoglypt
   translations of the hymns only WELS'12 or the Norwegian Synod's hymnals
   have, `Hymnal Index/other_english.csv`), or the title that an English-language witness
   (the Anglican lists, LBW, LSB, TLHy and the other English Lutheran lists)
   gives it;
4. where an English-language witness names a hymn by the original it
   translates (the Anglican lists' Latin hymns), the first line it prints,
   in title case: Stretton's *Quicumque Christum quaeritis* is *Ye, Whoe'er
   for Christ Are Seeking*;
5. else the English title a source gives the hymn (the `common_english` of
   its rows), as the English edition of Liliencron's concordance gives *O
   Herre Gott, begnade mich* "O Lord God, Be Gracious unto Me". This is all
   that a hymn of the lexicon without a title of its own takes.

So 3,903 of the workbook's 10,336 hymns, and 36,205 of its 52,398
prescriptions, have an English title: 191 hymns from the lexicon, 129 from
the table (64 from the index, 65 from *Hymnoglypt*), 3,479 whose own title
is English, and 104 by rules 4 and 5. Before, 334 had one.

The same reading of *Hymnoglypt* went into the Lutheran Hymn Index: 247 of
its rows that no English hymnal has (244 hymns of the Wisconsin Synod's
German hymnal of 1912, three Danish hymns of the Norwegian Synod's) were
titled in German or Danish and now carry Carver's translation as their title,
and three hymns of Walther's 1917 supplement gain one
(`Hymnal Index/README.md`, step 23). The Elberfeld, Fiedler, Heczko,
Landstad, Finnish (2021), *Psalmebog* and Vopelius lists that name those
rows by the index's title now name them in English, and the table above
keeps only the hymns that the index does not title. Most of the rest
are the Polish, Hungarian, Czech, Finnish, Swedish, Icelandic, Danish and Norwegian
songs whose original the transcriptions do not record, or which translate
nothing; a few are German hymns that neither the index nor *Hymnoglypt* has
in English (*Weltlich Ehr und zeitlich Gut*).

The English title does not change a hymn's identity. Guldberg's *O Haupt
voll Blut und Wunden* stays a hymn of its own in Compare by day, apart from
the *O Sacred Head, Now Wounded* of the other lists, though it shows the
same English title. And one name can stand for more than one hymn: *Also hat Gott die
Welt geliebt* is Gerhardt's hymn in the Elberfeld hymnal, a German hymn of
1586 in the Finnish book of 2021 and an unnamed one in Fiedler's, so it has
no English title.

## What this database does NOT do

**It is not the complete contents of those twelve orders.** Three
deliberate scoping decisions, and one gap:

- **From the Latin orders, only the hymn is taken.** Nördlingen
  1579 gives a full set of propers per Sunday — introit, antiphon, responsory,
  versicle, Magnificat antiphon, Benedicamus. Only the hymn field (`H:`)
  is extracted, because the rest are propers but not *hymns*. The other
  fields are still in `eko.db`'s document text if you want them. Hof is the
  exception: every song it sets is loaded, by its place in the service.
- **From Naumburg, Nördlingen 1544/1555 and Anhalt, only the hymn after the
  epistle is taken** (Anhalt: "before the gospel"). Their hymns for the
  introit, before and after the sermon, at vespers and on weekdays are left
  out. Of Pirna's two German hymns a Sunday only the second, after the
  epistle, is taken; the first is sung in the place of the introit (see
  *Thompson's lists*). On its high feasts it gives Latin propers, of which
  only the named sequences (*Grates nunc omnes*, *Victimae paschali*) are
  kept. Where Nördlingen 1544/1555 sets a figural piece or a German hymn,
  only the hymn is taken.
- **References to another day are not followed.** Mansfeld's Part IV sends
  Christmas, Easter, Pentecost and Quasimodogeniti back to its season lists in
  Part I; Naumburg and Nördlingen 1544/1555 keep the Circumcision, Epiphany
  and the Purification "likewise" as Christmas. None of these is repeated as
  a row. The one exception is "Idem" in a Sunday list (Naumburg's Palm
  Sunday, Nördlingen 1579's first and second Sundays after Trinity), which
  repeats the hymn of the entry before it. Where Mansfeld's Part IV repeats a
  hymn of Part I for the same day, it is counted once.
- **Hohenlohe's topical assignments are not in yet.** Its 1596 order also
  assigns hymns by *sermon topic* (12 doctrinal categories) and by
  *catechism part* (6), independent of the calendar. Only its feast
  entries are extracted so far. This is a gap, not a decision.

**Latin incipits are snapped to canonical forms.** The repertoire is a
small fixed set of ~30 office hymns, so OCR'd Latin is matched against
`hymn_tables/canon_latin.py` rather than preserved verbatim; anything not
recognised as a known office hymn is dropped rather than guessed at.

**Three rows were dropped as unresolvable** out of 830 extracted from the
Sehling orders — two were page furniture the parser mistook for a title,
one (`Herre gott`) is too short a fragment to identify. Everything else
resolved.

**`original_title` is not always German.** The Hymn of the Day table,
Selnecker's account, Krusemark's lists, *Te Laudamus*, *Lutheran Book of
Worship*, the SBH's Hymn of the Week and the Augustana Supplement cite hymns by
English title only; they give no German
incipit, so for those rows `original_title` holds the English title as
printed and `literal_english` is `NULL`. Filter on
`source LIKE '%Liliencron%' OR source LIKE 'Sehling%' OR source LIKE 'Ludecus%'
OR source LIKE '%Thompson%'` if you need German incipits specifically.

**Liliencron was OCR'd.** That PDF carries its text as vector outlines
with no text layer, so no parser can extract it — it is rendered at 300
dpi and read with tesseract. `hymn_tables/src_liliencron_ocr.txt` is the
OCR output, kept in the repo so the parse is reproducible without
re-running OCR. Umlauts are the weak point (`fiir` for `für`, `héchsten`
for `höchsten`); the known substitutions are repaired in
`parse_liliencron.py`'s `OCR_FIX`, but assume some remain.

**Liliencron's own editorial notes are applied, not ignored.** His
translator flags two printer's slips of an undefined siglum `G.` (it is
`Go.` at *Vom Himmel hoch*, `Ge.` at Cantate); both are resolved in the
parser. His Quasimodogeniti entry is prose rather than a table — the one
coincidence it records is carried in as `PROSE_ENTRIES`. Three hymn-identity
distinctions he insists on are honoured: the two Psalm 124 settings
(Jonas vs. Luther), the two hymns called *Jesus Christus unser Heiland*
(Easter vs. Communion), and *Herr Gott, dich loben alle wir* (Eber, on the
angels) against *Herr Gott, dich loben wir* (the German Te Deum).

**Krusemark's non-chief-hymn entries are not loaded, nor his Thompson
column** — see above. And
his PDF lives at the repo root (`Hymns_ABC_Krusemark.pdf`) rather than
under `hymn_tables/`, since it was committed there; `parse_krusemark.py`
reads it from that path.

## Example queries

**The full year for one order:**
```sql
SELECT occasion, original_title, common_english
FROM hymn_prescriptions
WHERE source LIKE 'Sehling 1, Nr. 159%'
ORDER BY id;
```

**Which hymn is prescribed most often** — already done for you as a view:
```sql
SELECT * FROM hymn_prescriptions_by_hymn LIMIT 10;
```

**Compare what different orders assign to the same Sunday:**
```sql
SELECT source, original_title, common_english
FROM hymn_prescriptions
WHERE occasion = 'Trinity 12';
```

**Every printed spelling of one hymn** — for searching the corpus text:
```sql
SELECT DISTINCT printed_title FROM attestations
WHERE canonical_title = 'Nun komm, der Heiden Heiland';
```

**Hymns with no English title** (the Low German psalm paraphrases,
mostly):
```sql
SELECT canonical_title, literal_english FROM hymns
WHERE common_english IS NULL ORDER BY canonical_title;
```
