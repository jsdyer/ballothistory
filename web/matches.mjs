export const number = n => n.toLocaleString('en-CA');
export const categories = {winner:'Winning total',lead:'Lead',valid:'Valid votes'};
export const stages = {match:'Same number',top:'Top two',full:'All valid votes'};

export function readMatch(data, hash) {
  const [field,total,view,extra] = (new URLSearchParams(hash.slice(1)).get('match') || '').split('.');
  const metric = Object.hasOwn(categories,field) ? field : 'winner';
  const count = Object.hasOwn(data.pairs[metric],total) ? total : String(data.presets[metric]);
  return {metric,count,stage:Object.hasOwn(stages,view) ? view : 'match',extended:extra==='more'};
}

export function matchHash({metric,count,stage,extended}) {
  return '#match='+[metric,count,stage].join('.')+(extended?'.more':'');
}

export function compare(data,{metric,count,stage,extended}) {
  const all=data.pairs[metric][count].map(key=>data.results[key]);
  const sameYear=all.filter(r=>r.year===all[0].year);
  const primary=sameYear.length>1 ? sameYear : all;
  const extra=all.slice(primary.length);
  const races=extended ? all : primary;
  const largest=Math.max(...races.map(r=>r.winner));
  const summary=races.map(r=>({
    ...r,other:r.valid-r.winner-r.second,share:100*r.winner/r.valid,points:100*r.lead/r.valid,
    scale:stage==='full'?r.valid:stage==='top'?largest:r[metric]
  }));
  const pointDigits=new Set(summary.map(r=>r.points.toFixed(2))).size===races.length?2:4;
  const closest=metric==='lead' && races.every(r=>r.year===races[0].year && data.closest[r.year]===r.lead);
  return {summary,extra,largest,closest,pointDigits};
}

export function choices(data,metric) {
  return Object.entries(data.pairs[metric]).map(([count,keys])=>{
    const names=keys.map(key=>data.results[key]);
    const years=[...new Set(names.map(r=>r.year))];
    const recent=names.filter(r=>r.year===years[0]);
    const label=recent.length>1&&recent.length<names.length ? recent.map(r=>r.name).join(' / ')+' + earlier' :
      names.map(r=>r.name).join(' / ');
    return {count,edition:years.length===1?years[0]:'Several years',
      text:number(+count)+' · '+label};
  }).sort((a,b)=>b.edition.localeCompare(a.edition,'en',{numeric:true}) || +a.count-+b.count);
}

export function insight(comparison, state, pick='') {
  const {summary,closest}=comparison;
  const {metric,stage}=state;
  const rates=metric==='lead';
  const ranks=summary.toSorted((a,b)=>rates ? a.valid-b.valid : a.lead-b.lead);
  const first=ranks[0], last=ranks.at(-1);
  const intro=closest ? 'These were the closest federal races in '+first.year+'. ' : '';
  if(stage==='match') {
    return intro+(rates ? 'Where was the lead largest as a share of valid votes?' :
      'Which race had the smallest lead in votes?');
  }
  const decision=pick ? (pick===first.key?'You found it. ':'The answer is '+first.name+'. ') : '';
  if(rates) {
    return decision+intro+'The same '+number(first.lead)+' votes made up a larger share in '+first.name+
      ' because fewer valid votes were cast there.';
  }
  if(metric==='winner') {
    if(stage==='full') {
      const byShare=summary.toSorted((a,b)=>a.valid-b.valid);
      const high=byShare[0],low=byShare.at(-1);
      if(high.share>75 && low.share<50) {
        return 'The same winning count was over three quarters of valid votes in '+high.name+
          ' and under half in '+low.name+'.';
      }
      return 'Each winner received '+number(first.winner)+' votes. Those votes made up the largest share in '+high.name+'.';
    }
    return decision+'The runner-up in '+first.name+' received '+number(first.second-last.second)+
      ' more votes than the runner-up in '+last.name+'. That accounts for the entire difference between the winning margins.';
  }
  return decision+'With '+number(first.valid)+' valid votes in each riding, the closest finish was in '+first.name+
    '. The top two there were '+number(first.lead)+' votes apart.';
}
