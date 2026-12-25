# -*- coding: utf-8 -*-
"""Export the thirty-nine Anglican lists of hymns.db to a workbook of their own, Anglican_Hymn_Lists.xlsx, for
readers of those lists: the hymns they give for the Sundays and holy days, with the days named as the Book of
Common Prayer (1662) names them and in its order. It only reads hymns.db and the lists' CSVs (through
export_xlsx.load() and merge_anglican); hymns.xlsx, the whole database's workbook, is export_xlsx.py's and
is not touched.

The counts are formulas. openpyxl writes them without values, and Excel computes them when it opens the
file; for a viewer that does not compute formulas, recalculate the file first (in LibreOffice, for
instance).

    py hymn_tables/export_anglican_xlsx.py
"""
import collections, os, re, sys
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import export_xlsx as X
import merge_anglican as M
import traditions

OUT = os.path.join(HERE, '..', 'Anglican_Hymn_Lists.xlsx')

FONT = 'Arial'
BODY = Font(name=FONT, size=10)
BOLD = Font(name=FONT, size=10, bold=True)
TITLE = Font(name=FONT, size=14, bold=True, color='1F3864')
HEAD = Font(name=FONT, size=11, bold=True, color='1F3864')
HDR_FILL = PatternFill('solid', fgColor='1F3864')
HDR_FONT = Font(name=FONT, size=10, bold=True, color='FFFFFF')
ALT_FILL = PatternFill('solid', fgColor='F2F5FA')
THIN = Side(style='thin', color='BFBFBF')
TOP = Alignment(vertical='top')
WRAP = Alignment(vertical='top', wrap_text=True)

