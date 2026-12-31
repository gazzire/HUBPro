import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
from install_hooks import update  # noqa: E402

OTHER = {"matcher": "Bash", "hooks": [{"type": "command", "command": "echo mine"}]}


class InstallTest(unittest.TestCase):
    def test_install_twice_then_remove_keeps_what_was_there(self):
        settings = {"theme": "auto", "hooks": {"PreToolUse": [OTHER]}}
        update(update(settings))
        self.assertEqual(len(settings["hooks"]["PreToolUse"]), 5)
        update(settings, remove=True)
        self.assertEqual(settings, {"theme": "auto", "hooks": {"PreToolUse": [OTHER]}})

    def test_remove_on_empty_settings_adds_nothing(self):
        self.assertEqual(update({}, remove=True), {})


if __name__ == "__main__":
    unittest.main()
