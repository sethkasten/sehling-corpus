# -*- coding: utf-8 -*-
"""Fold into hymns.db the hymns that nineteenth-century Scandinavian hymnals, the Polish Lutheran
hymnals of Cieszyn Silesia and of Prussian Silesia, and other books give for the Sundays and holy days, as
transcribed in the CSVs of LISTS. Run it after merge_ingemann.py.

- The Icelandic hymnal of 1886, "Sálmabók til kirkju- og heimasöngs" (sixth printing, Reykjavík:
  Prestaekknasjóðurinn, 1899; "Hymnal Index/Hymnal PDFs for hotd/Sálmabók til kirkju- og heimasöngs
  (1886 (1899 reprint)).pdf"): its table "Tilvísun til sálma út af guðspjöllum (og pistlum)
  helgidaganna" (PDF p. 19), the hymns on the Gospels (and Epistles) of the holy days, two or three for
  each, from which the priest chose the hymns of the Mass (the book's order of service: after the
  Epistle, "the hymn which the priest has chosen for it in the book"; then the sermon hymn).
- "Psalmebog for Kirke og Hjem" (Copenhagen, 1905 printing; "Psalmebog for Kirke og Hjem 1905.pdf"):
  its table "Psalmer til Søn- og Helligdags-Evangeliernes første (I.) og anden (II.) Tekstrække" (PDF
  pp. 721-736), the hymns named for each Sunday and holy day under each of the Danish church's two
  series of Gospels; the further numbers each series gives bare, without a first line, are not loaded.
- Landstad's "Kirkesalmebog" (1869-70; the Minneapolis printing of 1903, "Landstads Kirkesalmebog
  1903.pdf"): the hymns it prints for each Sunday and holy day under "Til Høimesse" ("Til Ottesang og
  Høimesse" on Christmas Day, Easter Day, the general day of prayer and Pentecost), from which the hymn
  of the High Mass after the Creed (its order of service: "8. Høimessesalme") was taken. The hymns it
  only names there, by first line and number, are not loaded. The Bergen printing of 1899 ("Landstads
  Kirkesalmebog 1899.pdf"), the same book number for number, fills what the scan lacks: the section of a
  hymn next to a missing page, the hymns missing from the scan and its register, the first lines taken
  from the register (checked there; pdf_page_1899 gives the page), and attributions, from its register
  of authors.
- Jerzy Heczko's "Kancjonał czyli Śpiewnik dla chrześcijan ewangelickich" (Cieszyn, 1865; the sixteenth
  edition, [1914?], "Heczko 1865 (1914 reprint).pdf"): its table "Wybór pieśni na niedzielę i święta
  podług ewangelij i lekcyj" (PDF pp. 691-693), five hymns, by number, for the Gospel and five for the
  Epistle ("lekcja") of each Sunday and holy day; the first lines are the hymns' own, read in the body
  of the book, and its notes (author; "N." German, "Cz." Czech, "Or." Polish) are kept as printed, the
  birth year always "u." (the book prints "u." or "ur.").
- The Gospel book of the Evangelical Lutheran Church of Finland, "Evankeliumikirja" (Kirkkokäsikirja II,
  1999; the revised edition of 2021, "Finland 2021.pdf"): of the hymn recommendations ("Virsisuositukset") of
  each Sunday and holy day, the hymns of the day ("Pv", päivän virsi), by their numbers in the hymnal of
  1986 (Virsikirja), some with the stanzas to be sung; the opening hymns ("A") and the further hymns
  ("Lisäksi") are not loaded, nor the eves and weekdays, which give no hymn of the day. What each hymn is,
  is taken from the church's own account of it at virsikirja.fi ("Virren tarina": the original's first
  line, and its author and translators); a Finnish hymn is named by its own first line.
- Ove Høegh-Guldberg's "Psalme-Bog" (Copenhagen, 1778), the hymnal of the Danish church from 1778 ("Guldberg
  1778", two files): the hymns its second register, "Register over de Materier, hvortil Psalmerne kan henføres"
  (second file, PDF pp. 97-100), puts under the feasts and seasons, Advent to the Trinity, by first line and by
  the page of the book (not the hymn's number), loaded on the season or feast ('Advent', 'Christmas season',
  'New Year (Circumcision)', "New Year's Eve", 'Passiontide', 'Holy Saturday' for Christ's burial, 'Easter
  season', 'Ascension', 'Pentecost', 'Trinity Sunday'). Its other headings, from the names and offices of
  Jesus on, are not loaded. The book has no list for the Sundays.
- "The Lutheran Hymnary" (Minneapolis, 1913), the English hymnal of the Norwegian Lutheran synods in America
  ("Hymnal Index/Hymnary Tables and PDFs/TLHy/TLHy.pdf"): the hymns of its section "The Church Year" (nos.
  157-517) under each Sunday and holy day, as the page heads give them (each right-hand page is headed by
  its day; a hymn that opens a day on a left-hand page names the day in its own heading). Its general hymns
  for "Lent and Passion Week" (nos. 296-309) are loaded on the season, 'Lent', as other lists' seasonal
  hymns are. Each hymn is its own row
  of the Lutheran Hymn Index (its TLHy number), and is named by it.
- The General Council's "Church Book, for the Use of Evangelical Lutheran Congregations" (1868), in a printing of
  1900 (Philadelphia: General Council Publication Board; copyright 1891; "Hymnal Index/Hymnary Tables and
  PDFs/CBUELC/Church_Book_for_the_Use_of_Evangelical_Lutheran_Congregations.pdf"): its "Table of Hymns for Sundays,
  Festivals, and other Occasions" (PDF pp. 7-8, the book's pp. 446-447), read on the page images (the scan's text
  gives the lists from Trinity 8 on to the Sunday before), each range ("113-116", "123-4") taken hymn by hymn, a
  number given twice for one day once: several hymns to each day, ten to fifty, and no chief hymn among them.
  Its days are this database's ('Whitsunday' 'Pentecost', 'Easter Eve' 'Holy Saturday', "Apostles' and Saints'
  Days" 'Common of Apostles', 'Day of Humiliation' 'Day of Repentance (Bußtag)', 'Church Consecration' 'Church
  Dedication', 'Burials' 'Burial'); new to the database are 'Ash Wednesday & Lent' (its one list for both),
  'Harvest Festival' (apart from its 'Thanksgiving'), 'Missions' ('Mission Services') and 'Laying of a
  Corner-stone'. Each hymn is named by its row of the Lutheran Hymn Index, by its CBUELC number (lettered 'a' where
  the music edition prints it twice), the additional hymns of the enlarged book (589-650; copyright 1891) included,
  which the index's CBUELC column has from the scan (its cbuelc_supplement.csv); 622, the second part of Neumeister's
  "Jesus nimmt die Sünder an", is on the row of 621, its first part. A modern witness.
- Gottfried Vopelius's "Neu Leipziger Gesangbuch" (Leipzig, 1682; "Vopelius 1682", four files): its "Kirchen-Ordnung
  dieser Christlichen Lieder, auff die Jahrs-Fest und Sontage gerichtet", at the head of its first register (fourth
  file, PDF pp. 264-275; the rows give the page of the whole scan, 1148-1159), the hymns for each Sunday and feast of
  the Leipzig churches, Advent to the 27th Sunday after Trinity, with the feasts of Mary, St John the Baptist, St
  Michael and the Apostles, by first line and the page of the book. Where it gives one list for two Sundays
  (Advent 3 and 4, Reminiscere and Oculi, Laetare and Judica) or for Easter Day "as also" the four Sundays after
  it, the list is loaded on each day; its lists for Christmastide ('Christmas season'), Lent ('Lent') and the
  weeks after the Purification ('Purification to Septuagesima') on the season. Its generic entries ("und die
  andere Advends-Lieder", "Item: Vom Creutz", page ranges), the responsories and prefaces of the feasts and the
  Passions are not loaded. It is an old German witness, which Appendix 8.A counts.
- Johann Christoph Olearius's "Evangelischer Lieder-Schatz" (Jena: Bielcke, four volumes, 1705-07, the general title
  of 1707; the Augsburg copy that the Bayerische Staatsbibliothek digitized: "Olearius (1707).pdf", the first volume,
  and "Olearius 2.pdf" to "Olearius 4.pdf"; volume gives the volume): for each Sunday and feast, the hymn on its Gospel
  that he heads the day's section with and treats at length (author, worth, history, commentators, with a sermon
  outline, "Disposition"). The first volume runs from Advent to Quinquagesima, with the three days of Christmas, New
  Year, Epiphany and the Purification; the second from Invocavit to Trinity Sunday, with the Annunciation, Holy Week
  and the second and third days of Easter and Pentecost; the third from the first Sunday after Trinity to the 13th,
  with St John the Baptist and the Visitation; the fourth from the 14th to the 27th, with St Michael and the apostles'
  days ("Festo Apostolico", 'Common of Apostles'): one hymn a day, 75 in all. The hymns were read from the headings, and
  checked against the first volume's register and the lists of hymns at the head of the second and third ("Ordentliches
  Verzeichniß derer hierinn abgehandelten Gesänge"); where a heading misprints its day (Rogate's "Dom. Exaudi.", the
  16th Sunday's "Dom. XI."), the list or the order of the sections gives it, and the note says so. The book's page is
  printed, the PDF page the file's (in the second volume the printed numbering gets ahead of the scan, by one page
  after Easter Day and by two before Trinity Sunday). The hymns his sections only mention are not loaded. Olearius, deacon at Arnstadt, preached on
  these hymns (he expounded Nun danket alle Gott on the Sunday after Christmas 1703, in place of the exordium): his
  list is a scheme like Carpzov's, an old German witness, which Appendix 8.A counts.
- The "Betrachtungen der Sonn- und Festtäglichen Evangelien in Liedern" (Wernigerode: Waisenhaus, printed by Johann
  Georg Struck, 1755; the copy of the Universitäts- und Landesbibliothek Sachsen-Anhalt in two files, "Betrachtungen der
  Sonn-und Festtaglichen Evangelien in Liedern (Vernigerode 1755)-1-100.pdf" and "-101-201.pdf"; the rows give the page
  of the whole scan, 1-201, and the book's page, four less): the song on the Gospel of each Sunday and feast, by its
  number and first line, songs 2-100, with the Gospel and the tune that its heading names in the note. They run from
  Advent to the 27th Sunday after Trinity, with the three days of Christmas, New Year, Epiphany, Holy Week, the second
  and third days of Easter and Pentecost, the feasts of Mary (with her Nativity), St John the Baptist, St Michael, the
  apostles' days, St Nicholas ('St Nicholas (6 Dec)', new to the database), St Lawrence, Holy Cross, St Catherine, All
  Saints, the Reformation and the dedication of a church ('Church Dedication'). The second and third days of Christmas
  each have a second song, for the day kept as St Stephen's or St John's (loaded on 'St Stephen (26 Dec)' and 'St John
  the Evangelist (27 Dec)'), and the Sunday after New Year, Palm Sunday and the 27th Sunday after Trinity two or three,
  one for each Gospel their headings give. Song 1 ("Ein Sonntagslied") and song 101 (the "Schluß-Betrachtung") are for
  no day and are not loaded; the Ascension's heading is printed without its number (44). The book prints each stanza as
  prose: the first line is the stanza's first verse line by the metre of its tune, in the book's spelling. The book
  does not name its author (its prefatory poem asks the reader to remember "den Verfasser"); the Halle library's
  catalogue gives it to Count Heinrich Ernst zu Stolberg-Wernigerode (1716-1778). The songs were written for the book:
  none is, by its first line, a hymn of the other witnesses, and each is named by its own first line. An old German
  witness, but a book of new songs, which names none of the hymns the other witnesses choose among: Appendix 8.A does
  not count it.
- Johann Sartorius's "Sonn- und Fest-Tägliche Andachten, Über die gewöhnliche Ewangelische Texte, Bestehend aus
  Übereinstimmenden Sprüchen, Heiliger Schrifft, und meist üblichen Ewangelischen Kirchen-Liedern ... In die Music
  übersetzet" (Hermannstadt: Stadt-Druckerey, 1747; VD18 10929800; the Göttingen copy, which the Niedersächsische
  Staats- und Universitätsbibliothek digitized, PPN723932387, read on its page images; the rows give the book's page
  where the day's piece begins and the image of the scan, two more): the texts of the church music that Sartorius
  (1712-1787), cantor at Hermannstadt and afterwards pastor at Holzmengen, set for each Sunday and feast, made of Bible
  sayings for the solo voices, a little verse of his own, and stanzas of the church's hymns, most for the choir
  ("Chor."), some for the solo voices ("C. C.", "A. T." and the like). They run from Advent to the 27th Sunday after
  Trinity, then the feasts: the apostles' days, the feasts of Mary, St John the Baptist, St Michael, and the second and
  third days of Christmas, Easter and Pentecost, 82 days; day_printed is the entry of the register (pp. 165-167), which
  puts them in the order of the year. Loaded: each hymn that a day's piece sings, one row for each hymn and day, with
  the stanzas sung in the note, the hymn stanzas of the solo voices too (often lines of "Ach bleib bei uns" or "Ach
  Gott, wie manches Herzeleid"); not the Bible choruses, the verse of his own, its refrains, or short pieces in verse
  that are no known hymn's stanzas (New Year's aria "Sey JEsu mein JEsu", St Matthew's "HErr, wenn dein Wort mir wäre
  nicht"). Easter Day (a scene in madrigal verse) and the Visitation (the Magnificat in prose) sing no hymn, and the
  Passion music printed after the register is not loaded: 128 rows on 80 days. A hymn is named by the lexicon, else
  by the Lutheran Hymn Index's row (index_ref), else by the spelling of another list that has it (same_as: Olearius's
  "O großer Gott von Macht" and "Ach, was soll ich Sünder machen", Ludecus's "Surrexit Christus hodiè Alleluia",
  Bach's "Liebster Immanuel, Herzog der Frommen", and the German that Fiedler's Polish hymnal gives for two of its
  hymns, "Meinen Jesum, der sich hat" and, 'probable', "Wenn ich in Angst und Not"), else by the title the book gives
  it ("Warum sind wir doch verliebt", original), else by its own first line. The cycle is
  the hymns of one church's music for the year, like Bach's at Leipzig: an old German witness, which Appendix 8.A
  counts.
- Laurentius Laurenti's "Evangelia Melodica, Das ist: Geistliche Lieder/ Und Lobgesänge/ Nach dem Sinn Der
  ordentlichen Sonn- und Fest-Tages Evangelien ... Nach Bekandten Melodien mit Fleiß eingerichtet; Auch daneben Zu
  einigen Musicalischen Jahrgängen/ nach neuen Melodien/ gewidmet" (Bremen: Johann Wessel, 1700; VD17 1:667299H; the
  Göttingen copy, which the Niedersächsische Staats- und Universitätsbibliothek digitized, PPN492783985; the rows give
  the book's page and the image of the scan, 24 more): the songs that Laurenti (1660-1722), director of music at the
  cathedral of Bremen, wrote on the Gospel of each Sunday and feast, Advent to the 27th Sunday after Trinity, with the
  three days of Christmas, Easter and Pentecost, New Year, the Epiphany, the feasts of Mary, Maundy Thursday, Good
  Friday, the Ascension, St John the Baptist and St Michael: 148 songs on 74 days, two to a day (the second headed
  "II."), four on Christmas Day and one on Maundy Thursday and on Good Friday. The scan has no text layer. The songs and their pages are
  the register's ("Richtige Verzeichnung derer Lieder", by first lines), the day of each page the scan's table of
  contents, which the headings of the pages where the days meet confirm; Pentecost Monday's first line is the page's,
  which the register shortens. The tunes the songs name are not transcribed. The closing "Demühtiges Lob- und
  Dank-Lied/ Zu JEsu im Glauben gerichtet" (p. 372, "Nun HErr JEsu/ meine Sonne"), Laurenti's thanks for the book,
  is for no day, and the register does not list it; it is loaded on Thanksgiving, which the book does not name, as a
  149th row on a 75th day. The songs were written for the book, and none is a hymn of the old witnesses; some
  came into later hymnals, and these are named as the Elberfeld hymnal (1898) or the Lutheran Hymn Index names them:
  nine by the index's row (index_ref: Ermuntert euch, ihr Frommen, TLH 72; Ihr armen Sünder, kommt zu Hauf, KELG 224;
  and the Wisconsin hymnal's of 1912), three by the Elberfeld hymnal's spelling (same_as); the rest by their own first
  lines, and of these "Wie wird doch so gering" (the Purification) groups with the Polish hymn that Fiedler's
  Kancyonał (1880) heads with that German first line (no. 131). An old German witness, but a book of new songs, like
  the Wernigerode book: Appendix 8.A does not count it.
- The Hermannstadt hymnal of 1770, "Das vollständig vermehrte Herrmannstädtische Gesang-Buch darinnen 694.
  auserlesene alte und neuere ... Lieder" (Hermannstadt: Samuel Schardi, 1770; VD18 13999729): the copy of the
  Württembergische Landesbibliothek, which it digitized (kxp1747924962), with Sartorius's Andachten of 1768 bound in; the
  image of the scan is the page + 16. It is arranged by the articles of faith ("Inhalt der christlichen Lehre in Liedern")
  and has no list for the Sundays. Two parts of it are loaded, from its register ("Register über die Gesänge nach dem
  Alphabet", which gives each hymn's page) and its table of contents (each heading's first page), with the pages where
  two headings meet read on the page: (1) the hymns under the headings of the feasts and seasons, as groups: 'Trinity
  Sunday' ("Nach seinen dreyen Personen", with the creeds, pp. 13-19), 'St Michael (29 Sept)' (the angels, pp. 22-26),
  'Advent' ("Von seiner Person ... Menschwerdung und Ankunft ins Fleisch", pp. 85-93), 'Christmas season' (pp. 103-115),
  'New Year (Circumcision)' (the Circumcision, pp. 116-118; "Fürs erlebte neue Jahr", pp. 513-516; "Um ein gesegnetes
  Jahr", p. 528), 'Epiphany' ("Von der Erscheinung", with the Magnificat, Benedictus and Nunc dimittis, pp. 119-123),
  'Passiontide' (pp. 124-171: no. 156, the Passion after Matthew in parts, one row, and the chorales the register lists
  within it), 'Easter season' (pp. 171-182), 'Ascension' (pp. 183-186), 'Pentecost' (pp. 189-198), 'Thanksgiving' (the
  prayers for rain, sunshine, the crops and harvest weather, pp. 539-543) and 'The Last Sundays', new to the database
  ("IV. Vom Stande der Vollendung", the last things, pp. 634-714, before the closing hymns); a register entry that is
  part of another item (a line of the Athanasian Creed, the second part of "Der Tag der ist so freudenreich") is not a
  row; (2) its "Ordnung der Lieder, welche zur heiligen Fastenzeit, Montags und Donnerstags, bey denen gewöhnlichen
  Paßionspredigten pflegen abgesungen zu werden" (image 10, "PDF p." of these rows; "p." is the hymn's): one hymn for
  each sermon, three with an alternative ("Oder:"), in six weeks: the Monday and Thursday after each Sunday of Lent,
  Invocavit to Judica ('Monday of Invocavit' to 'Thursday of Judica', new to the database), and in Holy Week 'Holy
  Monday', 'Maundy Thursday' ("Gr. D.") and 'Good Friday' ("Ch. Fr."). A hymn is named by the lexicon, else by the
  Lutheran Hymn Index's row, else by another list's spelling (same_as), else by its own first line. An old German
  witness, which Appendix 8.A counts only for Maundy Thursday and Good Friday (ONLY_ON in appendix_8a.py).
- The Ulm hymnal of 1739, "Ulmisches Kirchen-Gesang-Buch, Worinnen Alle In Löbl. Stadt und Landschafft beym
  öffentlichen GOttes-Dienst gebräuchliche ... Gesänge oder Lieder enthalten" (Ulm: Daniel Bartholomäi, 1739), the
  copy of the Württembergische Landesbibliothek, in two files ("Hymnal Index/Hymnal PDFs for hotd/Ulm (1739)-1-200.pdf"
  and "-201-465.pdf"; the book's page is the first file's page less 24, and the second file's page plus 176): its
  "Anweisung der Gesänge, so auf die Sonn-, Fest- und Feyertägliche Evangelia, in der Kirchen oder zu Haus können
  gebraucht und gesungen werden" (first file, PDF pp. 15-24, "PDF p." of these rows; "p." is the hymn's page, as the
  list gives it), read on the page images, since the scan has no text layer. Each day's list opens with a section of
  the book on most days ("Advents-Lieder. Pag. 14. seqq."), which is not a row but the note of the day's first row,
  and then names two hymns ("It."), three on Quinquagesima and the Regentenfest, with an alternative pair for the
  Sunday after New Year (the Baptism of Christ) and for Trinity 27 (on Matthew 25). The days are this database's; new
  to it are 'SS Philip and James (1 May)', 'SS Simon and Jude (28 Oct)' and "Magistrates' Feast and Oath Day (Ulm)"
  (the "Regenten-Fest, und folgenden Schwör-Tag"); the "Sabbaths-Feyer" is 'Ordinary Sundays'. A hymn is named by the
  lexicon, else by the Lutheran Hymn Index's row, else by another list's spelling (same_as), else by its own first
  line; Paul Gerhardt's "Also hat Gott die Welt geliebt" (p. 120) by its first two lines (original), since other hymns
  open alike. An old German witness, which Appendix 8.A does not count (NOT_A_DAYS_HYMN in appendix_8a.py).
- The Marburg hymnal of 1750, "Vollständiges Marburger Gesangbuch, Worinnen 615. Geist- und Trostreiche Gesänge,
  D. Martin Luthers und anderer bewährter Lehrer ... enthalten" (Marburg: Joh. Henrich Stock's daughter, the widow
  Ebersbach, 1750), the copy of the Universitätsbibliothek Paderborn (IPF1099; urn:nbn:de:hbz:466:1-51092, CC BY 4.0),
  not in this repository: the library's PDF of its "Verzeichniß derer Psalmen und Gesänge, welche bey denen Sonn- und
  Festtags Evangelien und Episteln durchs gantze Jahr können gesungen werden"
  (https://digital.ub.uni-paderborn.de/download/pdf/3251265; images 10-28 of the scan; "PDF p." of these rows, the
  PDF's first page being the library's title sheet; "p." is the hymn's page, as the register gives it), read on the
  page images, since the scan has no text layer; its first lines as printed, without the comma that ends most of
  them. For each Sunday it names two to nine hymns, unmarked, for the Gospel
  ('Gospel' in the rows' reading) and one to four "Bey der Epistel" ('Epistle'); Christmas, Maundy Thursday, Good
  Friday, Easter, Ascension, Pentecost and the saints' days, "die unbewegliche Festtage", have one list of two to four
  (no reading). The great feasts, the Annunciation and St Michael open with a section of the book ("Such die
  Weynachts-Gesänge. 16"), which is not a row but the note of the day's first row. The pages, checked against the
  library's structure of the book (each hymn's number, author and heading), name the hymns; where the register
  prints a page wrongly, or this copy blots it, the note says so. The days are this database's. A hymn is named by
  the lexicon, else by the Lutheran Hymn Index's row, else by another list's spelling (same_as) or a standard spelling
  (original), else by its own first line; Johann Flittner's "Jesu, meines Herzens Freud", Sebald Heyden's "Wer in
  dem Schutz des Höchsten ist" and Symphorian Pollio's "Mein Seel erhebt den Herren mein", which the register sets
  beside the Magnificat on the Visitation, are not given the lexicon hymn they resemble. An old German witness,
  loaded after Appendix 8.A was frozen, which it does not count (LATER in appendix_8a.py).
- The Gotha hymnal of 1767, "Geistliches neuvermehrtes Gothaisches Gesang-Buch" (Gotha, 1767), in nine files of 157
  scan pages each ("Hymnal Index/Hymnal PDFs for hotd/Geistliches neuvermehrtes Gothaisches Gesang-Buch (Gotha
  1767)-1-157.pdf" to "-1257-1413.pdf"): its "Verzeichnis, wie die Gesänge, so mit den gewöhnlichen Fest- und
  Sonntags-Evangelien und Episteln übereinstimmen, können gesungen werden" (the last file, PDF pp. 142-152, "PDF p."
  of these rows; "p." is the hymn's page, as the register gives it), read on the page images, since the scan's text
  layer is too poor to use. Its preface says that each day's list sets again the hymns the old Gotha hymnal gave the
  day and names the "Jesuslieder" that suit it; each list ends with the day's song from the book's "Neuer Anhang
  geistreicher Lieder auf die Sonn- Fest- und Aposteltage" (pp. 1272 ff.), most of them Erdmann Neumeister's. One to
  eleven hymns a day, Advent to the 27th Sunday after Trinity, with the three days of the great feasts, the feasts of
  Mary, St John the Baptist, St Michael, the apostles' days and the dedication of a church. A day's opening pointer to
  a section of the book ("Hieher gehören alle Weihnachtsgesänge von p. 14. bis 42, und 807 bis 825") is the note of
  its first row, and a remark after a hymn ("und andere Sterbelieder") that row's note; the verse-by-verse pointers
  to sections that close each list ("Luc. 21, 25 sq. vom jüngsten Gericht 763. 1265") are not loaded, nor "Auf die
  Aposteltage überhaupt. Siehe pag. 197 bis 199", which names no hymn. The days are this database's. A hymn is named
  by the lexicon, else by the Lutheran Hymn Index's row, else by another list's spelling (same_as) or by its first
  two lines as the book's index of first lines gives them (original), else by its own first line. The appendix's songs
  that open like an older hymn are kept apart from it: Neumeister's "Jesu, meine Freude, die" (p. 1275), "Meinen
  Jesum laß ich nicht, der Entschluß" (p. 1279), "Wie schön leucht't uns der Morgenstern, den wir im Himmel haben"
  (p. 1280), "Ich weiß, daß mein Erlöser lebet" (p. 1304), and Schmolck's "Schmücke dich, o liebe Seele, salbe dich
  mit Freudenöle" (p. 1347). An old German witness, loaded after Appendix 8.A was frozen, which it does not count
  (LATER in appendix_8a.py).
- The Leipzig hymnal of 1767, "Das privilegirte Vollständige und vermehrte Leipziger Gesangbuch, Darinnen die
  außerlesensten Lieder, wie solche in hiesigen und andern Kirchen gebräuchlich, an der Zahl 1015" (Leipzig: Sebastian
  Heinrich Barnbeck, 1767), Vopelius's hymnal "aufs neue verbessert, und durchgehends geändert" by Carl Gottlob
  Hofmann, the Bayerische Staatsbibliothek's copy (Liturg. 4845) as Google scanned it ("Hymnal Index/Hymnal PDFs for
  hotd/Das privilegirte vollständige und vermehrte Leipziger Gesangbuch (Leipzig 1767).pdf"): its "Zweytes Register,
  auf die Sonntage gerichtet" (PDF pp. 26-31, "PDF p." of these rows; "p." is the hymn's page, as the register gives
  it), read on the page images. For each Sunday and feast, Advent to the 27th Sunday after Trinity, with the second
  and third days of the great feasts, Candlemas, the Annunciation, St John the Baptist, the Visitation and St Michael,
  it names one to five hymns by their first words, cut short ("Herr Christ der ein'ge"), which are the rows' first
  lines as printed; the book's first register, of first lines and pages, gives them more fully. Christmas, New Year,
  Epiphany, Maundy Thursday, Easter, Pentecost and the Reformation festival have only a section of the book ("Die
  Weihnachtslieder 44") and so no row; where a day's list opens or ends with a section ("Die Paßionslieder 73"), that
  is the note of its first or last row. Where the register prints a page wrongly the note says so. The days are this
  database's. A hymn is named by the lexicon, else by the Lutheran Hymn Index's row, else by another list's spelling
  (same_as) or by its first two lines (Paul Gerhardt's "Also hat Gott die Welt geliebt, das merke, wer es höret", as
  in the Ulm and Gotha lists: original), else by its own shortened first line. An old German witness, loaded after
  Appendix 8.A was frozen, which it does not count (LATER in appendix_8a.py).
- The Mitau hymnal of 1771, "Mitauisches Gesangbuch" (Mitau: Johann Friedrich Steffenhagen, the ducal court printer of
  Courland), in five files ("Hymnal Index/Hymnal PDFs for hotd/Mitauisches (1771) 1-300.pdf" to "1201-1338.pdf"): the
  section of its Sunday songs "Auf die Evangelien und Episteln" (nos. 144-296; the first file, PDF pp. 137-267, "PDF p."
  of these rows; "p." is the book's page, the PDF page less 18), read on the page images, since the scan's text layer is
  too poor to use. Under each Sunday and feast, Advent to the 27th Sunday after Trinity, with the three days of the great
  feasts, New Year, Epiphany, the Purification, the Annunciation, Good Friday, Ascension and St Michael, it prints one to
  four songs "Ueber das Evangelium" ('Gospel' in the rows' reading) and none to four "Ueber die Epistel" ('Epistle'), most
  of them new songs on the reading, each to the tune of an older hymn (the rows' tune, its "Mel." as printed); a song
  with no heading of its own belongs to the reading before it. Maundy Thursday ("Siehe die Lieder vom heiligen
  Abendmahl"), St John the Baptist and the Visitation ("Siehe die Lieder auf dieses Fest") point to a section of the book
  and so have no row, as Good Friday's Gospel has none. The days are this database's. A song is named by the lexicon,
  else by the Lutheran Hymn Index's row, else by another list's spelling (same_as: the Gotha hymnal's appendix songs,
  most of them Erdmann Neumeister's, which it sets on the same days, and the Elberfeld and Hermannstadt hymnals'), else
  by its own first line; an older hymn in an altered text (Luther's "Christ lag in Todesbanden" and "Komm, Gott Schöpfer,
  Heiliger Geist", Heermann's "O Jesu Christe, wahres Licht", Neumark's "Wer nur den lieben Gott läßt walten",
  Falckner's "Auf, ihr Christen, Christi Glieder") is named as that hymn, and the note says so. An old German witness,
  loaded after Appendix 8.A was frozen, which it does not count (LATER in appendix_8a.py).
- The Lauban hymnal of 1795, "Neues Laubanisches Gesang-Buch zum Gebrauche bey dem öffentlichen Gottesdienste und bey
  der Hausandacht" (Lauban, in Upper Lusatia, 1795), the Universitätsbibliothek Greifswald's copy as the Digitale
  Bibliothek Mecklenburg-Vorpommern shows it (PPN1004504306, page by page, with no PDF): its "Das vierte Register, auf
  die Evangelia und Episteln an denen Sonn- und Festtagen" (images 50-68 of the scan, "PDF p." of these rows; the
  number is the hymn's), read on the page images. For each Sunday and feast, Advent to the 27th Sunday after Trinity,
  with Christmas night ('Christmas (Midnight)', under no reading), the three days of the great feasts, New Year,
  Epiphany, Maundy Thursday and Good Friday (the hymns of their morning and vesper services, each on its subject, in
  the rows' reading), and, "Ueber die besondern Festtage", the apostles' days, the feasts of Mary, St John the Baptist,
  St Michael, the Reformation festival and the dedication of the church, it lists by number the book's hymns on the
  Gospel ('Gospel' in the rows' reading; three to twelve) and on the Epistle ('Epistle'; two to ten), in the order of
  their first words, cut short ("Mit Ernst, o Menschenk."), which are the rows' first lines as printed; where it gives
  the reading's text (the third day of Christmas has two Gospels, John 1 and St John's John 21), the reading gives it
  too, and the note of its first row quotes the heading. Where the register prints a number wrongly, or the scan cuts
  it short, the book's third register, of first lines and numbers, gives the right one, and the note says so. The
  days are this database's. A hymn is named by the lexicon, else by the Lutheran Hymn Index's row, else by another
  list's spelling (same_as), else, where the register prints its first line in more than one form, by the fullest
  (original), else by its own first line. An old German witness, loaded after Appendix 8.A was frozen, which it does
  not count (LATER in appendix_8a.py).
- The Frankfurt an der Oder hymnal of 1590, "Geistliche Lieder D. M. Luth. Vnd anderer frommen Christen, nach ordnung
  der jarzeit, mit collecten vnd gebeten" (Frankfurt an der Oder: Andreas Eichorn, 1590; DKL 1590,04), the Bayerische
  Staatsbibliothek's copy (Liturg. 471 a#Beibd.1, digitized as bsb10186064): its "Register der Gesenge, so man auff die
  Sontage vnd Festage singen mag, vnd mit den Euangelien vnd Festen vberein kommen" (images 428-439 of the scan, "PDF p."
  of these rows; "fol." is the book's leaf, as the register gives it), read on the page images. For each Sunday and
  feast, Advent to the 27th Sunday after Trinity (the 3rd Sunday after Epiphany has none), with Christmas, New Year, the
  Innocents, Epiphany, the Purification, the Annunciation, Mid-Lent, St John the Baptist and the Visitation, it names one
  to ten hymns by their first lines. Some days share a heading (the 3rd and 4th Sundays of Advent, Septuagesima and
  Sexagesima, Invocavit to Oculi, the Passion psalms of Judica, Palm Sunday and Good Friday, and the 25th to 27th Sundays
  after Trinity) and are this database's combined days. Where the register adds a remark (the Christmas hymns until the
  Purification, the Easter hymns until the Ascension), it is the note of the row it stands by, with a gloss; where it
  prints a leaf wrongly, the row gives the leaf of the book's alphabetical register, where the hymn of its first line
  begins, and the note the printed one, with what stands on it. Wackernagel's
  Bibliographie (1855) describes the same register in Eichorn's edition of 1589, and the Leipzig (1583) and Magdeburg
  (1594) editions of the book announce one too. A hymn is named by the lexicon, else by the Lutheran Hymn Index's row,
  else by another list's spelling (same_as), else by its own first line. An old German witness, loaded after Appendix
  8.A was frozen, which it does not count (LATER in appendix_8a.py).
- Nikolaus Herman's "Die Sontags Euangelia / vnd von den fürnemsten Festen vber das gantze Jar / In Gesenge gefasset für
  Christliche Hausueter vnd jre Kinder" (Wittenberg, 1561; first printed 1560, with a preface by Paul Eber), as Rudolf
  Wolkan reprinted it, "Die Sonntags-Evangelia von Nicolaus Herman (1561)" (Prague, Vienna and Leipzig: F. Tempsky, 1895),
  from the Stolberg library's copy at Wernigerode, compared with the Königsberg copy of 1560: the archive.org scan
  diesonntagsevan02hermgoog ("PDF p." of these rows; "no." is Wolkan's number of the song, and the CSV gives his page),
  read on the page images, with the scan's text layer to find the songs. Herman (died 1561), cantor at Joachimsthal,
  put the Gospel of each Sunday and feast into a song "for the children and Christian householders": Advent to the 27th
  Sunday after Trinity, with Christmas, New Year, the Epiphany, the Innocents, Maundy Thursday, Easter Monday, the
  Ascension and Pentecost Monday, then the feasts of the saints, the Conversion of St Paul to St Michael. The book counts
  the Sundays after New Year, and these rows take the Sundays after Epiphany of their Gospels. Beside the Gospel songs it
  has songs of the feasts (six for Christmas, three more for Easter and for the Ascension, a second for Pentecost, St John
  the Baptist and Mary Magdalene), the Passion and a song on the three days of every Christian (put on Good Friday, as the
  book gives them no day), a song of St Dorothea (6 February, a day new to the database) and, for the last Sunday after
  Trinity, a song on the other text that "some take". Its last songs are for no day (the town and its mine, faith, the
  keys, grace at meals, the morning and evening blessings, the weather, and a closing one for householders), and are
  not loaded. A song is named by the lexicon, else by another list's spelling (same_as), else by its own first line;
  where the book has a first line twice, by its first two lines (original). An old German witness, but a book of songs
  for the home and school, like the Laurenti and Wernigerode books, and loaded after Appendix 8.A was frozen, which does
  not count it (LATER in appendix_8a.py).
- Bartholomaeus Ringwaldt's "Die Euangelia Auff alle Sontag vnd Fest / durchs gantze Jar / Neben etlichen Busspsalmen / in
  Reim vnd Gesangweise vertiret" (Frankfurt an der Oder: Johan Eichorn, 1582; the copy of the Staatsbibliothek zu Berlin,
  PPN896382192, in two PDFs of the repository, "PDF p." counting the pages of both in one, 1-557), read by eye on the page
  images. Ringwaldt, pastor at Langfeldt, put the Gospel of each Sunday and feast, Advent to the 26th Sunday after Trinity
  with the saints' days in their places, into a song with a prayer after it. The book has no index and no numbers. Each
  row has its part: the Gospel song; the prayer (or, on five days, an admonition); another song (six for Christmas, a
  second on the Supper, two on the Passion, four for Easter, two for the Ascension, one on baptism, two for weddings, one for
  churching, an Advent call to repentance, and Psalms 23, 51 and 130 and the Magnificat); and three prayers that later
  books have as hymns. Songs with no day in the book: the Supper's are on Maundy Thursday and the Passion's on Good Friday,
  by their place, and the wedding songs under 'Wedding'. New to the database: 'Corpus Christi'. A song is named by its own
  first line, or by its first two where another song begins like it (original); the three later hymns by the Lutheran Hymn
  Index's row or by another list's spelling. hymns.db has every row; hymns.xlsx takes the songs and the three later hymns,
  not the other prayers and the admonitions (WORKBOOK_PARTS). An old German witness, but one poet's book of new songs, like
  Herman's, and loaded after Appendix 8.A was frozen, which does not count it (LATER in appendix_8a.py).
- The Dresden court chapel, ca. 1650-1680: the orders of worship in the court diaries (Hofdiarien) of Elector Johann
  Georg II, as Mary E. Frandsen compiles them in "The Compilation--Complete Liturgical Year" of her "Worship Culture in
  a Seventeenth-Century Lutheran Court Chapel: Sacred Music, Chorales, and Liturgical Practices at the Dresden Court,
  ca. 1650-1680" (JSCM Instrumenta 5; "PDF p." of these rows is the compilation's page). For each Sunday and feast she
  merges the years' orders of the morning service (the Hauptgottesdienst), giving each place its chorales with the
  years that sang them (her letters tell two diaries of one year apart: 1662a, 1665a/c) and marking with "=KO 1662"
  what the court's church order of 1662 prescribes. The CSV takes the chorales the day chose: the introit (a German
  chorale, or a Latin hymn, in place of the Latin introit), after the Epistle (the de tempore hymn of the Saxon order),
  after the Gospel, the hymn before the sermon and after the sermon; after the introit on the weekdays of Holy Week,
  Maundy Thursday and Good Friday; and the two chorales that open the service on the days of penitence, prayer and
  fasting of 1676. For now only the chorale after the Epistle is loaded (PARTS); the other places stay in the CSV,
  to be added later if wanted. The CSV leaves out the ordinary's hymns (the Kyrie's, the Gloria's and the Creed's, "Allein zu dir"
  before the consecration), the German hymns sung between the sections of a figural Kyrie, the stanza after the
  blessing, the Latin introits sung as chant, the figural works, and the early communion services, vespers and
  occasional services. A row is one of Frandsen's chorales in one place ("part"), with its years and stanza in the
  note; the weekday services of Holy Week go on Holy Monday, Tuesday and Wednesday, and the three days of penitence of
  1676 on the Bußtag. A chorale is named by the lexicon, else by the Lutheran Hymn Index's row, else by another list's
  spelling (same_as), else by its own incipit (Frandsen gives the incipits in modern spelling). A record of what one
  chapel sang, year by year, rather than a book's list; an old German witness, loaded after Appendix 8.A was frozen,
  which does not count it (LATER in appendix_8a.py).
- The Marburg hymnal of 1702 ("Marburger Gesangbüchlein", BSB Liturg. 502, MDZ bsb10590292; "PDF p." of these rows is
  the scan's canvas): its "Register und Verzeichnus / was für Psalmen und Gesänge auf die Fest- und Sonntage / auch
  sonsten mögen gesungen werden" (canvases 21-30), which names one to five songs for each Sunday and feast, Advent to
  the 26th Sunday after Trinity, with the Purification and the Annunciation of Mary and St John the Baptist, and its
  rubrics for the feasts ("part"): the song after the Collect and Epistle, before the pastor goes into the pulpit, and
  the songs after the sermon, at Christmas, Easter, the Ascension and Pentecost; the song after the Passion sermons (on
  Lent); and the songs after the prayer-day sermon and at the monthly prayer-day sermons (on the Bußtag). At
  Christmas and Quasimodogeniti its list of the Sundays names no songs (the Christmas songs at the head of the book
  are to be used until the Purification, the Easter songs again on Quasimodogeniti); its "Passions-Gesänge" between
  Palm Sunday and Easter go on Good Friday. Its general rubrics for every Sunday, the catechism and weekday sermons,
  the daily prayer hours and funerals are not taken. A row's page is the book's, the register's misprints corrected
  (each noted). A song is named by the lexicon, else by the Lutheran Hymn Index's row, else by another list's
  spelling (same_as), else by a fuller form of its first line (original), else by its own first line. An old German
  witness, loaded after Appendix 8.A was frozen, which does not count it (LATER in appendix_8a.py).
- The Strassburg hymnal of 1616 ("Kirchen-Gesangbuch", Strassburg: Paul Ledertz, printed by Anton Bertram, "Für die
  Kirchen vnd Schulen der Augspurgischen Confession"; DKL 1616,08; BSB 2 Liturg. 431 f, MDZ bsb10496485; "PDF p." of
  these rows is the scan's canvas): its "Register der Kirchengesäng / Psalmen vnd Geistlichen Liedern / so durchs
  gantze Jahr auff die Sontags vnd hohe Fests Evangelia / ohn gefehr gesungen werden mögen" (canvases 678 and 675),
  which names one to nine songs for each Sunday and feast, Advent to the 27th Sunday after Trinity, some days sharing
  a heading: the four Sundays of Advent (on Advent) and Oculi to Palm Sunday and on to Easter (this database's
  combined day). Its cross-references are expanded, each row noted: the Christmas songs on the Sunday after New Year
  and Epiphany 1 and 2, the Easter songs on Quasimodogeniti and, as its "Ostergesänge" there, on Misericordias Domini,
  Jubilate and Cantate, and the Ascension songs on Exaudi. A row's page is the one on which the song begins: the
  register prints roman numerals, and its eleven misprints are corrected from the book's alphabetical register and its
  pages (each noted). A song is named by the lexicon, else by the Lutheran Hymn Index's row, else by another list's
  spelling (same_as), else by its own first line. An old German witness, loaded after Appendix 8.A was frozen, which
  does not count it (LATER in appendix_8a.py).
- The Meiningen hymnal of 1683 ("Geistliches neu-vermehrtes Gesang-Buch D. Martini Lutheri, Und anderer frommen
  Christen", Meiningen: Niclaus Hassert, 1683; VD17 12:121104F; BSB Liturg. 761, MDZ bsb10590889; "PDF p." of these
  rows is the scan's canvas): its "Register / Uber die Psalmen und Kirchen-Gesänge / welche mit den Evangelischen und
  Epistolischen Texten durch das gantze Jahr überein kommen" (canvases 35-80), which names for each Sunday and feast,
  Advent to the 27th Sunday after Trinity, with the three days of Christmas, Easter and Pentecost, New Year, Epiphany,
  the feasts of Mary, St John the Baptist, St Michael, St Mary Magdalene, the apostles' days and the dedication of the
  church, the hymns on the Gospel ('Gospel' in the rows' reading) and on the Epistle ('Epistle'; where a feast has two
  Epistles, the reading gives its text), up to eighteen for a reading, with the book's pages. A stanza it names ("Der
  3. Vers. aus dem Gesang ...") is a row of its hymn, the stanza in the note. A reference to a part of the book ("Die
  Advents-Lieder") gives no row, its words in the note of the reading's first row (Good Friday and Pentecost have only
  such references); a reference to another day's list ("Wie beym Evangel. am 1. Sont. nach Ostern" on St Thomas's day)
  gives that list's rows again, each noted; one to the same day's other reading ("Wie beym Evangelio") adds nothing.
  A row's page is the book's: the register's misprints are corrected, each noted, among them "Mag ich Unglück nicht
  widerstahn", which it puts at p. 450 seven times and at p. 550, where the book has it, nine times; a page lost in
  the binding is supplied from the hymn's other days or from the book. Its closing NOTA lets one choose the most
  fitting of the Epistle's hymns for the Gospel too, and the book's newer songs, which it leaves out, from the
  book's chapters. A hymn is named by the lexicon, else by the Lutheran Hymn Index's row, else by another list's
  spelling (same_as), else by a fuller form of its first line (original), else by its own first line. An old German
  witness, loaded after Appendix 8.A was frozen, which does not count it (LATER in appendix_8a.py).
- The Lüneburg hymnal of 1694 ("Lüneburgisches GEsang-Buch: Darinnen über 2000. so wol alte als neue Geistreiche
  Lieder", Lüneburg: Johann Stern, 1694; VD17 12:120229H; BSB Res/Liturg. 490, MDZ bsb00094299; "PDF p." of these rows
  is the scan's canvas): the first of its registers, "Das Erste. Auff die Sonn- und Fest-Tage" (canvases 1276-1282, in
  two columns), which names two to twenty hymns for each Sunday and feast, Advent to the 25th-27th Sunday after Trinity,
  some Sundays sharing a heading (Septuagesima and Sexagesima, Invocavit to Oculi: this database's combined days),
  with the book's pages ("auff die Zahl der Blätter"). A reference to a part of the book gives no row, its words in
  the note of the day's rows; where the register prints a first line shorter on one day than on another of the same
  page, the row is named by the fuller form (original), noted. Its "12. Sonntag nach Trin." between the 12th and the
  14th is the 13th (noted). A hymn is named by the lexicon, else by the Lutheran Hymn Index's row, else by another
  list's spelling (same_as), else by its own first line. An old German witness, loaded after Appendix 8.A was frozen,
  which does not count it (LATER in appendix_8a.py).
- The Reval hymnal of 1673 ("Neu Eestnisches Gesangbuch, Worinnen die Kirchen-Gesänge Sel. Hn. Lutheri und anderer
  Gottseligen Männer in die gewöhnliche Melodeyen und gleiche Reimen verfasset sind", Reval: Adolph Simon, 1673;
  archive.org NeuEestnischesGesangbuch1673, "PDF p." of these rows its page n): its "Son- und Fest-Tags Register.
  Verzeichnüß / was für Gesänge auff den Fest- und Sontagen für andern in den Kirchen und zu Hause mögen gesungen
  werden" (n459-n475), which names the book's Estonian hymns, most by the first lines of their German originals and
  thirteen by their own Estonian ones, for the seasons of Advent and of Lent ("Am Sontage Qvadragesima, und ferner die
  Fastenzeit biß an Ostern"), for Easter ("Auff Ostern und biß an Pfingsten"), each Sunday and feast, the feasts of
  Mary, St Michael and the apostles' days (this database's 'Common of Apostles'), with the book's pages. The lower half
  of its first page is torn away, with the rest of Advent and the head of the Christmas songs. The book's "Deutsch
  Register der Ehstnischen Lieder" (n476-n486) gives the German or Latin original of most of the hymns that the Sunday
  register names in Estonian ("Corde natus ex parentis", "In natali Domini", "Ascendit Christus hodie" ...), by which
  they are named, and the pages that the register misprints or loses at the page's edge (each noted); its Estonian
  register gives one more. A hymn is named by the lexicon, else by the Lutheran Hymn Index's row, else by another
  list's spelling (same_as), else by its original as the German register gives it (original), else by its own first
  line, German or Estonian (original_language). An old witness, loaded after Appendix 8.A was frozen, which does not
  count it (LATER in appendix_8a.py).
- Johann Crüger's "Erneuertes Gesangbüchlein" (Frankfurt am Main: Christoph Wust, 1662; BSB Cas A 1532, MDZ
  bsb11924038; "PDF p." of these rows is the scan's canvas): its "Fest- und Sonntags-Register der Gesänge / so mit den
  Fest- und Sonntäglichen Evangelien überein kommen" (canvases 30-39), which names one to six hymns for each Sunday and
  feast, with the feasts of Mary, St John the Baptist and St Michael, and the book's pages. A day whose entry only
  refers to a part of the book (the 1st and 2nd Sundays of Advent, Christmas, New Year, Epiphany and Easter) has no
  row; such a reference beside named hymns is in the note of the day's rows. A page hidden in the binding is supplied
  from the hymn's other days (noted; where it cannot be, it is left blank), and the register's two misprints are
  corrected (noted). A hymn is named by the lexicon, else by the Lutheran Hymn Index's row, else by another list's
  spelling (same_as), else by a fuller form of its first line (original), else by its own first line. An old German
  witness, loaded after Appendix 8.A was frozen, which does not count it (LATER in appendix_8a.py).
- The "Wagner hymnal", "Andächtiger Seelen geistliches Brand- und Gantz-Opfer / Das ist: vollständiges Gesangbuch /
  In acht unterschiedlichen Theilen" (Leipzig: Andreas Zeidler, 1697; BSB, MDZ bsb11288491; "PDF p." of these rows
  is the scan's canvas), the set that Bach used in Leipzig: its third volume's "Evangelien- und Epistel-Lieder"
  (pp. 1-293), new songs on the Gospel of each Sunday and feast, from Advent to the 27th Sunday after Trinity, with the
  feasts of Mary, St John the Baptist, St Michael, the apostles, St Mark and the Invention of the Cross, and, for most
  days, one on the Epistle (on the second days of Christmas, Easter and Pentecost, Maundy Thursday, Good Friday,
  Ascension, Trinity Sunday and the saints' days, on the Vesper lesson); a row per song, in the reading column. The book heads the
  Septuagesima and Sexagesima songs "the 7th" and "the 8th Sunday after Epiphany" (noted). The first lines are read
  from the scan and checked against the first-line index of the set at bach-cantatas.com; the songs are none of them in
  the lexicon or the Lutheran Hymn Index, and each is named by its own first line, with a literal English gloss. An
  old German witness, loaded after Appendix 8.A was frozen, which does not count it (LATER in appendix_8a.py).
- Thomas Kingo's "Den forordnede Kirke-Psalme-Bog" (Odense, 1699, the hymnal ordered for the churches of Denmark and
  Norway), in the Royal Danish Library's scan of a reprint "nøiagtig aftrykt efter Udgaven af 1778" (Copenhagen, 1833;
  KB e-mat 110408020896.pdf; "PDF p." of these rows is the scan's page): its psalms for the Sundays and feasts (pp.
  24-181), which name for each day the hymn of the Høymesse "for Prædiken, strax efter at Epistelen er læst for
  Alteret", the verse sung as the priest goes up into the pulpit, the closing hymn after the blessing, and the
  Aftensang's entrance and closing hymns, with alternatives ("Eller"); a day's hymn printed elsewhere in the book is
  referred to by its page. The 27th Sunday after Trinity refers to the 6th after Epiphany, whose rows it repeats
  (noted); the General Prayer Day has its own services (early, high mass with the litany, noon, evening). Every place is
  in the CSV's part column, but for now only the hymn after the Epistle is loaded (PARTS), as for the Dresden court
  chapel. A Danish hymn is named by the lexicon when it translates a German or Latin hymn of it (original), else by the
  Lutheran Hymn Index's row, else by its own first line. An old witness, loaded after Appendix 8.A was frozen, which
  does not count it (LATER in appendix_8a.py).
- The Dresden hymnal of 1726, "Das Privilegirte Ordentliche und Vermehrte Dreßdnische Gesang-Buch" (Dresden and
  Leipzig, 1726), the copy of the Francke Foundations, Halle (digital.francke-halle.de; "PDF p." of these rows is the
  scan's page, [657]-[662]): its "Das andere Register, Welches die Lieder anzeiget, die an ieden Sonn- und Fest-Tagen
  können gesungen werden", two to five songs for each Sunday and feast, with Holy Saturday ("Am Oster-Abend"), the
  Visitation, St Mary Magdalene, St Michael, the Reformation feast, the council election ("Bey der Raths-Wahl") and
  weddings ("Bey Braut-Messen"), by first line and the book's page; on Good Friday, the songs "bey denen Gottesdiensten
  Nachmittag" (noted). A reference to a part of the book ("Vom Jüngsten Gericht 574") is in the note of the day's rows;
  a day with only such references (New Year, Epiphany, Estomihi, Pentecost, St John the Baptist) has no row, nor have
  the register's four notes on the seasons (before Christmas the songs of the Incarnation, from Christmas to the
  Purification those of the birth of Christ, all Lent the Passion songs, Easter songs until the Ascension). Where one
  line names two to four songs that begin alike by their pages ("Wohl dem, der 318. 332. 419. 427"), each song is a row
  of its own, its first line as the book's first register ("nach dem ABC auf die Zahl der Blätter gerichtet") gives
  it; three misprinted pages are corrected from it (noted). A hymn is named by the lexicon, else by the Lutheran Hymn
  Index's row, else by another list's spelling (same_as), else by a fuller form of its first line (original), else by
  its own first line. An old German witness, loaded after Appendix 8.A was frozen, which does not count it (LATER in
  appendix_8a.py).
- The Nürnberg hymnal of 1713, "Singender Mund eines glaubigen Christen, Das ist: Vollständiges Gesang-Buch" (Nürnberg:
  Endter, 1713; Staats- und Stadtbibliothek Augsburg, MDZ bsb11288840; "PDF p." of these rows is the scan's canvas): its
  "Anweisung, Wie die Mit denen Sonn- und Fest-Täglichen Evangelien übereinstimmende Lieder vor- und nach jeder
  Predigt sowol in der Kirch als zu Haus abgesungen werden können" (canvases 13-24), two or three songs for each Sunday
  and feast, to be sung before and after the sermon (it does not say which where), with the apostles' days and the
  second days of Christmas (or St Stephen's), Easter and Pentecost, by first line and the book's page. A reference to a
  part of the book ("Die Advents-Gesänge 30 ec.") is in the note of the day's rows; a day with only such references
  (Good Friday, Easter, the Purification, the Annunciation) has no row. Read from the scan's OCR, its words put back
  into the printed lines, and checked on the page images; named as the Dresden hymnal's songs are. An old German
  witness, loaded after Appendix 8.A was frozen, which does not count it (LATER in appendix_8a.py).
- The Altdorf hymnal of 1752, "Altdorffische neu-eingerichtete Lieder-Tafel oder vollständiges Gesang-Buch" (Altdorf:
  Meyer, 1752; Staats- und Stadtbibliothek Augsburg, MDZ bsb11288825; "PDF p." of these rows is the scan's canvas):
  its "Register / über die Sonn- und Fest-Tage des gantzen Jahrs" (canvases 25-29), two or three songs for each Sunday
  from the 3rd in Advent to the 27th after Trinity, and for St Andrew, St Thomas and St Matthias, by first line and the
  book's page (some with "seq.", and the following, noted); the great feasts and the other saints' days refer only to
  parts of the book (the Advent, Christmas, Passion, Easter and Pentecost songs, the Apostles' songs ...), which have no
  row. Read and named as the Nürnberg list is. An old German witness, loaded after Appendix 8.A was frozen, which does
  not count it (LATER in appendix_8a.py).
- The Weißenfels hymnal of 1750, "Weißenfelsisches Gesang-Buch" (Weißenfels: Richter, 1750, with a preface by Ernst
  Gottfried Brehme; Staats- und Stadtbibliothek Augsburg, MDZ bsb11288531; "PDF p." of these rows is the scan's
  canvas): its "Register derer Lieder über die Sonn- und Festtagsevangelia" and "Register der Gesänge auf die
  Aposteltage" (canvases 791-812). For each Sunday and feast from Advent to the 27th Sunday after Trinity, the three
  days of Christmas, Easter and Pentecost, the Marian feasts, St John the Baptist and St Michael, ten apostles' days and
  the Reformation feast, it names parts of the book ("Vom Gebet 705"), which are in the note of the day's rows, and
  then, "Insonderh.", three to five songs, by first line and the book's column ("col." of these rows: the book is
  numbered by columns, two to a page). It adds the songs for the feast of the Baptism of Christ, which Weißenfels kept
  at the early service of the Sunday after New Year, and for the early service of Palm Sunday, on the Lord's Supper
  (rows of those days, noted). The one line that names two songs which begin alike by two columns (Trinity 3) gives a
  row for each; three misprinted columns are corrected from the book's alphabetical register (noted). Read from the
  scan's OCR, its words put back into the printed lines, and checked on the page images; named as the Dresden hymnal's
  songs are. An old German witness, loaded after Appendix 8.A was frozen, which does not count it (LATER in
  appendix_8a.py).
- The Greiz hymnal of 1766, "Geistreiches Greizisches vermehrtes Gesang-Buch" (Greiz: Sieghart, 1766; Staats- und
  Stadtbibliothek Augsburg, MDZ bsb11288561; "PDF p." of these rows is the scan's canvas): its "Das II. Register derer
  Lieder, so mit denen Sonn- und Festtags-Evangelien überein stimmen" (canvases 954-959, in two columns), one to six
  songs for each Sunday and feast from Advent to the 25th Sunday after Trinity, with the Marian feasts, St John the
  Baptist and St Michael, by first line and the book's page. A part of the book ("Vom Creuz und Leiden 476") is in the
  note of the day's rows; a day with only such references (New Year, Pentecost, the 26th and 27th after Trinity) has no
  row. Palm Sunday's list refers to those of Advent 1 and Quinquagesima ("Die Lieder am 1. S. des Adv. und am Sonnt.
  Quinqua."), whose songs are its rows, once each (noted); one misprinted page is corrected (noted). Read from the
  scan's OCR split into its columns, and checked on the page images; the first lines the register leaves unclear were
  read in the book itself. Named as the Dresden hymnal's songs are. An old German witness, loaded after Appendix 8.A
  was frozen, which does not count it (LATER in appendix_8a.py).
- The Gera hymnal of 1725, "Geist-reiches neu-vermehrtes Gerauisches Gesang-Buch" (Gera: Winter, 1725; compiled by
  Johann Avenarius; Bayerische Staatsbibliothek, MDZ bsb10589565, whose catalogue reads "Berauisches"; "PDF p." of these
  rows is the scan's canvas): its "Register derer Lieder, welche sich auf die Sonn- und Fest-Tags-Evangelia und Episteln
  schicken" (canvases 748-752, in two columns), one to four songs for each Sunday and feast from Advent to the 24th
  Sunday after Trinity, the three days of Christmas, the Marian feasts, St Michael, ten apostles' days and the
  dedication of the church ("Kirchweyh"), by first line and the book's page. The register sets parts of the book among
  the songs ("Die Advents-Lieder 79"); they are in the note of the day's rows, and a day with only such references (New
  Year, Maundy Thursday, St John the Baptist; the 25th to 27th after Trinity, for which the songs of death, the
  resurrection, the judgment, heaven and hell "können ... gesungen werden") has no row. The lists for Easter and
  Pentecost are for their holy days ("Auf die heiligen Oster-Feyer-Tage", noted); two misprinted pages are corrected
  from the book's alphabetical register (noted). Read on the page images; named as the Dresden hymnal's songs are. An
  old German witness, loaded after Appendix 8.A was frozen, which does not count it (LATER in appendix_8a.py).
- The Nördlingen hymnal of 1746, "Nördlingisches Gesang-Buch: oder: Singendes Haus- und Kirchen-Paradieß" ([Nördlingen]:
  Weysenhaus, 1746; first compiled by Daniel Haack, here in its seventeenth edition; Bayerische Staatsbibliothek, MDZ
  bsb10590304; "PDF p." of these rows is the scan's canvas): its "Register derer Gesänge, so mit den Sonn- Fest- und
  Feyrtäglichen Evangelien und Episteln übereinkommen" (canvases 12-46). For each Sunday from Advent to the 26th after
  Trinity it names songs on the Gospel and songs on the Epistle, about seven of each, by first line and the book's page
  (the reading in these rows); for the feasts and apostles' days, a list on the Gospel. Parts of the book it names are
  in the note of the day's rows (Easter Day has only such references and no row); a list that refers to another ("Wie an
  dem 12. Sonntag") has that list's songs, noted. Five misprinted pages are corrected (noted); "Ach! wachet auf, ihr
  faule", as the register and the book's alphabetical register begin it, is probably "Wachet auf, ihr faulen Christen"
  (probable, noted). Read from the scan's OCR and checked on the page images; named as the Dresden hymnal's songs are.
  An old German witness, loaded after Appendix 8.A was frozen, which does not count it (LATER in appendix_8a.py).
- The Hildburghausen hymnal of 1761, "Hildburghäusisches Gesang-Buch: oder Sammlung alter und neuer geistreicher Lieder"
  (Hildburghausen: Hanisch, 1761; edited by Siegmund Basch; Bayerische Staatsbibliothek, MDZ bsb10592163; "PDF p." of
  these rows is the scan's canvas): its "Register über die Gesänge, so mit den Sonn- und Fest-Tags-Evangelien und
  Episteln übereinkommen" and "Fest- und Aposteltags-Register" (canvases 18-36, in two columns). For each Sunday from
  Advent to the 27th after Trinity, the three days of Christmas, the great feasts, the apostles' and Marian days, the
  church dedication, the Reformation feast and the harvest festival, it names hymns on the Gospel and on the Epistle (on
  most feast days the Gospel alone), by their first words and the book's hymn number ("no." of these rows). Where the
  register's first words do not tell two hymns apart, the note gives the words after from the book's alphabetical
  register ("Register nach der Zahl der Lieder", canvases 726-746). A reference to another day's list ("Die Lieder vom
  1. Sonntag des Advents und Esto Mihi") is written out as that list's hymns (noted); St Mary Magdalene has only a part
  of the book and no row. Six misprinted numbers are corrected (noted). Read from the scan's OCR split into its columns,
  and checked on the page images; named as the Dresden hymnal's songs are. An old German witness, loaded after Appendix
  8.A was frozen, which does not count it (LATER in appendix_8a.py).
- The Schweinfurt hymnal of 1717, "Seelen-erquickendes Harpffen-Spiel: das ist: Schweinfurthisches neu-aufgelegtes
  Gesangbuch" (Schweinfurt: Morich, 1717; Bayerische Staatsbibliothek, MDZ bsb10592299; "PDF p." of these rows is the
  scan's canvas): its "andere Register auf die Sonn- und Fest-Tage" (canvases 15-40). For each Sunday and feast from
  Advent to the 27th Sunday after Trinity, with the apostles' and Marian days and the church dedication, it names songs
  on the Epistle and, more of them, on the Gospel, by first line and the book's page, and the parts of the book
  ("Titel") that suit the day, which are in the note of the day's rows; Advent 1, Christmas Day, Easter Day and Tuesday
  and Pentecost have only such references and no row. A day that refers to another's list ("Die Lieder am vorhergehenden
  25. Trinit") has that list's songs (noted). Five misprinted pages are corrected from the book's alphabetical register
  ("Das dritte Register", canvases 41-63; noted). Read from the scan's OCR and checked on the page images; named as the
  Dresden hymnal's songs are. An old German witness, loaded after Appendix 8.A was frozen, which does not count it
  (LATER in appendix_8a.py).
- The Frankfurt am Main hymnal of 1748, "Franckfurtisches Kirchen-Gesang-Buch von 500 alten und neuen bewährten
  geistlichen Gesängen" (Frankfurt am Main: Möller and others, 1748; Staats- und Stadtbibliothek Augsburg, MDZ
  bsb11288738; "PDF p." of these rows is the scan's canvas): its "Register derer Gesänge, Wie sie sich Zu denen Sonn-
  und Fest-Tags-Evangelien schicken" (canvases 54-68), six songs on the Gospel of each Sunday and feast, by the book's
  number ("Num.", the "no." of these rows) and page ("Blat."); one list a day, so the rows have no reading. The great
  feasts (Advent 1, Christmas, Epiphany, Easter, the Ascension, Pentecost, Trinity) and the 26th Sunday after Trinity
  refer only to parts of the book and have no row; a day that refers to another day's songs ("Siehe die Gesänge am XIII.
  Sonntage nach Trinitatis") has them (noted). The numbers and pages are checked against the book's register by rubrics
  (canvases 21-47); nine misprinted numbers or pages are corrected (noted). Named as the Dresden hymnal's songs are. An
  old German witness, loaded after Appendix 8.A was frozen, which does not count it (LATER in appendix_8a.py).
- The Schleusingen hymnal of 1768, "Geistliche Herzens-Music oder vermehrtes Schleusingisches Gesang-Buch"
  (Schleusingen: Müller, 1768; Staats- und Stadtbibliothek Augsburg, MDZ bsb11288705; "PDF p." of these rows is the
  scan's canvas): its "Sonn- und Festtags-Register" (canvases 13-30). For the Gospel and the Epistle of each Sunday and
  feast from Advent to the 24th Sunday after Trinity, with the apostles' and Marian days, it names parts of the book,
  which are in the note of the day's rows, songs by first line and page, and single stanzas ("Vers."), which are named
  as the hymn they belong to (noted). Epiphany 3 and SS Simon and Jude have only parts of the book and no row, as have
  the 25th to 27th Sundays after Trinity, for which the songs of sickness, death and the last things "können ...
  gesungen werden"; Easter and Pentecost have one list for their holy days (noted). Thirteen misprinted pages are
  corrected from the book's alphabetical register ("Register derer Lieder, auf die Zahl der Blätter gerichtet", canvases
  701-719; noted). Read from the scan's OCR and checked on the page images; named as the Dresden hymnal's songs are. An
  old German witness, loaded after Appendix 8.A was frozen, which does not count it (LATER in appendix_8a.py).
- The Striegau hymnal of 1749, "Herzens-Music oder Schlesisches Gesang-Buch" (Striegau, 1749; Bayerische
  Staatsbibliothek, MDZ bsb10590512; "PDF p." of these rows is the scan's canvas): its "Register der Gesänge, welche an
  den Sonn- und Fest-Tagen füglich können gesungen werden" (canvases 1059-1077). For each Sunday from Advent to the 27th
  after Trinity, with the feasts and apostles' days in the order of the year, it names one list of songs, not divided by
  Gospel and Epistle, by first line and the book's page (two songs may share a page), and parts of the book, which are
  in the note of the day's rows; Good Friday has only such references and no row. Advent 4 adds the songs of Advent 1
  (noted). Four misprinted pages are corrected from the book's alphabetical register (canvases 1078-1104; noted), and
  first lines the register prints too short to tell apart were read in the book itself (noted). Read from the scan's OCR
  and checked on the page images; named as the Dresden hymnal's songs are. An old German witness, loaded after Appendix
  8.A was frozen, which does not count it (LATER in appendix_8a.py).
- The Nürnberg hymnal of 1778, "Nürnbergisches allgemeines Gesang-Buch zum öffentlichen und Privat-Gottesdienst in der
  Stadt und auf dem Lande" (Nürnberg: Endter, 1778; probably edited by Andreas Rehberger; Bayerische Staatsbibliothek,
  MDZ bsb10592239; "PDF p." of these rows is the scan's canvas; the reprint of 1784, MDZ bsb00069242, has the same
  register): its "Register der Gesänge, so auf die Sonn- und Fest-Täge ... mit den Haupt-Lehren der Evangelien und
  Episteln übereinstimmend, können gebraucht werden" (canvases 573-594). For each Sunday and feast from Advent to the
  27th Sunday after Trinity, with Ash Wednesday, Maundy Thursday, Good Friday and the apostles' and Marian days, it
  names two to nine songs on the Gospel and three to five on the Epistle, by first line and the book's page; Easter Day
  and Pentecost refer only to the book's Easter and Pentecost songs and have no row. On Palm Sunday it adds songs "Da
  oft vom Heil. Abendmahl geprediget wird", whose rows have no reading (noted). Two misprinted pages are corrected from
  the book's alphabetical register (noted). Read from the scan's OCR and checked on the page images; named as the
  Dresden hymnal's songs are. An old German witness, loaded after Appendix 8.A was frozen, which does not count it
  (LATER in appendix_8a.py).
- Freylinghausen's "Geist-reiches Gesang-Buch" (Halle: Waysenhaus, 1705; Bayerische Staatsbibliothek, MDZ bsb10592575;
  "PDF p." of these rows is the scan's canvas): its "II. Register Der Gesänge / so mit den Sonn- und Feyertags
  Evangelien und Episteln übereinkommen" (canvases 1220-1257). For the Gospel and the Epistle of each Sunday and feast,
  Advent to the 27th Sunday after Trinity, with the apostles' and Marian days and the church dedication, it names about seven songs each, by first line and the book's page; the Ascension has one list for both readings, whose rows have no
  reading. A day that refers to another's list ("Siehe die Lieder über das Evangelium am ...") has that list's songs
  (noted), and the parts of the book it names are in the note of the day's rows. Five misprinted pages are corrected
  from the book's alphabetical register and its body (noted). Named as the Dresden hymnal's songs are. An old German
  witness, loaded after Appendix 8.A was frozen, which does not count it (LATER in appendix_8a.py).
- The Coburg hymnal of 1763, "Coburgisches Gesang-Buch" (Coburg: Findeisen, 1763; Bayerische Staatsbibliothek, MDZ
  bsb10592107; "PDF p." of these rows is the scan's canvas): its "Register der Gesänge und Psalmen, so mit den Sonn- und
  Feyertags Evangelien und Episteln übereinkommen" (canvases 15-37). For the Gospel and the Epistle of each Sunday and
  feast it names songs, their first lines cut to a word or two, by the book's page, and parts of the book, which are in
  the note of the day's rows; Maundy Thursday and Good Friday have one list, whose rows have no reading, and on 13
  feasts it names the song "Auf der Canzel", sung in the pulpit, whose row has no reading (noted). Each first line is
  read at its page in the book's alphabetical register and its body; a song named only by its page ("It. 310. 312.") is
  the song that begins there (noted). A day that refers to another's list has that list's songs (noted). 36 misprinted
  pages are corrected (noted). Named as the Dresden hymnal's songs are. An old German witness, loaded after Appendix 8.A
  was frozen, which does not count it (LATER in appendix_8a.py).
- The Altenburg hymnal of 1760, "Geistliches Neu-vermehrtes Altenburgisches Gesang- und Gebet-Buch" (Altenburg: Richter,
  1760; with a preface by Carl Andreas Redel; Bayerische Staatsbibliothek, MDZ bsb10592071; "PDF p." of these rows is
  the scan's canvas): its "Lieder-Register nach den Sonn- und Festtags Episteln und Evangelien" (canvases 28-44). For
  the Epistle and the Gospel of each Sunday and feast it names songs by first line and the book's column (the "col." of
  these rows), and at the end of the day single stanzas ("vers."), which are named as the hymn they belong to and have
  no reading (noted); on some feasts it names the Epistle and the Gospel together and gives one list, whose rows have no
  reading. Ten misprinted columns are corrected from the body (noted). Named as the Dresden hymnal's songs are. An old
  German witness, loaded after Appendix 8.A was frozen, which does not count it (LATER in appendix_8a.py).
- The Braunschweig hymnal of 1754, "Vollständiges Braunschweigisches Gesang-Buch" (Braunschweig: Meyer, 1754; Staats-
  und Stadtbibliothek Augsburg, MDZ bsb11288540; "PDF p." of these rows is the scan's canvas): its second register, "Auf
  die Sonn- und Fest-Tage, wie man die Gesänge auf die gewöhnliche Evangelia durchs ganze Jahr richten kan" (canvases
  35-41), the songs on the Gospel of each Sunday and feast by first line and the book's page, and the parts of the book
  that follow them ("samt andern Liedern vom jüngsten Gerichte 585"), which are in the note of the day's rows. The
  Annunciation names only a part of the book and has no row; the 7th Sunday after Trinity only refers to the songs of
  Laetare and of the 3rd Sunday after Trinity, and has no row of its own. At Michaelmas it adds a song for the harvest
  thanksgiving, which is on the Harvest Festival with no reading (noted). Ten misprinted pages are corrected from the
  book's first register and its body (noted). Named as the Dresden hymnal's songs are. An old German witness, loaded
  after Appendix 8.A was frozen, which does not count it (LATER in appendix_8a.py).
- The Brieg hymnal of 1763, "Briegisches neu-auserlesen Evangelisches Gesang-Buch" (Brieg: Tramp, 1763; Staats- und
  Stadtbibliothek Augsburg, MDZ bsb11288554; "PDF p." of these rows is the scan's canvas): "Das andere Register auf die
  Sonn- und Festtage" (canvases 728-740). For each Sunday and feast it names one list, for no reading: the parts of the
  book that fit the day, which are in the note of the day's rows, songs by first line and page, and at the end of the
  day single stanzas ("v. N."), which are named as the hymn they belong to (noted). Every page is checked against the
  book's first register and its body; 37 misprints are corrected (noted). Read from the scan's OCR and checked on the
  page images; named as the Dresden hymnal's songs are. An old German witness, loaded after Appendix 8.A was frozen,
  which does not count it (LATER in appendix_8a.py).
- The Silesian hymnal of 1787, "Allgemeines und Vollständiges Evangelisches Gesang-Buch für die Königl. Preuß. Schlesis.
  Lande" (Breslau: Korn, 1787; with a preface by Johann Friedrich Burg; Bayerische Staatsbibliothek, MDZ bsb10590338;
  "PDF p." of these rows is the scan's canvas): its "Register auf die Sonn- und Fest-Tags-Evangelien und Episteln"
  (canvases 1200-1214). For the Gospel and the Epistle of each Sunday and feast (most saints' days one list, with no
  reading) it names the parts of the book, which are in the note of the day's rows, songs by first line and page, and
  single stanzas ("Aus dem Liede: ... v. 9"), which are named as the hymn they belong to (noted). Every page is checked
  against the book's register of its songs, and where they disagree against its body; 17 misprints are corrected
  (noted). Two songs on pp. 447 and 448 begin "Also hat Gott die Welt geliebt", and the rows of p. 448 keep their own
  first line. Read from the scan's OCR and checked on the page images; named as the Dresden hymnal's songs are. An old
  German witness, loaded after Appendix 8.A was frozen, which does not count it (LATER in appendix_8a.py).
- The Cithara Sanctorum of 1737, Juraj Tranovský's Czech hymnal (Leipzig, 1737; Franckesche Stiftungen, Halle, VD18
  10750436-001; "PDF p." of these rows is the page's place in the Stiftungen's scan of the whole book): its first
  register ("I. Regstřjk ... podle Ewangelium, Epištoly a Katechysmu", PDF pp. 1535-1549). For the Gospel and the
  Epistle of each Sunday and feast of the whole year it names psalms, sung prayers by topic and songs, by first line and
  the hymnal's song number (the "no." of these rows); the psalms and prayers are in the note of the day's rows. A song
  it names only by its number takes its first line from the hymnal (noted). Holy Innocents names only psalms and the
  prayers and songs of St Stephen's day, and has no row. A song is named by its number: by the German or Latin song it
  translates, as the hymnal's register of the German songs gives it, by the lexicon or as the other lists name it; else
  as the Levoča Cithara of 1674 (Ruščin's table) names the same Czech first line; else by its own fullest first line, in
  Czech. Misprinted numbers are corrected from the body of the hymnal (noted). An old witness in Czech, loaded after
  Appendix 8.A was frozen, which does not count it (LATER in appendix_8a.py).
- The Swedish hymnal of 1695, "Then Swenska Psalm-Boken", in its printing with tunes ("Koralpsalmboken", Stockholm:
  Burchardi Tryckeri, 1697; Gothenburg University Library, GUPEA 2077/62592; "PDF p." of these rows is the page's place
  in the scan at archive.org, 1,207 leaves): the three psalms (one to four) that its section of the Epistles and Gospels
  prints between the Epistle and the Gospel of each Sunday and feast, by first line and the page of the psalm (leaves
  872-1015). The "no." of these rows is the psalm's number in the hymnal. The second, third and fourth days of Christmas
  are St Stephen's, St John's and the Holy Innocents' days, and the fourth days of Easter and Pentecost are new to the
  database ('Easter Wednesday', 'Pentecost Wednesday'). Every psalm is read on the page the list cites; a psalm is
  named by the German, Latin or Danish song it comes from, as Högmarck's Psalmopoeographia (1736) gives it, by the
  lexicon, the Lutheran Hymn Index or the other lists' titles; a psalm first written in Swedish by its own first line.
  An old witness in Swedish, loaded after Appendix 8.A was frozen, which does not count it (LATER in appendix_8a.py).
- The Hand-Buch of 1708, the Swedish realm's church handbook of 1693 in German for the German congregations of Livonia
  ("Hand-Buch, Worinnen verfasset ist, welcher gestalt Der Gottes-Dienst ... in unseren Schwedischen Versammlungen
  gehalten und verrichtet werden soll", Riga: Nöller, 1708; Göttingen, DD2002 A 412, PPN882065254; "PDF p." of these
  rows is the scan's image, the book's page and 28): the "Psalmen und Lobgesänge" that stand in its order of service
  after the Epistle, "an denen Sonn- Fest- Heiligen- und grossen Beth-Tagen zu singen" (pp. 44-57), by first line alone:
  three for most Sundays, more for the great feasts, two or three for the saints' days, with the Holy Week, all apostles
  and saints, the prayer days, and the general days of thanksgiving, fasting and prayer. Named by the lexicon, the index
  or the other lists' titles, else by its own first line. The four hymns that it gives for the pulpit on the great feasts
  (p. 62) are not loaded. An old German witness, loaded after Appendix 8.A was frozen, which does not count it (LATER in
  appendix_8a.py).
- The German hymnal of Riga in its printing of 1643 ("Vollständiges Rigisches Gesangbüchlein", Riga: Gerhard Schröder;
  Göttingen, 8 H E RIT I, 12936 [3], PPN786644508; "PDF p." of these rows is the scan's image): its "Verzeichniß der
  Gesänge so auff die Fest vñ Sontägliche Evangelien durchs gantze Jahr sich schicken zu singen" (images 527-546), which
  names one to twelve songs for each Sunday and feast by first line and page, beside the parts of the book that the day
  sings (the Christmas songs, the Easter songs); a part that it names without a song gives no row. The songs that a day
  takes from another day of the list ("Singet man die Psalmen so am ersten Sontag des Advents gesungen werden") are written
  out with a note. Three misprinted pages are corrected from the hymnal's alphabetical register (noted). Named by the
  lexicon, the index or the other lists' titles, else by the song's first line on its page.
- Georg Mancelius's Latvian hymnal, "Lettische Geistliche Lieder vnd Psalmen" (Riga: Gerhard Schröder, 1643), in the
  transcription of the University of Latvia's corpus of early written Latvian (senie.korpuss.lv, Manc1643_LGL), which has
  no page images: its list of the same title (pp. 405B-411B), a shorter form of the German hymnal's, which names the
  Latvian songs by the German titles that stand over them, and page; each row's note gives the Latvian first line. Both
  lists are old witnesses loaded after Appendix 8.A was frozen, which does not count them (LATER in appendix_8a.py).
- Five hymnals of the Baltic lands, each with a register of the songs for the Sundays and feasts, old witnesses loaded after
  Appendix 8.A was frozen, which does not count them (LATER in appendix_8a.py). "PDF p." of their rows is the scan's image.
  The Estonian and Latvian songs are named by their German originals, as the hymnals give them in their registers of German
  first lines or over the songs; each row's note gives the German line. Named by the lexicon, the index or the other lists'
  titles, else by the original's first line.
  - "Vollständiges Revalisches Gesang-Buch" (1706; Göttingen, PPN660949512), the German hymnal of Reval: "Das II. Register"
    (images 1227-1236), one to nineteen songs a day on the Epistle and on the Gospel. It names a song by first line and page,
    or by the number it bears in the book alone; such a number is looked up on the song pages. A run of numbers ("No. 635. biß
    699") is a whole part of the book and gives no row: it stands in the notes of the day's rows. Eleven numbers and four
    pages that it misprints are corrected with a note, the numbers by the book's subject register and the list's other days.
  - "Eesti-Ma Kele Koddo- ning Kirko-Ramat" (Tallinn, 1721; DIGAR, nlib-digar:111522, and for one leaf that it lacks :100522,
    "copy 2"), in Estonian: "II. Register", one to seven songs a day. Christmas, Palm Sunday and Easter name only a part of the
    book and have no row.
  - "Latwiska Dseesmu Grahmata" (Riga: Frölich, 1764; National Library of Latvia, 1284834), in Latvian: the register of the
    songs on the Gospels, in German and in Latvian side by side (images 776-830), five to fifteen a day.
  - "Tarto-Ma Kele Laulu-Ramat" (1783; DIGAR, nlib-digar:102325), in the Estonian of Tartu: "Register ehk Juhhataja" (pp.
    311-324), the songs on the Gospel and on the Epistle, one to seventeen a day.
  - "Kursemmes jauna un pilniga Dseesmu-Grahmata" (Mitau: Steffenhagen, 1796; National Library of Latvia, 1286629), the
    Latvian hymnal of Courland: its register of the songs for the feasts and Sundays (pp. 663-672), three to fifteen a day.
- Guðbrandur Þorláksson's "Vísnabók" ("Ein ný vísnabók", Hólar, 1612; "Guðbrands (1612).pdf"): its first part,
  "Sunnudaga guðspjöll í psálma snúin árið um kring, með ýmsu psálma og hymna lagi" (PDF pp. 13-81; the book's
  pp. 1-69), the psalm on the Gospel of each Sunday and feast, Advent to the 27th Sunday after Trinity, with
  Christmas night, the three days of Christmas and the Innocents, New Year, Epiphany, the feasts of Mary, St John
  the Baptist, St Michael and All Saints, the second and third days of Easter and Pentecost, Maundy Thursday and
  Good Friday; one psalm a day, its first line as printed (the printer's contractions written out), the tune that
  its heading names in the note. The short "Vísan" (or "Nokkrar vísur") printed after each psalm is not loaded.
  The psalms are Icelandic paraphrases of the Gospels, each named by its own first line; none is, by its first
  line, a hymn of the other witnesses. An old witness in Icelandic, which Appendix 8.A does not count.
- The church order of Riga in its seventh edition (Riga, 1592) of Briesmann's order of 1530, with the hymnal that
  grew with it until 1567 ("Riga KO 1592", two files of 80 and 81 pages, each page of the scan a two-page spread;
  the rows give the spread's number in the whole scan, 1-161, and the leaf of the book, which is numbered by
  leaves): the songs of its "Psalmen vnd andere Geistlike senge, de na gelegenheit der tydt gesungen werden" for
  the seasons. The "Gesenge vp Wynachten" (fols. 107r-113v) are on the season ('Christmas season'). The leaves after
  them (fols. 114-121) are lost from this copy, but the register gives the hymns that stood there by leaf, and
  those whose season is plain are loaded on it: Magnum nomen Domini (fol. 114) on 'Christmas season', Christ is
  erstanden (116), Christ lach in Dodes Banden and Jesus Christus "vp Ostern" (117) on 'Easter season', and
  Christ vur vp tho Hemmel (119) on 'Ascension'. The sequences of its Mass are its proper, not chief hymns, and
  are not loaded. Its copy lacks the order's first sixteen leaves (handwritten leaves that refer to "der
  hochteutschen Ausgabe" take their place), and with them the rubric of the Mass that names the German hymns
  sung after the Alleluia; a second file gives that rubric as Sehling prints the order of 1530 (5, p. 16):
  "Frölich woll wir haleluia singen" as the example for the Sundays that are not feasts ('Ordinary Sundays', new
  to the database), "Danck sag wir nu dem herrn got" (to the notes of Grates nunc omnes) at Christmas, "Christ lag
  in todes banden" at Easter and "Kom gott schepper heiliger geist" at Pentecost. Sehling prints the order
  without its hymnal, and hymns.db has no other rows from it. Its Low German is German: an old German witness,
  which Appendix 8.A counts.
- The Polish Lutheran hymnal of Prussian Silesia in Robert Fiedler's revision ("Kancyonał zawierający w sobie Pieśni
  Chrześciańskie stare i nowe", Brzeg, 1880; Fiedler's preface, as pastor of Międzybórz, is of 1859;
  "Fiedler 1880.pdf"): its third register, "Rejestr Pieśni na Niedziele i Święta" (PDF pp. 811-844), the hymns
  for the Gospel and for the Epistle of each Sunday and feast, Advent to the 27th Sunday after Trinity, with the
  end of the church year, the days of the Apostles, of Mary, of St John the Baptist and of St Michael, the dedication
  of a church, the harvest festival ('Thanksgiving'), the day of repentance, the Reformation and the commemoration
  of the dead, grouped under themes drawn from the readings, by first line and the page of the book. Only the hymns
  it names by first line are loaded: not its references to sections and pages ("Pieśni na gody 85 f.", "O kościele
  379"), nor those to another day's list ("Jako na Niedz. 3."), but Easter Tuesday's "Też same", the same hymns as
  Easter Monday's, which are loaded on that day; nor the hymns for ordinations, a bad harvest, war and peace, and
  the beginning and end of the service. The first lines are those of the book's first register, its index of first
  lines, the contractions written out; the page is the one the third register prints, which may be a stanza's
  within the hymn, and where it is wrong the note says so. The book's broken "4" prints like a "1" (571 for 574,
  241 for 244), and is read as the 4 it is. The register's "Lament. 2", "3" and "4" are the book's Lamentacye
  (nos. 165-167), named by their first lines. A hymn is named by the lexicon, else by the index's row, by the
  German original that the book's second register, of the hymns translated from the German, gives for its page
  ('certain' where the first lines agree word for word, 'probable' where they agree in sense, or the page has two
  hymns); else, if Heczko's Kancjonał has it, as Heczko's is (same_as), the second register's German in the note
  (it pairs some Polish hymns with German ones, Kochanowski's Psalm 91 with "Wer in den Schutz des Höchsten");
  else by that German; else by its own first line. New to the database: 'End of the church year' ("Przy skończeniu
  Roku kościelnego") and 'Commemoration of the dead' ("Na pamiątkę Zmarłych"). A modern witness.
- Niels Jesperssøn's Gradual, "Gradual. En almindelig Sangbog" (Copenhagen, 1573; the facsimile of 1935,
  "Jespersson 1573.pdf", whose PDF page is the book's page plus 20): the Danish hymns its order of the Mass gives
  each Sunday and feast, Advent to the Sundays after Trinity, with the days of Christmas, New Year, Epiphany, the
  Purification, the Annunciation, Holy Week, Ascension, St John the Baptist, the Visitation, St Michael and All
  Saints: the Danish introit ("Introitus dansk"), the Danish Alleluia of the country churches ("Haleluia Danske paa
  Landsbyerne"), the sequence ("Sequentz", "Nu bede wi den hellig Aand" on most Sundays, the Danish of Grates nunc
  omnes and of Victimae paschali at Christmas and Easter), the songs from the pulpit before the text and after the
  sermon on the feasts, the offertory, the song after the blessing, and on Christmas Day and Pentecost a song of the
  villages' Vespers; the part of the Mass is in the row's source. The book prints a season's whole order under its
  first day and keeps it by a rubric ("Paa de andre Aduent Søndager skal allting lige maade holdis", "Her effter
  indtil Kyndelmisse dag", "paa disse efterfølgende Søndage" in Lent, "paa vor Herris Himmelfards dag / oc alle
  Søndage mellom Paaske oc Pindze dag", "her fra oc til Aduenten / vden ny Introitus oc Offer sang"), and the order
  is loaded on each day it is kept; so are the Danish introit and offertory set on the fifth, ninth, thirteenth,
  seventeenth and twenty-first Sundays after Trinity, on the Sundays until the next are set (the book says so of the
  first Sunday's and the fifth's, "ind til Dominicam quintam", "til Dominicam Nonam"; the last are sung "til Aduent
  Søndag", p. 425). hymns.xlsx, and so Appendix 8.A, takes only two parts of it, the Danish Alleluia of the country
  churches and the songs from the pulpit, before the text and after the sermon, with Good Friday's song before the
  Passion (export_xlsx.JESPERSSON_PARTS).
  Not loaded: the hymns of every Mass (the Danish Kyrie, "Alleniste Gud i Himmerig", "Wi tro alle
  sammen paa en Gud", the stanza "Ære være Gud Fader i Himmerig" after the sermon, the Sanctus "Dig være loff oc
  priss", "O Guds lam vskyldig", "Jesus Christus er vor salighed", "Gud være loffuit", and the closing "Forlæ oss met
  fred naadelig" and "Beholt oss Herre ved dit Ord"); its Latin chants (the introits, Alleluias and sequences,
  Resonet in laudibus and the Te Deum, sung with or instead of their Danish); and its services for the Wednesday
  prayer days, the bridal Mass and the clergy's calends, and its responsories. A hymn is named by the lexicon, else
  by its original's title (Resonet in laudibus for the Danish sung after it, Olavus Petri's Swedish "O Jesu Christ,
  som mandom tog"), else, if Landstad's list or the Psalmebog for Kirke og Hjem has the same old Danish song, as
  that list has it (same_as: "Den signede dag", "Det hellige Kaarss"), else by its own first line. An old witness
  in Danish, which Appendix 8.A does not count.
- The Icelandic Graduale ("Grallari"), "Graduale. Ein almenneleg Messusöngs Bók": Guðbrandur Þorláksson's (Hólar,
  1594; "Hólar 1594", two files), its second edition (Hólar, 1607; "Hólar 1607") and its sixth (Skálholt, printed
  by Jón Snorrason, 1691; "Skálholt 1691", whose pages are numbered: the book's page is the PDF's less 31). Each
  gives the great feasts a Latin Mass and, "where it is not sung in Latin", a Mass in Icelandic, and the other
  Sundays their Latin introit and alleluia with the Icelandic order; the scans have no text layer and are read on
  the page images. Loaded: the hymn that the Mass in Icelandic sings for the Alleluia ("Haleluia") and its
  sequence ("Sequentian"), each named so in the row's source, and the sequence of the Latin Mass where the book
  prints one (Christmas, Easter, Pentecost, Trinity Sunday: "Sequence (Latin Mass)"). Like Jesperssøn's, the book
  prints a season's order under its first day and keeps it by rules ("um Jolaføstu tymann", "um allan Joltyma",
  "Intil Kindelmessu", "um alla Føstu", "til Uppstigningar Dags", "til Dominica x", "jnn til Adventu"), or gives a
  day "allur annar Saungur" as another's, and the hymns are loaded on each day the rules give them; a saint's day
  kept "sem fyrerfarande Sunnudag" takes what the Sundays it can follow all have. The Alleluia hymns change by
  season (Advent, the Christmas season, Lent, Easter, Trinity Sunday to the ninth Sunday after, the tenth to Advent),
  not with the blocks of three Sundays after Trinity that the opening hymns follow. The editions agree, but the
  second gives the other Sundays in Advent the first's sequence, and only the first gives the Sunday after
  Christmas the Christmas Alleluia; the sixth gives Pentecost a Mass in Icelandic, with its Alleluia on Psalm 117,
  and the sequence of Trinity Sunday to the ninth Sunday after. A hymn is named by the lexicon (Nun bitten wir den
  Heiligen Geist, Grates nunc omnes, Victimae paschali laudes, Veni sancte Spiritus), else by the Latin it
  translates (the Lenten tract, the Trinity alleluia, O adoranda Trinitas), else by its own first line. Old
  witnesses in Icelandic, which Appendix 8.A does not count.
- Péter Bornemisza's postil, "Prédikációk egész esztendő által minden vasárnapra rendeltetett evangéliomból"
  (Detrekő, 1584; "Hymnal Index/Hymnal PDFs for hotd/Bornemisza (1584)/", 723 page images, each an opening of two
  pages, here "PDF p." by its number in that series): the sermons on the Gospels of the Sundays and feasts, Advent
  to the 27th Sunday after Trinity. The first sermon of a day has a section "Ezkorra való éneklésről" (of the
  singing for this time), which names its songs by their first words: "Ének" (the song), "Más" (another), "Avagy"
  (or), "Utól" (after) and the like, the part of each row, or a list without labels. Loaded: every song these
  sections name, on 70 days (Easter Tuesday's and Pentecost Tuesday's sermons only refer to the songs above). The kind of each row: 'day', the day's songs; 'Creed', the Creed songs
  ("Hiszünk mind egy Istenben", "Mi hiszünk az egy Istenben", "Az keresztyénségben igaz vallás"); 'sermon', the
  song before the sermon ("Jer, mi kérjük a Szentlelket"); and 'register', the register of songs for four kinds of
  trouble that the section of Epiphany 4 is, its song for the day being the "Mostani ének" before the Gospel. The
  workbook, and Appendix 8.A, take only the rows of kind 'day'. Each row has the first words as the book gives
  them, in modern spelling, completed where Bornemisza's hymnal of 1582 ("Énekek három rendben", Detrekő; "Hymnal
  Index/Hymnal PDFs for hotd/Bornemisza (1582)/", 704 page images) or the Eperjes Gradual completes them; a literal
  English gloss; and the leaf, counted from the first sermon's, since the printed foliation has slips. Each song
  was looked up in the 1582 hymnal: hymnal_1582 gives the page of its scan where the song begins and the leaf its
  register gives (the register, from F to S only in this copy), and the note what its heading says (author, tune,
  psalm). A song is named by the lexicon where the hymnal's text of it is the German or Latin hymn's, stanza by
  stanza, 'certain' (Christ lag in Todesbanden, Ein feste Burg, Wir glauben all, Nun bitten wir, Aus tiefer Not,
  Puer natus in Bethlehem), or 'probable' where the postil's first words could mean more than one of the
  hymnal's songs or the song follows its original freely (Vater unser im Himmelreich, Ach Gott vom Himmel,
  Erbarm dich mein, Conditor alme siderum, Veni sancte Spiritus; and by their first lines Gloria laus et honor
  and Mitten wir im Leben sind); else by the Hymn Index's row for a Latin original (Iam lucis orto sidere), or by
  that original (Christus surrexit, mala nostra texit; Quicunque vult); else, where the Eperjes Gradual names the
  song too, by the Gradual's title for it (same_as), so that the two Hungarian witnesses group; the others keep
  their own first lines. An old witness in Hungarian, which Appendix 8.A does not count.
- Paul Henkel's German hymnal, "Das neu eingerichtete Gesang-Buch" (2nd ed., New Market, Va.: Ambrosius Henkel und Co.,
  1812; its preface is of 1810; archive.org dasneueingericht00henk): nos. 8-103, one or more hymns printed under each
  Sunday and feast, whose heading names its Gospel and Epistle. The preface says that they are set "nach dem Inhalt der
  so genannten Evangelien", so each is keyed Gospel, but Easter's no. 56, which paraphrases the Epistle. Its first
  lines were read on the page images and agree with the book's register of tunes.
- Henkel's English hymnal, "Church Hymn Book" (2nd ed., enlarged by Ambrose Henkel, New Market: Solomon Henkel, 1838;
  archive.org churchhymnbook00henk): nos. 17-308, printed "for the Gospels and Epistles throughout the ecclesiastical
  year", two or more for each text of a day, so that each is keyed Gospel or Epistle. Its first edition (1816,
  churchhymnbookco00henk) has about one hymn for each of 57 Gospels and 50 Epistles, and is not loaded.
- The Danish hymnal "Psalmebog til Kirke- og Huus-Andagt" (1855; the 81st printing, 1893, psalmebogtilkir00folkgoog):
  its list "Fortegnelse over Høimesse-Psalmer" (pp. X-XII), one psalm for the High Mass of each Sunday and feast.
- Wilhelm Löhe's "Die Episteln und Evangelien des Kirchenjahres" (Nürnberg: U. E. Sebald, 1861; archive.org 10524512bsb):
  after each day's Gospel its psalms and hymns, taken, his preface says, from an old Nürnberg lectionary and from the
  hymn table of Philipp Hahn's Kirchenbuch (Magdeburg, 1692), with Burg's hymnal as a help. A small rule parts the hymns
  for the Epistle, above it, from those for the Gospel, below; a day without the rule has rows with no reading. A day
  that refers to another ("S. den ersten Festtag") has that day's hymns too, with no reading (noted). His references to
  whole parts of a hymnal ("Passionslieder") are not loaded, and leave Holy Monday, Holy Tuesday and Good Friday without
  a row. The CSV gives the day's psalms besides (column psalms; the first is the introit's).
- The Ohio Synod's "Gesang-Buch für Gemeinden des Evangelisch-Lutherischen Bekenntnisses" (Columbus, 1870; archive.org
  gesangbuchfrgem00unkngoog): its "Liederverzeichniß zu den Perikopen" (pp. 607-608), mostly three hymns, by number, for
  the Epistle and three for the Gospel of each Sunday and feast; the first lines are the hymns' own in the book.
- The village of Altenhausen, near Magdeburg, about 1870, as Th. Plügge remembers its services ("Liturgische und
  gottesdienstliche Einrichtungen in einem magdeburgischen Dorfe", Siona 27 (1902), pp. 9-10 and 98-99; archive.org
  siona-27): the opening and chief hymns its pastor and cantor kept to from year to year, each row with its place in the
  service. He says that the sermon's text had no part in the choice, so no row has a reading. A hymn sung on every
  Sunday of a season is on each (noted); those he can no longer place are on the season ('Epiphany season', new to the
  database, 'Trinity season').
- F. Kern of Altdorf, "Vorschläge bezüglich der in den Hauptgottesdiensten der Sonn- und Festtage des Kirchenjahres zu
  singenden Lieder" (Siona 10 (1885), pp. 55-64 and 71-80; Munich, bsb11648779): for the Gospel and for the Epistle of
  each Sunday and feast an opening hymn, a chief hymn and closing stanzas, by number in the Bavarian hymnal of 1854,
  with the hymn's opening words. Each row has its place in the service and its reading. New to the database:
  'Confirmation' and "King's Birthday and Name Day (Bavaria)".
  Of Kern's and Altenhausen's lists hymns.db has every place in the service; hymns.xlsx takes only the chief hymns
  (WORKBOOK_PARTS). These seven books of 1812-1885 are named by one table (tools/registers/names_1800s.txt): the
  lexicon, else the index's row, else as an earlier list names the hymn, else by the first line. They were loaded after
  Appendix 8.A was frozen, and it does not count them (LATER in appendix_8a.py).
- Six longer registers in hymnals of the nineteenth century, each with many hymns a day (tools/registers/write_1800s_2.py):
  - the "Psalmebog, udgiven af Synoden for den norske evangelisk-lutherske Kirke i Amerika" (1870; read in the "second,
    unchanged edition", Decorah, 1890; archive.org psalmebog01amergoog): its register of the hymns for the Sundays, feasts
    and other occasions, by number, the High Mass's first, then those under "Aftensang" (evensong). hymns.db has both
    (part), hymns.xlsx only the first (WORKBOOK_PARTS). New to the database: 'Churching of Women' and 'Ordination'.
  - the hymnal of the principality of Reuß, elder line (20th edition, Greiz, 1897; 11814992bsb): hymns and single
    stanzas, by number, for the Gospel and the Epistle of each Sunday and feast.
  - "Das vermehrte Görlitzische Gesang-Buch" (Görlitz, 1807; 10593352bsb), an older hymnal reprinted: its "Anweisung",
    by number, in which an asterisk parts the hymns on the Gospel from those on the Epistle.
  - the Magdeburg hymnal (Faber, 1817; 10593231bsb), also older: five to twelve hymns on the Gospel and as many on the
    Epistle of each day, by first line and page.
  - the Lüneburg hymnal (12th edition, Lüneburg: Stern, 1800; 10590273bsb; the register was already in the printing of
    1770): hymns for the Gospel and the Epistle, first six to fifteen with their openings, then others by number alone
    (part: 'with opening', 'number only'). New to the database: 'Hail Day (Hagelfeier)'.
  - "Svenska Psalm-Boken af år 1819" (Chicago: Engberg-Holmberg, copyright 1884; svenskapsalmbok00kyrkgoog): its
    "Uppgift på psalmer lämpade efter kyrkoårets högmessotexter", by number in ascending order, for the old High Mass
    text of each Sunday and feast and for the two series of new texts (part: 'old Gospel', 'new texts, first year', 'new
    texts, second year'; column lesson). hymns.db has all three, hymns.xlsx only the old Gospels' hymns (WORKBOOK_PARTS),
    since the other lists here choose for that lesson.
  They are named as the seven above, by names_1800s.txt and names_1800s_2.txt; a single stanza is named as its hymn. They
  were loaded after Appendix 8.A was frozen, and it does not count them (LATER in appendix_8a.py).
- Eight lists of the twentieth and twenty-first centuries, from the drafts of tools/registers/modern:
  - the Ohio Synod's "Evangelical Lutheran Hymnal" (Columbus, 1908; archive.org evanuthe00evan), pp. 103-104 (PDF pp.
    613-614): "Hymns for the Epistles" and "Hymns for the Gospels", five of each for a day, by number. The number printed
    for the Gospel of Trinity 12, 593, is past the book's end; it is read as 493, the hymn on the healing of the deaf man.
  - the "Common Service Book" (Philadelphia, 1918; commonserviceb00unknuoft), its Table IX, pp. 630-631 (PDF pp. 946-947),
    by number, with ranges of the book, which are taken hymn by hymn as the Church Book's are.
  - the Swedish Gospel book of 1921, "Evangelier och epistlar", in the hymnal's printing of 1932 (runeberg.org/psalmbok/1932),
    read as text on the web, by the page numbers of that site: the hymn it prints after each text of the High Mass, the
    old Gospel's and those of two new series, in Lent also the Passion texts' (part, lesson).
  - the Swedish handbook committee's proposal of 1938 (SOU 1938:2), printed pp. 85-91: a hymn for the entrance and one for
    the gradual of each day.
  - "Suggested Chief Hymns for ELH" (Bethany Lutheran College, web page): titles only; the numbers are the Evangelical
    Lutheran Hymnary's.
  - the Hymn of the Day list of LCMS Worship for "Lutheran Service Book" (2006), for the one-year and the three-year
    lectionary (part). It replaces the forty hymns that the Hymn of the Day conflation table gives that book
    (parse_hotd_selnecker.py), every one of which it has.
  - LCMS Worship's hymn suggestions for the one-year lectionary, 2024-25, by their places in the service.
  - the two hymns of the week of each Sunday and holy day in the Evangelical Church in Germany's "Ordnung gottesdienstlicher
    Texte und Lieder" (2018), from the Amtsblatt der VELKD, pp. 570-578.
  hymns.db has all their rows, hymns.xlsx those of WORKBOOK_PARTS. New to the database: the three-year lectionary's
  Propers, the days of St Joseph, St Timothy and St James of Jerusalem, 'Christian Education', and Germany's two days of
  remembrance (27 Jan and 9 Nov). Appendix 8.A does not count them (LATER in appendix_8a.py).

Each row gives the first line, a literal English gloss and, where the text shows it, the hymn it
translates or is: 'certain' (word for word, or line for line in the same metre) or 'probable' (it
agrees in sense, on a day that suits it). A hymn is named by the lexicon, if the original is one of its
hymns; else by the Lutheran Hymn Index's title for the original's row (index_ref, a hymnal number on
it); else by the original's title; else by its own first line. A Danish hymn that is its own original
is named the same way, so that the Icelandic translation of it and the Danish lists group together:
Ingemann's hymns by their first lines as printed in his Høimesse-Psalmer (1825), others by the Danish
book's first line or the index's title for it. Heczko's hymns from the Czech are named the same way:
those that are hymns of the Czech lists (the Slovak lists of merge_slovak.py and Závorka's Rubryka) by
the Czech first line as that list prints it, so that they group; and a hymn that is the same as one of
theirs, though the Czech is not shown to be its original, by that list's title for it (same_as).
"""
import csv, os, re, sqlite3, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import index_rows, index_titles, lexicon
from resolve import resolve
from merge_sources import provenance

