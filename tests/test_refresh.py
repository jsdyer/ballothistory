import importlib.util
import io
import json
from urllib.error import HTTPError
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import store_data


class RefreshTests(unittest.TestCase):
    @unittest.skipUnless(importlib.util.find_spec('pypdf'), 'Install the refresh requirements to test PDF support')
    def test_reader_handles_public_ontario_pdf_encryption(self):
        from pypdf import PdfReader, PdfWriter
        fixture = io.BytesIO()
        writer = PdfWriter()
        writer.add_blank_page(72, 72)
        writer.add_metadata({'/Title': 'Public return'})
        writer.encrypt('', algorithm='AES-128')
        writer.write(fixture)
        self.assertEqual(PdfReader(fixture).metadata.title, 'Public return')


    def test_pdf_negotiation_retries_once_and_keeps_source_url(self):
        url = 'https://example.org/report.pdf'
        denied = HTTPError(url, 406, 'Not Acceptable', {}, None)
        with TemporaryDirectory() as folder, patch.object(store_data.time, 'sleep'), \
                patch.object(store_data, 'urlopen', side_effect=[denied, io.BytesIO(b'%PDF')]) as fetch:
            path = store_data.Sources(folder).get('report.pdf', url)
            self.assertEqual(path.read_bytes(), b'%PDF')
            requests = [call.args[0] for call in fetch.call_args_list]
            self.assertEqual([r.full_url for r in requests], [url, url])
            self.assertIn('application/pdf', requests[0].get_header('Accept'))
            self.assertEqual(requests[1].get_header('Accept'), '*/*')

    def test_persistent_rejection_still_fails_collection(self):
        denied = HTTPError('https://example.org', 406, 'Not Acceptable', {}, None)
        with TemporaryDirectory() as folder, patch.object(store_data.time, 'sleep'), \
                patch.object(store_data, 'urlopen', side_effect=denied) as fetch:
            with self.assertRaises(HTTPError):
                store_data.Sources(folder).get('report.pdf', 'https://example.org')
            self.assertEqual(fetch.call_count, 2)

    def test_same_day_identical_capture_is_stable_and_changed_detail_is_published(self):
        with TemporaryDirectory() as folder, patch.object(store_data, 'ROOT', Path(folder)):
            web = Path(folder) / 'web'
            web.mkdir()
            (web / 'config.json').write_text(json.dumps({'columns': ['id', 'group']}))
            detail = {'days': 2}

            def collect(sources, config, stage):
                store_data.dump(stage / 'details' / 'example.json', detail)
                return [['id', 'Example']], 'published edition'

            store_data.publish(collect)
            index = web / 'data' / 'index.json'
            first = json.loads(index.read_text())
            first['checked_at'] = first['checked_at'][:10] + 'T00:00:00+00:00'
            store_data.dump(index, first)
            store_data.publish(collect)
            self.assertEqual(json.loads(index.read_text()), first)
            detail['days'] = 3
            store_data.publish(collect)
            self.assertEqual(json.loads((web / 'data/details/example.json').read_text()), detail)