# the lists, oldest first: witness in hymns.db, short name, year, church, the book and what is taken from it
LISTS = [
 ('Wither, The Hymnes and Songs of the Church (1623)', 'Wither 1623', '1623', 'Church of England',
  "George Wither, The Hymnes and Songs of the Church (London, 1623), with tunes by Orlando Gibbons. Its songs for "
  "the feasts, Advent to Trinity Sunday (two at Christmas), for the saints' days of the Prayer Book, St Andrew to "
  "All Saints, and for Rogation week, St George's day and the Ember weeks, one to each. Its song for every Sunday "
  "and those for other occasions are not included."),
 ("The Parish-Clerk's Guide (1709)", "Parish-Clerk's Guide 1709", '1709', 'Church of England',
  "B[enjamin] P[ayne], The Parish-Clerk's Guide: or, the Singing Psalms used in the Parish-Churches suited to the "
  "Feasts and Fasts of the Church of England (London, 1709), its 'Psalms suited for the Feasts and Fasts of the "
  "Church': one to nine psalms of the Old Version for each of the great feasts and fasts and the state days, by "
  "psalm and verse. The book prints no words: the first lines are those of the first verse it names, from editions of "
  "the Old Version of 1705 and 1713. Its short portions for any Sunday, sung between the first and second service, "
  "are not included."),
 ('Ken, Hymns for all the Festivals of the Year (1721)', 'Ken 1721', '1721', 'Church of England',
  "Thomas Ken, bishop of Bath and Wells, Hymns for all the Festivals of the Year (in his Works, 1721), read in the "
  "edition Bishop Ken's Christian Year (London, 1868): a poem for each Sunday and holy day, Advent Sunday to the "
  "twenty-fifth Sunday after Trinity, and the saints' days. Devotional verse rather than hymns for singing."),
 ('Smart, Hymns for the Fasts and Festivals (1765)', 'Smart 1765', '1765', 'Church of England',
  "Christopher Smart, 'Hymns and Spiritual Songs for the Fasts and Festivals of the Church of England', in his "
  "Translation of the Psalms of David (London, 1765): thirty-five hymns of his own for the feasts, the saints' days, "
  "the state days and the King's accession, one to each (New Year and the Circumcision have one each, both on 1 "
  "January). Poems rather than hymns for singing; no place in the service is named."),
 ('Romaine, An Essay on Psalmody (1775)', 'Romaine 1775', '1775', 'Church of England',
  "William Romaine, An Essay on Psalmody (London, 1775), 'a Collection out of the Book of Psalms, suited to every "
  "Sunday in the Year': two psalms for the morning and one for the afternoon of each Sunday and chief holy day, the "
  "Old Version altered, most of them with his note on how the psalm fits the day. The two of the morning are given, "
  "with his notes in full."),
 ('Drummond and Miller, Select Portions of the New Version (1798)', 'Drummond and Miller 1798', '1798', 'Church of England',
  "George Hay Drummond (words) and Edward Miller (music), Select Portions of the New Version of Psalms, for every "
  "Sunday throughout the Year; with the principal Festivals and Fasts (10th edition, London, 1798; first edition, "
  "1790): two psalms for the morning and one for the evening of each Sunday, and one for each of five holy days and state days. The "
  "psalms of the morning are given, and those of the days that have only one."),
 ('Woodd, An Arrangement of Select Psalms and Hymns (1800)', 'Woodd 1800', '1800', 'Church of England',
  "Basil Woodd, The Psalms of David, and other Portions of the Sacred Scriptures (3rd edition, London, 1800; first "
  "edition, 1794): 'An Arrangement of Select Psalms and Hymns, according to the Sundays, &c. throughout the Year', one to "
  "four for each Sunday and holy day, chosen by the subject of the day or by its Epistle and Gospel. A different "
  "choice from that of his edition of 1821, which is a list of its own here: the two give the same hymn for the same "
  "day only eight times."),
 ('Woodd, Select Psalms and Hymns, according to the Sundays and Holidays (1821)', 'Woodd 1821', '1821',
  'Church of England',
  "Basil Woodd, Select Psalms and Hymns, according to the Sundays, Holidays, &c. throughout the year, the second "
  "part of his New Metrical Version of the Psalms of David (new edition, 1821; first printed 1794): one hymn or "
  "more for each Sunday and holy day, each under a text of Scripture. The metrical psalms it names for each day "
  "are not included."),
 ('Heber, Hymns for the Weekly Church Service (1827)', 'Heber 1827', '1827', 'Church of England',
  "Reginald Heber, Hymns, written and adapted to the weekly church service of the year (New York, 1827): the hymns "
  "he wrote or chose for each Sunday and holy day of the Book of Common Prayer, one to four a day. A hymn headed "
  "for two days is given on both."),
 ('Layman, A Selection of Psalms and Hymns (1829)', 'Layman 1829', '1829', 'Church of England',
  "A Selection of Psalms and Hymns, adapted in portions, for every Sunday and festival of the Church of England, "
  "by a Layman (London: Rivington, 1829): for each day a metrical psalm and a hymn for the morning, and the same "
  "for the evening. The morning hymn is given."),
 ('Horne, A Manual of Parochial Psalmody (1829)', 'Horne 1829', '1829', 'Church of England',
  "Thomas Hartwell Horne, A Manual of Parochial Psalmody (London, 1829), its arrangement of psalms and hymns for the "
  "Sundays, festivals and fasts, by their places in the service: after the third collect, before the Communion "
  "Service (the Introit) and before the sermon in the morning, and two places in the evening. The psalm or hymn "
  "before the morning sermon is given, with the passage of the day that it refers to."),
 ('Cotterill, A Selection of Psalms and Hymns (1829)', 'Cotterill 1829', '1829', 'Church of England',
  "Thomas Cotterill, A Selection of Psalms and Hymns for Public and Private Use, adapted to the Festivals of the "
  "Church of England (1829): its 'Index of Psalms and Hymns, applicable to the Lessons, Collects, Gospels, or "
  "Epistles, of every Sunday throughout the Year', one to nine for each. The index gives pages, not numbers. Where "
  "two pieces begin on the page, the one that suits the day's lessons, collect, Epistle or Gospel is given, or both "
  "where the choice is not clear, with a note."),
 ('Quebec, Psalms and Hymns (1834)', 'Quebec 1834', '1834', 'Church of England in Canada (Diocese of Quebec)',
  "A Selection of Psalms and Hymns for every Sunday and principal festival throughout the year, for the "
  "congregations of the Diocese of Quebec (Toronto, 1834): its general index gives each day three psalms of the "
  "New Version and one hymn (three at Christmas, two at Easter and Whitsun). The hymns are given."),
 ('Alford, Psalms and Hymns (1844)', 'Alford 1844', '1844', 'Church of England',
  "Henry Alford, vicar of Wymeswold, Psalms and Hymns, adapted to the Sundays and Holydays throughout the Year "
  "(London: Rivington, 1844): the psalm and the hymn, or the one or two hymns, of each Sunday and holy day. Its "
  "psalms are named by their number, its hymns numbered in Roman figures."),
 ('Stretton, Church Hymns (1850)', 'Stretton 1850', '1850', 'Church of England',
  "Henry Stretton, Church Hymns; or, Hymns for the Sundays, Festivals and other Seasons of the Ecclesiastical "
  "Year, as observed in the Church of England (London: Rivington, 1850): one to three hymns for each Sunday and "
  "holy day. Where a rubric lets a day's hymns serve the days after it, they are given on those days too. The "
  "hymns for Evensong and for occasions are not included."),
 ('Woodford, Hymns, arranged for the Sundays and Holy-days (1855)', 'Woodford 1855', '1855', 'Church of England',
  "James Russell Woodford, Hymns, arranged for the Sundays and Holy-days of the Church of England (London: Masters, "
  "1855): its table gives each Sunday and holy day two hymns for the morning and two for the evening. The two of "
  "the morning are given, with the hymn it has for the Ember Week. Its hymn 54, named for the morning of the sixth "
  "Sunday after the Epiphany, the second and third after Easter, and the sixth and twenty-first after Trinity, is "
  "on pages that the only scan lacks, and is left out."),
 ('A Church Hymn Book, by three clergymen (1855)', 'Church Hymn Book 1855', '1855', 'Church of England',
  "A Church Hymn Book, compiled by three clergymen (1855): its 'Hymns Proper for Sundays and Holy Days', four to a "
  "Sunday, and one or two to most of the other days. No place in the service is named."),
 ('Darling, Hymns for the Church of England (1860)', 'Darling 1860', '1860', 'Church of England',
  "Thomas Darling, Hymns for the Church of England (London: Longman, 1860): its table gives each Sunday and holy "
  "day four hymns or so, and says that 'when only one hymn is required for any day, the first hymn may be "
  "considered as the one most appropriate for the day'. That first hymn is given."),
 ('Rorison, Hymns Adapted to the Church Services (1860)', 'Rorison 1860', '1860', 'Scottish Episcopal Church',
  "George Rorison, Hymns adapted to the Church Services throughout the Christian Year, with a selection of metrical "
  "psalms (2nd edition, London, 1860; first edition, 1850-51): its 'Table of Approximate Use throughout the Year', seven singings "
  "to each Sunday and holy day, four in the morning (after the third collect, before the Communion Service, before and "
  "after the sermon) and three in the evening. The hymn before the morning sermon is given."),
 ('Carlyle, A Manual of Psalmody (1861)', 'Manual of Psalmody 1861', '1861', 'Church of England',
  "B. P. Carlyle, A Manual of Psalmody (2nd edition, London: Haddon, 1861), for the parish of Cam, Gloucestershire: "
  "its Calendar Index gives two psalms or hymns to each of the three services of a Sunday, and one list to each "
  "holy day. The two of the Sunday morning are given, and all of the holy days'."),
 ('A Church Hymn Book, Toronto (1863)', 'Toronto 1863', '1863', 'Church of England in Canada (Toronto and Ontario)',
  "A Church Hymn Book for the use of Congregations of the United Church of England and Ireland, sanctioned by the "
  "Bishops of Toronto and Ontario (3rd edition, Toronto: Rowsell, 1863): its table gives each Sunday and chief holy "
  "day hymns for the morning and the evening. Those of the morning are given: two, sometimes with an alternative, "
  "and from the first Sunday after Trinity mostly one, the second of the morning, as the book leaves the first to "
  "be taken from its general hymns."),
 ('Wordsworth, The Holy Year (1864)', 'Wordsworth 1864', '1864', 'Church of England',
  "Christopher Wordsworth, The Holy Year (new edition, 1864): the hymns that its 'Calendar of Hymns for Sundays, "
  "Holydays, and other Occasions' gives each Sunday and holy day, his own and those of its supplement."),
 ('Mercer, The Church Psalter and Hymn Book (1864)', 'Mercer 1864', '1864', 'Church of England',
  "William Mercer, The Church Psalter and Hymn Book, with tunes, John Goss assisting (rearranged edition, London: "
  "Nisbet, 1864): its table 'Hymns proper for Sundays and Holy Days' gives each Sunday and chief holy day three "
  "hymns for the morning and three for the evening, with alternatives. The hymns of the morning are given, with "
  "their alternatives."),
 ('Green, A Book of Church Hymns (1865)', 'Green 1865', '1865', 'Church of England',
  "W. E. Green, A Book of Church Hymns (1865): the hymns it prints under each Sunday and holy day, one to seven, "
  "mostly three, many of them translated from the Latin. It marks a place in the service only at Advent: its first "
  "hymn, for the morning, is given, and its third, for the evening, is not."),
 ('Alford, The Year of Praise (1867)', 'Alford 1867', '1867', 'Church of England',
  "Henry Alford, dean of Canterbury, The Year of Praise (London: Strahan, 1867): four hymns to each Sunday and "
  "chief holy day and one to each other holy day. Its preface says that the first of the four 'in every case is "
  "chosen with a view to the principal subject of the day, and is intended to serve as an Introit', sung 'when the "
  "clergy go up to the Lord's Table for the Communion Service'. That first hymn is given."),
 ('Sarum Hymnal (1868)', 'Sarum Hymnal 1868', '1868', 'Church of England',
  "The Sarum Hymnal (Salisbury: Brown and Aylward; London: Simpkin, Marshall, 1868), edited by Earl Nelson, J. R. "
  "Woodford and E. A. Dayman: its Kalendar of hymns for the Sundays and holy days. The hymn or hymns 'After Third "
  "Collect', at Morning Prayer, which its preface calls those 'more especially suited to the teaching of the "
  "Epistle and Gospel, and of the Morning Lessons', are given; its processional, Introit, Evensong and general "
  "hymns are not included."),
 ('New Mitre Hymnal (1875)', 'New Mitre 1875', '1875', 'Anglican',
  "The New Mitre Hymnal (1875): 'An arrangement of hymns for every Sunday throughout the year, exclusive of "
  "morning, evening, and sacramental hymns', four or more hymns to a Sunday, the first two those the book prints "
  "for the day."),
 ('The Hymnal Companion to the Book of Common Prayer (1877)', 'Hymnal Companion 1877', '1877', 'Church of England',
  "Edward Henry Bickersteth, The Hymnal Companion to the Book of Common Prayer (with tunes, London: Sampson Low, "
  "1877): its tables to help the clergy choose suitable hymns, eight to each Sunday and great day and about four to "
  "each other holy day. No place in the service is named, though the first is often a morning hymn and the last an "
  "evening hymn. All are given."),
 ('Westminster Abbey Hymn-Book (1883)', 'Westminster Abbey 1883', '1883', 'Church of England',
  "The Westminster Abbey Hymn-Book, edited by John Troutbeck (London: Novello, 1883): the hymns it prints under "
  "each Sunday from Advent to Trinity Sunday, mostly four, and under each holy day. The hymns of the Sundays after "
  "Trinity stand among its general hymns, without a word which belongs to which Sunday, and are not included."),
 ('Common Praise (1893)', 'Common Praise 1893', '1893', 'Church of England',
  "Common Praise; Psalms, Hymns, and Spiritual Songs, for use in the Church of England (London: Church of England "
  "Book Society; twelfth edition, 1893; first edition 1879): its table 'Hymns appropriate for particular Sundays', "
  "seven hymns for each Sunday and for Christmas Day, the Epiphany, Ash Wednesday, Good Friday and Ascension Day."),
 ('English Hymnal (1906)', 'English Hymnal 1906', '1906', 'Church of England',
  "The English Hymnal (London, 1906): its table 'Hymns arranged for Sundays and Holy Days' gives hymns for "
  "Mattins, the Holy Communion, Evensong and the procession. The first hymn of the Holy Communion, sung before the "
  "Gospel (often the medieval sequence), is given."),
 ('Book of Common Praise (1908)', 'Book of Common Praise 1908', '1908', 'Church of England in Canada',
  "The Book of Common Praise, being the Hymn Book of the Church of England in Canada (1908): its 'Hymns for Sundays "
  "and Holy Days' suggests eight to ten hymns for each Sunday, without places in the service, to 'help to introduce new "
  "hymns and prevent too frequent repetition'. The hymns are given; the two to four a day that it suggests as solos or "
  "anthems for small choirs are not. It leaves the saints' days to the book's table of contents."),
 ('Living Church Annual, Table of Hymns (1914)', 'Living Church Annual 1914', '1914', 'Episcopal Church (USA)',
  "'A Table of Hymns for 1914', in The Living Church Annual (Milwaukee: The Young Churchman Co., 1914): four hymns for "
  "the morning and four for the evening of each Sunday and holy day of that year, by number in the Hymnal of 1892. The "
  "hymns of the morning are given. The hymns printed for 18 October as the nineteenth Sunday after Trinity are those of "
  "Saint Luke, whose day it was, and stand on his day."),
 ('Lowrie, A Yearly Table of Hymns (1917)', 'Lowrie 1917', '1917', 'Episcopal Church (USA)',
  "Walter Lowrie, 'A Yearly Table of Hymns', in The Living Church Annual and Churchman's Almanac for 1917 "
  "(Milwaukee): the table he used at St Paul's Church in Rome, five hymns for the morning service and five for "
  "the evening of each Sunday and holy day, by number in the Church Hymnal of 1892. The morning hymn before the "
  "sermon is given."),
 ('Douglas, Notes on the New Hymnal (1921-22)', 'Douglas 1921-22', '1921-22', 'Episcopal Church (USA)',
  "Winfred Douglas, 'Notes on the New Hymnal', in The Living Church (Milwaukee), December 1921 to December 1922: "
  "hymns for the Holy Communion of each Sunday and holy day, by number in the Hymnal of 1916. The Sequence hymn, "
  "sung between the Epistle and the Gospel, is given, with his alternatives."),
 ('Songs of Praise (1931)', 'Songs of Praise 1931', '1931', 'Church of England',
  "Songs of Praise, enlarged edition (London: Oxford University Press, 1931): its 'Hymns arranged for Sundays and "
  "other days throughout the year'. The hymn of the Communion that it marks (G), for the day's Gospel, is given; "
  "the great days mark none and are not included."),
 ('Book of Common Praise (1938)', 'Book of Common Praise 1938', '1938', 'Church of England in Canada',
  "The Book of Common Praise, the hymnal of the Church of England in Canada (revised edition, 1938): its table of "
  "hymns for the Sundays and holy days. The 'Praise (Sequence)' hymn of the morning service is given, and both "
  "hymns where a cell gives two."),
 ('The Hymnal 1940 (Episcopal Church)', 'Hymnal 1940', '1940', 'Episcopal Church (USA)',
  "The Hymnal 1940 of the Protestant Episcopal Church in the U.S.A.: its 'Liturgical Index. Hymns Suggested for "
  "the Services of the Church Year'. The Sequence hymn of the Holy Communion is given."),
 ('The 1662 Book of Common Prayer: International Edition (2021)', '1662 International Edition', '2021', 'Anglican (USA)',
  "'Liturgical Index of Hymns: For the Propers in The 1662 Book of Common Prayer: International Edition' (InterVarsity "
  "Press, web document): one hymn that suits each lesson of Morning and Evening Prayer and each Epistle and Gospel. The "
  "hymns for the Epistle and the Gospel are given, without those of Morning and Evening Prayer. The index is unfinished "
  "and ends at the fifth Sunday in Lent."),
]
SHORT = {w: s for w, s, _y, _c, _d in LISTS}
ORDER = {w: i for i, (w, *_rest) in enumerate(LISTS)}

