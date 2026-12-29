import re
import unittest
from pathlib import Path

from hubpro import server

ROOT = Path(__file__).resolve().parents[1]


class SiteTest(unittest.TestCase):
    def test_local_files_exist(self):
        html = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
        for name in re.findall(r'(?:href|src)="(?!https?:)([^"]+)"', html):
            self.assertTrue((ROOT / "docs" / name).is_file(), name)

    def test_search_never_builds_html_from_catalog_text(self):
        script = (ROOT / "docs" / "search.js").read_text(encoding="utf-8")
        for risky in ("innerHTML", "outerHTML", "insertAdjacentHTML", "document.write", "eval("):
            self.assertNotIn(risky, script)

    def test_readmes_list_every_tool(self):
        for readme in ("README.md", "README.pt-BR.md"):
            text = (ROOT / readme).read_text(encoding="utf-8")
            for name in server.tools():
                self.assertIn("`%s`" % name, text, "%s missing in %s" % (name, readme))


if __name__ == "__main__":
    unittest.main()
