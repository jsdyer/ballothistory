import {select, shares, sum, seats} from './boundaries-model.mjs';
const $ = id => document.getElementById(id);
const num = n => n.toLocaleString('en-CA');
function add(root, tag, text) {
  const item = document.createElement(tag);
  item.textContent = text;
  root.append(item);
  return item;
}
function draw(r, retrieved) {
  $('place').textContent = r.name + ' · ' + r.province;
  $('story').textContent = r.winner === r.first
    ? r.winner + ' led both the 2021 estimate and the 2025 count.'
    : r.first + ' came first in the 2021 estimate. ' + r.winner + ' won in 2025.';
  $('bars').replaceChildren();
  for (const {party, old, now, delta} of shares(r)) {
    const cell = add($('bars'), 'div', '');
    add(cell, 'strong', party);
    const measure = delta === null ? '—' : (delta > 0 ? '+' : '') + delta.toFixed(1) + ' pp';
    add(cell, 'b', measure);
    for (const [pct, data, label] of [[old,r.estimated,'2021 estimate'], [now,r.actual,'2025 result']]) {
      const row = add(cell, 'div', '');
      row.setAttribute('aria-label', label + ', ' + party);
      const track = add(row, 'span', '');
      add(track, 'i', '').style.width = (pct || 0) + '%';
      add(row, 'span', pct === null ? '—' : pct.toFixed(1) + '% · ' + num(data[party]));
    }
  }
  $('total').textContent = num(sum(r.estimated)) + ' estimated valid votes in 2021 and '
    + num(sum(r.actual)) + ' valid votes in 2025. Changes in percentage points (pp). Transposition retrieved ' + retrieved + '.';
  $('candidates').href = '../?group=Federal+2025&q=fed-2025-' + r.id + '#rows';
  const path = '?id=' + r.id;
  $('share').href = path;
  history.replaceState(null, '', path);
}
async function init() {
  const {rows, original, retrieved} = await (await fetch('../data/boundaries.json')).json();
  for (const name of [...new Set(rows.map(r => r.province))].sort()) $('province').add(new Option(name, name));
  let id = new URLSearchParams(location.search).get('id') || '59006';
  function render() {
    const totals=seats(rows, original, $('province').value);
    const tbody=$('seats').tBodies[0];
    $('seats').caption.textContent=$('province').value || 'Canada';
    tbody.replaceChildren();
    for (const [party, counts] of totals) {
      const tr=add(tbody,'tr','');
      add(tr,'th',party).scope='row';
      for (const count of counts) add(tr,'td',count);
    }
    const filtered = select(rows, $('q').value, $('province').value, $('lead').value);
    $('display').hidden = !filtered.length;
    $('count').textContent = filtered.length
      ? 'Of ' + filtered.length + ' matching ridings, ' + filtered.filter(r => r.first !== r.winner).length + ' had different first-place parties in the estimate and the actual count.'
      : 'No matching ridings. Try part of a name or clear the filters.';
    if (!filtered.length) return;
    $('riding').replaceChildren(...filtered.map(r => new Option(r.name + ' · ' + r.id, r.id)));
    const record = filtered.find(r => r.id === id) || filtered[0];
    $('riding').value = record.id;
    draw(record, retrieved);
  }
  $('compare').onsubmit = e => e.preventDefault();
  $('compare').oninput = render;
  $('compare').onreset = () => { id = '59006'; setTimeout(render, 0); };
  $('riding').onchange = () => { id = $('riding').value; draw(rows.find(r => r.id === id), retrieved); };
  render();
}
init().catch(() => { $('count').textContent = 'The comparison could not load. Retry or open the Elections Canada tables below.'; });