# (witness, CSV, how its rows were read, days new to the database)
LISTS = [
    ('Icelandic hymnal (1886)', 'Salmabok_1886_Holy_Day_Hymns.csv', 'its table of hymns for the holy days', set()),
    ('Psalmebog for Kirke og Hjem (1905)', 'PfKoH_1905_Sunday_Hymns.csv', 'its table of hymns for the Sundays', set()),
    ('Landstad, Kirkesalmebog (1903)', 'Landstad_1903_High_Mass_Hymns.csv', 'its hymns for the High Mass', set()),
    ('Heczko, Kancjonał (1914)', 'Heczko_1914_Sunday_Hymns.csv', 'its hymns for the Gospels and Epistles',
     {'Day of Repentance (Bußtag)'}),
    ('Finnish Evankeliumikirja (2021)', 'Finland_2021_Hymns_of_the_Day.csv', 'its hymns of the day',
     {'Creation Sunday', 'Family Sunday', 'Independence Day (Finland, 6 Dec)'}),
    ('The Lutheran Hymnary (1913)', 'TLHy_1913_Church_Year_Hymns.csv', 'its hymns for the church year', set()),
    ('Church Book (1868)', 'CBUELC_1868_Table_of_Hymns.csv', 'its table of hymns for Sundays, festivals and other occasions',
     {'Ash Wednesday & Lent', 'Harvest Festival', 'Missions', 'Laying of a Corner-stone',
      'Day of Repentance (Bußtag)'}),            # the Bußtag comes too with a list loaded after it
    ('Guldberg, Psalme-Bog (1778)', 'Guldberg_1778_Feast_Hymns.csv', 'its register of subjects', {"New Year's Eve"}),
    ('Vopelius, Neu Leipziger Gesangbuch (1682)', 'Vopelius_1682_Kirchen_Ordnung.csv', 'its Kirchen-Ordnung', set()),
    ('Olearius, Evangelischer Lieder-Schatz (1705-07)', 'Olearius_1705-07_Lieder_Schatz.csv', 'its hymns on the Gospels',
     set()),
    ('Betrachtungen der Evangelien in Liedern (Wernigerode, 1755)', 'Wernigerode_1755_Gospel_Songs.csv',
     'its songs on the Gospels', {'St Nicholas (6 Dec)'}),
    ('Sartorius, Sonn- und Fest-Tägliche Andachten (1747)', 'Sartorius_1747_Andachten.csv',
     'the hymns of its church music for the Sundays and feasts', set()),
    ('Laurenti, Evangelia melodica (1700)', 'Laurenti_1700_Evangelia_Melodica.csv', 'its songs on the Gospels', set()),
    ('Hermannstadt hymnal (1770)', 'Hermannstadt_1770_Seasonal_Hymns.csv', 'its hymns under the feasts and seasons',
     {'The Last Sundays'}),
    # the same witness: its order of hymns for the Passion sermons of Lent, on the Mondays and Thursdays
    ('Hermannstadt hymnal (1770)', 'Hermannstadt_1770_Passion_Sermons.csv', 'its order of hymns for the Passion sermons',
     {f'{d} of {s}' for d in ('Monday', 'Thursday') for s in ('Invocavit', 'Reminiscere', 'Oculi', 'Laetare', 'Judica')}
     | {'Holy Monday'}),                       # Holy Monday comes too with Bornemisza's list and the Anglican lists
    ('Ulm hymnal (1739)', 'Ulm_1739_Anweisung.csv', 'its "Anweisung der Gesänge" on the Gospels',
     {'SS Philip and James (1 May)', 'SS Simon and Jude (28 Oct)', "Magistrates' Feast and Oath Day (Ulm)",
      'Ordinary Sundays'}),                    # the ordinary Sundays come too with Riga's order
    ('Marburg hymnal (1750)', 'Marburg_1750_Verzeichniss.csv',
     'its register of hymns for the Gospels and Epistles',
     {'SS Philip and James (1 May)', 'SS Simon and Jude (28 Oct)'}),      # these come too with Ulm's list
    ('Gotha hymnal (1767)', 'Gotha_1767_Verzeichnis.csv',
     'its register of hymns for the Sunday and feast Gospels',
     {'SS Philip and James (1 May)', 'SS Simon and Jude (28 Oct)'}),      # these come too with Ulm's list
    ('Leipzig hymnal (1767)', 'Leipzig_1767_Zweytes_Register.csv',
     'its second register, of hymns for the Sundays and feasts', set()),
    ('Mitau hymnal (1771)', 'Mitau_1771_Gospel_and_Epistle_Songs.csv', 'its songs on the Gospels and Epistles', set()),
    ('Lauban hymnal (1795)', 'Lauban_1795_Vierte_Register.csv',
     'its fourth register, of hymns on the Gospels and Epistles of the Sundays and feasts',
     {'SS Philip and James (1 May)', 'SS Simon and Jude (28 Oct)'}),      # these come too with Ulm's list
    ('Frankfurt an der Oder hymnal (1590)', 'Frankfurt_Oder_1590_Register.csv',
     'its register of hymns for the Sundays and feasts', set()),
    ('Herman, Die Sontags Evangelia (1561)', 'Herman_1561_Sontags_Evangelia.csv',
     'its songs on the Sunday Gospels and the feasts', {'St Dorothea (6 Feb)', 'SS Philip and James (1 May)'}),
    ('Ringwaldt, Die Evangelia (1582)', 'Ringwaldt_1582_Evangelia.csv', 'his songs on the Gospels of the Sundays and feasts',
     {'Corpus Christi', 'Wedding', 'St Nicholas (6 Dec)', 'SS Philip and James (1 May)', 'SS Simon and Jude (28 Oct)'}),
    ('Dresden court chapel (c. 1650-80)', 'Dresden_Court_1650-80_Chorales.csv',
     "Frandsen's compilation of the court diaries' orders of worship, the chorales of the morning service",
     {'Day of Repentance (Bußtag)', 'SS Simon and Jude (28 Oct)',
      'St Mark (25 April)'}),
    ('Marburg hymnal (1702)', 'Marburg_1702_Register.csv',
     'its register of the psalms and songs for the feasts and Sundays', {'Day of Repentance (Bußtag)'}),
    ('Strassburg hymnal (1616)', 'Strassburg_1616_Register.csv',
     'its register of the church songs for the Sunday and feast Gospels',
     {'Lent 3-5 (Oculi, Laetare, Judica), Palm Sunday & Holy Week'}),
    ('Meiningen hymnal (1683)', 'Meiningen_1683_Register.csv',
     'its register of the hymns on the Gospels and Epistles of the Sundays and feasts',
     {'SS Philip and James (1 May)', 'SS Simon and Jude (28 Oct)'}),      # these come too with Ulm's list
    ('Lüneburg hymnal (1694)', 'Lueneburg_1694_Register.csv', 'its first register, of hymns for the Sundays and feasts',
     set()),
    ('Reval hymnal (1673)', 'Reval_1673_Register.csv', 'its register of hymns for the Sundays and feasts', set()),
    ('Crüger, Erneuertes Gesangbüchlein (1662)', 'Cruger_1662_Register.csv',
     'its register of hymns on the Gospels of the feasts and Sundays', set()),
    ('Wagner hymnal (Leipzig, 1697)', 'Wagner_1697_Register.csv', 'its third volume\'s songs on the Gospels and Epistles',
     {'Invention of the Holy Cross (3 May)', 'SS Philip and James (1 May)', 'SS Simon and Jude (28 Oct)',
      'St Mark (25 April)'}),
    ('Kingo, Den forordnede Kirke-Psalme-Bog (1699)', 'Kingo_1699_Kirke_Psalme_Bog.csv', 'its psalms for the Sundays and feasts',
     {'Thanksgiving', 'All Saints (1 Nov)', 'General Prayer Day (Store Bededag)'}),
    ('Dresden hymnal (1726)', 'Dresden_1726_Register.csv',
     'its second register, of the songs that may be sung on each Sunday and feast', {'Council Election (Ratswahl)', 'Wedding'}),
    ('Nürnberg hymnal (1713)', 'Nuernberg_1713_Anweisung.csv',
     'its instruction on the songs to be sung before and after the sermon on each Sunday and feast',
     {'SS Philip and James (1 May)', 'SS Simon and Jude (28 Oct)'}),      # these come too with Ulm's list
    ('Altdorf hymnal (1752)', 'Altdorf_1752_Register.csv', 'its register of the Sundays and feasts', set()),
    ('Weißenfels hymnal (1750)', 'Weissenfels_1750_Register.csv',
     'its registers of the songs on the Gospels of the Sundays and feasts, and for the apostles\' days',
     {'SS Philip and James (1 May)', 'SS Simon and Jude (28 Oct)'}),
    ('Greiz hymnal (1766)', 'Greiz_1766_Register.csv',
     'its second register, of the songs that agree with the Gospels of the Sundays and feasts', set()),
    ('Gera hymnal (1725)', 'Gera_1725_Register.csv',
     'its register of the songs that suit the Gospels and Epistles of the Sundays and feasts',
     {'SS Philip and James (1 May)', 'SS Simon and Jude (28 Oct)'}),
    ('Nördlingen hymnal (1746)', 'Noerdlingen_1746_Register.csv',
     'its register of the songs that agree with the Gospels and Epistles of the Sundays, feasts and holy days',
     {'SS Philip and James (1 May)', 'SS Simon and Jude (28 Oct)'}),
    ('Hildburghausen hymnal (1761)', 'Hildburghausen_1761_Register.csv',
     'its registers of the hymns that agree with the Gospels and Epistles of the Sundays and feasts, and of the feasts and '
     'apostles\' days', {'SS Philip and James (1 May)', 'SS Simon and Jude (28 Oct)', 'Harvest Festival'}),
    ('Schweinfurt hymnal (1717)', 'Schweinfurt_1717_Register.csv', 'its second register, on the Sundays and feasts',
     {'SS Philip and James (1 May)', 'SS Simon and Jude (28 Oct)'}),
    ('Frankfurt am Main hymnal (1748)', 'Frankfurt_1748_Register.csv',
     'its register of the songs that suit the Gospels of the Sundays and feasts', set()),
    ('Schleusingen hymnal (1768)', 'Schleusingen_1768_Register.csv', 'its register of the Sundays and feasts',
     {'SS Philip and James (1 May)'}),
    ('Striegau hymnal (1749)', 'Striegau_1749_Register.csv',
     'its register of the songs that may fitly be sung on the Sundays and feasts',
     {'SS Philip and James (1 May)', 'SS Simon and Jude (28 Oct)'}),
    ('Nürnberg hymnal (1778)', 'Nuernberg_1778_Register.csv',
     'its register of the songs that agree with the chief teachings of the Gospels and Epistles of the Sundays and feasts',
     {'SS Philip and James (1 May)', 'SS Simon and Jude (28 Oct)'}),
    ('Freylinghausen hymnal (1705)', 'Freylinghausen_1705_Register.csv',
     'its second register, of the songs that agree with the Gospels and Epistles of the Sundays and feasts',
     {'SS Philip and James (1 May)', 'SS Simon and Jude (28 Oct)'}),
    ('Coburg hymnal (1763)', 'Coburg_1763_Register.csv',
     'its register of the songs and psalms that agree with the Gospels and Epistles of the Sundays and feasts',
     {'SS Philip and James (1 May)', 'SS Simon and Jude (28 Oct)'}),
    ('Altenburg hymnal (1760)', 'Altenburg_1760_Register.csv',
     'its register of the songs on the Epistles and Gospels of the Sundays and feasts', {'Wedding'}),
    ('Braunschweig hymnal (1754)', 'Braunschweig_1754_Register.csv',
     'its second register, of the songs on the Gospels of the Sundays and feasts', {'Harvest Festival'}),
    ('Brieg hymnal (1763)', 'Brieg_1763_Register.csv', 'its second register, on the Sundays and feasts',
     {'SS Philip and James (1 May)', 'SS Simon and Jude (28 Oct)', 'Wedding'}),
    ('Silesian hymnal (1787)', 'Silesia_1787_Register.csv',
     'its register of the songs on the Gospels and Epistles of the Sundays and feasts',
     {'SS Philip and James (1 May)', 'SS Simon and Jude (28 Oct)', 'Wedding'}),
    ('Cithara Sanctorum (Leipzig, 1737)', 'Cithara_1737_Register.csv',
     'its first register, of the psalms and songs for the Gospels and Epistles of the Sundays and feasts',
     {'SS Philip and James (1 May)', 'SS Simon and Jude (28 Oct)', 'St Luke (18 Oct)'}),
    ('Swedish hymnal (1695)', 'Swedish_1695_Psalms_of_the_Day.csv',
     'its psalms between the Epistle and the Gospel of each Sunday and feast',
     {'SS Philip and James (1 May)', 'SS Simon and Jude (28 Oct)', 'Easter Wednesday', 'Pentecost Wednesday'}),
    ('Riga church handbook (1708)', 'Riga_1708_Handbook_Songs.csv',
     'its psalms and songs after the Epistle for the Sundays, feasts and prayer days',
     {'SS Philip and James (1 May)', 'SS Simon and Jude (28 Oct)'}),
    ('Riga hymnal (1643)', 'Riga_1643_Register.csv',
     'its list of the songs that suit the Gospels of the feasts and Sundays', set()),
    ("Mancelius's Latvian hymnal (1643)", 'Mancelius_1643_Register.csv',
     'its list of the songs that suit the Gospels of the feasts and Sundays', set()),
    ('Reval hymnal (1706)', 'Reval_1706_Register.csv', 'its register of songs on the Epistles and Gospels', set()),
    ('Tallinn hymnal (1721)', 'Tallinn_1721_Register.csv', 'its register of songs for the Sundays and feasts', set()),
    ('Riga hymnal (1764)', 'Riga_1764_Register.csv', 'its register of songs on the Sunday and feast Gospels', set()),
    ('Tartu hymnal (1783)', 'Tartu_1783_Register.csv', 'its register of songs on the Gospels and Epistles', set()),
    ('Courland hymnal (1796)', 'Courland_1796_Register.csv', 'its register of songs for the feasts and Sundays', set()),
    ('Guðbrandur, Vísnabók (1612)', 'Visnabok_1612_Gospel_Psalms.csv', 'its psalms on the Sunday Gospels', set()),
    ('Riga church order (1592)', 'Riga_1592_Seasonal_Songs.csv', 'its songs for the seasons', set()),
    # the same witness: the order of 1530 that it reprints, on the leaves its copy lacks, as Sehling prints it
    ('Riga church order (1592)', 'Riga_1530_Mass_Rubric.csv', 'the Mass of the order of 1530 it reprints',
     {'Ordinary Sundays'}),
    ('Fiedler, Kancyonał (1880)', 'Fiedler_1880_Sunday_Hymns.csv', 'its register of hymns for the Sundays and feasts',
     {'End of the church year', 'Commemoration of the dead', 'Day of Repentance (Bußtag)'}),   # the last new with Heczko
    ('Jesperssøn, Graduale (1573)', 'Jespersson_1573_Graduale_Hymns.csv',
     'its order of the Mass for the Sundays and feasts', set()),
    ('Graduale (Hólar, 1594)', 'Holar_1594_Graduale_Hymns.csv', 'its Masses for the Sundays and feasts', set()),
    ('Graduale (Hólar, 1607)', 'Holar_1607_Graduale_Hymns.csv', 'its Masses for the Sundays and feasts', set()),
    ('Graduale (Skálholt, 1691)', 'Skalholt_1691_Graduale_Hymns.csv', 'its Masses for the Sundays and feasts', set()),
    ('Bornemisza, Prédikációk (1584)', 'Bornemisza_1584_Predikaciok_Songs.csv', 'its songs for the Sundays and feasts',
     {'Christmas (Fourth Day, 28 Dec)', 'Holy Monday'}),       # Holy Monday comes too with the Anglican lists, later
    ('Henkel, Gesang-Buch (1812)', 'Henkel_1812_Gesangbuch.csv', 'its hymns on the Sunday and feast Gospels', set()),
    ('Henkel, Church Hymn Book (1838)', 'Henkel_1838_Church_Hymn_Book.csv', 'its hymns for the Gospels and Epistles', set()),
    ('Psalmebog til Kirke- og Huus-Andagt (1855)', 'Danish_1855_High_Mass_Psalms.csv', 'its list of High Mass psalms', set()),
    ('Löhe, Episteln und Evangelien (1861)', 'Loehe_1861_Episteln_Evangelien.csv', 'its hymns for each day', {'Holy Wednesday'}),
    ('Ohio Synod hymnal (1870)', 'Ohio_1870_Pericope_Hymns.csv', 'its list of hymns for the Epistles and Gospels', set()),
    ('Altenhausen (c. 1870)', 'Altenhausen_1870_Village_Hymns.csv', "Plügge's account of the village's services",
     {'Epiphany season', 'Commemoration of the dead', 'Harvest Festival'}),
    ('Kern, Siona (1885)', 'Kern_1885_Service_Hymns.csv', 'his hymns for the chief services',
     {'Confirmation', "King's Birthday and Name Day (Bavaria)", 'Harvest Festival', 'Day of Repentance (Bußtag)'}),
    ('Norwegian Synod Psalmebog (1870)', 'Norwegian_Synod_1870_Psalmebog.csv',
     'its register of the hymns for the Sundays, feasts and other occasions',
     {'Churching of Women', 'Ordination', 'Confirmation', 'Harvest Festival', 'Missions', 'Wedding'}),
    ('Reuß hymnal (1897)', 'Reuss_1897_Verzeichnis.csv',
     'its list of the hymns and stanzas that suit the Gospels and Epistles', {'Day of Repentance (Bußtag)', 'Harvest Festival'}),
    ('Görlitz hymnal (1807)', 'Goerlitz_1807_Anweisung.csv',
     'its instruction on the hymns for the Sundays and feasts', {'Wedding'}),
    ('Magdeburg hymnal (1817)', 'Magdeburg_1817_Register.csv',
     'its register of the hymns that agree with the Gospels and Epistles of the Sundays and feasts', set()),
    ('Lüneburg hymnal (1800)', 'Lueneburg_1800_Register.csv',
     'its list of hymns on the Gospels and Epistles of the Sundays and feasts', {'Hail Day (Hagelfeier)', 'Harvest Festival'}),
    ('Swedish Psalmbok (1819)', 'Swedish_1819_Psalmbok_Register.csv',
     'its list of psalms for the High Mass texts of the church year', set()),
    ('Ohio Synod Evangelical Lutheran Hymnal (1908)', 'Ohio_1908_Gospels_and_Epistles.csv',
     'its lists of hymns for the Epistles and Gospels', set()),
    ('Common Service Book (1918)', 'Common_Service_Book_1918_Table.csv',
     'its table of hymns for the Sundays and festivals', set()),
    ('Swedish Gospel book (1921)', 'Swedish_1921_Evangeliebok.csv', 'its hymns after the High Mass texts',
     {'Day of Repentance (Bußtag)', 'Missions'}),
    ('Swedish handbook proposal (1938)', 'Swedish_1938_Handbook_Proposal.csv',
     'its list of hymns for the entrance and the gradual', {'Day of Repentance (Bußtag)', 'Missions'}),
    ('ELH chief hymns (Bethany Lutheran College)', 'ELH_Chief_Hymns.csv', 'its list of suggested chief hymns', set()),
    ('Lutheran Service Book (2006)', 'LSB_Hymn_of_the_Day.csv', "LCMS Worship's Hymn of the Day list",
     {'Christian Education', 'Easter Wednesday', 'Harvest Festival', 'Holy Monday', 'Holy Tuesday', 'Holy Wednesday',
      'Missions', *(f'Proper {n}' for n in range(3, 30)), 'St Barnabas (11 June)', 'St James of Jerusalem (23 Oct)',
      'St Joseph (19 March)', 'St Luke (18 Oct)', 'St Mark (25 April)', 'St Timothy (24 Jan)'}),
    ('LCMS hymn suggestions (2024-25)', 'LCMS_2024-25_Hymn_Suggestions.csv',
     "LCMS Worship's suggestions for the one-year lectionary", set()),
    ('EKD hymns of the week (2018)', 'EKD_2018_Hymns_of_the_Week.csv', 'the Ordnung gottesdienstlicher Texte und Lieder',
     {'Commemoration of the dead', 'Day of Repentance (Bußtag)', 'Harvest Festival', 'St Luke (18 Oct)',
      'St Mark (25 April)', 'St Nicholas (6 Dec)', 'Remembrance of the November pogroms (9 Nov)',
      'Remembrance of the victims of National Socialism (27 Jan)'}),
    ('Sehling 11, IV.20 (Hof, Ordo ecclesiasticus, 1592), pp. 407-477', 'Hof_1592_Ordo.csv',
     'its scheme for the whole year',
     {'Ascension to Pentecost', 'Common of Martyrs', 'Holy Wednesday', 'Last Sunday after Trinity', 'Ordinary Sundays',
      'St Laurence (10 Aug)', 'Wedding', 'Wednesdays and Fridays',
      *(f'Early service, week {n}, {d}' for n in range(1, 7)
        for d in ('Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'))}),
    ('Sehling 18, I/23 (Pfalz-Zweibrücken, Ordnung der Kirchengesänge, 1565), pp. 337-341', 'Zweibruecken_1565_Kirchengesaenge.csv',
     'its songs for three weeks and the feasts',
     {'Ordinary Sundays', 'Wedding', 'Wednesdays and Fridays',
      *(f'Week {n}, {d}' for n in (1, 2, 3) for d in ('Sunday', 'Wednesday', 'Friday', 'Saturday'))}),
    ('Sehling 17, II/17 (Heilbronn, Ordnung des Kirchengesangs, 1543), pp. 320-326', 'Heilbronn_1543_Kirchengesang.csv',
     'its song for the Vespers and the Mass', {'Epiphany season', 'Ordinary Sundays', 'St Kilian (8 July)'}),
    ('Sehling 12, VIII.7 (Nördlingen, Kirchenordnung, 1579), pp. 335-393', 'Noerdlingen_1579_Vespers.csv',
     'its Latin song for the Vespers', set()),
    ('Sehling 15, Nr. 54 (Hohenlohe, Schul- und Gesangsordnung, 1596), pp. 641-660', 'Hohenlohe_1596_Gesangsordnung.csv',
     'its songs for the feasts, the Sundays and the Friday sermon', {'Fridays', 'Ordinary Sundays'}),
]
GULDBERG = 'Guldberg, Psalme-Bog (1778)'      # an old witness in Danish, which Appendix 8.A does not count
VISNABOK = 'Guðbrandur, Vísnabók (1612)'      # an old witness in Icelandic, which Appendix 8.A does not count
# old German books of new songs on the Gospels, which Appendix 8.A does not count
WERNIGERODE = 'Betrachtungen der Evangelien in Liedern (Wernigerode, 1755)'
LAURENTI = 'Laurenti, Evangelia melodica (1700)'
# an old German hymnal that Appendix 8.A counts only for its Passion-sermon hymns of Maundy Thursday and Good Friday
HERMANNSTADT = 'Hermannstadt hymnal (1770)'
# an old German hymnal whose list offers two hymns for a day beside the season's section of the book, "in church or at
# home", which Appendix 8.A does not count
ULM = 'Ulm hymnal (1739)'
# an old German hymnal whose register offers several hymns for each Sunday's Gospel and Epistle, "which can be sung";
# loaded after Appendix 8.A was frozen, and so not counted in it (LATER in appendix_8a.py)
MARBURG = 'Marburg hymnal (1750)'
# an old German hymnal whose register sets for each Sunday and feast the old Gotha hymnal's hymns, then hymns of its own
# and of its new appendix; loaded after Appendix 8.A was frozen, and so not counted in it (LATER in appendix_8a.py)
GOTHA = 'Gotha hymnal (1767)'
# an old German hymnal, Vopelius's revised, whose second register names one to five hymns for each Sunday and feast;
# loaded after Appendix 8.A was frozen, and so not counted in it (LATER in appendix_8a.py)
LEIPZIG = 'Leipzig hymnal (1767)'
# an old German hymnal whose Sunday songs are set on the Gospel and the Epistle of each Sunday and feast, most of them
# new; loaded after Appendix 8.A was frozen, and so not counted in it (LATER in appendix_8a.py)
MITAU = 'Mitau hymnal (1771)'
# an old German hymnal whose fourth register lists by number the book's hymns on the Gospel and the Epistle of each
# Sunday and feast; loaded after Appendix 8.A was frozen, and so not counted in it (LATER in appendix_8a.py)
LAUBAN = 'Lauban hymnal (1795)'
# an old German hymnal whose register names the hymns one may sing on each Sunday and feast; loaded after Appendix
# 8.A was frozen, and so not counted in it (LATER in appendix_8a.py)
FRANKFURT_ODER = 'Frankfurt an der Oder hymnal (1590)'
# an old German book of songs on the Gospels of the Sundays and feasts, for the home and school; loaded after Appendix
# 8.A was frozen, and so not counted in it (LATER in appendix_8a.py)
HERMAN = 'Herman, Die Sontags Evangelia (1561)'
# an old German book of one pastor's songs on the Gospels of the Sundays and feasts; loaded after Appendix 8.A was
# frozen, and so not counted in it (LATER in appendix_8a.py)
RINGWALDT = 'Ringwaldt, Die Evangelia (1582)'
# the chorales of the Dresden court chapel's morning service, year by year, as Frandsen compiles them from the court
# diaries; loaded after Appendix 8.A was frozen, and so not counted in it (LATER in appendix_8a.py)
DRESDEN = 'Dresden court chapel (c. 1650-80)'
# an old German hymnal whose register names the psalms and songs one may sing on each Sunday and feast, with the
# songs after the Epistle and after the sermon on the great feasts; loaded after Appendix 8.A was frozen, and so not
# counted in it (LATER in appendix_8a.py)
MARBURG_1702 = 'Marburg hymnal (1702)'
# an old German hymnal whose register names the songs one may sing on the Gospels of each Sunday and feast; loaded
# after Appendix 8.A was frozen, and so not counted in it (LATER in appendix_8a.py)
STRASSBURG = 'Strassburg hymnal (1616)'
# old German hymnals (Reval's Estonian, its register in German) whose registers name the hymns one may sing on each
# Sunday and feast; loaded after Appendix 8.A was frozen, and so not counted in it (LATER in appendix_8a.py)
MEININGEN = 'Meiningen hymnal (1683)'
LUENEBURG = 'Lüneburg hymnal (1694)'
REVAL = 'Reval hymnal (1673)'
CRUGER = 'Crüger, Erneuertes Gesangbüchlein (1662)'
WAGNER = 'Wagner hymnal (Leipzig, 1697)'
KINGO = 'Kingo, Den forordnede Kirke-Psalme-Bog (1699)'
# old German hymnals whose registers name two to five songs that may be sung on each Sunday and feast (Nürnberg's
# "before and after the sermon"); loaded after Appendix 8.A was frozen, and so not counted in it (LATER in appendix_8a.py)
DRESDEN_1726 = 'Dresden hymnal (1726)'
NUERNBERG = 'Nürnberg hymnal (1713)'
ALTDORF = 'Altdorf hymnal (1752)'
WEISSENFELS = 'Weißenfels hymnal (1750)'
GREIZ = 'Greiz hymnal (1766)'
GERA = 'Gera hymnal (1725)'
# old German hymnals whose registers name the songs that suit each Sunday and feast, most of them on its Gospel and
# its Epistle apart (Striegau's one list a day, Frankfurt's on the Gospel only); loaded after Appendix 8.A was frozen,
# and so not counted in it (LATER in appendix_8a.py)
NOERDLINGEN = 'Nördlingen hymnal (1746)'
HILDBURGHAUSEN = 'Hildburghausen hymnal (1761)'
SCHWEINFURT = 'Schweinfurt hymnal (1717)'
FRANKFURT_MAIN = 'Frankfurt am Main hymnal (1748)'
SCHLEUSINGEN = 'Schleusingen hymnal (1768)'
STRIEGAU = 'Striegau hymnal (1749)'
NUERNBERG_1778 = 'Nürnberg hymnal (1778)'
# old German hymnals whose registers name the songs on the Gospel and the Epistle of each Sunday and feast (Braunschweig's
# on the Gospel only, Brieg's one list a day), with single stanzas named as their hymns; and the Czech Cithara Sanctorum,
# whose register names for each reading psalms, sung prayers and songs by number; loaded after Appendix 8.A was frozen,
# and so not counted in it (LATER in appendix_8a.py)
FREYLINGHAUSEN = 'Freylinghausen hymnal (1705)'
COBURG = 'Coburg hymnal (1763)'
ALTENBURG = 'Altenburg hymnal (1760)'
BRAUNSCHWEIG = 'Braunschweig hymnal (1754)'
BRIEG = 'Brieg hymnal (1763)'
SILESIA = 'Silesian hymnal (1787)'
CITHARA_1737 = 'Cithara Sanctorum (Leipzig, 1737)'
# the psalms between the Epistle and the Gospel in the Swedish realm: the Swedish hymnal of 1695, and the handbook of
# 1693 in German for Livonia (1708), whose list goes song by song with the Finnish handbook's of 1694; loaded after
# Appendix 8.A was frozen, and so not counted in it (LATER in appendix_8a.py)
SWEDISH_1695 = 'Swedish hymnal (1695)'
RIGA_1708 = 'Riga church handbook (1708)'
# the two hymnals printed at Riga in 1643 with one list of songs for the Sundays and feasts, the fuller in the German
# book, the shorter in the Latvian; loaded after Appendix 8.A was frozen, and so not counted in it (LATER in
# appendix_8a.py)
RIGA_1643 = 'Riga hymnal (1643)'
MANCELIUS = "Mancelius's Latvian hymnal (1643)"
# hymnals of the Baltic lands in German (Reval 1706), Estonian (Tallinn, Tartu) and Latvian (Riga 1764, Courland) whose
# registers name the songs that suit each Sunday and feast; loaded after Appendix 8.A was frozen, and so not counted in
# it (LATER in appendix_8a.py)
REVAL_1706 = 'Reval hymnal (1706)'
TALLINN = 'Tallinn hymnal (1721)'
RIGA_1764 = 'Riga hymnal (1764)'
TARTU = 'Tartu hymnal (1783)'
COURLAND = 'Courland hymnal (1796)'
# seven lists of the nineteenth century: Paul Henkel's German and English hymnals, the Danish hymnal of 1855, Löhe's
# lectionary, the Ohio Synod's hymnal, and two from the journal Siona, a village's custom and Kern's proposals; loaded
# after Appendix 8.A was frozen, and so not counted in it (LATER in appendix_8a.py)
HENKEL_1812 = 'Henkel, Gesang-Buch (1812)'
HENKEL_1838 = 'Henkel, Church Hymn Book (1838)'
DANISH_1855 = 'Psalmebog til Kirke- og Huus-Andagt (1855)'
LOEHE = 'Löhe, Episteln und Evangelien (1861)'
OHIO = 'Ohio Synod hymnal (1870)'
ALTENHAUSEN = 'Altenhausen (c. 1870)'
KERN = 'Kern, Siona (1885)'
# six longer registers in hymnals of the nineteenth century, three of them (Görlitz, Magdeburg, Lüneburg) older hymnals
# reprinted; loaded after Appendix 8.A was frozen, and so not counted in it (LATER in appendix_8a.py)
NORWEGIAN_SYNOD = 'Norwegian Synod Psalmebog (1870)'
REUSS = 'Reuß hymnal (1897)'
GOERLITZ = 'Görlitz hymnal (1807)'
MAGDEBURG = 'Magdeburg hymnal (1817)'
LUENEBURG_1800 = 'Lüneburg hymnal (1800)'
SWEDISH_1819 = 'Swedish Psalmbok (1819)'
# eight lists of the twentieth and twenty-first centuries; loaded after Appendix 8.A was frozen, and so not counted in it
# (LATER in appendix_8a.py; Lutheran Service Book is there among the MODERN)
OHIO_1908 = 'Ohio Synod Evangelical Lutheran Hymnal (1908)'
COMMON_SERVICE = 'Common Service Book (1918)'
SWEDISH_1921 = 'Swedish Gospel book (1921)'
SWEDISH_1938 = 'Swedish handbook proposal (1938)'
ELH = 'ELH chief hymns (Bethany Lutheran College)'
LSB = 'Lutheran Service Book (2006)'
LCMS_2024 = 'LCMS hymn suggestions (2024-25)'
EKD = 'EKD hymns of the week (2018)'
# one of Sehling's church orders, with every song it sets, by its place in the service; Appendix 8.A keeps to the 58 rows it
# had when the appendix was frozen (appendix_8a_hof_1592.json)
HOF = 'Sehling 11, IV.20 (Hof, Ordo ecclesiasticus, 1592), pp. 407-477'
ZWEIBRUECKEN = 'Sehling 18, I/23 (Pfalz-Zweibrücken, Ordnung der Kirchengesänge, 1565), pp. 337-341'
HEILBRONN = 'Sehling 17, II/17 (Heilbronn, Ordnung des Kirchengesangs, 1543), pp. 320-326'
NOERDLINGEN_1579 = 'Sehling 12, VIII.7 (Nördlingen, Kirchenordnung, 1579), pp. 335-393'   # its Vespers; its psalms are rows_sunday.json's
HOHENLOHE = 'Sehling 15, Nr. 54 (Hohenlohe, Schul- und Gesangsordnung, 1596), pp. 641-660'
NO_SCAN = {MANCELIUS, HOF, ZWEIBRUECKEN, HEILBRONN, NOERDLINGEN_1579, HOHENLOHE} # read in a transcription without page images, or cited by Sehling's pages: the book's page alone
WEB = {ELH, SWEDISH_1921}  # read as text on the web: the hymn's number, and the web edition's page where it has pages
# the places in the service of the lists whose CSV has more than is loaded: of the Dresden court chapel's chorales,
# for now only the one after the Epistle, the de tempore hymn of the Saxon order (its other places may come later)
PARTS = {DRESDEN: ('after the Epistle',), KINGO: ('after the Epistle',)}
# the places in the service (or the lessons) that the workbook takes of a list whose every one hymns.db has: the chief
# hymn's; the High Mass's; the old Gospel's; the gradual; the hymn of the day; the one-year lectionary's; the hymn after
# the Epistle
WORKBOOK_PARTS = {KERN: ('chief hymn', 'chief and closing hymn', 'opening, chief or closing hymn'),
                  ALTENHAUSEN: ('chief hymn', 'opening or chief hymn'),
                  RINGWALDT: ('Gospel song', 'another song', 'prayer, a hymn in later books'),
                  NORWEGIAN_SYNOD: ('High Mass', ''), SWEDISH_1819: ('old Gospel',),
                  SWEDISH_1921: ('old Gospel',), SWEDISH_1938: ('gradual',), LCMS_2024: ('of the day',),
                  LSB: ('one-year', 'one-year and three-year')}
