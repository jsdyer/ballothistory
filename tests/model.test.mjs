import test from 'node:test';
import assert from 'node:assert/strict';
import {selectRows,sourceLink,orderedResults} from '../web/model.mjs';
test('search supports new records, accents, extra words and exact facets',()=>{
 const rows=[['Montréal','QC','2023',51],['Halifax','NS','2025',17],['Other','QC','2025',27]];
 assert.deepEqual(selectRows(rows,'montreal 51','2023',2),[rows[0]]);
 assert.deepEqual(selectRows(rows,'','2025',2),rows.slice(1));
 assert.deepEqual(selectRows(rows,'other','',2),[rows[2]]);
});
test('external source links must use a public web scheme',()=>{
 assert.equal(sourceLink('javascript:alert(1)'),'');
 assert.equal(sourceLink('https://user:pw@example.org/'),'');
 assert.equal(sourceLink('https://example.org/'),'https://example.org/');
});
test('order works across all matches, keeps ties stable and leaves missing values last',()=>{
 const rows = [
   ['West','','','',5,3,42,''],
   ['École','','','',11,1,50,0],
   ['Bay','','','',9,1,45,23.2],
   ['Oak','','','',8,4,60,null]
 ];
 const names = order => orderedResults(rows,order).map(r=>r[0]);
 assert.deepEqual(names('closest'),['École','Bay','West','Oak']);
 assert.deepEqual(names('widest'),['Oak','West','École','Bay']);
 assert.deepEqual(names('turnout'),['Bay','École','West','Oak']);
 assert.deepEqual(names('riding'),['Bay','École','Oak','West']);
 assert.deepEqual(names('unknown'),['West','École','Bay','Oak']);
 assert.deepEqual(rows.map(r=>r[0]),names(''));
});
