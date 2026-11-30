"""Join official federal candidate tables and total BC voting-area returns."""
from collections import defaultdict
import csv
import re
import subprocess
from store_data import histories,publish

def reader(path):
    """Many historical files combine a UTF-8 header with legacy encoded rows."""
    def lines():
        with path.open('rb') as stream:
            for raw in stream:
                try: yield raw.decode('utf-8-sig')
                except UnicodeDecodeError: yield raw.decode('cp1252')
    return csv.reader(lines())

def provincial_2024(path):
    pages=subprocess.check_output(['pdftotext','-layout',str(path),'-']).decode().split('\f')
    result=defaultdict(list); turnout={}; district_totals={}
    for page in pages:
        if 'Summary of results by candidate' in page[:180]:
            for line in page.splitlines():
                if not re.search(r'[\d.,]+%\s*$',line): continue
                fields=re.split(r'\s{2,}',line.strip())
                if len(fields)==5: district=fields.pop(0)
                if len(fields)!=4: raise ValueError('Unparsed BC candidate: '+line)
                name,party,votes,share=fields
                result[district].append([name.rstrip('*')+' · '+party,int(votes.replace(',','')),float(share.rstrip('%'))])
        elif 'Total registered' in page[:1200] and 'rejected' in page[:1200]:
            for line in page.splitlines():
                fields=re.split(r'\s{2,}',line.strip())
                if len(fields)>5 and fields[0] in result and fields[-1].endswith('%'):
                    turnout[fields[0]]=float(fields[-1].rstrip('%'))
                    district_totals[fields[0]]=int(fields[-5].replace(',',''))
    if len(result)!=93 or result.keys()!=district_totals.keys():raise ValueError('Incomplete BC district coverage')
    for district,votes in result.items():
        if sum(v[1] for v in votes)!=district_totals[district]:raise ValueError('BC candidate votes disagree with district '+district)
    return result,turnout

def collect(source,c,stage):
    rows=[]; details={}
    for number,(year,edition) in c['federal'].items():
        files={}
        for t in ['11','12']:
            path=source.get(f'fed{number}-{t}.csv',c['inputs']['federal'].format(edition=edition,table=t))
            data=reader(path);header=next(data)
            if 'Electoral District' not in header[1]:raise ValueError('Federal results columns changed')
            files[t]=list(data)
        districts=defaultdict(list)
        for r in files['12']:
            if r and r[2].strip().isdigit():
                districts[r[2].strip()].append([r[3],int(r[6].replace(',','')),float(r[7])])
        for r in files['11']:
            if not r or not r[2].strip().isdigit():continue
            code=r[2].strip();key=f'fed-{year}-{code}'; votes=sorted(districts[code],key=lambda x:-x[1])
            if not votes or sum(x[1] for x in votes)!=int(r[6]):raise ValueError('Candidate votes disagree with district '+code)
            details[key]=votes
            rows.append([r[1],f'Federal {year}',r[0].split('/')[0],votes[0][0],votes[0][1],votes[0][1]-votes[1][1] if len(votes)>1 else '',int(r[6]),float(r[11]),code,key,'https://www.elections.ca/content.aspx?section=res&dir=rep/off/'+number+'gedata&document=summary&lang=e'])
    totals=defaultdict(lambda:defaultdict(int))
    data=reader(source.get('bcvotes.csv',c['inputs']['bc']));header=next(data)
    for values in data:
        if not values:continue
        r=dict(zip(header,values))
        if 'General Election' not in r['EVENT_NAME'] or r['VOTE_CATEGORY']!='Valid' or not r['VOTES_CONSIDERED'].strip():continue
        key=(r['EVENT_YEAR'],r['ED_NAME'],r['ED_ABBREVIATION'])
        totals[key][r['CANDIDATE']+' · '+r['AFFILIATION']]+=int(r['VOTES_CONSIDERED'])
    def add_bc(year,name,code,entries,turnout=''):
        entries.sort(key=lambda x:-x[1]);total=sum(e[1] for e in entries);key='bc-'+str(year)+'-'+(code or name)
        details[key]=entries
        rows.append([name,'BC '+str(year),'British Columbia',entries[0][0],entries[0][1],entries[0][1]-entries[1][1] if len(entries)>1 else '',total,turnout,code,key,c['sources'][1][1]])
    for (year,name,code),votes in totals.items():
        total=sum(votes.values())
        add_bc(year,name,code,[[name,v,round(100*v/total,2)] for name,v in votes.items()])
    candidates,turnouts=provincial_2024(source.get('bc2024.pdf',c['inputs']['bc2024']))
    for district,votes in candidates.items():add_bc('2024',district,'',votes,turnouts.get(district,''))
    histories(stage,details)
    return sorted(rows,key=lambda r:(r[0],r[1])), 'Federal general elections 2015–2025 and British Columbia general elections 2005–2024'

if __name__=='__main__':publish(collect)
