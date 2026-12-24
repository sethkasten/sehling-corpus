# -*- coding: utf-8 -*-
"""Write the CSVs of the seven Anglican books of 1709-1860 into hymn_tables/, each hymn named: by the row of the
Lutheran Hymn Index that has its first line (names.py), corrected by the tables below, which were settled by reading
the texts in the books; else by its Latin, Greek or German original (OR); else, where the lists print one text in several
ways, by one spelling of them (named_as). It never cites its own lists.

    python3.13 tools/registers/anglican/write_lists.py
"""
import collections, csv
from names import R, idx, key, ref as index_ref
import rows, index_rows, index_titles, merge_anglican as M
from export_xlsx import norm
NEW={'clerk':'Parish_Clerks_Guide_1709_Feasts_and_Fasts.csv','smart':'Smart_1765_Fasts_and_Festivals.csv','romaine':'Romaine_1775_Psalms.csv',
 'drummond':'Drummond_Miller_1798_Morning_Psalms.csv','woodd':'Woodd_1800_Sunday_Hymns.csv','horne':'Horne_1829_Psalms_and_Hymns.csv','rorison':'Rorison_1860_Church_Services.csv'}
DB, K = idx()
full={'While Bethlehem\'s shepherds':'While Bethlehem\'s shepherds watched their flocks','Brightest and best of the sons':'Brightest and best of the sons of the morning',
 'The Twelve stood breathless':'The Twelve stood breathless in their dread','Why pour\'st thou forth thine anxious':'Why pour\'st thou forth thine anxious plaint',
 'Sing to the Lord a new-made song: Let earth':'Sing to the Lord a new-made song: Let earth in one assembled throng'}
P,C='probable','certain'
# index row by hand: line -> (ref, confidence); None: the index row of a like opening is another text
IX={'Christ the Lord is risen to day':('LSB 469',C),'Christ the Lord is risen to-day!':('LSB 469',C),"The Lord's my Shepherd, I'll not want":('LSB 710',C),
 'I know that my Redeemer lives':('LSB 461',C),'My soul praise the Lord':('CHL 19',C),"Tho' troubles assail":('AH 589',P),'Glory be to God on high!':('CHL 10',C),
 'No change of times shall ever shock':('ELHB 281',P),'In sweet exalted strains':('TLH 638',P),'Bright King of glory, awful God':('CHPPPW 66',P),
 'How sweetly flowed the Gospel sound':('CHL 544',P),'Ye sons and daughters of the Lord':('LSB 470',C),'Had not the Lord, may Israel say':('CHL 425',P),
 'Awake - arise - lift up thy voice':('HS91 743',C),'Come let us join our joyful songs':('LSB 812',P),'Come, Holy Spirit, from above':('ELHB 255',P),
 'Creator of the starry poles':('ELH 108',C),"Sing, my tongue, the Saviour's glory":('LSB 454',C),'Sing, my tongue, the body broken':('LSB 630',C),
 'By the Cross in anguish weeping':('LBW 110',P),"From the Father's glory shining":('LSB 874',P),'Gladdening Light of holiest ray':('LSB 888',P),
 'Alleluia! ever-swelling':('LSB 417',C),"Of Judah's cities noblest far":('LW 76',C),'Jesus lives! to Him the throne':('TLHy 331',P),
 'Thy sweet remembrance, Lord, imparts':('TLH 350',P),"While Bethlehem's shepherds watched their flocks":('TLH 109',P),
 'All praise to Thee, who safe hast kept':('LSB 868',P),'Ten thousand thousand precious gifts':('TLH 31',P),'By the sympathy that wept':('LSB 419',P),
 'Brightest and best of the sons of the morning':('LSB 400',P)}
NO={'I lift my heart to thee','Lord, hear the voice of my complaint',"The heav'ns declare thy glory, Lord",'The heavens declare thy glory, Lord','Behold the Lamb of God',
 'O praise the Lord, for he is good','O praise the Lord, for He is good','Give thanks unto the Lord our God','God is our refuge and our strength'}
