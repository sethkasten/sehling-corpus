# -*- coding: utf-8 -*-
"""Editorial assignments of a chief hymn to days the old witnesses leave open.

For these days the German lists made before 1623, which Appendix 8.A of the book counts, give too little evidence to choose
a hymn: no hymn has three lists, or, on Quinquagesima, the lists are divided and no hymn has a quarter of them, and
the hymn assigned is one of the two with the most.  On the Sundays after Christmas and New Year, Maundy Thursday and
St Mary Magdalene's day the hymn assigned has two lists, the most that any hymn has there.  The
hymns below are assigned by the editor of the corpus.  They are not prescriptions:
merge_sources.py stores them in their own table, `editorial_assignments`, and they
never enter `hymn_prescriptions` or any witness count.  (occasion, canonical title, note)

Quasimodogeniti's assignment, O filii et filiae, was withdrawn: Christ lag in Todesbanden has three lists.
"""
EDITORIAL = [
 ('Sunday after Christmas', 'Gelobet seist du, Jesu Christ',
  "no hymn has three of the German lists before 1623; this one and Hilf Gott, wie geht das immer zu have two each, and both of this one's give it as the chief hymn"),
 ('Sunday after New Year', 'Gelobet seist du, Jesu Christ',
  "no hymn has three of the German lists before 1623; this one and Danksagen wir alle Gott have two each"),
 ('Quinquagesima (Estomihi)', 'Durch Adams Fall ist ganz verderbt',
  "the German lists before 1623 are divided and no hymn has a quarter of them; none has more than this one"),
 ('Maundy Thursday', 'Jesus Christus, unser Heiland',
  "no hymn has three of the German lists before 1623; this one has the most, two, both as the chief hymn"),
 ('Easter Monday', 'Ach bleib bei uns, Herr Jesu Christ', None),
 ('Easter Monday', 'Christ ist erstanden', None),
 ('Pentecost Monday', 'Komm, Heiliger Geist, Herre Gott', None),
 ('St Mary Magdalene (22 July)', 'Allein zu dir, Herr Jesu Christ',
  "no hymn has three of the German lists before 1623; this one and Erbarm dich mein, o Herre Gott have two each"),
]
