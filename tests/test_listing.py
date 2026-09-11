import importlib.util
import json
from pathlib import Path
import tempfile
import unittest


HELPER = Path(__file__).resolve().parents[1] / 'skills/makerworld-listing/scripts/build_listing.py'
spec = importlib.util.spec_from_file_location('listing', HELPER)
listing = importlib.util.module_from_spec(spec)
spec.loader.exec_module(listing)


class ListingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.model = self.root / 'cable clip & holder.3mf'
        # This helper copies bytes; slicer/geometry checks belong upstream.
        self.model.write_bytes(b'opaque project fixture')
        self.source = self.root / 'input.json'
        self.output = self.root / 'output'
        self.data = {'title': 'Cable clip <small>', 'description': 'Route a cable.\nKeep it accessible.',
                     'tags': ['cable clip', 'desk'], 'model': str(self.model),
                     'private_notes': 'Excluded input field'}

    def build(self):
        self.source.write_text(json.dumps(self.data), encoding='utf-8')
        return listing.build(self.source, self.output)

    def test_handoff_preserves_model_and_excludes_private_input(self):
        page = self.build().read_text(encoding='utf-8')
        self.assertEqual((self.output / self.model.name).read_bytes(), self.model.read_bytes())
        exported = json.loads((self.output / 'listing.json').read_text(encoding='utf-8'))
        self.assertEqual(set(exported), {'title', 'description', 'tags', 'model'})
        self.assertEqual(exported['model'], self.model.name)
        self.assertNotIn(str(self.root), page)
        self.assertIn('Cable clip &lt;small&gt;', page)
        self.assertIn('cable%20clip%20%26%20holder.3mf', page)
        self.assertEqual(len(list(self.output.iterdir())), 3)

    def test_existing_handoff_is_preserved(self):
        self.build()
        with self.assertRaises(FileExistsError):
            self.build()

    def test_invalid_input_leaves_no_output(self):
        for change in ({'model': 'missing.3mf'}, {'tags': [42]}, {'description': ''}):
            with self.subTest(change=change):
                original = self.data.copy()
                self.data.update(change)
                with self.assertRaises(ValueError):
                    self.build()
                self.assertFalse(self.output.exists())
                self.data = original

    def test_relative_model_path(self):
        self.data['model'] = self.model.name
        self.assertTrue(self.build().is_file())


if __name__ == '__main__':
    unittest.main()
