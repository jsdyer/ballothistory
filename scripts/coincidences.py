"""A small index of federal counts repeated within or across general elections."""

from collections import defaultdict
import json


def matching_counts(rows, config, data_dir):
    """Keep exact integer matches only, validating each against candidate returns."""
    years = {str(year): edition for year, edition in config['federal'].values()}
    sources = {}
    results = {}
    groups = {key: defaultdict(list) for key in ('winner', 'lead', 'valid')}
    closest = {}
    exclusions = set(config['matches']['exclude'])
    for row in rows:
        if not row[1].startswith('Federal '):
            continue
        year = row[1].split()[1]
        code, key = row[8:10]
        if key in exclusions:
            continue
        if key in results or key != f'fed-{year}-{code}':
            raise ValueError('Review federal record ID ' + key)
        winner, lead, valid = row[4:7]
        if any(type(n) is not int for n in (winner, lead, valid)) or not 0 < lead <= winner <= valid:
            raise ValueError('Review federal count ' + key)
        results[key] = dict(name=row[0].split('/')[0].replace('--', '—'), year=year, code=code,
                            province=row[2], key=key, winner=winner, lead=lead, valid=valid)
        closest[year] = min(lead, closest.get(year, lead))
        for metric, by_total in groups.items():
            by_total[results[key][metric]].append(key)
        if year not in sources:
            sources[year] = {table:config['inputs']['federal'].format(edition=years[year], table=table)
                             for table in ('11', '12')}
    # The most recent edition comes first. Group on unrounded integer counts.
    pairs = {}
    included = set()
    for metric, by_total in groups.items():
        pairs[metric] = {}
        for total, keys in by_total.items():
            if len(keys) < 2:
                continue
            pairs[metric][str(total)] = sorted(keys, key=lambda k: (-int(results[k]['year']), results[k]['name']))
            included.update(keys)
        default = str(config['matches']['presets'][metric])
        if default not in pairs[metric]:
            raise ValueError('Review the matched-count example for ' + metric)
    cache = {}
    for key in sorted(included):
        bucket = sum(map(ord, key)) % 257
        if bucket not in cache:
            cache[bucket] = json.loads((data_dir / 'details' / f'{bucket}.json').read_text())
        votes = sorted((r[1] for r in cache[bucket][key]), reverse=True)
        result = results[key]
        if (len(votes) < 2 or votes[0] != result['winner'] or votes[0] - votes[1] != result['lead']
                or sum(votes) != result['valid']):
            raise ValueError('Candidate votes disagree with matching count ' + key)
        result['second'] = votes[1]
    return dict(pairs=pairs, results={k:results[k] for k in sorted(included)}, sources=sources,
                closest=closest, presets=config['matches']['presets'], count=len(results))
