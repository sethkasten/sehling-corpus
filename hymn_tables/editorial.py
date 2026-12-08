# -*- coding: utf-8 -*-
"""Editorial assignments of a chief hymn to days the old witnesses leave open.

For these days the sources in hymns.db give too little evidence to choose a hymn:
no hymn has three old witnesses, or, on Quinquagesima, the witnesses are divided and
no hymn has a quarter of them, and the hymn assigned is the one with the most.  The
hymns below are assigned by the editor of the corpus.  They are not prescriptions:
merge_sources.py stores them in their own table, `editorial_assignments`, and they
never enter `hymn_prescriptions` or any witness count.  (occasion, canonical title, note)

Since Vopelius's Leipzig Kirchen-Ordnung (1682) is counted, Quinquagesima and Quasimodogeniti have a hymn
of their own witnesses (Durch Adams Fall, 5 of 18; Christ lag in Todesbanden, 3 of 8), which Appendix 8.A
shows instead of the assignment; their assignments are kept for the Compare by day sheet.
"""
EDITORIAL = [
 ('Quinquagesima (Estomihi)', 'Durch Adams Fall ist ganz verderbt',
  "the old witnesses are divided and no hymn has a quarter of them; this one has the most"),
 ('Easter 1 (Quasimodogeniti)', 'O filii et filiae',
  "Jean Tisserand's Easter hymn (English: O Sons and Daughters of the King / Ye Sons and Daughters of the King)"),
 ('Easter Monday', 'Ach bleib bei uns, Herr Jesu Christ', None),
 ('Easter Monday', 'Christ ist erstanden', None),
 ('Pentecost Monday', 'Komm, Heiliger Geist, Herre Gott', None),
]
