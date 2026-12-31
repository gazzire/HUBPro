import importlib.util
import pathlib
import shutil
import subprocess
import tempfile
import unittest

FILE = pathlib.Path(__file__).resolve().parent.parent / "skills" / "paralelo" / "conferir.py"
spec = importlib.util.spec_from_file_location("paralelo_conferir", FILE)
conferir = importlib.util.module_from_spec(spec)
spec.loader.exec_module(conferir)


class Paralelo(unittest.TestCase):
    def test_one_owner_per_file(self):
        self.assertEqual(conferir.clashes({"a": ["x.py", "docs/"], "b": ["y.py"]}), [])
        self.assertEqual(conferir.clashes({"a": ["docs/"], "b": ["./docs/README.md"]}),
                         [("./docs/README.md", "a", "b")])

    @unittest.skipUnless(shutil.which("git"), "git not installed")
    def test_folder_in_use(self):
        with tempfile.TemporaryDirectory() as folder:
            subprocess.run(["git", "-C", folder, "init", "-q"], check=True)
            self.assertEqual(conferir.busy(folder), [])
            pathlib.Path(folder, "new.py").write_text("x")
            self.assertIn("new.py", conferir.busy(folder)[0])


if __name__ == "__main__":
    unittest.main()
