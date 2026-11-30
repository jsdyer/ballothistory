import json
from pathlib import Path
import sys
import unittest
import xml.etree.ElementTree as ET
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from build import ROOT,build,match

class PublicationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):build()

    def test_real_examples_are_canonical_and_linked(self):
        cfg=json.loads((ROOT/'web/config.json').read_text())
        urls=[n.text for n in ET.parse(ROOT/'dist/sitemap.xml').findall('./{*}url/{*}loc')]
        base='https://coolcode.ca/'+cfg['id']+'/'
        for page in cfg['pages']:
            path='results/'+page['slug']+'/'
            self.assertIn(base+path,urls)
            html=(ROOT/'dist'/path/'index.html').read_text()
            self.assertIn('rel="canonical" href="'+base+path+'"',html)
            self.assertIn('<tbody><tr>',html)
            self.assertIn(base+path,(ROOT/'dist/index.html').read_text())
        self.assertFalse('{{' in (ROOT/'dist/index.html').read_text())

    def test_shards_cover_the_capture_and_are_nonempty(self):
        data=ROOT/'web/data'; index=json.loads((data/'index.json').read_text())
        self.assertEqual(index['count'],sum(g['count'] for g in index['groups']))
        for group in index['groups']:
            rows=json.loads((data/group['file']).read_text())
            self.assertTrue(rows)
            self.assertTrue(all(row[1]==group['label'] for row in rows))


    def test_2024_bc_summary_reconciles_with_published_district_results(self):
        data = ROOT / 'web/data'
        index = json.loads((data / 'index.json').read_text())
        group = next(group for group in index['groups'] if group['label'] == 'BC 2024')
        rows = json.loads((data / group['file']).read_text())
        self.assertEqual(len({row[0] for row in rows}), 93)
        close_race = next(row for row in rows if row[0] == 'Surrey-Guildford')
        self.assertEqual(close_race[3:8], ['Garry Begg · BC NDP', 8947, 22, 19066, 50.76])

    def test_ontario_2025_candidate_and_district_totals(self):
        data = ROOT / 'web/data'
        group = next(g for g in json.loads((data/'index.json').read_text())['groups']
                     if g['label'] == 'Ontario 2025')
        rows = json.loads((data/group['file']).read_text())
        self.assertEqual(len({row[8] for row in rows}), 124)
        self.assertEqual(sum(row[6] for row in rows), 5022142)
        ajax = next(row for row in rows if row[0] == 'Ajax')
        self.assertEqual(ajax[3:8], ['ROBERT CERJANEC · Ontario Liberal Party', 18499, 331, 41142, 41.56])
        for row in rows:
            key = row[9]
            bucket = sum(map(ord, key)) % 257
            candidates = json.loads((data/'details'/f'{bucket}.json').read_text())[key]
            self.assertEqual(sum(candidate[1] for candidate in candidates), row[6])
