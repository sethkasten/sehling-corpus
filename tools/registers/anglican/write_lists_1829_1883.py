# -*- coding: utf-8 -*-
"""Write the CSVs of the twelve Anglican books of 1829-1883 into hymn_tables/, each hymn named as write_lists.py
names those of 1709-1860: by the row of the Lutheran Hymn Index that has its first line, corrected by the tables
below; else by its Latin, Greek or German original; else, where the lists print one text in several ways, by one
spelling of them (named_as). The tables were settled by reading the texts in the books; the originals are those that
Green and the Westminster Abbey Hymn-Book name over or under their hymns, or that Julian's Dictionary of Hymnology
gives for the translation. A line in them stands for every spelling of it (names.key).

    python3.13 tools/registers/anglican/write_lists_1829_1883.py
"""
import collections, csv
from names import R, idx, key, ref as index_ref
import rows, index_rows, index_titles, merge_anglican as M
from export_xlsx import norm
NEW={'cotterill':'Cotterill_1829_Psalms_and_Hymns.csv','alford44':'Alford_1844_Psalms_and_Hymns.csv',
 'woodford':'Woodford_1855_Hymns.csv','churchhymnbook':'Church_Hymn_Book_1855.csv','darling':'Darling_1860_Hymns.csv',
 'manual':'Manual_of_Psalmody_1861.csv','toronto':'Toronto_1863_Church_Hymn_Book.csv','mercer':'Mercer_1864_Church_Psalter.csv',
 'green':'Green_1865_Church_Hymns.csv','alford67':'Alford_1867_Year_of_Praise.csv','companion':'Hymnal_Companion_1877.csv',
 'abbey':'Westminster_Abbey_Hymn_Book_1883.csv'}
