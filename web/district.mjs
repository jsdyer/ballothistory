// District codes are re-used. Only the 45th general election is on this map.
export function electionDistrict(row) {
  return row[1]==='Federal 2025' && typeof row[8]==='string' && /^\d{5}$/.test(row[8])
    && row[9]==='fed-2025-'+row[8] ? row[8] : null;
}

export function districtActions(id, onMap=false) {
  const box=document.createElement('div');
  box.className='district-actions';
  function action(label,url) {
    const link=document.createElement('a');
    link.textContent=label;
    link.referrerPolicy='no-referrer';
    link.href=url;
    box.append(link);
  }
  if(id==='24073') {
    action('Terrebonne’s 2025 result was annulled. See Elections Canada’s notice.',
      'https://www.elections.ca/content.aspx?dir=pre&document=feb1326&lang=e&section=med');
    box.firstChild.className='annulled';
  }
  if(!onMap)action('2021 vs 2025 on the same map','./boundaries/?id='+id);
  action('Riding profile and census →','https://coolcode.ca/civiclookup/#riding='+id);
  action('House votes for this riding →','https://coolcode.ca/voterecord/#district='+id+'&session=45-1');
  return box;
}
