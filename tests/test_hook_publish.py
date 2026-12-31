import unittest

try:
    from tests.hook_helpers import run_hook
except ImportError:
    from hook_helpers import run_hook


class PublishGuardTest(unittest.TestCase):
    def check(self, command):
        return run_hook("publish_guard.py", {"tool_name": "Bash", "tool_input": {"command": command}})

    def test_asks_before_publishing(self):
        for command in ("git push", 'git -C "C:/a b" push -u origin x', "gh pr create --fill",
                        "gh pr merge 3 --merge", "npm publish", "wrangler pages deploy ."):
            self.assertEqual(self.check(command), "ask", command)

    def test_leaves_local_work_alone(self):
        for command in ("git status", "git commit -m 'push later'", "gh pr view 3", "npm test"):
            self.assertIsNone(self.check(command), command)


if __name__ == "__main__":
    unittest.main()