DB, K = idx()
C,P='certain','probable'
k1=lambda d:{key(a):b for a,b in d.items()}
# index row by hand: the first line is the row's but for a word or two (probable), or the same text (certain)
IX=k1({"Christ the Lord is risen to-day":('LSB 469',C),"Christ our Lord is risen to day":('LSB 469',P),'Hail! holy, holy, holy Lord':('CBUELC 259',C),
 'The world is very evil':('LSB 513',C),'Arm of the Lord! awake, awake':('TBW07 269',C),'Ye servants of God':('LBW 252',C),
 'Jerusalem, Jerusalem, Name ever dear to me':('LSB 673',P),'Whom have we. Lord, in heaven':('CHL 576',C),
 'The strain upraise of joy and praise':('CBUELC 19a',C),'God, that madest earth and heaven, Darkness and light':('LSB 877',C),
 'God, who madest earth and heaven, Father, Son, and Holy Ghost':('TLH 549',C),'Ye servants of the Lord, Each in his office wait':('TLHy 429',C),
 'Thou, who camest from above, Bringing light':('CBUELC 243',P),'For all the saints, who from their labours rest':('LSB 677',C),
 'Thou knowest, Lord, the weariness and sorrow':('TLHy 556',C),'O Lord of health and life, what tongue can tell':('TLHy 235',C),
 'Hallelujah! Hallelujah! hearts to Heaven and voices raise':('LSB 477',C),
 'Hark! the sound of holy voices, chanting at the crystal sea':('TLH 471',C),'See the vineyard lately planted':('CBUELC 271',P),
 'Jesus! Refuge of the soul':('TLH 345',P),'Jesu! Lover of our souls':('TLH 345',P),"When marshall'd on the heavenly plain":('TBW67 76',P),
 'Return, my wandering heart, return':('CHL 336',P),'O Zion! when we think on Thee':('TBW67 117',P),'My great Redeemer, and my Lord':('CBUELC 150',P),
 'When we survey the wondrous cross':('LSB 425',P),'Father! to Thee our souls we lift':('CBUELC 415',P),'Christians, awake':('TLH 84',C),
 'Turn not, O Lord, thy face from me':('CBUELC 357',P),'O Lord, turn not from us Thy face':('TLHy 470',P),
 'Have mercy, Lord; O Lord, forgive':('CBUELC 355',P),'In Thee I put my stedfast trust':('TBW67 329',C),'How honourable is the place':('TBW67 115',P),
 'Where the angelic hosts adore Thee':('THOS 318',P),'In duty and in suffering too':('CBUELC 152',P),'To Thy temple we repair':('LSB 981',P),
 'O God how endless is Thy love!':('CHL 398',P),"I'm not ashamed to own the Lord":('CSB 180',P),'Thou Refuge of my weary soul':('ELHB 502',P),
 'While shepherds watched their flock by night':('TLH 109',C),'O Christ, whose glory fills the skies':('LSB 873',P),
 'Teach us, our God and King':('SBH 451a',P),'My God, whatever of earthly bliss':('TLHy 473',P),'Nearer, my God, nearer to thee':('TLH 533',P),
 "See, from Sion's hallowed mountain":('TBW67 121',P),'The Son of man goes forth to war':('LSB 661',P),'Hail the day that sees him go':('TLH 213',P),
 'Day of wrath, day of mourning':('TLH 607',C),'Think, kind Jesu, my salvation':('TLH 607',C),'Thy presence, gracious Lord, afford':('ELHB 4',P),
 'Author of good, to Thee I turn':('CBUELC 414',P),'Blessed be Thy love, good Lord':('ELHB 388',P),'How happy is the man that hears':('CBUELC 377',P),
 'O happy day, when first was poured':('TLH 115',P),'As the winged arrow flies':('TLH 113',C),'Behold, where in a mortal frame':('CBUELC 151',P),
 'Jerusalem, our happy home':('LSB 673',P),'That Easter-tide with joy was bright':('LW 147',P),"Jesu, our hope, our heart's desire":('LSB 553',P),
 'Come, Holy Ghost, Who ever One':('LH 6',P),'Guide us, O Thou great Redeemer':('LSB 918',P),"Christ lay awhile in Death's strong bands":('LSB 458',C),
 'It was a strange and dreadful strife':('LSB 458',C),'Come, Holy Ghost, Lord God, fulfil':('LSB 497',C),'Jesus, my chief pleasure':('LSB 743',C),
 'From depths of woe I raise to thee':('LSB 607',C),'Thrice blessed are the pure in heart':('SBH 394',P),'O Christ, who art both Light and Day':('LSB 882',P),'O Christ who art the Light and Day':('LSB 882',C),
 'Much in sorrow, oft in woe':('ELHB 500',P),'The Lord is king! lift up your voice':('ALH 144',P),'Son of Man, to Thee we cry':('CBUELC 232',P),
 'Songs of praise the angels sung':('TLH 35',C),"Did Christ o'er sinners weep":('TBW67 82',P),'O quickly come, dread Judge of all':('TBW07 526',P),
 'Rest of the weary':('CBUELC 186',C),'Spirit divine, attend our prayers':('TBW67 108',C),'Forward be our watchword':('SBH 565',C),
 'Joy fills our inmost heart to-day':('CSB 534',C),'O sacred Head, once wounded':('LSB 449',P),'Blest day of God, how calm, how bright':('CBUELC 35',P),
 "Lord, how joyful 'tis to see":('TLHy 412',P),'For thee, O better country':('TLH 614',P),"Prayer is the Christian's vital breath":('TLH 454',P),
 'Souls of men, why will ye scatter':('LBW 290',P),'Hail the heaven-born Prince of Peace':('LSB 380',C),
 # translations of a hymn that the index has in another translation
 'Wake! a voice is sounding nigh':('LSB 345',C),'O Word Eternal! who wast God':('TL 312a',C),"Thou who didst leave Thy Father's breast":('TL 312a',C),
 'Maker of the starry sphere':('ELH 108',C),'To hail thine Advent, Lord, we lift':('LSB 331',C),'Draw nigh, draw nigh, Emmanuel':('LSB 357',C),
 'Be present, ye faithful':('LSB 379',C),'Assemble, ye faithful':('LSB 379',C),'Hail, ye flowers of martyrdom':('LSB 969',C),
 "Bethlehem! earth's noblest cities":('LW 76',C),'Bethlehem! of noblest cities':('LW 76',C),"'Tis for conquering kings to gain":('SBH 509',C),
 'O Christ, Redeemer of our race':('TL 170',C),'Christ! Redeemer of our race':('TL 170',C),'O Christ, the Light of heavenly day':('LSB 839',C),
 'With fast and prayer for sinful man':('LH 32',C),'Glory and praise to Thee, Redeemer blest':('LSB 442',C),'Now glory, praise, and honour be':('LSB 442',C),
 'The royal banner is unfurled':('LSB 455',C),'By the Cross, sad vigil keeping':('LBW 110',C),'Ah Head! so pierced and wounded':('LSB 449',C),
 'Let us now, our voices raising':('CBUELC 175',P),'The Supper of the Lamb to share':('LSB 633',C),'Hallelujah! Hallelujah! Finished is the battle now':('LSB 464',C),
 "'Tis the Day of Resurrection":('LSB 478',C),'Christ, the Rock on which I build':('LSB 741',C),'Jesus lives! henceforth is death':('TLHy 331',P),
 'Jesu! Lord of heavenly grace':('LSB 553',P),'Holy Ghost! the Comforter':('TLHy 378',P),'God eternal, Lord of all':('LW 8',P),'We praise, we worship Thee, O God':('LW 8',P),
 'O Christ, the leader of that war-worn host':('LSB 659',C),'A tower of strength is God our Lord':('LSB 656',C),'A stronghold sure our God remains':('LSB 656',C),
 'Jesu! guide our way':('LSB 718',C),'The mighty gates of earth unbar':('LSB 340',C),'The Eternal Spirit\'s gifts':('LH 85',C),
 'O God, of all the strength and stay':('LH 8',C),'Almighty God, Thy throne above':('LH 8',C),'God, the Lord of place and time':('LH 7',C),
 'Creator of the light supreme':('LH 9',C),'Maker of all things, God most High':('LH 21',C),"Thou, the Father's Image blest":('LSB 874',C),
 'Ere the waning light decay':('LSB 889',C),'The star of morn now wakes from sleep':('LSB 870',C),
 'O Jesu, Light of all below':('LSB 554',P),'O Jesu, Lord of light and grace':('ELH 487',P),'Jerusalem the heavenly':('CBUELC 588',P),'Christ to my heart true joy can give':('ELHB 503',P)})
