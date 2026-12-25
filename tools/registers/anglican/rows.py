# -*- coding: utf-8 -*-
"""The rows of nineteen Anglican books of 1709-1883, as dicts, from the transcriptions beside this script
(<book>_table.txt: the days and what each names; <book>_lines.txt: the first lines of its numbers or pages)."""
import os, re
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), '')
def tab(f): return [l.rstrip('\n').split('|') for l in open(T+f,encoding='utf-8') if l.strip() and l[0]!='#']
def horne():
    L={r[0]:r for r in tab('horne1829_lines.txt')}
    USE={'M':'Morning, after the third collect','I':'Introit, before the Communion Service','S':'Morning, before the sermon',
         'E':'Evening, after the third collect','F':'Evening, before the sermon'}
    out=[]
    for day,pr,pdf,x in tab('horne1829_table.txt'):
        for part in x.split('; '):
            k,rest=part[0],part[2:]
            note=''
            m=re.search(r' \[printed: ([^\]]+)\]',rest)
            if m: note=f'the table prints {m[1]}, a psalm the book does not have for the day; corrected by the edition of 1852'; rest=rest.replace(m[0],'')
            m=re.search(r' \[verses ([^\]]+)\]',rest); ver=''
            if m: ver=m[1]; rest=rest.replace(m[0],'')
            alts=re.split(r'(?<=[\d)])/(?=[\dh])',rest)
            refall=None
            m2=re.match(r'^([\d.h]+(?:/[\d.h]+)+) \((.+)\)$',rest)
            if m2: refall=m2[2]
            for a in alts:
                m=re.match(r'^(h?[\d.]+)(?: \((.+)\))?$',a.strip())
                if not m: raise SystemExit((day,k,a))
                key,ref=m[1],m[2] or refall or ''
                l=L[key]
                if key[0]=='h': num='Hy. '+key[1:]
                else:
                    p=key.split('.'); num='Ps. '+p[0]+(f', Part {p[1]}' if len(p)>1 else '')
                    if ver: num+=f', v. {ver}'
                n=[note] if note else []
                if len(alts)>1: n.append('one of '+{2:'two',3:'three'}[len(alts)]+' given for the place')
                if ref.startswith('from Ps. 119'): n.append('from Ps. 119'); ref=''
                v=(l[2] if len(l)>2 else '')
                out.append(dict(day=day,day_printed=pr,use=USE[k],slot=k,number=num,page='',pdf_page=pdf,first_line=l[1],
                    version={'N':'New Version','O':'Old Version','':''}[v],refers_to=ref,note='; '.join(n)))
    return out
def rorison():
    L={r[0]:r for r in tab('rorison1860_lines.txt')}
    M=['Morning, after the third collect','Morning, before the Communion Service','Morning, before the sermon','Morning, after the sermon']
    E=['Evening, after the third collect','Evening, before the sermon','Evening, after the sermon']
    out=[]
    for day,pr,pdf,m,e in tab('rorison1860_table.txt'):
        for U,x in ((M,m),(E,e)):
            for u,k in zip(U,x.split()):
                l=L[k]; out.append(dict(day=day,day_printed=pr,use=u,slot=u,number=k,page='',pdf_page=pdf,first_line=l[1],author=l[2],note=''))
            if len(x.split())!=len(U): print('RORISON',day,x)
    return out
def romaine():
    N={(r[0],r[1],r[2]):r[3] for r in tab('romaine1775_notes.txt')}; used=set()
    U={'1':'Morning, first psalm','2':'Morning, second psalm','A':'Afternoon'}
    out=[]
    for day,pr,s,ps,pg,fl in tab('romaine1775_table.txt'):
        c=N.get((day,s,ps),''); 
        if c: used.add((day,s,ps))
        out.append(dict(day=day,day_printed=pr,use=U[s],slot=s,number='Ps. '+ps,page=pg,pdf_page=str(int(pg)+2),first_line=fl,note='',comment=c))
    if set(N)-used: raise SystemExit(f'Romaine: notes of no psalm in the table: {set(N)-used}')
    return out
