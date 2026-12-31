import importlib.util
import pathlib
import unittest

FILE = pathlib.Path(__file__).resolve().parent.parent / "skills" / "conferir-fontes" / "conferir.py"
spec = importlib.util.spec_from_file_location("fontes_conferir", FILE)
conferir = importlib.util.module_from_spec(spec)
spec.loader.exec_module(conferir)

TEXT = """See doi 10.1000/xyz123. And (https://example.com/a).
arXiv: 2101.00001v2 and again https://example.com/a
"""


class Fontes(unittest.TestCase):
    def test_finds_each_once(self):
        self.assertEqual(conferir.sources(TEXT), [(1, "doi", "10.1000/xyz123"), (1, "url", "https://example.com/a"),
                                                  (2, "arxiv", "2101.00001v2")])

    def test_report(self):
        answers = {"https://doi.org/api/handles/10.1000/xyz123": 404, "https://example.com/a": 200}
        out = conferir.report(TEXT, lambda url: answers.get(url, 0))
        self.assertIn("Fontes: 3, 1 não existe(m).", out)
        self.assertIn("linha 1: NÃO EXISTE  10.1000/xyz123", out)
        self.assertIn("não conferido  2101.00001v2", out)

    def test_local_addresses_are_not_opened(self):
        for url in ("http://127.0.0.1/x", "http://192.168.0.1/", "http://[::1]/", "http:///x"):
            self.assertEqual(conferir.fetch(url), -1, url)


if __name__ == "__main__":
    unittest.main()