# lines whose index row, or whose namesake in another list, is another text; the name that keeps them apart
NO=k1({'God is our refuge and our strength':"God is our refuge and our strength, When trouble's hour is near",
 'The heavens declare thy glory':'The heavens declare thy glory, The firmament thy power','Jerusalem! Jerusalem!':'Jerusalem, Jerusalem! enthroned once on high',
 'Jerusalem! Jerusalem! Enthroned once on high':'Jerusalem, Jerusalem! enthroned once on high','Oh! bless the Lord, my soul':'O bless the Lord, my soul, His grace to thee proclaim',
 'Glory to God on high':'Glory to God on high, Father of earth and sky','Father, Son, and Holy Ghost':'Father, Son, and Holy Ghost, One in Three, and Three in One',
 'Come, Father, Son, and Holy Ghost':'Come, Father, Son, and Holy Ghost, One God in Persons Three','The day is past and gone':'The day is past and gone, Great God, we bow to Thee',
 'Behold the Lamb of God':'Behold the Lamb of God! Behold, believe, and live','Behold the Lamb of God! Behold, believe, and live':'Behold the Lamb of God! Behold, believe, and live',
 'God of eternal love':'God of eternal love, Our Father and our Friend','Jesus! Shepherd of the sheep':'Jesus! Shepherd of the sheep, Powerful is thine arm to keep'})
