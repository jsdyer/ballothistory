"""Re-express 2021 and 2025 votes on the 343 districts of the 2023 Order."""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
from urllib.request import urlopen

BASE = 'https://www.elections.ca/res/rep/tra/2023rep/csv/Transposition_343_FED'
ROOT = Path(__file__).resolve().parents[1]
P21 = {"Conservative Party of Canada": "Conservative", "Liberal Party of Canada": "Liberal",
       "New Democratic Party": "NDP", "Green Party of Canada": "Green",
       "Bloc Québécois": "Bloc Québécois", "People's Party of Canada": "PPC"}
P25 = {"Conservateur": "Conservative", "Libéral": "Liberal",
       "NPD-Nouveau Parti démocratique": "NDP", "Parti Vert": "Green",
       "Bloc Québécois": "Bloc Québécois", "Parti populaire - PPC": "PPC"}

def transform(votes, summary, actual, details):
    old = defaultdict(Counter)
    rejected = {}
    seen = set()
    for r in votes:
        code, party, n = r['FED_NUM'], r['Political_Party_EN'], r['Transposed_Votes']
        if (code, party) in seen:
            raise ValueError('Duplicate party in ' + code)
        seen.add((code, party))
        if n == 'NA':
            continue
        if party == 'Rejected_Ballots':
            rejected[code] = int(n)
        else:
            old[code][P21.get(party, 'Others')] += int(n)
    ids = {r[8] for r in actual}
    if len(ids) != len(actual) or ids != set(old) or ids != set(summary):
        raise ValueError('Mismatched district IDs')
    out = []
    for r in actual:
        code, key = r[8:10]
        a = old[code]
        s = summary[code]
        b = Counter()
        for candidate, count, _ in details[key]:
            b[P25.get(candidate.split('/')[-1], 'Others')] += count
        first = P21[s['Estimated_First_Place_EN']]
        winner = P25[r[3].split('/')[-1]]
        if (sum(a.values()) + rejected[code] != int(s['Transposed_Votes'])
                or rejected[code] != int(s['Rejected_Ballots'])
                or sum(b.values()) != r[6] or b[winner] != r[4]
                or a[first] != max(a.values())):
            raise ValueError('Inconsistent district counts ' + code)
        out.append(dict(id=code, name=r[0].split('/')[0].replace('--', '—'), province=r[2],
                        name2021=s['FED_EN'], estimated=a, actual=b, first=first, winner=winner))
    return out

def old_seats(rows):
    totals = defaultdict(Counter)
    for r in rows:
        totals[r[2]][P25[r[3].split('/')[-1]]] += 1
    if len(rows) != 338 or len(totals) != 13:
        raise ValueError('Incomplete 2021 results')
    return totals

def copy_checked(stage, details, records):
    frozen = (ROOT / 'web' / 'data' / 'boundaries.json').read_bytes()
    rows = json.loads(frozen)['rows']
    if old_seats([r for r in records if r[1] == 'Federal 2021']) != json.loads(frozen)['original']:
        raise ValueError('2021 district results changed')
    if len(rows) != 343:
        raise ValueError('Expected all 343 districts')
    for row in rows:
        counts = Counter()
        for label, votes, _ in details['fed-2025-' + row['id']]:
            counts[P25.get(label.split('/')[-1], 'Others')] += votes
        if counts != row['actual']:
            raise ValueError('Reconcile new federal results with the 2021 transposition')
    (stage / 'boundaries.json').write_bytes(frozen)

def main():
    cli = argparse.ArgumentParser()
    cli.add_argument('--votes', type=Path)
    cli.add_argument('--summary', type=Path)
    args = cli.parse_args()
    hashes = {}
    def read(path, suffix):
        url = BASE + suffix + '.csv'
        raw = path.read_bytes() if path else urlopen(url, timeout=90).read()
        hashes[url] = hashlib.sha256(raw).hexdigest()
        return list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))
    votes, summary = read(args.votes, ''), read(args.summary, '_Summary')
    d = ROOT / 'web' / 'data'
    group = next(g for g in json.loads((d / 'index.json').read_bytes())['groups'] if g['label'] == 'Federal 2025')
    actual = json.loads((d / group['file']).read_bytes())
    details = {}
    for file in (d / 'details').glob('*.json'):
        details.update(json.loads(file.read_bytes()))
    rows = transform(votes, {s['FED_NUM']:s for s in summary}, actual, details)
    if len(rows) != 343 or len(summary) != 343:
        raise ValueError('Incomplete 2023 Order')
    old = next(g for g in json.loads((d / 'index.json').read_bytes())['groups'] if g['label'] == 'Federal 2021')
    original = old_seats(json.loads((d / old['file']).read_bytes()))
    result = dict(rows=rows, original=original, retrieved=datetime.now(timezone.utc).date().isoformat(), sha256=hashes)
    (d / 'boundaries.json').write_text(json.dumps(result, ensure_ascii=False, separators=(',', ':')) + '\n')

if __name__ == '__main__':
    main()
