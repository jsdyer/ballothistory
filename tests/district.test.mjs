import test from 'node:test';
import assert from 'node:assert/strict';
import {electionDistrict} from '../web/district.mjs';

test('A reused district code only links from the matching 2025 federal record',()=>{
  const row=(election,id='12006',key='fed-2025-12006')=>[null,election,,,,,,,id,key];
  assert.equal(electionDistrict(row('Federal 2025')),'12006');
  for(const other of ['Federal 2021','Ontario 2025','Federal 2019',null])
    assert.equal(electionDistrict(row(other)),null);
  for(const code of ['012006','12006?','12007',12006,null])
    assert.equal(electionDistrict(row('Federal 2025',code)),null);
  assert.equal(electionDistrict(row('Federal 2025','12006','fed-2021-12006')),null);
});