# the original: line -> (title, language[, the lexicon's hymn, where the index has no row])
L,G,GR='Latin','German','Greek'
OR=k1({'Wake! a voice is sounding nigh':('Vox clara ecce intonat',L),'O Word Eternal! who wast God':('Verbum supernum prodiens, a Patre olim exiens',L),
 "Thou who didst leave Thy Father's breast":('Verbum supernum prodiens, e Patris aeterni sinu',L),'Maker of the starry sphere':('Conditor alme siderum',L),
 'To hail thine Advent, Lord, we lift':('Instantis adventum Dei',L),'Draw nigh, draw nigh, Emmanuel':('Veni, veni, Emmanuel',L),
 'Be present, ye faithful':('Adeste fideles',L),'Assemble, ye faithful':('Adeste fideles',L),'Hail, ye flowers of martyrdom':('Salvete, flores martyrum',L),
 "Bethlehem! earth's noblest cities":('O sola magnarum urbium',L),'Bethlehem! of noblest cities':('O sola magnarum urbium',L),
 "'Tis for conquering kings to gain":('Victis sibi cognomina',L),'O Christ, Redeemer of our race':('Christe, Redemptor omnium, ex Patre',L),
 'Christ! Redeemer of our race':('Christe, Redemptor omnium, ex Patre',L),'O Christ, the Light of heavenly day':('O Jesu Christe, wahres Licht',G),
 'With fast and prayer for sinful man':('Ex more docti mystico',L),'Glory and praise to Thee, Redeemer blest':('Gloria, laus et honor',L),
 'Now glory, praise, and honour be':('Gloria, laus et honor',L),'The royal banner is unfurled':('Vexilla regis prodeunt',L),
 'By the Cross, sad vigil keeping':('Stabat mater dolorosa',L),'Ah Head! so pierced and wounded':('O Haupt voll Blut und Wunden',G),
 'Let us now, our voices raising':('Prome vocem, mens, canoram',L),'The Supper of the Lamb to share':('Ad coenam Agni providi',L),
 'Hallelujah! Hallelujah! Finished is the battle now':('Finita iam sunt praelia',L),"'Tis the Day of Resurrection":('Ἀναστάσεως ἡμέρα',GR),
 'Christ, the Rock on which I build':('Jesus, meine Zuversicht',G),'Jesus lives! henceforth is death':('Jesus lebt, mit ihm auch ich',G),
 'Jesu! Lord of heavenly grace':('Jesu, nostra redemptio',L),"Jesu, our hope, our heart's desire":('Jesu, nostra redemptio',L),
 'Holy Ghost! the Comforter':('Veni, Sancte Spiritus',L),'God eternal, Lord of all':('Te Deum laudamus',L),'We praise, we worship Thee, O God':('Te Deum laudamus',L),
 'O Christ, the leader of that war-worn host':('Christe, du Beistand deiner Kreuzgemeine',G),'A tower of strength is God our Lord':('Ein feste Burg ist unser Gott',G),
 'A stronghold sure our God remains':('Ein feste Burg ist unser Gott',G),'Jesu! guide our way':('Jesu, geh voran',G),
 'The mighty gates of earth unbar':('Macht hoch die Tür, die Tor macht weit',G),"The Eternal Spirit's gifts":('Aeterna Christi munera',L),
 'O God, of all the strength and stay':('Rerum Deus tenax vigor',L),'Almighty God, Thy throne above':('Rerum Deus tenax vigor',L),
 'God, the Lord of place and time':('Rector potens, verax Deus',L),'Creator of the light supreme':('Lucis Creator optime',L),
 'Maker of all things, God most High':('Deus Creator omnium',L),"Thou, the Father's Image blest":('Splendor paternae gloriae',L),
 'O Jesu, Lord of light and grace':('Splendor paternae gloriae',L),'Ere the waning light decay':('Te lucis ante terminum',L),
 'The star of morn now wakes from sleep':('Jam lucis orto sidere',L),'O Jesu, Light of all below':('Jesu, Rex admirabilis',L),
 'Come, Holy Ghost, Who ever One':('Nunc sancte nobis Spiritus',L),'That Easter-tide with joy was bright':('Claro paschali gaudio',L),
 'O Christ, who art both Light and Day':('Christe, qui lux es et dies',L),'From depths of woe I raise to thee':('Aus tiefer Not schrei ich zu dir',G),
 "Christ lay awhile in Death's strong bands":('Christ lag in Todesbanden',G),'It was a strange and dreadful strife':('Christ lag in Todesbanden',G),
 'Come, Holy Ghost, Lord God, fulfil':('Komm, Heiliger Geist, Herre Gott',G),'Jesus, my chief pleasure':('Jesu, meine Freude',G),
 'God, who madest earth and heaven, Father, Son, and Holy Ghost':('Gott des Himmels und der Erden',G),'O sacred Head, once wounded':('O Haupt voll Blut und Wunden',G),
 'Day of wrath, day of mourning':('Dies irae, dies illa',L),'Think, kind Jesu, my salvation':('Dies irae, dies illa',L),
 'The strain upraise of joy and praise':('Cantemus cuncti melodum',L),"Lord, how joyful 'tis to see":('O quam juvat fratres',L),
 'Jerusalem the heavenly':('Urbs Sion inclita',L),'Christ to my heart true joy can give':('Ach Gott, wie manches Herzeleid',G),
 # no index row of their own
 'Day of wrath! that awful day':('Dies irae, dies illa',L,''),'Day of anger, that dread day':('Dies irae, dies illa',L,''),
 'When the Lord on that dread day':('Dies irae, dies illa',L,''),'Thou didst toil my soul to gain':('Dies irae, dies illa',L,''),
 'That great day of wrath and terror':('Apparebit repentina dies magna Domini',L,''),
 'Lo! from the desert homes':('Nunc suis tandem novus e latebris',L,''),'God from on high hath heard':('Jam desinant suspiria',L,''),
 'The Word, who dwelt above the skies':('Verbum quod ante saecula',L,''),'First of Martyrs, he whose name':('O qui tuo, dux martyrum',L,''),
 "Expelled by tyrant's harsh command":('Jussu tyranni pro fide',L,''),'The Hymn for infant martyrs raise':('Hymnum canentes martyrum',L,''),
 'Why, cruel Herod, rage and fear':('Crudelis Herodes',L,'Hostis Herodes impie'),'Why, cruel Herod, quake with fear':('Crudelis Herodes',L,'Hostis Herodes impie'),
 'Harp, awake, tell out the story':('Epiphaniam Domino canamus gloriosam',L,''),
 'O Jesu! Creator of the world':('Auctor Beate saeculi',L,''),'Jesu, Creator of the world':('Auctor Beate saeculi',L,''),
 'In stature grows the heavenly child':('Divine crescebas puer',L,''),
 'The heavenly Child in stature grows':('Divine crescebas puer',L,''),'Creator of the world, to Thee':('Te, laeta Mundi Conditor',L,''),
 'O Lord, in perfect bliss above':('Rebus creatis nil egens',L,''),'How blest were they who walked in love':('Vos ante Christi tempora',L,''),
 'O ye who followed Christ in love':('Vos ante Christi tempora',L,''),'The solemn season calls us now':('Solemne nos jejunii',L,''),
 'Gracious Father, bend Thine ear':('Audi benigne conditor',L,'Audi benigne conditor'),
 'Forth goes the standard of our King':('Vexilla regis prodeunt',L,'Vexilla regis prodeunt'),
 'King of angels! Lord of grace':('Rex angelorum praepotens',L,''),'Weep, holy Angels, lo! your God':('Lugete, pacis angeli',L,''),
 "Sion's Daughter, weep no more":('Venit e caelo Mediator alto',L,''),'Overwhelmed in depths of woe':('Saevo dolorum turbine',L,''),
 'The Spoiler fierce is lying low':('Pastore percusso minas',L,''),'In our Lord\'s atoning grief':('In passione Domini',L,''),
 "Thou, sore oppress'd":('Nun gingst auch du',G,''),
 'Christ is become our Paschal Lamb':('Jam Pascha nostrum Christus est',L,''),'Now Christ our passover is slain':('Jam Pascha nostrum Christus est',L,''),
 "O Thou the heaven's eternal King":('Rex sempiterne caelitum',L,''),'King Eternal! Lord of grace':('Rex aeterne Domine',L,''),
 'Come, and let us drink of that New River':('Δεῦτε πόμα πίωμεν',GR,''),
 'O Thou eternal King most High':('Aeterne rex altissime',L,''),'O Christ, above all glory seated':('Aeterne rex altissime',L,''),
 'Thou, Christ! Thy work hast done':('Opus peregisti tuum',L,''),'O Saviour, who for man hast trod':('Opus peregisti tuum',L,''),
 'Redeemer! now thy work is done':('Opus peregisti tuum',L,''),'O Thou, gone up our Harbinger':('Nobis Olympo redditus',L,''),
 'O Christ who hast prepared a place':('Nobis Olympo redditus',L,''),'O Christ, Who dost prepare a place':('Nobis Olympo redditus',L,''),
 'Come, Heavenly Spirit, come':('Veni, superne Spiritus',L,''),
 'Come, Holy Ghost, eternal God':('Veni, Creator Spiritus',L,'Veni creator Spiritus'),'O Holy Ghost, into our minds':('Veni, Creator Spiritus',L,'Veni creator Spiritus'),
 'Creator Spirit, Power divine':('Veni, Creator Spiritus',L,'Veni creator Spiritus'),
 'Holy Spirit, come, we pray':('Veni, Sancte Spiritus',L,'Veni sancte Spiritus'),'Come, Holy Spirit, from above':('Veni, Sancte Spiritus',L,'Veni sancte Spiritus'),
 'O Thou Almighty source of love':('Summae Parens clementiae',L,''),'Almighty God, whose love displayed':('Summae Parens clementiae',L,''),
 'Parent of all, whose love displayed':('Summae Parens clementiae',L,''),'Thrice Holy God of wondrous might':('Ter sancte, ter potens Deus',L,''),
 'Most high and holy Trinity':('Hochheilige Dreifaltigkeit',G,''),'Father of all, to Thee we raise':('Te Deum Patrem colimus',L,''),
 'Almighty Father, just and good':('Te Deum Patrem colimus',L,''),'O God of our salvation, Lord':('O fortis, o clemens Deus',L,''),
 'This is the day the light was made':('Die dierum principe',L,''),"As now the sun's declining rays":('Labente jam solis rota',L,''),
 'O Thou, who hid from mortal sight':('O luce quae tua lates',L,''),'Jesu, Thy mercies are untold':('Amor Jesu dulcissimus',L,''),
 'All ye who seek a calm relief':('Quicumque certum quaeritis',L,''),"Thou that art the Father's word":('Ave Jesu Christe, Verbum Patris',L,''),
 'The year is gone beyond recall':('Lapsus est annus',L,''),'Sion! ope thy hallowed gates':('Templi sacratas pande',L,''),
 'Let all on earth with songs rejoice':('Exultet orbis gaudiis',L,''),'Behold! the messengers of Christ':('Christi perennes nuntii',L,''),
 'Those whom one glory crowns above':('Coelo quos eadem gloria consecrat',L,''),'Jerusalem! blest city':('Coelestis O Jerusalem',L,''),
 'Jerusalem, the holy':('Coelestis O Jerusalem',L,''),'Word of God above':('Patris aeterni',L,''),'Those eternal bowers':('Τὰς ἕδρας τὰς αἰωνίας',GR,''),
 'Source of good, whose power controls':('Brunnquell aller Güter',G,''),
 'Steep and thorny is the way':('Steil und dornicht ist der Pfad',G,''),'Thou Lamb of God, thou Prince of Peace':('Stilles Lamm und Friedefürst',G,''),
 'Holy Lamb! who Thee receive':('Du heiliges Kind',G,''),
 "O ye, your Saviour's name who bear":('Ihr, die ihr euch von Christo nennt',G,''),
 'Come, Saviour, Jesus, from above':('Venez, Jésus, mon salutaire','French','')})