def drummond():
    U={'1':'Morning, first psalm','2':'Morning, second psalm','-':''}
    out=[]
    for day,pr,pg,s,ps,v,fl in tab('drummond1798_table.txt'):
        note=''
        m=re.search(r' ?\[printed: ([^\]]+)\]',v)
        if m: note=f'the heading prints v. {m[1]}; corrected by the verses the book prints'; v=v.replace(m[0],'')
        out.append(dict(day=day,day_printed=pr,use=U[s],slot=s,number=f'Ps. {ps}, '+('v. '+v if v[0].isdigit() and 'vers' not in v else v),page=pg,pdf_page=str(int(pg)+4),first_line=fl,version='New Version',note=note))
    return out
def woodd():
    L={r[0]:r for r in tab('woodd1800_lines.txt')}
    PD={2:12,17:17,23:22,32:27,40:30,51:37,72:43,87:47,91:51,97:54,101:58,110:64,112:65,131:74,144:78}
    off=lambda p: p+(10 if p<=112 else 12 if p<=126 else 14 if p<=290 else 16)
    out=[]
    for day,pr,x in tab('woodd1800_table.txt'):
        for k in x.split(', '):
            l=L[k]; ps=k.startswith('Psa. ')
            n=l[2]
            out.append(dict(day=day,day_printed=pr,use='',slot='',number='Ps. '+k[5:] if ps else '',page='' if ps else k,
                pdf_page=str(PD[int(k[5:])] if ps else off(int(k))),first_line=l[1],note=n))
    return out
def smart():
    return [dict(day=d,day_printed=pr,use='',slot='',number=n,page=pg,pdf_page=str(int(pg)+18),first_line=fl,author='Christopher Smart',note='')
            for d,pr,n,pg,fl in tab('smart1765_table.txt')]
def clerk():
    return [dict(day=d,day_printed=pr,use='',slot='',number=ref,page=pg,pdf_page=str(int(pg)+2),first_line=fl,version='Old Version',note=n)
            for d,pr,pg,ref,fl,n in tab('clerk1709_table.txt')]
# --- the twelve books of 1829-1883: their tables' short day labels, as the database has them
DAY={**{f'Easter {i+1}':f'Easter {i+1} ({x})' for i,x in enumerate(('Quasimodogeniti','Misericordias Domini','Jubilate','Cantate','Rogate'))},
 **{f'Lent {i+1}':f'Lent {i+1} ({x})' for i,x in enumerate(('Invocavit','Reminiscere','Oculi','Laetare','Judica'))},
 'Quinquagesima':'Quinquagesima (Estomihi)','Ascension 1':'Sunday after Ascension (Exaudi)','Holy Week Monday':'Holy Monday','Holy Week Tuesday':'Holy Tuesday',
 'Holy Week Wednesday':'Holy Wednesday','Dedication':'Church Dedication','Ember Days':'Ember weeks','Rogation Days':'Rogation days','St Andrew':'St Andrew (30 Nov)',
 'St Thomas':'St Thomas (21 Dec)','St Stephen':'St Stephen (26 Dec)','St John Evangelist':'St John the Evangelist (27 Dec)','Holy Innocents':'Holy Innocents (28 Dec)',
 'Conversion of St Paul':'Conversion of St Paul (25 Jan)','Purification':'Purification of Mary (2 Feb)','St Matthias':'St Matthias (24 Feb)','Annunciation':'Annunciation (25 March)',
 'St Mark':'St Mark (25 April)','SS Philip and James':'SS Philip and James (1 May)','St Barnabas':'St Barnabas (11 June)','St John Baptist':'St John the Baptist (24 June)',
 'St Peter':'St Peter and St Paul (29 June)','St James':'St James (25 July)','St Bartholomew':'St Bartholomew (24 Aug)','St Matthew':'St Matthew (21 Sept)','St Michael':'St Michael (29 Sept)',
 'St Luke':'St Luke (18 Oct)','SS Simon and Jude':'SS Simon and Jude (28 Oct)','All Saints':'All Saints (1 Nov)',"Saints' Days":"Saints' days (common)","New Year's Eve":"New Year's Eve (31 Dec)",
 'Whitsun Eve':'Pentecost Vigil'}
