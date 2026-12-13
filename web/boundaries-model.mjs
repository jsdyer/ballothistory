export const sum = votes => Object.values(votes).reduce((a, b) => a + b, 0);
const fold = s => s.normalize('NFD').replace(/\p{Mark}/gu, '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
export function select(rows, query, province, lead) {
  const terms = fold(query).split(' ');
  return rows.filter(r => (!province || r.province === province)
    && (!lead || (lead === 'same') === (r.first === r.winner))
    && terms.every(t => fold([r.id, r.name, r.name2021].join(' ')).includes(t)));
}
export function shares({estimated, actual}) {
  const parts = [...new Set([...Object.keys(actual), ...Object.keys(estimated)])];
  return parts.sort((a, b) => (actual[b] || 0) - (actual[a] || 0)).map(party => {
    const percent = v => party in v ? 100 * v[party] / sum(v) : null;
    const old = percent(estimated), now = percent(actual);
    return {party, old, now, delta: old === null || now === null ? null : now - old};
  });
}
export function seats(rows, original, province) {
  const map = new Map();
  const record = party => {
    if (!map.has(party)) map.set(party, [0, 0, 0]);
    return map.get(party);
  };
  for (const [region, parties] of Object.entries(original)) {
    if (province && province !== region) continue;
    for (const [name, n] of Object.entries(parties)) record(name)[0] += n;
  }
  for (const r of rows) {
    if (province && province !== r.province) continue;
    record(r.first)[1]++;
    record(r.winner)[2]++;
  }
  const table = [...map].sort((a,b) => b[1][2]-a[1][2]);
  table.push(['Total', [0,1,2].map(i => table.reduce((n, [, counts])=>n+counts[i],0))]);
  return table;
}