JESPERSSON = 'Jesperssøn, Graduale (1573)'   # an old witness in Danish, which Appendix 8.A does not count
# the Icelandic Graduale in three editions: old witnesses in Icelandic, which Appendix 8.A does not count
GRADUALE = ('Graduale (Hólar, 1594)', 'Graduale (Hólar, 1607)', 'Graduale (Skálholt, 1691)')
BORNEMISZA = 'Bornemisza, Prédikációk (1584)'   # an old witness in Hungarian, which Appendix 8.A does not count
BORNEMISZA_KINDS = ('day',)                  # its rows that the workbook takes: not the Creed, the song before
                                             # the sermon or Epiphany 4's register
WITNESSES = {w for w, _c, _v, _n in LISTS}
NAMED = ('certain', 'probable')

def entries(path):
    return list(csv.DictReader(open(os.path.join(HERE, path), encoding='utf-8')))

def source(witness, via, e):
    series = f'series {e["series"]}, ' if e.get('series') else ''
    series += f'{e["reading"]}, ' if e.get('reading') else ''
    series += f'{e["part"]}, ' if e.get('part') else ''      # the part of the Mass (Jesperssøn's, the Graduale's)
    series += f'vol. {e["volume"]}, ' if e.get('volume') else ''    # a book in volumes, each its own file (Olearius's)
    if e.get('sehling'):                     # a part its scan lacks, as Sehling prints it (Riga's order of 1530)
        return f'{witness} (via {via}; item {e["seq"]}, {series}Sehling {e["sehling"]})'
    if e['pdf_page']:
        page = f'PDF p. {e["pdf_page"]}'
    elif e.get('pdf_page_1899'):
        page = f'page missing from the scan; 1899 printing, PDF p. {e["pdf_page_1899"]}'
    elif witness in NO_SCAN:
        return f'{witness} (via {via}; item {e["seq"]}, {series}p. {e["page"]})'
    elif witness in WEB:
        return f'{witness} (via {via}; item {e["seq"]}, {series}no. {e["number"]}{", p. " + e["page"] if e["page"] else ""})'
    else:
        page = 'page missing from the scan'
    if e['number']:
        where = f'no. {e["number"]}, '
    elif e.get('folio'):                     # a book numbered by leaves (Riga's)
        where = f'fol. {e["folio"]}, '
    elif e.get('column'):                    # a book numbered by columns (Weißenfels's)
        where = f'col. {e["column"]}, '
    elif e['page']:
        where = f'p. {e["page"]}, '          # Guldberg's register gives pages
    else:
        where = ''                           # an unpaged book (the Hólar Graduale): the PDF page alone
    return f'{witness} (via {via}; item {e["seq"]}, {series}{where}{page})'

