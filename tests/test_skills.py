import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from hubpro import server

ITEM = {"c": "SKL-0001", "n": "acme/review", "l": "https://github.com/acme/review", "v": "VERMELHO"}


def text_of(tool, **args):
    return server.call(tool, args)["content"][0]["text"]


class SkillsTest(unittest.TestCase):
    def test_local_skill(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "proof").mkdir()
            (Path(tmp) / "proof" / "SKILL.md").write_text("---\ndescription: Proofread text\n---\nBody", encoding="utf-8")
            with mock.patch.dict(os.environ, {"HUBPRO_SKILLS": tmp}):
                self.assertIn("proof: Proofread text", text_of("my_skills", query="proofread"))
                self.assertIn("Body", text_of("load_skill", name="proof"))
                self.assertTrue(server.call("load_skill", {"name": "../x"})["isError"])

    def test_third_party_needs_approval(self):
        tree = {"tree": [{"path": "skills/a/SKILL.md"}]}
        with mock.patch("hubpro.library.find", return_value=ITEM), mock.patch("hubpro.library.details", return_value=[]), \
                mock.patch("hubpro.web.get_json", return_value=tree) as listing, \
                mock.patch("hubpro.web.get", return_value="SKILL BODY"):
            first = text_of("load_library_skill", code="SKL-0001")
            self.assertIn("RED", first)
            self.assertNotIn("SKILL BODY", first)
            listing.assert_not_called()
            self.assertIn("SKILL BODY", text_of("load_library_skill", code="SKL-0001", confirm=True))


if __name__ == "__main__":
    unittest.main()
