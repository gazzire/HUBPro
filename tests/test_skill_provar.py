import os
import unittest
from pathlib import Path
from unittest import mock

from hubpro import skills

FOLDER = Path(__file__).resolve().parent.parent / "skills"


class Provar(unittest.TestCase):
    def test_hubpro_loads_the_skill(self):
        with mock.patch.dict(os.environ, {"HUBPRO_SKILLS": str(FOLDER)}):
            self.assertIn("Provar antes de dizer pronto", str(skills.load_skill({"name": "provar"})))


if __name__ == "__main__":
    unittest.main()