ORDINAL = ['First', 'Second', 'Third', 'Fourth', 'Fifth', 'Sixth', 'Seventh', 'Eighth', 'Ninth', 'Tenth', 'Eleventh',
           'Twelfth', 'Thirteenth', 'Fourteenth', 'Fifteenth', 'Sixteenth', 'Seventeenth', 'Eighteenth', 'Nineteenth',
           'Twentieth', 'Twenty-first', 'Twenty-second', 'Twenty-third', 'Twenty-fourth', 'Twenty-fifth',
           'Twenty-sixth']
LENT = ['Invocavit', 'Reminiscere', 'Oculi', 'Laetare', 'Judica']
EASTER = ['Quasimodogeniti', 'Misericordias Domini', 'Jubilate', 'Cantate', 'Rogate']
# the database's days -> the Prayer Book's names, in its order: the Sundays and holy days from Advent to the
# Sunday next before Advent, with the three holy days after Christmas Day where the Prayer Book has them;
# then the saints' days from St Andrew; then the days that are not of the calendar
DAYS = ([(f'Advent {i}', f'The {ORDINAL[i - 1]} Sunday in Advent') for i in range(1, 5)] + [
 ('Christmas Eve', 'Christmas Eve'),
 ('Christmas', 'Christmas Day'),
 ('St Stephen (26 Dec)', "Saint Stephen's Day (26 Dec)"),
 ('St John the Evangelist (27 Dec)', "Saint John the Evangelist's Day (27 Dec)"),
 ('Holy Innocents (28 Dec)', "The Innocents' Day (28 Dec)"),
 ('Sunday after Christmas', 'The Sunday after Christmas Day'),
 ("New Year's Eve (31 Dec)", "New Year's Eve (31 Dec)"),
 ('New Year (Circumcision)', 'The Circumcision of Christ (1 Jan)'),
 ('Sunday after New Year', "The Sunday after New Year's Day"),
 ('Christmas 2', 'The Second Sunday after Christmas'),
 ('Epiphany', 'The Epiphany (6 Jan)'),
 ('Baptism of Christ (Octave of Epiphany)', 'The Baptism of Christ (the Octave of the Epiphany)')]
 + [(f'Epiphany {i}', f'The {ORDINAL[i - 1]} Sunday after the Epiphany') for i in range(1, 7)] + [
 ('Septuagesima', 'Septuagesima Sunday'),
 ('Sexagesima', 'Sexagesima Sunday'),
 ('Quinquagesima (Estomihi)', 'Quinquagesima Sunday'),
 ('Ash Wednesday', 'Ash Wednesday')]
 + [(f'Lent {i} ({LENT[i - 1]})', f'The {ORDINAL[i - 1]} Sunday in Lent') for i in range(1, 6)] + [
 ('Palm Sunday', 'The Sunday next before Easter'),
 ('Holy Week', 'Holy Week'),
 ('Holy Monday', 'Monday before Easter'),
 ('Holy Tuesday', 'Tuesday before Easter'),
 ('Holy Wednesday', 'Wednesday before Easter'),
 ('Maundy Thursday', 'Thursday before Easter'),
 ('Good Friday', 'Good Friday'),
 ('Holy Saturday', 'Easter Even'),
 ('Easter', 'Easter Day'),
 ('Easter Monday', 'Monday in Easter Week'),
 ('Easter Tuesday', 'Tuesday in Easter Week'),
 ('Easter Wednesday', 'Wednesday in Easter Week')]
 + [(f'Easter {i} ({EASTER[i - 1]})', f'The {ORDINAL[i - 1]} Sunday after Easter') for i in range(1, 6)] + [
 ('Rogation days', 'The Rogation Days'),
 ('Ascension Eve', 'The Eve of the Ascension'),
 ('Ascension', 'Ascension Day'),
 ('Sunday after Ascension (Exaudi)', 'The Sunday after Ascension Day'),
 ('Pentecost Vigil', 'Whitsun Eve'),
 ('Pentecost', 'Whitsunday'),
 ('Pentecost Monday', 'Monday in Whitsun Week'),
 ('Pentecost Tuesday', 'Tuesday in Whitsun Week'),
 ('Pentecost Wednesday', 'Wednesday in Whitsun Week'),
 ('Trinity Sunday', 'Trinity Sunday')]
 + [(f'Trinity {i}', f'The {ORDINAL[i - 1]} Sunday after Trinity') for i in range(1, 27)] + [
 # the lists' "Last Sunday after Trinity" and "Sunday next before Advent", whatever its number in the year
 ('Trinity 27', 'The Sunday next before Advent'),
 ('St Andrew (30 Nov)', "Saint Andrew's Day (30 Nov)"),
 ('St Thomas (21 Dec)', 'Saint Thomas the Apostle (21 Dec)'),
 ('Conversion of St Paul (25 Jan)', 'The Conversion of Saint Paul (25 Jan)'),
 ('Purification of Mary (2 Feb)', 'The Purification of Saint Mary the Virgin (2 Feb)'),
 ('St Matthias (24 Feb)', "Saint Matthias's Day (24 Feb)"),
 ('Annunciation (25 March)', 'The Annunciation of the Blessed Virgin Mary (25 Mar)'),
 ('St George (23 April)', "Saint George's Day (23 Apr)"),
 ('St Mark (25 April)', "Saint Mark's Day (25 Apr)"),
 ('SS Philip and James (1 May)', "Saint Philip and Saint James's Day (1 May)"),
 ('St Barnabas (11 June)', 'Saint Barnabas the Apostle (11 June)'),
 ('St John the Baptist (24 June)', "Saint John Baptist's Day (24 June)"),
 ('St Peter and St Paul (29 June)', "Saint Peter's Day (29 June)"),
 ('St James (25 July)', 'Saint James the Apostle (25 July)'),
 ('Transfiguration', 'The Transfiguration of Christ (6 Aug)'),
 ('St Bartholomew (24 Aug)', 'Saint Bartholomew the Apostle (24 Aug)'),
 ('St Matthew (21 Sept)', 'Saint Matthew the Apostle (21 Sept)'),
 ('St Michael (29 Sept)', 'Saint Michael and All Angels (29 Sept)'),
 ('St Luke (18 Oct)', 'Saint Luke the Evangelist (18 Oct)'),
 ('SS Simon and Jude (28 Oct)', 'Saint Simon and Saint Jude (28 Oct)'),
 ('All Saints (1 Nov)', "All Saints' Day (1 Nov)"),
 ('Remembrance Day (11 Nov)', 'Remembrance Day (11 Nov)'),
 # the state days, whose services were printed with the Prayer Book of 1662 until 1859 (the Fire's in some printings)
 ('King Charles the Martyr (30 Jan)', 'King Charles the Martyr (30 Jan)'),
 ('Restoration of Charles II (29 May)', "King Charles the Second's Restoration (29 May)"),
 ('Gunpowder Plot (5 Nov)', 'Gunpowder Treason (5 Nov)'),
 ('Fire of London (2 Sept)', 'The Fire of London (2 Sept)'),
 ('Accession of George III (25 Oct)', "The King's Accession (George III, 25 Oct)"),
 ('Common of Apostles', 'Apostles and Evangelists (in common)'),
 ("Saints' days (common)", "Saints' days (in common)"),
 ('Feasts of the Virgin Mary', 'Feasts of the Blessed Virgin Mary'),
 ('Ember weeks', 'The Ember Days'),
 ('Church Dedication', 'The Dedication of a Church'),
 ('Thanksgiving', 'Thanksgiving Day'),
])
DAY = dict(DAYS)
DAY_ORDER = {d: i for i, (d, _n) in enumerate(DAYS)}
# the whole database groups the Te Deum with Luther's German Te Deum; here it keeps the Prayer Book's name
DISPLAY = {'Herr Gott, dich loben wir': 'Te Deum laudamus'}