# originals that rest on the text alone, or on another form of the translation in Julian
UNSURE={key(l) for l in ('O Thou, gone up our Harbinger','O Thou Almighty source of love','Behold! the messengers of Christ','All ye who seek a calm relief',
 'Now Christ our passover is slain')}
# the same text under another spelling: line -> the name it takes
NA=k1({"Weep, weep not o'er thy children's tomb":"Oh weep not o'er thy children's tomb",'Awake, O sword, the Father cried':'"Awake, O sword," the Father cries',
 'Lord! whose grace, in power excelling':'Lord! whose love, in power excelling','While sinners utter boasting words':'When sinners utter boasting words',
 'Ye sons of men, prepare the plough':'Ye sons of earth, prepare the plough','Though wicked men grow rich and great':'Though wicked men grow rich or great',
 'Lord, dost Thou say, ask what Thou wilt':'And dost thou say, Ask what thou wilt',"Who place on Sion's God their trust":"Who place in Sion's God their trust",
 'From Egypt lately come':"From Egypt's bondage come",'Eternal Spirit! Source of truth':'Eternal Spirit, God of truth',"Thou! who gav'st Thy servant grace":"Oh God, who gav'st thy servant grace",
 'O Lord of earth, of air, and sea':'Oh King of earth and air and sea!','Oh what unbounded zeal and love':'See what unbounded zeal and love',
 'Be Thou our guardian, Thou our guide':'Be Thou our Guardian and our Guide','Come, Saviour, long expected':'Come, O Saviour, long expected',
 'Come, Thou Saviour long-expected':'Come, O Saviour, long expected','O God of my salvation, hear':'God of my salvation, hear','O the bitter shame and sorrow':'O that the bitter shame and sorrow',
 'Fierce raged the storm of wind':'Fierce was the storm of wind','How shall a contrite spirit pray':'How shall a contrite sinner pray',
 'Heal me, my Saviour, heal':'Heal me, O my Saviour, heal','Lord, how little do we know':'O Lord, how little do we know',
 'He is gone, a cloud of light':'He is gone—beyond the skies','He is gone, and we remain':'He is gone—beyond the skies',
 'My blessed Saviour, is thy love':'O blessed Saviour, is Thy love','Sing to the Lord a new-made song':'Sing to the Lord a new-made song, who wondrous things has done',
 'Thou, Lord, by strictest search':'Thou, Lord, by strictest search hast known','No, not despairingly':'No, not despairingly come I to Thee',
 'My rest is in heaven, my rest is not here':'My rest is in heaven','How blessed are they who always keep':'How blest are they who always keep'})
