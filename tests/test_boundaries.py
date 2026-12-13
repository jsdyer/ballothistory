from pathlib import Path
import unittest
import sys
import json
import tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from boundaries import ROOT, copy_checked

class Boundaries(unittest.TestCase):
    def test_snapshot_refresh_preserves_only_matching_results(self):
        details = {}
        for path in (ROOT / 'web/data/details').glob('*.json'):
            details.update(json.loads(path.read_bytes()))
        old=json.loads((ROOT/'web/data/group-9.json').read_bytes())
        with tempfile.TemporaryDirectory() as d:
            copy_checked(Path(d), details, old)
            self.assertEqual(len(json.loads((Path(d) / 'boundaries.json').read_bytes())['rows']),343)
            details['fed-2025-59001'][0][1] += 1
            with self.assertRaises(ValueError):
                copy_checked(Path(d), details, old)
