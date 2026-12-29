import re
import unittest
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1] / "docs"
SITE = "https://gazzire.github.io/HUBPro/"


class ClaudeTxtTest(unittest.TestCase):
    def test_every_own_link_exists_and_every_catalog_file_is_listed(self):
        text = (DOCS / "claude.txt").read_text(encoding="utf-8")
        linked = set(re.findall(re.escape(SITE) + r"(\S+?\.txt)", text))
        for name in linked:
            self.assertTrue((DOCS / name).is_file(), name)
        for path in (DOCS / "catalog").glob("*.txt"):
            self.assertIn("catalog/" + path.name, linked)


if __name__ == "__main__":
    unittest.main()
