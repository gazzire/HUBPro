import unittest

try:
    from tests.hook_helpers import run_hook
except ImportError:
    from hook_helpers import run_hook


class DestroyGuardTest(unittest.TestCase):
    def run_command(self, command, tool="Bash"):
        return run_hook("destroy_guard.py", {"tool_name": tool, "tool_input": {"command": command}})

    def test_refuses_drive_and_home(self):
        for command in ("rm -rf /", "rm -rf ~", "sudo rm -fr $HOME", "format C:", 'rm -rf "C:/Users/ana"',
                        "Remove-Item -Recurse -Force C:\\", "ls && rmdir /s /q D:\\"):
            self.assertEqual(self.run_command(command), "deny", command)

    def test_asks(self):
        for command in ("rm -rf .", "Remove-Item * -Recurse", "git push --force origin main",
                        "git -C x reset --hard", "git clean -fd", "git push origin +main"):
            self.assertEqual(self.run_command(command), "ask", command)

    def test_leaves_the_rest_alone(self):
        for command in ("rm -rf build", "rm file.txt", "git push origin main", "git push --force-with-lease",
                        'git commit -m "never run rm -rf / here"', "echo 'git reset --hard'",
                        "cat <<'EOF'\nrm -rf /\nEOF", "Remove-Item x.txt -Force", "git clean -n"):
            self.assertIsNone(self.run_command(command), command)


if __name__ == "__main__":
    unittest.main()