# by the hymn's number, where one book prints two texts with the same opening, or the opening is another text's elsewhere
BY={('manual','115'):('name','Come, Holy Spirit, from above, Eternal source of heavenly love'),
 ('manual','94'):('name','The heavens declare thy glory, Lord, Which that alone can fill'),
 ('manual','95'):('name','The heavens declare thy glory, Lord, The thousand worlds that meet our eyes'),
 ('manual','111'):('name','Come ye who love the Lord, And feel his quickening power'),
 ('manual','218'):('ref','Glory be to God on high, God whose glory fills'),
 ('mercer','238'):('name','Glory be to God on high, Praise Him, all below the sky'),
 ('mercer','457'):('name','Arm of the Lord, awake! awake! Thine own immortal strength put on'),
 ('companion','163'):('name','Behold the Lamb of God, who bore')}
kin=collections.defaultdict(list); first={}; used=set(); report=collections.defaultdict(set)

def by_ref(o,ref,conf):
    h=index_titles.row(ref); o.update(index_ref=ref,index_title=index_titles.title_of_row(h),lexicon=index_rows.hymn(h)[0] or '',confidence=conf)

def ident(b,r):
    l=r['first_line']; q=key(l)
    o=dict(original='',original_language='',confidence='',lexicon='',index_ref='',index_title='',named_as='')
    if (b,r['number']) in BY:
        how,v=BY[b,r['number']]; used.add((b,r['number']))
        if how=='name': o['named_as']=v
        else: by_ref(o,index_ref(DB,next(h for h,t in DB.execute('select id,title from hymns') if t==v)),C)
        return o
    if q in NO: used.add(('NO',q)); o['named_as']=NO[q]; return o
    if q in OR and len(OR[q])==3:
        used.add(('OR',q)); t,lang,lex=OR[q]; o.update(original=t,original_language=lang,lexicon=lex,confidence=P if q in UNSURE else C); return o
    if q in IX: used.add(('IX',q)); by_ref(o,*IX[q])
    elif K.get(q): by_ref(o,index_ref(DB,sorted(K[q])[0]),C); report['several rows'].add(l) if len(K[q])>1 else None
    else:
        for w,e in kin.get(q,[]):
            if e['index_ref']: by_ref(o,e['index_ref'],P); break
    if o['index_ref']:
        if q in OR: used.add(('OR',q)); o.update(original=OR[q][0],original_language=OR[q][1])
        else:
            for w,e in kin.get(q,[]):
                if e['original'] and e['index_ref']==o['index_ref']: o.update(original=e['original'],original_language=e['original_language']); break
        return o
    for w,e in kin.get(q,[]):                # a loaded list knows the original
        if e['original'] or e['lexicon']:
            o.update({f:e[f] for f in ('original','original_language','lexicon','confidence')}); report['original from a loaded list'].add(l); return o
    if q in NA: used.add(('NA',q)); o['named_as']=NA[q]; return o
    for w,e in kin.get(q,[]): o['named_as']=e.get('named_as') or e['first_line']; return o
    if first[q]!=l: o['named_as']=first[q]
    return o

