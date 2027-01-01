import pathlib
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "hooks"))
import coauthor_guard as guard  # noqa: E402

L = guard.LINE


class Guard(unittest.TestCase):
    def setUp(self):
        patcher = mock.patch.object(guard, "released", return_value=False)
        self.released = patcher.start()
        self.addCleanup(patcher.stop)

    def ok(self, command, cwd=""):
        self.assertIsNone(guard.decide(command, cwd), command)

    def no(self, command, cwd=""):
        result = guard.decide(command, cwd)
        self.assertIsNotNone(result, command)
        self.assertEqual(result[0], "deny")

    def test_commit_without_line(self):
        self.no('git commit -m "x"')
        self.no('cd a && git -C "b c" commit -am x')
        self.no("git commit")

    def test_commit_with_line(self):
        self.ok(f'git commit -m "x" -m "{L}"')
        self.ok(f'git commit -m "x\n\n{L}"')
        self.ok(f"git commit -F - <<'EOF'\nx\n\n{L}\nEOF")
        self.ok(f"git commit -m @'\nx\r\n\r\n{L}\r\n'@")
        self.ok(f'git commit -m x --trailer "{L}"')

    def test_wrong_line(self):
        self.no(f'git commit -m "x\n{L}"')
        self.no('git commit -m x -m "Co-Authored-By: Claude Sonnet 5.6 <noreply@anthropic.com>"')
        self.no(f'git commit -m x -m "{L}" -m "{L}"')

    def test_message_file(self):
        with tempfile.TemporaryDirectory() as d:
            pathlib.Path(d, "good").write_text(f"x\n\n{L}\n", encoding="utf-8")
            pathlib.Path(d, "bad").write_text("x\n", encoding="utf-8")
            self.ok("git commit -F good", d)
            self.no("git commit -F bad", d)

    def test_other_commands(self):
        self.ok("git log --grep commit")
        self.ok('rg "git commit" .')
        self.ok("git commit-tree abc")

    def test_release(self):
        self.released.return_value = True
        self.ok('git commit -m "x"')
        self.no(f"Set-Content {guard.RELEASE} ok")


if __name__ == "__main__":
    unittest.main()
