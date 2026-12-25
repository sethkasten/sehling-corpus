# -*- coding: utf-8 -*-
"""Editorial assignments of a chief hymn to days the old witnesses leave open.

For these days the lists made before 1623, which Appendix 8.A of the book counts, give too little evidence to choose
a hymn: no hymn has three lists, or, on Quinquagesima, the lists are divided and no hymn has a quarter of them, and
the hymn assigned is one of the two with the most.  The
hymns below are assigned by the editor of the corpus.  They are not prescriptions:
merge_sources.py stores them in their own table, `editorial_assignments`, and they
never enter `hymn_prescriptions` or any witness count.  (occasion, canonical title, note)

Quasimodogeniti's assignment, O filii et filiae, was withdrawn: Christ ist erstanden and Christ lag in Todesbanden have
three lists each.
"""
EDITORIAL = [
 ('Quinquagesima (Estomihi)', 'Durch Adams Fall ist ganz verderbt',
  "the lists before 1623 are divided and no hymn has a quarter of them; none has more than this one"),
 ('Easter Monday', 'Ach bleib bei uns, Herr Jesu Christ', None),
 ('Easter Monday', 'Christ ist erstanden', None),
 ('Pentecost Monday', 'Komm, Heiliger Geist, Herre Gott', None),
]
