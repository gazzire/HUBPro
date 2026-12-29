import unittest
from unittest import mock

from hubpro import server

REPO = {"full_name": "acme/tool", "stargazers_count": 7, "description": "A tool"}


class GithubTest(unittest.TestCase):
    def test_search(self):
        with mock.patch("hubpro.web.get_json", return_value={"items": [REPO]}) as get:
            text = server.call("github_search", {"query": "mcp python"})["content"][0]["text"]
        self.assertIn("acme/tool (7 stars)", text)
        self.assertIn("q=mcp%20python", get.call_args[0][0])

    def test_issues_marks_pull_requests(self):
        data = [{"number": 2, "state": "open", "title": "Fix", "pull_request": {}}]
        with mock.patch("hubpro.web.get_json", return_value=data):
            text = server.call("github_issues", {"repo": "acme/tool"})["content"][0]["text"]
        self.assertIn("#2 [PR] open: Fix", text)

    def test_user_shows_profile_fields(self):
        user = {"login": "acme", "bio": None, "public_repos": 1, "followers": 2, "type": "Organization",
                "name": "Acme Inc", "company": None, "location": "Brazil", "blog": "https://acme.example"}
        with mock.patch("hubpro.web.get_json", side_effect=lambda url, *a: [REPO] if "/repos" in url else user):
            text = server.call("github_user", {"user": "acme"})["content"][0]["text"]
        for part in ("Type: Organization", "Name: Acme Inc", "Location: Brazil", "Website: https://acme.example"):
            self.assertIn(part, text)
        self.assertNotIn("Company", text)

    def test_rejects_bad_names(self):
        with mock.patch("hubpro.web.get_json") as get:
            for bad in ("../x", "a/..", "a/b?x=1", "a"):
                self.assertTrue(server.call("github_repo", {"repo": bad})["isError"], bad)
            get.assert_not_called()


if __name__ == "__main__":
    unittest.main()
