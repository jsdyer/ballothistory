import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {select,shares,sum} from '../web/boundaries-model.mjs';
const {rows} = JSON.parse(readFileSync('web/data/boundaries.json'));
test('all districts, valid votes, missing parties and first-place changes', () => {
  assert.equal(new Set(rows.map(r => r.id)).size,343);
  assert.equal(select(rows,'','','different').length,58);
  const [r]=select(rows,'cloverdale langley','British Columbia','different');
  assert.equal(r.id,'59006');
  assert.equal(shares(r).find(p=>p.party==='Green').delta,null);
  assert.ok(Math.abs(shares(r).reduce((a,p)=>a+p.old,0)-100)<1e-8);
  assert.equal(sum(select(rows,'10001','','')[0].estimated),35214);
  assert.ok(select(rows,'quebec','','').length>0);
});
import {seats} from '../web/boundaries-model.mjs';
test('original seats and both 343-riding results retained',()=>{
  const {original}=JSON.parse(readFileSync('web/data/boundaries.json'));
  assert.deepEqual(seats(rows,original,'').at(-1)[1],[338,343,343]);
  assert.deepEqual(seats(rows,original,'British Columbia').at(-1)[1],[42,43,43]);
});
