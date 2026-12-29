import unittest

from hubpro import pages, server


class PagesTest(unittest.TestCase):
    def test_text_drops_scripts(self):
        self.assertEqual(pages.to_text("<h1>Hi</h1><script>bad()</script><p>there</p>"), "Hi\nthere")

    def test_refuses_local_and_other_schemes(self):
        for url in ("http://127.0.0.1/", "http://192.168.0.1/", "http://localhost/", "file:///etc/passwd"):
            self.assertTrue(server.call("read_page", {"url": url})["isError"], url)


if __name__ == "__main__":
    unittest.main()
