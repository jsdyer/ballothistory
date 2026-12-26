import {electionDistrict,districtActions} from './district.mjs';
import {selectRows, sourceLink, orderedResults} from './model.mjs?v=returns2';
const base = new URL('./', import.meta.url);
const $ = id => document.getElementById(id);
const group = $('group'), facet = $('facet'), query = $('query'), output = $('rows'), status = $('status');
const params = new URLSearchParams(location.search);
const order = $('order');
let matches = [];
let rows = [], found = [], page = 0, serial = 0;
const take = 20;
const cached = new Map();

async function fetchJSON(path) {
  const response = await fetch(new URL(path, base));
  if (!response.ok) throw new Error('Download failed');
  return response.json();
}
function el(tag, text) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  return node;
}
function options(select, labels, first) {
  select.replaceChildren();
  if (first) select.add(new Option(first, ''));
  for (const label of labels) select.add(new Option(label, label));
}
function field(dl, label, value, style) {
  const pair = el('div');
  pair.className = style;
  pair.append(el('dt', label), el('dd', String(value)));
  dl.append(pair);
}
function draw(cfg) {
  output.replaceChildren();
  for (const row of found.slice(page * take, (page + 1) * take)) {
    const item = el('li'), title = el('h3', row[0]), details = el('dl');
    const district=electionDistrict(row);
    const labels=district==='24073'?{3:'Original leader (annulled result)',4:'Leader votes'}:{};
    const edition = el('p', row[1] + '  ·  ' + row[2] + (row[8] ? '  ·  District ' + row[8] : ''));
    edition.className = 'byline';
    if (district === '24073') edition.append(el('strong', 'Original result annulled'));
    for (const i of cfg.show) {
      if ([1, 2, 8].includes(i)) continue;
      const raw = row[i];
      const value = Number.isFinite(raw) ? raw.toLocaleString('en-CA') + (i === 7 ? '%' : '') : raw;
      if (value || i === 7) field(details, labels[i] || cfg.columns[i], value || 'Unreported', 'col-' + i);
    }
    item.append(edition, title, details);
    for (const [i,label] of cfg.links || []) {
      const url = sourceLink(row[i]);
      if (url) { const a=el('a', label); a.href=url; item.append(a, document.createTextNode(' ')); }
    }
    if (cfg.detailFile && row[cfg.detailFile]) {
      const more=el('details'); more.append(el('summary',cfg.detailLabel));
      more.addEventListener('toggle', async () => {
        if (!more.open || more.dataset.loaded) return;
        more.dataset.loaded='yes';
        const message = el('p', 'Loading candidate votes…');
        message.setAttribute('role', 'status');
        more.querySelector('p')?.remove();
        more.append(message);
        try {
          const key = String(row[cfg.detailFile]);
          const bucket = [...key].reduce((sum, c) => sum + c.codePointAt(0), 0) % 257;
          const detail = (await fetchJSON('data/details/'+bucket+'.json'))[key];
          const wrapper=el('div'); wrapper.className='scroll';
          const table=el('table'), head=el('tr');
          for (const label of cfg.detailColumns) head.append(el('th',label));
          const thead=el('thead');
          thead.append(head);const tbody=el('tbody');
          for (const [candidate, votes, share] of detail) {
            const tr = el('tr'), name = el('td', candidate);
            if (Number.isFinite(share) && share >= 0 && share <= 100) {
              const track = el('div'), bar = el('span');
              track.className = 'share-track';
              track.setAttribute('aria-hidden', 'true');
              bar.style.width = share + '%';
              track.append(bar);
              name.append(track);
            }
            tr.append(name, el('td', votes == null ? 'Unreported' : votes.toLocaleString('en-CA')),
              el('td', share == null ? 'Unreported' : share + '%'));
            tbody.append(tr);
          }
          table.append(thead,tbody);wrapper.append(table);message.replaceWith(wrapper);
        } catch {delete more.dataset.loaded;message.textContent='Could not load the votes. Reopen to retry.';}
      }); item.append(more);
    }
    if (district) item.append(districtActions(district));
    output.append(item);
  }
  status.textContent = found.length ? found.length.toLocaleString('en-CA')+(found.length===1?' match':' matches')+' · Showing '+(page*take+1)+'–'+Math.min((page+1)*take,found.length) : 'No matches. Try another search or change the filters.';
  $('prev').disabled=page===0; $('next').disabled=(page+1)*take>=found.length;
}
async function main() {
  const [cfg,index] = await Promise.all([fetchJSON('config.json'),fetchJSON('data/index.json')]);
  options(group,index.groups.map(i=>i.label),cfg.allowAll?'All '+cfg.groupLabel.toLowerCase():'');
  const requested=params.get('group'); const defaults=cfg.defaultGroup;
  const hasSearch=['q','facet','extra','scope'].some(k=>params.has(k));
  group.value=!requested&&cfg.allowAll&&hasSearch?'':index.groups.some(g=>g.label===requested)?requested:(index.groups.some(g=>g.label===defaults)?defaults:(cfg.allowAll?'':index.groups.at(-1).label));
  query.value=params.get('q')||'';
  order.value = params.get('order') || '';
  if (order.selectedIndex < 0) order.value = '';
  function reorder() {
    page = 0;
    found = orderedResults(matches, order.value);
    $('sort-note').hidden = order.value !== 'turnout' || !matches.some(row => !Number.isFinite(row[7]));
    draw(cfg);
  }
  function filter(updateURL) {
    page=0;
    const extra = $('extra')?.value;
    const near = $('radius')?.value;
    const lat = $('latitude')?.value, lon = $('longitude')?.value;
    if (near && (!lat || !lon)) {status.textContent='Enter latitude and longitude to search within this radius.'; output.replaceChildren(); found=[]; $('next').disabled=true; $('prev').disabled=true; return;}
    const rad = degree => degree * Math.PI / 180;
    function inRadius(row) {
      if (!near) return true;
      if (!row[10] || !row[11]) return false;
      const a=Math.sin(rad(row[10]-Number(lat))/2)**2 + Math.cos(rad(Number(lat)))*Math.cos(rad(row[10]))*Math.sin(rad(row[11]-Number(lon))/2)**2;
      return 12742*Math.asin(Math.sqrt(Math.min(1,a)))<=Number(near);
    }
    matches=selectRows(rows,query.value,facet.value,cfg.facetIndex,r=>(!extra||r[cfg.extraFacet]===extra)&&inRadius(r));
    if(updateURL) {
      const url=new URL(location.href);
      url.hash='';
      for(const [key,val] of [['group',group.value],['facet',facet.value],['q',query.value.trim()],['extra',extra],['order',order.value]]) {
        if(val) url.searchParams.set(key,val); else url.searchParams.delete(key);
      }
      if(!group.value && cfg.allowAll) url.searchParams.set('scope','all'); else url.searchParams.delete('scope');
      history.replaceState(null,'',url);
    }
    reorder();
  }
  async function load(selectedFacet='', updateURL=true, selectedExtra='') {
    const seq=++serial;
    order.disabled = true;
    facet.disabled = true;
    $('form').querySelectorAll('button').forEach(button => {button.disabled = true;});
    $('sort-note').hidden = true;
    status.textContent='Loading records…'; output.replaceChildren(); $('prev').disabled=true; $('next').disabled=true;
    try {
      const list=index.groups.filter(g=>!group.value||g.label===group.value);
      const data=await Promise.all(list.map(async g=>{
        if(!cached.has(g.file)) cached.set(g.file,await fetchJSON('data/'+g.file));
        return cached.get(g.file);
      }));
      if(seq!==serial)return;
      rows=data.flat(); const values=[...new Set(rows.map(r=>String(r[cfg.facetIndex]??'')).filter(Boolean))].sort((a,b)=>a.localeCompare(b,'en',{numeric:true}));
      options(facet,values,'All'); facet.value=values.includes(selectedFacet)?selectedFacet:'';
      if ($('extra')) {
        const choices=[...new Set(rows.map(r=>r[cfg.extraFacet]).filter(Boolean))].sort();
        options($('extra'),choices,'All'); $('extra').value=choices.includes(selectedExtra)?selectedExtra:'';
      }
      order.disabled = false;
      facet.disabled = false;
      $('form').querySelectorAll('button').forEach(button => {button.disabled = false;});
      filter(updateURL);
    } catch { if(seq===serial){ rows=[];found=[];status.textContent='Could not load these records. Choose another group or reload to retry.'; } }
  }
  group.addEventListener('change',()=>load(facet.value));
  order.addEventListener('change', () => {
    const url = new URL(location.href);
    url.hash='';
    if (order.value) url.searchParams.set('order', order.value);
    else url.searchParams.delete('order');
    history.replaceState(null, '', url);
    reorder();
  });
  $('extra')?.addEventListener('change',()=>filter(true));
  facet.addEventListener('change',()=>filter(true));
  $('form').addEventListener('submit',e=>{e.preventDefault();filter(true);
    if (matchMedia('(max-width: 46rem)').matches) {
      status.focus({preventScroll:true});
      document.querySelector('.result-head').scrollIntoView({block:'start'});
    }
  });
  $('clear').addEventListener('click',()=>{query.value='';facet.value='';order.value='';if($('extra'))$('extra').value='';if($('radius'))$('radius').value='';filter(true);query.focus();});
  for(const [id,step] of [['prev',-1],['next',1]]) $(id).addEventListener('click',()=>{page+=step;draw(cfg);status.focus();});
  await load(params.get('facet')||'',false,params.get('extra')||'');
  if(location.hash==='#rows' && found.length===1 && found[0][cfg.detailFile]===query.value) {
    const details=output.querySelector('details');
    if(details) details.open=true;
    output.scrollIntoView();
  }
}
main().catch(()=>{status.textContent='The search index could not be loaded. The saved results below are available.';});
