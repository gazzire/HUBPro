import json
import unittest
from unittest import mock

from hubpro import library, server

ITEM = {"c": "SKL-0001", "n": "acme/review", "t": "Skill", "l": "https://github.com/acme/review",
        "d": "Revisa texto", "de": "Reviews text", "e": 3, "o": "", "v": "AMARELO", "m": 1}
PAGE = "<script>const D=%s;\nlet x;</script>" % json.dumps([ITEM])
DETAILS = {"p": [{"commit": "abcdef123", "data": "2026-12-23",
                  "riscos": [["alto", "x", "SKILL.md", "y", "Talks about keys.", "z"]]}]}


class LibraryTest(unittest.TestCase):
    def setUp(self):
        library._cache.clear()
        for name, value in (("get", PAGE), ("get_json", DETAILS)):
            patch = mock.patch("hubpro.web." + name, return_value=value)
            patch.start()
            self.addCleanup(patch.stop)

    def test_search_shows_risk(self):
        text = server.call("search_library", {"query": "review"})["content"][0]["text"]
        self.assertIn("SKL-0001", text)
        self.assertIn("YELLOW", text)

    def test_check_shows_findings(self):
        text = server.call("check_item", {"code": "skl-0001"})["content"][0]["text"]
        self.assertIn("Talks about keys.", text)

    def test_unknown_code(self):
        self.assertTrue(server.call("check_item", {"code": "SKL-9"})["isError"])


if __name__ == "__main__":
    unittest.main()