def number(v):
    return int(v) if re.fullmatch(r'\d+', v or '') else (v or '')

def load():
    """one dict to each Anglican row of hymns.db, with its list's CSV entry"""
    out = []
    for r in X.load():
        if traditions.tradition(r['wit']) != 'Anglican':
            continue
        if r['wit'] not in SHORT:
            raise SystemExit(f'export_anglican_xlsx: {r["wit"]} is not among the thirty-nine lists')
        if r['occ'] not in DAY:
            raise SystemExit(f'export_anglican_xlsx: no Prayer Book name for the day {r["occ"]!r}')
        e = M._entry(r['src'])
        original = ''
        if e['original'] and e['confidence'] in M.NAMED:
            original = e['original'] + (f' ({e["original_language"]})' if e['original_language'] else '')
            if e['confidence'] == 'probable':
                original += ', probably'
        note = e['note']
        if e.get('issue'):                       # Douglas's weekly notes: the issue ("The Living Church, 3 December 1921")
            note = e['issue'] + (f'; {note}' if note else '')
        said = '; '.join(x for x in (e.get('comment'), f'refers to {e["refers_to"]}' if e.get('refers_to') else '') if x)
        out.append({'occ': r['occ'], 'day': DAY[r['occ']], 'printed_day': e['day_printed'], 'wit': r['wit'],
                    'list': SHORT[r['wit']], 'use': e['use'], 'no': number(e['number']), 'page': number(e['page']),
                    'first': r['orig'], 'author': e['author'], 'hymn': DISPLAY.get(r['ident'], r['ident']),
                    'original': original, 'said': said, 'note': note, 'seq': int(e['seq']),
                    'chief': 'yes' if r['chief'] else 'no', 'basis': r['basis']})
    out.sort(key=lambda x: (DAY_ORDER[x['occ']], ORDER[x['wit']], x['seq']))
    return out