NTH=('first','second','third','fourth')
def lines(f): return {r[0]:r[1:] for r in tab(f)}
def row(day,pr,use,number,line,pdf,page='',note=''):
    return dict(day=DAY.get(day,day),day_printed=pr,use=use,slot=use,number=number,page=page,pdf_page=str(pdf),first_line=line,note=note)
def choices(day,pr,service,x,L,pdf,page='',start=0,notes={}):
    """a service's hymns in order, "a/b" being two given for one place"""
    out=[]
    for i,p in enumerate(x.split()):
        a=p.split('/')
        for n in a:
            no=n.replace('.',', part ')
            nt=['one of '+{2:'two',3:'three'}[len(a)]+' given for the place'] if len(a)>1 else []
            if notes.get((day,n)): nt.append(notes[day,n])
            out.append(row(day,pr,f'{service}, {NTH[i+start]} hymn',no,L[n][0],pdf,page,'; '.join(nt)))
    return out
def cotterill():
    L=lines('cotterill1829_lines.txt'); out=[]
    for day,pr,_pg,_pdf,x in tab('cotterill1829_table.txt'):
        for k in x.split():
            m=re.match(r'(\d+)([ab]*)$',k); p=m[1]
            nt={'':'','ab':'the table gives the page, on which two pieces begin; both are given'}.get(m[2],'the table gives the page, on which two pieces begin; this one suits the day')
            for c in (m[2] or ' '): out.append(row(day,pr,'','',L[(p+c).strip()][0],int(p)+20,p,nt))
    return out
def alford44():
    return [row(day,pr,'',no,l,pdf,pg) for day,pr,pg,pdf,no,l in tab('alford1844_table.txt')]
def woodford():
    L=lines('woodford1855_lines.txt'); out=[]
    for day,pr,pdf,m,e in tab('woodford1855_table.txt'):
        for s,x in (('Morning',m),('Evening',e)):
            for i,n in enumerate(x.split()):
                if n=='54': continue          # pp. 60-61, with this hymn, are missing from the scan
                nt=''
                if n=='29p': n,nt='29','the table prints 39, an Easter hymn; read as 29'
                out.append(row(day,pr,'' if day=='Ember Days' else f'{s}, {NTH[i]} hymn',n,L[n][0],pdf,'',nt))
    return out
def churchhymnbook():
    L=lines('church_hymn_book1855_lines.txt')
    return [row(day,pr,'',n,L[n][0],pdf) for day,pr,pdf,x in tab('church_hymn_book1855_table.txt') for n in x.split()]
def manual():
    L=lines('manual_of_psalmody1861_lines.txt'); out=[]
    for r in tab('manual_of_psalmody1861_table.txt'):
        day,pr,pg,pdf=r[:4]
        if len(r)==5: out+=[row(day,pr,'',n,L[n][0],pdf,pg) for n in r[4].split()]
        else:
            for s,x in zip(('Morning','Afternoon','Evening'),r[4:]): out+=choices(day,pr,s,x,L,pdf,pg)
    return out
def rom(s):
    v=dict(i=1,v=5,x=10,l=50,c=100); n=0
    for a,b in zip(s,s[1:]+' '): n+=-v[a] if v.get(b,0)>v[a] else v[a]
    return str(n)
def darling():
    L=lines('darling1860_lines.txt'); out=[]
    for day,pr,pdf,x in tab('darling1860_table.txt'):
        for i,n in enumerate(x.split()): out.append(row(day,pr,'First hymn' if not i else 'Further hymn',rom(n),L[rom(n)][0],pdf))
    return out
def toronto():
    L=lines('toronto1863_lines.txt'); out=[]
    for day,pr,pdf,m,e in tab('toronto1863_table.txt'):
        after=re.match(r'Trinity \d',day)          # the table's own hymn is the second of the morning, the first of the evening
        out+=choices(day,pr,'Morning',m,L,pdf,start=1 if after else 0)+choices(day,pr,'Evening',e,L,pdf)
    return out
