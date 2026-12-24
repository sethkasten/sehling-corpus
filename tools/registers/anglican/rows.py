# -*- coding: utf-8 -*-
"""The rows of the seven Anglican books of 1709-1860, as dicts, from the transcriptions beside this script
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
B=dict(clerk=clerk,smart=smart,romaine=romaine,drummond=drummond,woodd=woodd,horne=horne,rorison=rorison)
if __name__=='__main__':
    import collections
    for k,f in B.items():
        r=f(); print(k,len(r),len({x['day'] for x in r}),'days',len({x['first_line'] for x in r}),'lines',dict(collections.Counter(x['use'] for x in r)))
        d=[ (x['day'],x['use'],x['number'],x['page']) for x in r]; print('   dups',[k for k,v in collections.Counter(d).items() if v>1])