_BY_SOURCE = {}
def _entry(src):
    if not _BY_SOURCE:
        for w, path, via, _n in LISTS:
            for e in entries(path):
                _BY_SOURCE[source(w, via, e)] = e
    return _BY_SOURCE[src]

def canonical(src):
    """the lexicon's hymn of a row whose source is one of these lists', or None: export_xlsx.py then
    names it by name(src), else by its first line"""
    e = _entry(src)
    return e['lexicon'] if e['lexicon'] and e['confidence'] in NAMED else None

def name(src):
    """the index's title for the original's row, else the original's title, else the title of the same
    hymn in another list (same_as), or None"""
    e = _entry(src)
    if e['index_title']:
        return e['index_title']
    if e['confidence'] not in NAMED:
        return None
    return e['original'] or e.get('same_as') or None

def check(witness, es, known, new_days):
    names = {e[0] for e in lexicon.L} | set(lexicon.LATIN_EN)
    for e in es:
        where = f'merge_hymnals: {witness}, item {e["seq"]} (no. {e["number"]})'
        day = re.sub(', (Wednesday|Friday)$', '', e['day'])     # the weekday sermons of a Sunday's week (Hof's)
        if day not in known and not {day, e['day']} & new_days:
            raise SystemExit(f'{where}: no such day {e["day"]!r}')
        if e['lexicon'] and e['lexicon'] not in names:
            raise SystemExit(f'{where}: {e["lexicon"]!r} is not in the lexicon')
        if (e['lexicon'] or e['index_ref'] or e['original'] or e.get('same_as')) and e['confidence'] not in NAMED:
            raise SystemExit(f'{where}: an identification that is not certain or probable names the hymn')
        if e['index_ref']:
            hid = index_titles.row(e['index_ref'])
            if e['index_title'] != index_titles.title_of_row(hid):
                raise SystemExit(f'{where}: the row of {e["index_ref"]} is not "{e["index_title"]}"')
            led = index_rows.hymn(hid)[0]
            if (led or '') != e['lexicon']:
                raise SystemExit(f'{where}: the row of {e["index_ref"]} is {led!r} in the lexicon')

