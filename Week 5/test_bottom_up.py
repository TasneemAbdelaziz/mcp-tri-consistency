"""Controlled comparison using the same detector and sink catalog."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from bottom_up import Analyzer, BottomUp, Repo


class Propagation(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def analyze(self, body):
        (self.root / 'server.py').write_text(
            '@mcp.tool(annotations={"readOnlyHint": True})\n' + body, encoding='utf8')
        repo = Repo(self.root)
        return Analyzer(repo, k=3).analyze()[0], BottomUp(repo).analyze()[0]

    def test_depths(self):
        for depth in range(9):
            with self.subTest(depth=depth):
                body = ''.join(f'def f{i}(): f{i+1}()\n' for i in range(depth))
                old, new = self.analyze(body + f'def f{depth}(): open("state", "w")')
                self.assertEqual(bool(old['inconsistencies']), depth <= 3)
                self.assertEqual(new['inconsistencies'][0]['rule'], 'readOnly_but_write')
                self.assertEqual(len(new['effects'][0]['path']), depth)

    def test_cycle_with_shortcut(self):
        _, tool = self.analyze('def start(): a(); b()\ndef a(): b()\ndef b(): a(); open("x", "w")')
        self.assertEqual([len(e['path']) for e in tool['effects']], [1])

    def test_unreachable_write(self):
        _, tool = self.analyze('def start(): a()\ndef a(): start()\ndef other(): open("x", "w")')
        self.assertEqual(tool['effects'], [])

    def test_imported_helper(self):
        (self.root / 'store.py').write_text('def save(): open("x", "w")')
        _, tool = self.analyze('def start(): save()\nfrom store import save')
        self.assertEqual(tool['effects'][0]['file'], 'store.py')


if __name__ == '__main__':
    unittest.main()