def mercer():
    L=lines('mercer1864_lines.txt'); out=[]
    for day,pr,pdf,m,e in tab('mercer1864_table.txt'): out+=choices(day,pr,'Morning',m,L,pdf)+choices(day,pr,'Evening',e,L,pdf)
    return out
def companion():
    L=lines('hymnal_companion1877_lines.txt'); out=[]
    for day,pr,pg,pdf,x in tab('hymnal_companion1877_table.txt'):
        for n in x.split():
            nt='with the proper stanza for the day' if n[-1]=='*' else ''
            if (day,n)==('Quinquagesima','373'): nt='the middle figure is damaged in the print'
            n=n.strip('*'); out.append(row(day,pr,'',re.sub(r'([abc])$',lambda m:', part '+str('abc'.index(m[1])+1),n),L[n][0],pdf,pg,nt))
    return out
def spans(stem,use):
    """a book whose hymns are printed under their days: the first and last of each day"""
    L=lines(stem+'_lines.txt'); out=[]
    for day,pr,a,b in tab(stem+'_table.txt'):
        for i,n in enumerate(range(int(a),int(b)+1)):
            for d in (('Pentecost Monday','Pentecost Tuesday') if day=='Whitsun week' else (day,)):
                u,nt=use(day,n,i,int(b)-int(a)+1); out.append(row(d,pr,u,str(n),L[str(n)][0],L[str(n)][1],'',nt))
    return out
def alford67(): return spans('alford1867',lambda d,n,i,k:('' if k==1 else ('First hymn, the Introit','Second hymn','Third hymn','Fourth hymn')[i],''))
def abbey(): return spans('westminster1883',lambda d,n,i,k:('',''))
def green(): return spans('green1865',lambda d,n,i,k:({1:'Morning',3:'Evening'}.get(n,''),'may be used throughout Advent' if n<4 else ''))
def praise08():
    L=lines('common_praise1908_lines.txt'); out=[]
    for day,pr,pdf,h,solo in tab('common_praise1908_table.txt'):
        for use,x in (('',h),('Solo or anthem',solo)):
            for n in x.split(): out.append(row(day,pr,use,re.sub(r'b$',' (2)',n),L[n][0],pdf,{'17':'xvii','18':'xviii'}[pdf]))
    return out
def annual14():
    L=lines('living_church_annual1914_lines.txt'); out=[]
    for day,pr,pg,m,e in tab('living_church_annual1914_table.txt'):
        nt={}
        if day.startswith('St Luke'):
            nt={(day,n):"printed under the Sunday, but the day's hymns are for saints, and no. 172 is the hymnal's for St Luke, whose day this was" for n in (m+' '+e).split()}
        pdf=str(int(pg)+59)
        out+=choices(day,pr,'Morning',m,L,pdf,pg,notes=nt)+choices(day,pr,'Evening',e,L,pdf,pg,notes=nt)
    return out
def bcp1662():
    out=[]
    for day,pr,pg,ep,h1,go,h2 in tab('bcp1662_index_table.txt'):
        out+=[row(day,pr,'Epistle','',h1,pg,pg,ep),row(day,pr,'Gospel','',h2,pg,pg,go)]
    return out
B=dict(clerk=clerk,smart=smart,romaine=romaine,drummond=drummond,woodd=woodd,horne=horne,rorison=rorison,
       cotterill=cotterill,alford44=alford44,woodford=woodford,churchhymnbook=churchhymnbook,darling=darling,manual=manual,toronto=toronto,mercer=mercer,
       green=green,alford67=alford67,companion=companion,abbey=abbey,
       praise08=praise08,annual14=annual14,bcp1662=bcp1662)
if __name__=='__main__':
    import collections
    for k,f in B.items():
        r=f(); print(k,len(r),len({x['day'] for x in r}),'days',len({x['first_line'] for x in r}),'lines',dict(collections.Counter(x['use'] for x in r)))
        d=[ (x['day'],x['use'],x['number'],x['page']) for x in r]; print('   dups',[k for k,v in collections.Counter(d).items() if v>1])