# original: line -> (title, language, lexicon's hymn, confidence)
OR={'Creator of the starry poles':('Conditor alme siderum','Latin'),"Sing, my tongue, the Saviour's glory":('Pange lingua gloriosi proelium certaminis','Latin'),
 'Sing, my tongue, the body broken':('Pange lingua gloriosi corporis mysterium','Latin'),'By the Cross in anguish weeping':('Stabat mater dolorosa','Latin'),
 "From the Father's glory shining":('Splendor paternae gloriae','Latin'),'Gladdening Light of holiest ray':('Φῶς ἱλαρόν','Greek'),'Alleluia! ever-swelling':('Alleluia, dulce carmen','Latin'),
 "Of Judah's cities noblest far":('O sola magnarum urbium','Latin'),'Jesus lives! to Him the throne':('Jesus lebt, mit ihm auch ich','German'),
 'Thy sweet remembrance, Lord, imparts':('Jesu, dulcis memoria','Latin'),'Ye sons and daughters of the Lord':('O filii et filiae','Latin'),'O come, all ye faithful':('Adeste fideles','Latin'),
 'Day of wrath, O day of mourning':('Dies irae, dies illa','Latin'),'That day of wrath, that dreadful day':('Dies irae, dies illa','Latin'),'That day of wrath! that dreadful day':('Dies irae, dies illa','Latin'),
 'Source of light and life divine':('Lucis creator optime','Latin'),'Commit thou all thy griefs':('Befiehl du deine Wege','German'),'Who are these, like stars appearing':('Wer sind die vor Gottes Throne','German'),
 'Come, Holy Ghost! our souls inspire':('Veni, Creator Spiritus','Latin'),'Creator Spirit! by whose aid':('Veni, Creator Spiritus','Latin'),'Creator, Spirit, by whose aid':('Veni, Creator Spiritus','Latin'),
 # no index row of their own
 'Great Mover of the heart, whose hand':('Supreme motor cordium','Latin','',C),'The Apostles wept with hearts forlorn':('Tristes erant apostoli','Latin','',C),
 'Christ, above all glory seated':('Aeterne rex altissime','Latin','',P),'The fiery sun is gone':('Jam sol recedit igneus','Latin','O lux beata Trinitas',P),
 'Jesu, whom nations all adore':('Jesu, Redemptor omnium','Latin','',P),'Creator Spirit, Lord of grace':('Veni, Creator Spiritus','Latin','Veni creator Spiritus',C),
 'Holy Spirit from on high':('Veni, Sancte Spiritus','Latin','Veni sancte Spiritus',C),'Father of Mercies, hear!':('Audi benigne conditor','Latin','Audi benigne conditor',P),
 'Father of mercies, hear':('Audi benigne conditor','Latin','Audi benigne conditor',P),
 'Come, Holy Ghost, Creator, come, Inspire the souls of Thine':('Veni, Creator Spiritus','Latin','Veni creator Spiritus',C),
 'Come, Holy Ghost, Creator! come, And visit all the souls of Thine':('Veni, Creator Spiritus','Latin','Veni creator Spiritus',C)}
# the same text under another spelling: line -> the name it takes
NA={'What shall we render unto thee, thou glorious Lord':'What shall we render unto Thee','Jesus, how precious is thy name':'Jesus, how glorious is Thy name!',
 'Shall loyal nations hail the day':'Let joyful nations hail the day','Deep in the dust, before thy throne':'Lord, in the dust, before Thy throne',
 "With glory clad, with strength array'd":'With glory clad, with might arrayed','With glory clad, with strength arrayed':'With glory clad, with might arrayed',
 "O Thou who gav'st thy servant grace":"Oh God, who gav'st Thy servant grace",
 'Let all the lands with shouts of joy':'Let all the land with shouts of joy','O Lord, that art my righteous judge':'O Lord, thou art my righteous Judge',
 'Lift up your heads, eternal gates!':'Erect your heads, eternal gates','Blest is the man, that stands in awe':'That man is blest who stands in awe',
 'I will give thanks to Thee, Lord':'I will give thanks to thee, O Lord','To render thanks unto the Lord':'O render thanks unto the Lord',
 'Ye children, who do serve the Lord':'Ye children which do serve the Lord','My heart is set to bless the Lord':'My heart is set to laud the Lord',
 'O greatly blessed the people are':'Greatly blest the people are',
 # texts that open as another hymn's title does, kept apart from it
 'Lord, hear the voice of my complaint':'Lord, hear the voice of my complaint, Accept my secret prayer',"The heav'ns declare thy glory, Lord":'The heavens declare thy glory, Lord, Which that alone can fill',
 'The heavens declare thy glory, Lord':'The heavens declare thy glory, Lord, Which that alone can fill','Behold the Lamb of God':'Behold the Lamb of God, Who takes our sins away',
 'God is our refuge and our strength':'God is our refuge and our strength, In straits a present aid','I lift my heart to thee':'I lift my heart to thee, my God and guide most just',
 }
