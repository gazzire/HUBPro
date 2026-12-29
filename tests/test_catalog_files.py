import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import build_catalog


class CatalogFilesTest(unittest.TestCase):
    def test_line_keeps_one_item_per_line(self):
        item = {"c": "SKL-1", "v": None, "n": "a|b", "de": "x\ny", "l": "https://github.com/o/r"}
        self.assertEqual(build_catalog.line(item), "SKL-1|UNCHECKED|a/b|x y|o/r")

    def test_split_respects_the_limit(self):
        parts = build_catalog.split(["x" * 40] * 10, limit=100)
        self.assertEqual(sum(map(len, parts)), 10)
        self.assertTrue(all(len("\n".join(p)) <= 100 for p in parts))

    def test_published_files_match_the_index(self):
        folder = ROOT / "docs" / "catalog"
        index = (folder / "index.txt").read_text(encoding="utf-8")
        names = sorted(p.name for p in folder.glob("*.txt") if p.name != "index.txt")
        self.assertTrue(names)
        for name in names:
            self.assertIn(build_catalog.SITE + name, index)
            self.assertLess(len((folder / name).read_text(encoding="utf-8")), 81000, name)


if __name__ == "__main__":
    unittest.main()
