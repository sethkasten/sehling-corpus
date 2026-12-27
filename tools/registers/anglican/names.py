# -*- coding: utf-8 -*-
"""The Lutheran Hymn Index's rows by the first lines of English hymns: key() folds the spellings and elisions of
the old books ("heav'n", "shew", "o'er"), idx() gives the rows of each folded title, and ref() a hymnal number that
names a row."""
import collections, os, re, sqlite3, sys, unicodedata
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '')
sys.path.insert(0, R + 'hymn_tables')
import index_titles
W={'shew':'show','shews':'shows','jesu':'jesus','saviour':'savior','saviours':'saviors','honour':'honor','honours':'honors','favour':'favor','o':'o','oh':'o','thro':'through','tho':'though','tis':'it is','twas':'it was','th':'the','oer':'over','ev':'ever','evry':'every','heavn':'heaven','heavns':'heavens','heavnly':'heavenly','powr':'power','powrs':'powers','hours':'hours','showrs':'showers','flowrs':'flowers','givn':'given','risn':'risen','evn':'even','evning':'evening','eer':'ever','neer':'never','wondrous':'wondrous','wonderous':'wondrous','dangrous':'dangerous','glorys':'glories','gracious':'gracious','offrings':'offerings','hallowd':'hallowed','towrs':'towers','today':'to day','tomorrow':'to morrow','forever':'for ever','lifes':'lifes','immanuel':'emmanuel','sion':'zion','sions':'zions','halleluia':'alleluia','hallelujah':'alleluia','halleluias':'alleluias','strait':'straight','cloathed':'clothed','burthen':'burden','whateer':'whatever','whereer':'wherever','wondring':'wondering','suffring':'suffering','blessd':'blessed','blest':'blessed','labour':'labor','righteousnesss':'righteousness','abrahams':'abraham','abram':'abraham','abrams':'abraham'}
def key(s):
    t=unicodedata.normalize('NFKD',s.lower()).replace('’',"'").replace('‘',"'")
    t=''.join(c for c in t if not unicodedata.combining(c))
    t=re.sub(r"\([^)]*\)",' ',t)
    t=re.sub(r"'d\b","ed",t); t=re.sub(r"(\w)'(\w)",r'\1\2',t); t=t.replace("'",' ')
    t=re.sub(r'[^a-z0-9]+',' ',t).split()
    o=[]
    for w in t:
        w=W.get(w,w)
        w=re.sub(r'eed$','eed',w)
        o+=w.split()
    x=' '.join(o)
    x=re.sub(r'\b(\w+?)yed\b',lambda m:m[0],x)
    return x
def idx():
    db=sqlite3.connect(R+'Hymnal Index/hymnal.db')
    K=collections.defaultdict(set)
    for h,t in db.execute('select id,title from hymns'): K[key(t)].add(h)
    for h,t in db.execute('select hymn_id,title from hymn_titles'): K[key(t)].add(h)
    for h,t in db.execute('select hymn_id,title from hymn_alternative_titles'): K[key(t)].add(h)
    num=collections.defaultdict(set)
    for h,c,n,s in db.execute('select hymn_id,hymnal_code,number,suffix from hymn_numbers where is_page=0'): num[(c,str(n)+(s or ''))].add(h); num[(c,str(n))].add(h)
    for hy,n,f,e in db.execute('select hymnal,number,first_line,english from hymnary_index'):
        for h in num.get((hy,str(n)),()):
            if len(num[(hy,str(n))])==1:
                for x in (f,e):
                    if x: K[key(x)].add(h)
    for hy,n,f,e in db.execute('select hymnal,number,first_line,english from hymnal_first_lines'):
        for h in num.get((hy,str(n)),()):
            if len(num[(hy,str(n))])==1 and e: K[key(e)].add(h)
    for n,f in db.execute('select number,first_line from tlh_hymns'):
        for h in num.get(('TLH',str(n)),()):
            if f and len(num[('TLH',str(n))])==1: K[key(f)].add(h)
    for n,f in db.execute('select number,first_line from tlhy_index'):
        for h in num.get(('TLHy',str(n)),()):
            if f and len(num[('TLHy',str(n))])==1: K[key(f)].add(h)
    K.pop('',None)
    return db,K
ORD=['LSB','TLH','ELH','LW','LBW','ELW','CW21','CW93','SBH','TLHy','HS98','WS00','CWS','CWP','ELHB','CBUELC','HCSS','BOH','ANS','AH','RCH','CHL','TL','WS69','ACS','WOV','TBW67','TBW07','LH','CL21','SSB03','SSB70','LPC','KELG']
_ref={}
def ref(db,h):
    if h in _ref: return _ref[h]
    c=collections.defaultdict(list)
    for code,n,s in db.execute('select hymnal_code,number,suffix from hymn_numbers where hymn_id=? and is_page=0 order by position',(h,)): c[code].append(f'{code} {n}{s or ""}')
    r=None
    for code in ORD+sorted(set(c)-set(ORD)):
        for x in c.get(code,()):
            try:
                if index_titles.row(x)==h: r=x; break
            except SystemExit: pass
            except Exception: pass
        if r: break
    _ref[h]=r; return r
