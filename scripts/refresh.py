"""Join official federal candidate tables and total BC voting-area returns."""
from collections import defaultdict
import csv
import re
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
    from pypdf import PdfReader

    candidates = defaultdict(list)
    district_totals = {}
    turnout = {}
    district = None
    for page in PdfReader(path).pages:
        plain = page.extract_text()
        heading = plain[:600]
        if 'Summary of results by candidate' in heading and 'Candidate ballot name' in heading:
            layout = page.extract_text(extraction_mode='layout', layout_mode_space_vertically=False)
            for line in layout.splitlines():
                if not re.search(r'\d+\.\d+%\s*$', line):
                    continue
                fields = re.split(r'\s{2,}', line.strip())
                if len(fields) == 5:
                    district = fields.pop(0)
                if len(fields) != 4 or not district:
                    raise ValueError('Unparsed Elections BC candidate row: ' + line)
                name, party, votes, share = fields
                candidates[district].append([name.rstrip('*') + ' · ' + party,
                                             int(votes.replace(',', '')), float(share.rstrip('%'))])
        elif 'Summary of results by electoral district' in heading and 'Total registered' in heading:
            # These table cells are rotated in the PDF. Their reading order is
            # district name plus nine numeric columns, ending in voter turnout.
            for line in plain.splitlines():
                fields = line.rsplit(maxsplit=9)
                if len(fields) == 10 and fields[0] in candidates and fields[-1].endswith('%'):
                    district_totals[fields[0]] = int(fields[-5].replace(',', ''))
                    turnout[fields[0]] = float(fields[-1].rstrip('%'))
        elif district_totals:
            break
    if len(candidates) != 93 or candidates.keys() != district_totals.keys():
        raise ValueError(f'Elections BC reported {len(candidates)} candidate districts '
                         f'and {len(district_totals)} matched district totals; expected 93 of each')
    for district, votes in candidates.items():
        if sum(candidate[1] for candidate in votes) != district_totals[district]:
            raise ValueError('Candidate votes disagree with Elections BC district total for ' + district)
    return candidates, turnout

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
    from ontario import ontario_2025
    for code, name, votes, turnout in ontario_2025(source.get('on2025.pdf', c['inputs']['on2025'])):
        key = 'on-2025-' + code
        details[key] = votes
        rows.append([name, 'Ontario 2025', 'Ontario', votes[0][0], votes[0][1],
                     votes[0][1] - votes[1][1], sum(row[1] for row in votes),
                     turnout, code, key, c['inputs']['on2025']])
    # The historic transposition is fixed. Validate the current election
    # edition against it before replacing the complete data directory.
    from boundaries import copy_checked
    copy_checked(stage, details, rows)
    histories(stage,details)
    return sorted(rows,key=lambda r:(r[0],r[1])), 'Federal general elections 2015–2025; British Columbia 2005–2024; Ontario 2025'

if __name__=='__main__':publish(collect)
