import {number, categories, stages, readMatch, matchHash, compare, choices, insight} from './matches.mjs';
const $ = id => document.getElementById(id);
function el(tag,text) {
  const node=document.createElement(tag);
  if (text!==undefined) node.textContent=text;
  return node;
}
function link(label,href) {
  const node=el('a',label);
  node.href=href;
  return node;
}
function pct(x) {return x.toFixed(2)+'%';}
function card(row, state, pointDigits, reveal) {
  const {metric,stage}=state;
  const box=el('div');
  box.className='race';
  const target='?'+new URLSearchParams({group:'Federal '+row.year,q:row.key})+'#rows';
  const name=el('h3');
  name.append(link(row.name,target));
  box.append(el('small',[row.year,row.province,'District '+row.code].join(' · ')),name);
  function bar(label,votes,pattern) {
    const line=el('div');
    line.className='number-line';
    const count=el('strong',number(votes));
    line.append(el('span',label),count);
    const track=el('div');
    track.className='track';
    track.setAttribute('aria-hidden','true');
    const ink=el('span');
    ink.className=pattern;
    ink.style.width=(100*votes/row.scale)+'%';
    track.append(ink);
    box.append(line,track);
  }
  if(stage==='match') {
    bar(categories[metric],row[metric],'equal');
    const choose=el('button','My pick');
    choose.type='button';
    choose.className='pick';
    choose.setAttribute('aria-label','My pick · '+row.name+' '+row.year);
    choose.onclick=()=>reveal(row.key);
    box.append(choose);
  } else {
    bar('Winner',row.winner,'');
    bar('Second',row.second,'striped');
    if(stage==='full') bar('All others',row.other,'others');
    const result=el('p');
    result.className='lead';
    if(stage==='top') {
      result.append('Lead ',el('strong',number(row.lead)),' votes');
    } else {
      result.append('Winner ',el('strong',pct(row.share)),' of '+number(row.valid)+' valid votes');
      box.append(el('p','Gap of '+number(row.lead)+' votes · '+row.points.toFixed(pointDigits)+' percentage points'));
    }
    box.append(result);
  }
  return box;
}

function display(data) {
  const section=$('coincidence');
  let state=readMatch(data,location.hash);
  function update(changes,pick='') {
    state={...state,...changes};
    history.replaceState(null,'',matchHash(state));
    render(pick);
    if(pick) $('match-note').focus({preventScroll:true});
    if(section.getBoundingClientRect().top<0 || (pick && $('match-note').getBoundingClientRect().bottom>innerHeight)) {
      section.scrollIntoView();
    }
  }
  function buttons(container, entries, handler) {
    for(const [key,label] of Object.entries(entries)) {
      const b=el('button',label);
      b.type='button';
      b.dataset.value=key;
      b.onclick=()=>handler(key);
      container.append(b);
    }
  }
  buttons($('pair-types'),categories,metric=>update({metric,count:String(data.presets[metric]),extended:false,stage:'match'}));
  buttons($('pair-stages'),stages,stage=>update({stage}));
  $('pair-options').onchange=e=>update({count:e.target.value,extended:false,stage:'match'});
  $('include-year').onclick=()=>update({extended:!state.extended});
  $('random-pair').onclick=()=>{
    const alternatives=Object.keys(data.pairs[state.metric]).filter(c=>c!==state.count);
    if(alternatives.length) update({count:alternatives[Math.floor(Math.random()*alternatives.length)],extended:false,stage:'match'});
  };
  $('match-scope').textContent=number(data.count)+' federal district results · Source checked '+data.checked;
  function render(pick='') {
    const {metric,count,stage,extended}=state;
    const comparison=compare(data,state);
    const {summary,extra,largest,pointDigits}=comparison;
    const formatted=number(+count);
    const titles={
      winner:'Each winner got '+formatted+' votes.',
      lead:'Each race came down to '+formatted+' votes.',
      valid:'Each riding counted '+formatted+' valid votes.'
    };
    $('match-title').textContent=stage==='match' ? titles[metric] : {
      winner:'How close was a win with '+formatted+' votes?',
      lead:'What does a lead of '+formatted+' votes look like?',
      valid:'Same '+formatted+' valid votes. Same winning share?'
    }[metric];
    for(const [id,key] of [['pair-types',metric],['pair-stages',stage]]) {
      for(const b of $(id).children) b.setAttribute('aria-pressed',b.dataset.value===key);
    }
    const menu=$('pair-options');
    if(menu.dataset.metric!==metric) {
      menu.dataset.metric=metric;
      menu.replaceChildren();
      const groups=new Map();
      for(const choice of choices(data,metric)) {
        if(!groups.has(choice.edition)) {
          const group=el('optgroup');
          group.label=choice.edition;
          menu.append(group);
          groups.set(choice.edition,group);
        }
        groups.get(choice.edition).append(new Option(choice.text,choice.count));
      }
    }
    menu.value=count;
    $('pair-count').textContent='Try another match · '+menu.options.length+' in this list';
    $('random-pair').disabled=menu.options.length<2;
    const reveal=key=>update({stage:metric==='lead'?'full':'top'},key);
    $('races').replaceChildren(...summary.map(r=>card(r,state,pointDigits,reveal)));
    $('coincidence').dataset.stage=stage;
    $('match-scale').textContent={
      match:'Pick a riding to reveal the results, or choose Top two to skip the guess.',
      top:'Each bar runs from 0 to '+number(largest)+' votes. Subtract second place from first to get the lead.',
      full:'Each bar runs from 0 to 100% of that riding’s valid votes. Gap in percentage points = lead ÷ valid votes × 100.'
    }[stage];
    $('match-note').textContent=insight(comparison,state,pick);
    $('include-year').hidden=!extra.length;
    if(extra.length) $('include-year').textContent=extended ? 'Back to '+summary[0].year : 'Find the same count in '+extra[0].year+' →';
    $('match-link').href=location.pathname+matchHash(state);
    const sourceList=$('pair-sources');
    sourceList.replaceChildren();
    for(const year of new Set(summary.map(r=>r.year))) {
      const ref=el('p',year+' · '+summary.filter(r=>r.year===year).map(r=>r.code).join(' and ')+' · ');
      const tables=data.sources[year];
      ref.append(link('Table 11 · Districts (CSV)',tables['11']),' · ',link('Table 12 · Candidates (CSV)',tables['12']));
      sourceList.append(ref);
    }
    section.hidden=false;
  }
  function fromHash() {
    state=readMatch(data,location.hash);
    render();
    if(location.hash.startsWith('#match=')) section.scrollIntoView();
  }
  fromHash();
  window.addEventListener('hashchange',()=>{if(location.hash.startsWith('#match=')) fromHash();});
}
if(!location.search || location.hash.startsWith('#match=')) {
  fetch(new URL('data/matches.json',import.meta.url)).then(response=>response.ok?response.json():null)
    .then(data=>{if(data) display(data);}).catch(()=>{$('coincidence').hidden=true;});
}
