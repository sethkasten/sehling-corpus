# -*- coding: utf-8 -*-
"""Write hymn_tables/TLH_Handbook_Table_of_Hymns.csv from tlh_handbook_table.txt, the transcription of the "Table of Hymns
for the Feasts, Festivals, and Sundays of the Church-Year" in The Handbook to The Lutheran Hymnal, pp. 612-614 (photographs:
Hymnal Index/Hymnary Tables and PDFs/TLH/HOTD1-3.webp). A line of it: the day as printed | the Epistle | its hymns | the
Gospel | its hymns. The first lines are the hymnal's, the names those of the numbers' rows in the Lutheran Hymn Index.

    python3.13 tools/registers/modern/write_tlh_handbook.py
"""
import collections, csv, os, re, sys
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(HERE,'..','..','..')
sys.path.insert(0,os.path.join(ROOT,'hymn_tables'))
import index_titles,index_rows
T=os.path.join(ROOT,'Hymnal Index','Hymnary Tables and PDFs','TLH','')
FL={}
for r in csv.DictReader(open(T+'TLH_index.csv',encoding='utf-8')): FL.setdefault(int(re.match(r'\d+',r['number'])[0]),r['first_line'])
for r in csv.DictReader(open(T+'tlh_1941.csv',encoding='utf-8')):
    if r['first_line']: FL[int(r['number'])]=r['first_line']
W='First Second Third Fourth Fifth Sixth Seventh Eighth Ninth Tenth Eleventh Twelfth Thirteenth Fourteenth Fifteenth Sixteenth Seventeenth Eighteenth Nineteenth Twentieth Twenty-first Twenty-second Twenty-third Twenty-fourth Twenty-fifth Twenty-sixth Twenty-seventh'.split()
D={'Christmas Day':'Christmas','Second Christmas Day':'Christmas (Second Day, 26 Dec)','Sunday after Christmas':'Sunday after Christmas','The Circumcision and the Name of Jesus':'New Year (Circumcision)','Sunday after New Year':'Sunday after New Year','The Epiphany of Our Lord':'Epiphany','Septuagesima Sunday':'Septuagesima','Sexagesima Sunday':'Sexagesima','Quinquagesima Sunday':'Quinquagesima (Estomihi)','Ash Wednesday':'Ash Wednesday','Palmarum, the Sixth Sunday in Lent':'Palm Sunday','Monday of Holy Week':'Holy Monday','Tuesday of Holy Week':'Holy Tuesday','Wednesday of Holy Week':'Holy Wednesday','Maundy Thursday':'Maundy Thursday','Good Friday':'Good Friday','Holy Saturday, Easter Eve':'Holy Saturday','Easter Day':'Easter','Easter Monday':'Easter Monday','Easter Tuesday':'Easter Tuesday','The Ascension of Our Lord':'Ascension','Exaudi, the Sunday after the Ascension':'Sunday after Ascension (Exaudi)','Whitsunday, the Feast of Pentecost':'Pentecost','Monday of Whitsun-week':'Pentecost Monday','Tuesday of Whitsun-week':'Pentecost Tuesday','The Feast of the Holy Trinity':'Trinity Sunday'}
for i,w in enumerate(W,1):
    D[f'The {w} Sunday after Trinity']=f'Trinity {i}'
    if i<5: D[f'{w} Sunday in Advent']=f'Advent {i}'
    if i<7: D[f'{w} Sunday after the Epiphany']=f'Epiphany {i}'
for i,(l,e) in enumerate(zip('Invocavit Reminiscere Oculi Laetare Judica'.split(),'Quasimodogeniti,Misericordias Domini,Jubilate,Cantate,Rogate'.split(',')),1):
    D[f'{l}, the {W[i-1]} Sunday in Lent']=f'Lent {i} ({l})'; D[f'{e}, the {W[i-1]} Sunday after Easter']=f'Easter {i} ({e})'
out=[];p=612;cnt=collections.Counter()
for l in open(os.path.join(HERE,'tlh_handbook_table.txt'),encoding='utf-8'):
    d,er,en,gr,gn=l.rstrip('\n').split('|')
    if d.startswith('Judica'): p=613
    if d.startswith('The Fifth Sunday after Trinity'): p=614
    for reading,ref,nums in (('Epistle',er,en),('Gospel',gr,gn)):
        for n in nums.split():
            n=int(n); hid=index_titles.row(f'TLH {n}'); lex=index_rows.hymn(hid)[0] or ''
            note='Printed "251-2".' if d.startswith('The Seventeenth') and n in(251,252) else ''
            cnt[bool(lex)]+=1
            out.append([len(out)+1,d,D[d],reading,ref,'',n,p,'',FL[n],FL[n],'','English','certain',lex,f'TLH {n}',index_titles.title_of_row(hid),'',note])
with open(os.path.join(ROOT,'hymn_tables','TLH_Handbook_Table_of_Hymns.csv'),'w',newline='',encoding='utf-8') as f:
    w=csv.writer(f,lineterminator='\n'); w.writerow('seq,day_printed,day,reading,lesson,part,number,page,pdf_page,first_line,literal_english,original,original_language,confidence,lexicon,index_ref,index_title,same_as,note'.split(',')); w.writerows(out)
print(len(out),cnt)