F=['seq','day_printed','use','number','page','pdf_page','first_line','author','original','original_language','confidence','day','lexicon','index_ref','index_title','named_as','note']
def run(NEW, tables=True):
    """write the lists NEW names: book in rows.B -> CSV"""
    stat=collections.defaultdict(collections.Counter)
    for w,p,_v,_n in M.LISTS:                # the lists already loaded: their hymns by first line
        if p in NEW.values(): continue
        for e in M.entries(p): kin[key(e['first_line'])].append((w,e))
    books={k:rows.B[k]() for k in NEW}
    for k in books:
        for r in books[k]: first.setdefault(key(r['first_line']),r['first_line'])
    for b,rs in books.items():
        with open(R+'hymn_tables/'+NEW[b],'w',encoding='utf-8',newline='') as fh:
            w=csv.DictWriter(fh,F,lineterminator='\n'); w.writeheader()
            for i,r in enumerate(rs,1):
                o=ident(b,r)
                if o['named_as'] and norm(o['named_as'])==norm(r['first_line']): o['named_as']=''
                row={f:'' for f in F}; row.update({f:v for f,v in r.items() if f in F}); row.update(o); row['seq']=i
                w.writerow(row); stat[b]['lexicon' if o['lexicon'] else 'index' if o['index_ref'] else 'original' if o['original'] else 'named_as' if o['named_as'] else 'own line']+=1
    for t,n in () if not tables else (('IX',IX),('NO',NO),('OR',OR),('NA',NA)):
        u=[l for l in n if (t,l) not in used]
        if u: print(t,'unused',u)
    if tables: print('BY unused',[k for k in BY if k not in used])
    for s,v in report.items(): print(s,len(v),sorted(v))
    for b in books: print(b,len(books[b]),dict(stat[b]))
if __name__=='__main__': run(NEW)
