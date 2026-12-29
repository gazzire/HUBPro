import unittest
from unittest import mock

from hubpro import server


class HackerNewsTest(unittest.TestCase):
    def test_front_page_links_text_posts(self):
        hits = [{"title": "Ask HN", "points": 5, "url": None, "objectID": "42"}]
        with mock.patch("hubpro.web.get_json", return_value={"hits": hits}):
            text = server.call("hn_front_page", {})["content"][0]["text"]
        self.assertIn("item?id=42", text)


if __name__ == "__main__":
    unittest.main()
