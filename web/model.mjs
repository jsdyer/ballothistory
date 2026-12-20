export function fold(value) {
  return String(value ?? '').normalize('NFD').replace(/\p{M}/gu, '').toLocaleLowerCase('en-CA');
}

export function selectRows(rows, query, facet, facetIndex, extra = () => true) {
  const words = fold(query).trim().split(/\s+/u).filter(Boolean);
  return rows.filter(row => (!facet || String(row[facetIndex]) === facet) && extra(row) &&
    (!words.length || words.every(word => fold(row.filter(cell => typeof cell !== 'string' ||
      !/^https?:\/\//i.test(cell)).join(' ')).includes(word))));
}

export function sourceLink(value) {
  try {
    const url = new URL(value);
    return ['http:', 'https:'].includes(url.protocol) && !url.username && !url.password ? url.href : '';
  } catch { return ''; }
}

// Return a fresh list so reverting the order also restores the original ties.
export function orderedResults(rows, order) {
  const list = [...rows];
  if (order === 'riding') {
    return list.sort((a, b) => a[0].localeCompare(b[0], 'en-CA', {sensitivity: 'base'}));
  }
  if (!['closest', 'widest', 'turnout'].includes(order)) return list;
  const field = order === 'turnout' ? 7 : 5;
  const sign = order === 'closest' ? 1 : -1;
  return list.sort((a, b) => {
    const x = a[field], y = b[field];
    if (!Number.isFinite(x) || !Number.isFinite(y)) {
      return Number(Number.isFinite(y)) - Number(Number.isFinite(x));
    }
    return sign * (x - y);
  });
}
