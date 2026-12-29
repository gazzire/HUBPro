import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ServerTest(unittest.TestCase):
    def test_stdio_session(self):
        messages = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
                    {"jsonrpc": "2.0", "method": "notifications/initialized"},
                    {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
                    {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "list_tools"}},
                    {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "nope"}}]
        out = subprocess.run([sys.executable, str(ROOT / "run.py")], capture_output=True, encoding="utf-8",
                             input="".join(json.dumps(m) + "\n" for m in messages), timeout=30, check=True).stdout
        answers = [json.loads(line) for line in out.splitlines()]
        self.assertEqual([a["id"] for a in answers], [1, 2, 3, 4])
        self.assertIn("list_tools", [t["name"] for t in answers[1]["result"]["tools"]])
        self.assertFalse(answers[2]["result"]["isError"])
        self.assertTrue(answers[3]["result"]["isError"])


if __name__ == "__main__":
    unittest.main()