def header(ws, heads, widths, freeze='B2'):
    ws.append(heads)
    for c in range(1, len(heads) + 1):
        cell = ws.cell(row=1, column=c)
        cell.fill, cell.font = HDR_FILL, HDR_FONT
        cell.alignment = Alignment(vertical='center', wrap_text=True)
    ws.row_dimensions[1].height = 30
    ws.freeze_panes = freeze
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w

def main():
    rows = load()
    days = sorted({r['occ'] for r in rows}, key=DAY_ORDER.get)
    n = len(rows)
    wb = Workbook()
    wb.properties.title = 'Hymns for the Sundays and holy days in thirty-nine Anglican lists, 1623-2021'
    wb.properties.creator = 'hymn_tables/export_anglican_xlsx.py'

    # ---------------- All entries ----------------
    ae = wb.active
    ae.title = 'All entries'
    header(ae, ['Day', 'Day as the book names it', 'List', 'Use', 'No.', 'Page', 'First line as printed', 'Author',
                'Hymn', 'Original', "The book's comment", 'Note', 'Chief hymn', 'Why'], [34, 30, 24, 26, 16, 7, 44, 24, 40, 30, 60, 50, 11, 50])
    for r in rows:
        ae.append([r['day'], r['printed_day'], r['list'], r['use'], r['no'], r['page'], r['first'], r['author'],
                   r['hymn'], r['original'], r['said'], r['note'], r['chief'], r['basis']])
    for row in ae.iter_rows(min_row=2, max_row=n + 1, max_col=14):
        for c in row:
            c.font, c.alignment = BODY, TOP
    ae.auto_filter.ref = f'A1:N{n + 1}'
    LIST_COL, HYMN_COL = f"'All entries'!$C$2:$C${n + 1}", f"'All entries'!$I$2:$I${n + 1}"

    # ---------------- By day ----------------
    bd = wb.create_sheet('By day', 0)
    header(bd, ['Day', 'Hymn', 'Lists', 'Which lists', 'As printed'], [34, 40, 7, 40, 70], freeze='C2')
    groups = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rows:
        groups[r['occ']][r['hymn']].append(r)
    rn, band, three = 2, False, 0
    for d in days:
        band = not band
        items = sorted(groups[d].items(), key=lambda kv: (-len({x['wit'] for x in kv[1]}), kv[0].lower()))
        for hymn, rs in items:
            wits = sorted({x['wit'] for x in rs}, key=ORDER.get)
            forms = collections.OrderedDict()
            for x in sorted(rs, key=lambda x: ORDER[x['wit']]):
                forms.setdefault(x['first'], [])
                if x['list'] not in forms[x['first']]:
                    forms[x['first']].append(x['list'])
            printed = (next(iter(forms)) if len(forms) == 1 else
                       '; '.join(f'{f} ({", ".join(ls)})' for f, ls in forms.items()))
            bd.cell(row=rn, column=1, value=DAY[d])
            bd.cell(row=rn, column=2, value=hymn)
            # the number of lists: the names in column D, which are separated by semicolons
            bd.cell(row=rn, column=3, value=f'=IF(D{rn}="",0,LEN(D{rn})-LEN(SUBSTITUTE(D{rn},";",""))+1)')
            bd.cell(row=rn, column=4, value='; '.join(SHORT[w] for w in wits))
            bd.cell(row=rn, column=5, value=printed)
            many = len(wits) >= 3
            three += many
            for col in range(1, 6):
                c = bd.cell(row=rn, column=col)
                c.font = BOLD if (col <= 2 and many) else BODY
                c.alignment = WRAP if col in (4, 5) else TOP
                c.border = Border(bottom=THIN)
                if band:
                    c.fill = ALT_FILL
            bd.cell(row=rn, column=3).number_format = '0'
            rn += 1
    bd.auto_filter.ref = f'A1:E{rn - 1}'
    by_day_rows = rn - 2

    # ---------------- Matrix ----------------
    mx = wb.create_sheet('Matrix', 1)
    header(mx, ['Day', 'Lists'] + [s for _w, s, _y, _c, _d in LISTS], [34, 7] + [30] * len(LISTS), freeze='C2')
    cells = collections.defaultdict(list)
    for r in rows:
        if r['first'] not in cells[(r['occ'], r['wit'])]:
            cells[(r['occ'], r['wit'])].append(r['first'])
    last_col = get_column_letter(2 + len(LISTS))
    for i, d in enumerate(days, start=2):
        mx.cell(row=i, column=1, value=DAY[d]).font = BOLD
        c = mx.cell(row=i, column=2, value=f'=COUNTA(C{i}:{last_col}{i})')
        c.font, c.number_format = BODY, '0'
        mx.cell(row=i, column=1).alignment = c.alignment = TOP
        for j, (w, *_rest) in enumerate(LISTS, start=3):
            v = cells.get((d, w))
            if v:
                c = mx.cell(row=i, column=j, value='\n'.join(v))
                c.font, c.alignment = BODY, WRAP
    mx_last = len(days) + 1

    # ---------------- Lists ----------------
    ls = wb.create_sheet('Lists', 3)
    header(ls, ['List', 'Year', 'Church', 'The book, and what is given from it', 'Entries', 'Days'],
           [24, 9, 28, 100, 9, 8])
    for i, (w, s, y, church, desc) in enumerate(LISTS, start=2):
        col = get_column_letter(2 + i - 1)         # the list's column in Matrix: C for the first
        ls.append([s, y, church, desc, f'=COUNTIF({LIST_COL},A{i})', f'=COUNTA(Matrix!{col}2:{col}{mx_last})'])
        for c in ls[i]:
            c.font, c.alignment = BODY, (WRAP if c.column in (3, 4) else TOP)
        ls.cell(row=i, column=5).number_format = ls.cell(row=i, column=6).number_format = '0'
    total = len(LISTS) + 2
    ls.cell(row=total, column=1, value='All thirty-nine').font = BOLD
    c = ls.cell(row=total, column=5, value=f'=SUM(E2:E{total - 1})')
    c.font, c.number_format = BOLD, '0'
    c = ls.cell(row=total, column=6, value=f'=COUNTA(Matrix!A2:A{mx_last})')
    c.font, c.number_format = BOLD, '0'
    ls.cell(row=total + 1, column=1, value='Days: the days on which the list gives a hymn; for all thirty-nine, the days '
            'on which any of them does.').font = BODY

    # ---------------- Read me ----------------
    rm = wb.create_sheet('Read me', 0)
    rm.column_dimensions['A'].width = 110
    rm.column_dimensions['B'].width = 10
    text = [
     ('Hymns for the Sundays and holy days in thirty-nine Anglican lists, 1623–2021', TITLE),
     ('', BODY),
     ('This workbook gathers the hymns that thirty-nine books and lists of the Church of England and of the Anglican '
      'churches of Canada and the United States give for the Sundays and holy days of the Prayer Book year, from '
      'George Wither\'s Hymnes and Songs of the Church (1623) to the index of the 1662 Prayer Book\'s International Edition (2021). The sheet '
      'Lists says what each book is and what is taken from it: a book\'s hymns for each day, or, where it gives '
      'several services, the hymn of one place in the service (the Sequence before the Gospel, the morning hymn '
      'before the sermon, the Introit, the hymn after the third collect of Morning Prayer) or the hymns of the morning.', BODY),
     ('They were transcribed for a study of the hymns that the Lutheran church orders and hymnals of the sixteenth '
      'century and after assign to the Sundays and feasts, in which they stand beside the Lutheran lists for '
      'comparison. This workbook has them alone.', BODY),
     ('', BODY),
     ('Sheets', HEAD),
     ('By day: every hymn the lists give for each day, how many lists give it and which, and its first line as '
      'they print it. Hymns given by three lists or more are in bold. Start here.', BODY),
     ('Matrix: one row to a day, one column to a list, with the first lines as the list prints them.', BODY),
     ('All entries: every entry of every list, with the day as the book names it, the place in the service, the '
      'hymn\'s number and page, the author where the book gives one, what the book says of the choice (Romaine\'s '
      'notes, in full, and the passage of the day that Horne names), and the transcriber\'s notes. Filter it by list '
      'or by day.', BODY),
     ('Lists: the thirty-nine books, oldest first, and what is taken from each.', BODY),
     ('On All entries, Chief hymn says whether the entry is the day\'s chief hymn, and Why by which rule: A, the list says so by its '
      'place in the service (before the Gospel, the Sequence, before the morning sermon) or calls it the hymn most appropriate for the '
      'day (Darling\'s first); B, the list gives most days one hymn (the median or the mode is 1, or the mean is under 1.5); C, it is '
      'the only hymn that the list gives the day. The rest are one of several, or are keyed for another place in the service, as '
      'Alford\'s first hymn of 1867, for the Introit, is.', BODY),
     ('On All entries, No. is the hymn\'s number in its book, or the psalm and its verses. Page is the book\'s page: '
      'the hymn\'s, for the lists that cite their hymns by page (Ken, both of Woodd\'s, Heber, Layman, Cotterill, Stretton) and for '
      'Wither\'s songs, Smart\'s hymns, and Romaine\'s and Drummond and Miller\'s psalms; for the Parish-Clerk\'s '
      'Guide\'s, both of the Living Church Annual\'s, Songs of Praise\'s, both of the Books of Common Praise\'s, the Hymnal 1940\'s and the 1662 International Edition\'s, and '
      'for Alford\'s of 1844, the Manual of Psalmody\'s and the Hymnal Companion\'s, the page of the table that gives '
      'the list. The Sarum Hymnal\'s Kalendar is unpaged, and its entries have none; '
      'nor have those of the other books that number their hymns.', BODY),
     ('', BODY),
     ('Days', HEAD),
     ('The days are named as the Book of Common Prayer (1662) names them, where it has them, and run in its order: the Sundays and '
      'holy days from Advent Sunday to the Sunday next before Advent, then the saints\' days from St Andrew, then '
      'the days that are not of the calendar (the state days of the older Prayer Books, the Ember Days, the '
      'dedication of a church, Thanksgiving Day). '
      'Column B of All entries gives each book\'s own heading for the day ("Trinity XXIV", "2nd Christmas", '
      '"Sunday next before Advent"). The last Sunday of the Trinity season ("Last Sunday after Trinity", "Sunday '
      'next before Advent") is one day here, whatever its number in the year.', BODY),
     ('', BODY),
     ('Hymns', HEAD),
     ('One hymn is one line on By day, whatever words a book opens it with. A hymn that translates a Latin or '
      'German hymn that the study follows is named by that hymn\'s first line (Veni creator Spiritus, Vexilla regis '
      'prodeunt); any other by its title in the Lutheran Hymn Index, a concordance of some 6,000 hymns in Lutheran '
      'and other English hymnals; else, where its Latin, Greek or German original is known, by the original\'s first '
      'line (Rerum creator omnium); else by its own first line. "As printed" and "First line as printed" give each '
      'book\'s own words. Two versions of one hymn on one day (Cosin\'s and Tate and Brady\'s Veni Creator at '
      'Whitsun) count once for the list that gives both. The column Original names the Latin, Greek or German that an '
      'English hymn translates, where that is known ("probably" where it is not certain).', BODY),
     ('A few hymns of the same first line are not the same hymn, and some books alter a hymn\'s opening; the '
      'notes say where the transcriber found it so ("printed \'Sing praise to God\'"; "the index\'s first line '
      'has ..."). "The index" in the notes is the Lutheran Hymn Index.', BODY),
     ('', BODY),
     ('Reading the lists', HEAD),
     ('Ken\'s are poems for each Sunday and holy day, devotional verse rather than hymns for singing, and so are '
      'Smart\'s for the fasts and festivals. Wither gives songs for the feasts and saints\' days only, and the '
      'Parish-Clerk\'s Guide psalms for the great feasts and fasts only. The Guide, Romaine and Drummond and Miller '
      'give metrical psalms and no hymns, and Horne mostly psalms: a psalm is named by the first line sung, so two '
      'lists that give different verses of one psalm, or the Old Version and the New, stand as different hymns. '
      'Horne\'s and Rorison\'s are the psalm or hymn before the morning sermon, and Romaine\'s and Drummond and '
      'Miller\'s the two psalms of the morning, whose places in the service their books do not name. Woodford\'s, the Manual of '
      'Psalmody\'s, Toronto\'s and Mercer\'s are the hymns of the morning, the Manual\'s with every hymn of the holy days; Darling\'s '
      'is the one hymn his book would have sung where one is wanted, and Alford\'s of 1867 the Introit. The Hymnal Companion gives '
      'eight hymns for the whole of a Sunday, Common Praise seven it finds appropriate for each '
      'Sunday, and the New Mitre Hymnal, the Church Hymn Book of 1855 and Westminster Abbey four or so; the others one to a few. Lowrie\'s, Douglas\'s, the Book of '
      'Common Praise\'s and the Hymnal 1940\'s are the hymn of one place in the service, chosen by number in their '
      'hymnals, and so are the Sarum Hymnal\'s, the hymn or hymns after the third collect of Morning Prayer, which '
      'its preface says suit the teaching of the Epistle and Gospel and the morning lessons; Songs of Praise marks a hymn for the day\'s Gospel and gives none for the great days.', BODY),
     ('', BODY),
     ('In figures', HEAD),
    ]
    for i, (t, f) in enumerate(text, start=1):
        c = rm.cell(row=i, column=1, value=t)
        c.font, c.alignment = f, Alignment(vertical='top', wrap_text=True)
    figures = [
     ('Entries (a hymn given by a list for a day)', f"=COUNTA('All entries'!A2:A{n + 1})"),
     ('Days', f'=COUNTA(Matrix!A2:A{mx_last})'),
     ('Lists', f'=COUNTA(Lists!A2:A{len(LISTS) + 1})'),
     ('Hymns', f'=SUMPRODUCT(1/COUNTIF({HYMN_COL},{HYMN_COL}))'),
     ('Hymns given for a day by three lists or more (lines in bold on By day)', f"=COUNTIF('By day'!C2:C{by_day_rows + 1},\">=3\")"),
    ]
    start = len(text) + 1
    for k, (label, formula) in enumerate(figures):
        rm.cell(row=start + k, column=1, value=label).font = BODY
        c = rm.cell(row=start + k, column=2, value=formula)
        c.font, c.number_format = BOLD, '#,##0'
    tail = start + len(figures) + 1
    rm.cell(row=tail, column=1, value='Made from hymns.db with hymn_tables/export_anglican_xlsx.py. The figures and '
            'the counts on the sheets are formulas, which Excel computes when it opens the file.').font = BODY

    wb.save(OUT)
    print('wrote', os.path.normpath(OUT))
    print(f'  {n} entries from {len({r["wit"] for r in rows})} lists on {len(days)} days; '
          f'{len({r["hymn"] for r in rows})} hymns; By day {by_day_rows} lines, {three} of them given by three lists or more')

if __name__ == '__main__':
    main()
