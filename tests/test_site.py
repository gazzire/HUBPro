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

    def test_tagline_is_the_same_everywhere(self):
        html = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
        for readme, text in (("README.md", "HUBPro: a tool that gives Claude new powers."),
                             ("README.pt-BR.md", "HUBPro: uma ferramenta que dá poderes ao Claude.")):
            self.assertIn(text, (ROOT / readme).read_text(encoding="utf-8"))
            self.assertIn(text, html)

    def test_readmes_list_every_tool(self):
        for readme in ("README.md", "README.pt-BR.md"):
            text = (ROOT / readme).read_text(encoding="utf-8")
            self.assertLess(text.index("git clone https://github.com/gazzire/HUBPro"),
                            text.index("claude mcp add"), readme)
        for readme in ("README.md", "README.pt-BR.md"):
            text = (ROOT / readme).read_text(encoding="utf-8")
            for name in server.tools():
                self.assertIn("`%s`" % name, text, "%s missing in %s" % (name, readme))


if __name__ == "__main__":
    unittest.main()