BYBOOK={('romaine','Behold how good a thing it is'):'Behold how good a thing it is, And how becoming well',('rorison','Behold how good a thing it is'):'Behold how good a thing it is, How fair a sight to see'}
anglican=collections.defaultdict(list)
for w,p,_v,_n in M.LISTS[:17]:               # those loaded before these seven
    for e in M.entries(p): anglican[key(e['first_line'])].append((w,e))
books={k:f() for k,f in rows.B.items() if k in NEW}
for k in books:
    for r in books[k]: r['first_line']=full.get(r['first_line'],r['first_line'])
used=set()
def ident(k,l):
    o=dict(original='',original_language='',confidence='',lexicon='',index_ref='',index_title='',named_as='')
    ex=sorted(K.get(key(l),()))
    ref=conf=None
    if l in IX: ref,conf=IX[l]; used.add(('IX',l))
    elif l in NO: used.add(('NO',l))
    elif ex: ref,conf=index_ref(DB,ex[0]),C
    kin=anglican.get(key(l),[])
    if l in OR and len(OR[l])==4:
        t,lang,lex,cf=OR[l]; o.update(original=t,original_language=lang,lexicon=lex,confidence=cf); used.add(('OR',l)); return o
    if ref is None and l not in NO:
        for w,e in kin:
            if e['index_ref']: ref,conf=e['index_ref'],P; break
    if ref:
        h=index_titles.row(ref); o.update(index_ref=ref,index_title=index_titles.title_of_row(h),lexicon=index_rows.hymn(h)[0] or '',confidence=conf)
        if l in OR: o.update(original=OR[l][0],original_language=OR[l][1]); used.add(('OR',l))
        return o
    if l in NA: o['named_as']=NA[l]; used.add(('NA',l)); return o
    if (k,l) in BYBOOK: o['named_as']=BYBOOK[k,l]; used.add((k,l)); return o
    for w,e in kin:
        if e['original'] or e['lexicon']: print('KIN HAS ORIGINAL',l,w[:15],e['original'],e['lexicon'])
        o['named_as']=e['first_line']; return o
    f=first[key(l)]
    if f!=l: o['named_as']=f
    return o
first={}
for k in books:
    for r in books[k]: first.setdefault(key(r['first_line']),r['first_line'])
F=['seq','day_printed','use','number','page','pdf_page','first_line','author','original','original_language','confidence','day','lexicon','index_ref','index_title','named_as','version','refers_to','note','comment']
stat=collections.Counter()
for k,rs in books.items():
    keep=[f for f in F if f not in ('version','refers_to','comment') or any(r.get(f) for r in rs)]
    with open(R+'hymn_tables/'+NEW[k],'w',encoding='utf-8',newline='') as fh:
        w=csv.DictWriter(fh,keep,lineterminator='\n'); w.writeheader()
        for i,r in enumerate(rs,1):
            o=ident(k,r['first_line'])
            if o['named_as'] and norm(o['named_as'])==norm(r['first_line']): o['named_as']=''
            row={f:'' for f in keep}; row.update({f:v for f,v in r.items() if f in keep}); row.update(o); row['seq']=i
            w.writerow(row); stat[k,('lex' if o['lexicon'] else 'index' if o['index_ref'] else 'orig' if o['original'] else 'named_as' if o['named_as'] else 'own')]+=1
for t,n in (('IX',IX),('NO',NO),('OR',OR),('NA',NA)):
    u=[l for l in n if (t,l) not in used]
    if u: print(t,'unused',u)
for s in sorted(stat): print(s,stat[s])
