import test from 'node:test';
import assert from 'node:assert/strict';
import {readMatch,matchHash,compare,choices,insight} from '../web/matches.mjs';

const data={
  pairs:{winner:{15:['b','a','c'],25:['d','e']},lead:{4:['b','d']},valid:{50:['a','d']}},
  presets:{winner:15,lead:4,valid:50},closest:{2025:4},
  results:{
    a:{key:'a',name:'Alpha',year:'2025',winner:15,second:8,lead:7,valid:50},
    b:{key:'b',name:'Bravo',year:'2025',winner:15,second:11,lead:4,valid:30},
    c:{key:'c',name:'Charlie',year:'2021',winner:15,second:7,lead:8,valid:40},
    d:{key:'d',name:'Delta',year:'2025',winner:25,second:21,lead:4,valid:50},
    e:{key:'e',name:'Echo',year:'2025',winner:25,second:16,lead:9,valid:55}
  }
};

test('Winning counts hide another year until requested and keep exact numbers in the link',()=>{
  const state=readMatch(data,'#match=winner.15.top');
  assert.equal(matchHash(state),'#match=winner.15.top');
  const result=compare(data,state);
  assert.deepEqual(result.summary.map(r=>r.name),['Bravo','Alpha']);
  assert.equal(result.extra[0].name,'Charlie');
  assert.ok(result.summary.every(r=>r.scale===15));
  assert.match(insight(result,state,'a'),/answer is Bravo/);
  assert.match(insight(result,state,'b'),/You found it/);
  const more=readMatch(data,'#match=winner.15.full.more');
  assert.equal(compare(data,more).summary.length,3);
  assert.equal(matchHash(more),'#match=winner.15.full.more');
});
test('Shares use each riding’s valid count, not turnout or the sum of the first two',()=>{
  const state=readMatch(data,'#match=lead.4.full');
  const results=compare(data,state);
  assert.equal(results.closest,true);
  assert.deepEqual(results.summary.map(r=>r.scale),[30,50]);
  assert.equal(results.summary[0].other,4);
  assert.equal(results.summary[0].share,50);
  assert.equal(results.summary[1].points,8);
  assert.match(insight(results,state,'b'),/You found it/);
  const valid=readMatch(data,'#match=valid.50.top');
  assert.deepEqual(compare(data,valid).summary.map(r=>r.scale),[25,25]);
});
test('Unknown links fall back to one verified example and choices include added pairs',()=>{
  assert.deepEqual(readMatch(data,'#match=__proto__.constructor.toString'),readMatch(data,''));
  assert.equal(choices(data,'winner').length,2);
  assert.equal(readMatch(data,'#match=winner.25.match').count,'25');
});
