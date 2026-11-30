"""Regressions for scanned destinations that differ from stable favorite keys."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import catalog


class ReviewedLinkTests(unittest.TestCase):
    def test_scan_resume_merge_keeps_key_and_uses_reviewed_target(self):
        legacy = 'https://www.freecadweb.org/'
        official = 'https://github.com/FreeCAD/FreeCAD/releases/latest'
        row = {'name': 'FreeCAD', 'url': legacy, 'officialUrl': official,
               'linkCheck': {'status': 'reachable', 'sourceUrl': official}}
        stale = {'name': 'FreeCAD', 'url': legacy, 'sourceTitle': 'Other site',
                 'linkCheck': {'status': 'reachable', 'sourceUrl': legacy}}
        self.assertEqual(catalog.merge([row], [stale]), [row])
        with tempfile.TemporaryDirectory() as tmp:
            input_path, output_path = Path(tmp)/'base.json', Path(tmp)/'scan.json'
            input_path.write_text(json.dumps([row]))
            output_path.write_text(json.dumps([stale]))
            argv = ['catalog.py', 'scan', '--input', str(input_path),
                    '--output', str(output_path), '--resume', '--source', 'web']
            final = 'https://github.com/FreeCAD/FreeCAD/releases/tag/1.0'
            body = b'<head><meta property="og:title" content="FreeCAD releases"></head>'
            with patch.object(sys, 'argv', argv), patch.object(
                catalog.Http, 'get', return_value=(200, {}, body, final)
            ) as get:
                catalog.main()
            get.assert_called_once_with(official, is_api=False)
            result = json.loads(output_path.read_text())
        merged, = catalog.merge([row], result)
        self.assertEqual(merged['url'], legacy)
        self.assertEqual(merged['officialUrl'], official)
        self.assertEqual(merged['linkCheck']['sourceUrl'], official)
        self.assertEqual(merged['linkCheck']['finalUrl'], final)
        self.assertEqual(merged['sourceTitle'], 'FreeCAD releases')

    def test_unreviewed_official_url_does_not_change_scan_target(self):
        legacy = 'https://www.freecadweb.org/'
        for row in [{'url': legacy, 'officialUrl': 'https://example.org/'},
                    {'url': 'https://github.com/a/b', 'officialUrl': 'https://example.org/'}]:
            self.assertEqual(catalog.scan_target(row), row['url'])


if __name__ == '__main__':
    unittest.main()