def rows(known):
    out, loaded = [], []
    for w, path, via, new_days in LISTS:
        es = [e for e in entries(path) if w not in PARTS or e['part'] in PARTS[w]]
        check(w, es, known, new_days)
        out += [(e['day'], e['first_line'], e['literal_english'], e['index_title'] or None, source(w, via, e))
                for e in es]
        loaded += [(w, e) for e in es]
    return out, loaded

def main():
    db = sqlite3.connect(os.path.join(HERE, '..', 'hymns.db'))
    c = db.cursor()
    for w in WITNESSES:
        if c.execute('SELECT 1 FROM hymn_prescriptions WHERE source LIKE ?', (w + ' (via%',)).fetchone():
            raise SystemExit('merge_hymnals: hymns.db has these rows already; rebuild it first '
                             '(build_hymn_db.py and the merges before this one)')
    known = {o for (o,) in c.execute('SELECT DISTINCT occasion FROM hymn_prescriptions')}
    rs, loaded = rows(known)
    c.executemany('INSERT INTO hymn_prescriptions (occasion,original_title,literal_english,'
                  'common_english,source) VALUES (?,?,?,?,?)', rs)
    have = {t for (t,) in c.execute('SELECT canonical_title FROM hymns')}
    new = sorted({e['lexicon'] for _w, e in loaded if e['lexicon'] and e['confidence'] in NAMED} - have)
    for t in new:
        canon, lit, com, _alt, ok = resolve(t)
        assert ok and canon == t, t
        c.execute('INSERT INTO hymns VALUES (?,?,?,?)',
                  (t, lit, com, 'Latin' if t in lexicon.LATIN_EN else 'German'))
    c.executemany('INSERT INTO translation_candidates VALUES (?,?,?,?,?)', provenance(new))
    db.commit()
    for w in dict.fromkeys(w for w, _path, _via, _n in LISTS):     # a witness may have two files (Riga)
        mine = [(r, e) for r, (ww, e) in zip(rs, loaded) if ww == w]
        named = [e for _r, e in mine if e['confidence'] in NAMED]
        print(f'{w:<36}: {len(mine)} on {len({r[0] for r, _e in mine})} occasions')
        print(f'  named by the lexicon  : {sum(1 for e in named if e["lexicon"])}')
        print(f'  by the index          : {sum(1 for e in named if e["index_ref"] and not e["lexicon"])}')
        print(f'  by the original       : {sum(1 for e in named if e["original"] and not e["index_ref"] and not e["lexicon"])}')
        if any(e.get('same_as') for e in named):
            print(f'  as the same hymn      : {sum(1 for e in named if e.get("same_as"))}')
    print(f'  days new to the db    : {sorted({r[0] for r in rs} - known)}')
    print(f'  hymns new to the db   : {len(new)}  {new}')
    print(f'  total rows now        : {c.execute("SELECT COUNT(*) FROM hymn_prescriptions").fetchone()[0]}')
    db.close()

if __name__ == '__main__':
    main()
