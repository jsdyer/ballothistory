from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from build import ROOT, read
from coincidences import matching_counts


class CountTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.path=ROOT/'web/data'
        cls.cfg=read(ROOT/'web/config.json')
        cls.rows=[r for g in read(cls.path/'index.json')['groups'] for r in read(cls.path/g['file'])]
        cls.data=matching_counts(cls.rows,cls.cfg,cls.path)

    def test_archived_coincidences(self):
        d=self.data
        self.assertNotIn('fed-2025-24073',d['results'])
        self.assertEqual(d['count'],1356)
        trio=[d['results'][k] for k in d['pairs']['winner']['28702']]
        self.assertEqual([(r['code'],r['winner'],r['second'],r['lead'],r['valid']) for r in trio],
                          [('59016',28702,27620,1082,58841),('47014',28702,5338,23364,37013),
                           ('35097',28702,9628,19074,45720)])
        self.assertEqual(d['closest']['2019'],153)
        self.assertEqual(d['pairs']['lead']['153'],['fed-2019-59023','fed-2019-60001'])
        self.assertEqual(set(d['pairs']['valid']['50635']),{'fed-2019-24020','fed-2019-35098'})
        for field, pairs in d['pairs'].items():
            for count,keys in pairs.items():
                self.assertGreaterEqual(len(set(keys)),2)
                self.assertTrue(all(d['results'][key][field]==int(count) for key in keys))

    def test_reordering_and_bad_summary(self):
        self.assertEqual(self.data,matching_counts(reversed(self.rows),self.cfg,self.path))
        rows=[r.copy() for r in self.rows]
        next(r for r in rows if r[9]=='fed-2025-59016')[5]+=1
        with self.assertRaisesRegex(ValueError,'Candidate votes disagree'):
            matching_counts(rows,self.cfg,self.path)
