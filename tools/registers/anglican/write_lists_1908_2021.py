# -*- coding: utf-8 -*-
"""Writes hymn_tables/<list>.csv for the Book of Common Praise of 1908, the Living Church Annual of 1914 and the hymn
index to the 1662 Prayer Book, International Edition, from the drafts beside it (rows.py), with the naming rules and
the tables of write_lists_1829_1883.py; names of these books' own hymns stand below.

    python3.13 write_lists_1908_2021.py"""
import write_lists_1829_1883 as W
from write_lists_1829_1883 import k1, key, C, P, L, GR

# the hymn whose row of the Lutheran Hymn Index has another title, or whose line the book cuts short
W.IX.update(k1({'Behold the Lamb of God':('TLH 165',C),'Praise the Lord! ye heavens':('ELH 64',C),'Lift up your heads':('SBH 308',C),'O Strength and Stay upholding all':('SBH 219',C),
 'Hail! Festal day (Easter)':('LSB 489',C),'Beneath the Cross of Jesus':('LBW 107',C),"The Lord's my Shepherd, I'll not want":('LSB 710',C),
 'Holy, Holy, Holy, Lord God of hosts':('SBH 135',C),'Holy, Holy, Holy, Lord':('SBH 135',C),'Hail, gladdening Light, of His pure glory poured':('LSB 888',C),
 "O Brightness of the immortal Father's face":('LSB 888',C),'Glory to Thee, Who safe hast kept':('LSB 868',C),'Now that the sun is gleaming bright':('LSB 870',C),
 'Blest Creator of the light':('LH 9',C),'O kind Creator, bow thine ear':('LH 34',C),"How vain the cruel Herod's fear":('LSB 399',C),
 "The Lamb's high banquet called to share":('LSB 633',C),'O what the joy and the glory must be':('LSB 675',C),
 'O sacred head, surrounded':('LSB 449',C),'O sacred head, sore wounded':('LSB 449',C),'Commit thou all thy ways':('LSB 754',C),
 'Saviour, blessed Saviour, listen whilst':('SBH 425',C),'Ancient of days, Who sittest throned':('SBH 137',C),
 'Rise, crowned with light':('TLH 503',C),'Lord, Who throughout these forty days':('LSB 418',C),'Angels, roll the rock away':('CHL 160',C),
 'Alleluia! Alleluia! Hearts and voices':('LSB 477',C),'How wondrous and great':('CBUELC 306a',C),'A tower of strength our God doth stand':('LSB 656',C),
 'Ye servants of the Lord, Each in your office wait':('TLHy 429',C),'"Sleepers, wake!" a voice astounds us':('LSB 516',C)}))
# English hymns with no row, by the Latin or Greek they translate (the 1908 book names most of them)
W.OR.update(k1({'By precepts taught of ages past':('Ex more docti mystico',L,''),'Lo! now is our accepted day':('Ecce tempus idoneum',L,''),
 'O sinner, lift the eye of faith':('Attolle paulum lumina',L,''),'O Lord most high, eternal King':('Aeterne rex altissime',L,''),
 'Joy! because the circling year':('Beata nobis gaudia',L,'Beata nobis gaudia'),'Giver of the perfect gift':('Summi largitor praemii',L,''),
 'All ye who seek for sure relief':('Quicumque certum quaeritis',L,''),'Jesu, grant me this, I pray':('Dignare me, O Jesu, rogo te',L,''),
 'O heavenly Jerusalem':('Coelestis O Jerusalem',L,''),"Soldiers, who are Christ's below":('Pugnate, Christi milites',L,''),
 'Disposer Supreme':('Supreme, quales, Arbiter',L,''),'Those eternal bowers man hath never trod':('Τὰς ἕδρας τὰς αἰωνίας',GR,''),
 'Let our choir new anthems raise':('Τῶν ἱερῶν ἀθλοφόρων',GR,'')}))
W.UNSURE.update(key(l) for l in ('Jesu, grant me this, I pray',))
# the same text under another spelling: line -> the name it takes
W.NA.update(k1({'Be Thou my Guardian and my Guide':'Be Thou our Guardian and our Guide','When wounded sore the stricken heart':'When, wounded sore, the stricken soul',
 'Lord, not despairingly':'No, not despairingly come I to Thee',"Come to our poor nature's night":"Come to our dark nature's night",
 'How bright these glorious spirits':'How bright these glorious spirits shine','There were ninety and nine that safely lay':'There were ninety and nine',
 'O praise ye the Lord':'O praise ye the Lord! Prepare your glad voice',"Heal us, Emmanuel, hear our pray'r":'Heal us, Emmanuel! hear our prayer',
 'Glory to Thee, O Lord, Who from this world of sin':'Glory to thee, O Lord'}))
# three litanies that open alike
W.BY.clear()
W.BY.update({('praise08',n):('name',f'God the Father, God the Son (Litany {t})') for n,t in (('784','for Advent'),('785','of the Incarnate Word'),('788','of the Passion'))})
NEW={'praise08':'Book_of_Common_Praise_1908.csv','annual14':'Living_Church_Annual_1914.csv','bcp1662':'BCP_1662_International_Index.csv'}
if __name__=='__main__': W.run(NEW, tables=False)
