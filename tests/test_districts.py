import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from build import ROOT, check_ridings


class DistrictLinks(unittest.TestCase):
    def test_crosswalk_rejects_changed_totals_geographies_and_identifiers(self):
        comparison = json.loads((ROOT/'web/data/boundaries.json').read_text())['rows']
        rows = [[None, 'Federal 2025', d['province'], None, None, None,
                 sum(d['actual'].values()), None, d['id'], 'fed-2025-'+d['id']]
                for d in comparison]
        check_ridings(rows, comparison)
        with self.assertRaises(ValueError):
            check_ridings([*rows, rows[0]], [*comparison, comparison[0]])
        for column, value in [(1, 'Federal 2021'), (2, 'Elsewhere'), (6, rows[0][6]+1),
                              (8, rows[1][8]), (9, rows[1][9])]:
            with self.subTest(column=column):
                wrong = rows[0].copy()
                wrong[column] = value
                with self.assertRaises(ValueError):
                    check_ridings([wrong, *rows[1:]], comparison)
