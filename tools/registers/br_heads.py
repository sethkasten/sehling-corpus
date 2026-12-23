"""br_heads.py: Brieg 1763's Sunday register: the day headings by draft line (draft.txt), with the OCR put right, and
the database's day for each."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from regpaths import WORK, REPO
HEADS = {2: 'Am 1. Sonnt. des Advents.', 16: 'Am 2. Advent.', 25: 'Am 3. Advent.', 34: 'Am 4. Advent.',
         43: 'Am 1. Weyhn. Feyertage.', 51: 'Am 2. Weyhn. Feyertage.', 59: 'Am 3. Weyhn. Feyertage.',
         66: 'Am Sonnt. nach Weyhnachten.', 73: 'Am Neuen Jahrstage.', 84: 'Am Sonnt. nach dem Neujahr.',
         91: 'Am Feste Epiphaniä.', 101: 'Am 1. Sonnt. nach Epiphaniä.', 109: 'Am 2. Sonnt. nach Epiphaniä.',
         117: 'Am 3. Sonnt. nach Epiphaniä.', 126: 'Am 4. Sonnt. nach Epiphaniä.', 136: 'Am 5. Sonnt. nach Epiphaniä.',
         143: 'Am 6. Sonnt. nach Epiphaniä.', 150: 'Am Sonntage Septuagesimä.', 158: 'Am Sonntage Sexagesimä.',
         169: 'Am Sonntage Esto mihi.', 178: 'Am Sonnt. Invocavit.', 189: 'Am Sonnt. Reminiscere.', 203: 'Am Sonntage Oculi.',
         213: 'Am Sonntage Lätare.', 225: 'Am Sonntage Judica.', 233: 'Am Sonntage Palmarum.', 245: 'Am grünen Donnerstage.',
         256: 'Am Char-Freytage.', 270: 'Am 1. Oster-Feyertage.', 279: 'Am 2. Oster-Feyertage.', 288: 'Am 3. Oster-Feyertage.',
         300: 'Am Sonnt. Quasimodogeniti.', 313: 'Am Sonnt. Misericord. Domini.', 328: 'Am Sonntage Jubilate.',
         342: 'Am Sonntage Cantate.', 354: 'Am Sonntage Rogate.', 367: 'Am Himmelfahrts-Tage.', 381: 'Am Sonntage Exaudi.',
         396: 'Am 1. Pfingst-Feyertage.', 409: 'Am 2. Pfingst-Feyertage.', 424: 'Am 3. Pfingst-Feyertage.',
         437: 'Am Feste Trinitatis.', 453: 'Am 1. Sonnt. nach Trinitatis.', 473: 'Am 2. Sonnt. nach Trinitatis.',
         489: 'Am 3. Sonnt. nach Trinitatis.', 505: 'Am 4. Sonnt. nach Trinitatis.', 523: 'Am 5. Sonnt. nach Trinitatis.',
         538: 'Am 6. Sonnt. nach Trinitatis.', 551: 'Am 7. Sonnt. nach Trinitatis.', 567: 'Am 8. Sonnt. nach Trinitatis.',
         583: 'Am 9. Sonnt. nach Trinitatis.', 601: 'Am 10. Sonnt. nach Trinitatis.', 617: 'Am 11. Sonnt. nach Trinitatis.',
         631: 'Am 12. Sonnt. nach Trinitatis.', 646: 'Am 13. Sonnt. nach Trinitatis.', 663: 'Am 14. Sonnt. nach Trinitatis.',
         686: 'Am 15. Sonnt. nach Trinitatis.', 702: 'Am 16. Sonnt. nach Trinitatis.', 721: 'Am 17. Sonnt. nach Trinitatis.',
         736: 'Am 18. Sonnt. nach Trinitatis.', 749: 'Am 19. Sonnt. nach Trinitatis.', 765: 'Am 20. Sonnt. nach Trinitatis.',
         784: 'Am 21. Sonnt. nach Trinitatis.', 801: 'Am 22. Sonnt. nach Trinitatis.', 815: 'Am 23. Sonnt. nach Trinitatis.',
         828: 'Am 24. Sonnt. nach Trinitatis.', 848: 'Am 25. Sonnt. nach Trinitatis.', 866: 'Am 26. Sonnt. nach Trinitatis.',
         905: 'Am 27. Sonnt. nach Trinitatis.', 880: 'Am Tage St. Andreä.', 891: 'Am Tage St. Thomä.',
         922: 'Am Tage Pauli Bekehrung.', 935: 'Am Tage Mariä Reinigung.', 952: 'Am Tage St. Matthiä.',
         966: 'Am Feste Mariä Verkündigung.', 981: 'Am Tage Philippi und Jacobi.', 996: 'Am Feste Johannis des Täuffers.',
         1009: 'Am Tage St. Petri und Pauli.', 1021: 'Am Feste Mariä Heimsuchung.', 1033: 'Am Tage Mariä Magdalenä.',
         1046: 'Am Tage St. Jacobi.', 1059: 'Am Tage St. Bartholomäi.', 1071: 'Am Tage Joh. Enthauptung.',
         1084: 'Am Tage St. Matthäi.', 1094: 'Am Feste Michaelis.', 1106: 'Am Tage Simonis und Judä.', 1121: 'Bey Braut-Messen.'}
DAYS = ['Advent 1', 'Advent 2', 'Advent 3', 'Advent 4', 'Christmas', 'Christmas (Second Day, 26 Dec)',
        'Christmas (Third Day, 27 Dec)', 'Sunday after Christmas', 'New Year (Circumcision)', 'Sunday after New Year', 'Epiphany',
        'Epiphany 1', 'Epiphany 2', 'Epiphany 3', 'Epiphany 4', 'Epiphany 5', 'Epiphany 6', 'Septuagesima', 'Sexagesima',
        'Quinquagesima (Estomihi)', 'Lent 1 (Invocavit)', 'Lent 2 (Reminiscere)', 'Lent 3 (Oculi)', 'Lent 4 (Laetare)',
        'Lent 5 (Judica)', 'Palm Sunday', 'Maundy Thursday', 'Good Friday', 'Easter', 'Easter Monday', 'Easter Tuesday',
        'Easter 1 (Quasimodogeniti)', 'Easter 2 (Misericordias Domini)', 'Easter 3 (Jubilate)', 'Easter 4 (Cantate)',
        'Easter 5 (Rogate)', 'Ascension', 'Sunday after Ascension (Exaudi)', 'Pentecost', 'Pentecost Monday', 'Pentecost Tuesday',
        'Trinity Sunday'] + [f'Trinity {k}' for k in range(1, 28)] + [
        'St Andrew (30 Nov)', 'St Thomas (21 Dec)', 'Conversion of St Paul (25 Jan)', 'Purification of Mary (2 Feb)',
        'St Matthias (24 Feb)', 'Annunciation (25 March)', 'SS Philip and James (1 May)', 'St John the Baptist (24 June)',
        'St Peter and St Paul (29 June)', 'Visitation of Mary (2 July)', 'St Mary Magdalene (22 July)', 'St James (25 July)',
        'St Bartholomew (24 Aug)', 'Beheading of St John the Baptist (29 Aug)', 'St Matthew (21 Sept)', 'St Michael (29 Sept)',
        'SS Simon and Jude (28 Oct)', 'Wedding']
# the register's order: Trinity 27 stands after the two Advent-season apostles' days on its page
_seq = [n for n in sorted(HEADS) if n not in (880, 891, 905)]
_seq = _seq[:_seq.index(866) + 1] + [905, 880, 891] + _seq[_seq.index(866) + 1:]
DAYMAP = {HEADS[n]: d for n, d in zip(_seq, DAYS)}
assert len(DAYMAP) == len(HEADS) == len(DAYS), (len(DAYMAP), len(HEADS), len(DAYS))
