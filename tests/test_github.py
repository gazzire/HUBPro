import base64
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
        with mock.patch("hubpro.web.get_json", side_effect=lambda url, *a: {"items": []} if "/search/" in url else [REPO] if "/repos" in url else user):
            text = server.call("github_user", {"user": "acme"})["content"][0]["text"]
        for part in ("Type: Organization", "Name: Acme Inc", "Location: Brazil", "Website: https://acme.example"):
            self.assertIn(part, text)
        self.assertNotIn("Company", text)

    def test_user_lists_most_starred(self):
        user = {"login": "acme", "bio": "", "public_repos": 1, "followers": 0}
        def fake(url, *a):
            if "/search/" in url:
                self.assertIn("q=user:acme&sort=stars", url)
                return {"items": [REPO]}
            return [] if "/repos" in url else user
        with mock.patch("hubpro.web.get_json", side_effect=fake):
            text = server.call("github_user", {"user": "acme"})["content"][0]["text"]
        self.assertIn("Most starred:\nacme/tool (7 stars)", text)

    def test_commits_show_marks_and_no_email(self):
        data = [{"sha": "abcdef1234567", "parents": [{}, {}],
                 "commit": {"message": "Join\n\nlong text", "verification": {"verified": True},
                            "author": {"name": "Ana", "email": "ana@example.com", "date": "2026-12-01T10:00:00Z"}}}]
        with mock.patch("hubpro.web.get_json", return_value=data):
            text = server.call("github_commits", {"repo": "acme/tool"})["content"][0]["text"]
        self.assertEqual(text, "abcdef1 2026-12-01 Ana: Join [merge, signed]")

    def test_files_reads_one_file_and_a_folder(self):
        def item(path, data):
            return {"type": "file", "path": path, "size": len(data), "encoding": "base64",
                    "content": base64.b64encode(data).decode()}
        one, two = item("src/a.py", b"x = 1\n"), item("src/b.bin", b"\0\1")
        folder = [one, two, {"type": "dir", "path": "src/sub", "size": 0}]

        def fake(url, *a):
            return one if url.endswith("a.py") else two if url.endswith("b.bin") else folder
        with mock.patch("hubpro.web.get_json", side_effect=fake):
            single = server.call("github_files", {"repo": "acme/tool", "path": "src/a.py"})["content"][0]["text"]
            listed = server.call("github_files", {"repo": "acme/tool", "path": "src"})["content"][0]["text"]
            read = server.call("github_files", {"repo": "acme/tool", "path": "src", "read": True})["content"][0]["text"]
        self.assertIn("x = 1", single)
        self.assertIn("dir src/sub", listed)
        self.assertNotIn("x = 1", listed)
        self.assertIn("--- src/a.py ---\nx = 1", read)
        self.assertIn("(not a text file)", read)

    def test_files_rejects_paths_that_climb(self):
        with mock.patch("hubpro.web.get_json") as get:
            self.assertTrue(server.call("github_files", {"repo": "acme/tool", "path": "a/../../x"})["isError"])
            get.assert_not_called()

    def test_comments_show_author_text_and_reactions(self):
        issue = {"state": "closed", "title": "Crash", "comments": 2, "user": {"login": "ana"}, "body": "It breaks"}
        said = [{"user": None, "created_at": "2026-12-01T10:00:00Z", "body": "Fixed in 2.0",
                 "reactions": {"+1": 3, "heart": 0}}]
        with mock.patch("hubpro.web.get_json", side_effect=lambda url, *a: said if "/comments" in url else issue):
            text = server.call("github_comments", {"repo": "acme/tool", "number": 7})["content"][0]["text"]
        for part in ("#7 [closed] Crash", "It breaks", "deleted user, 2026-12-01 [+1 3]:\nFixed in 2.0",
                     "Only the first 1 comments"):
            self.assertIn(part, text)

    def test_comments_need_a_number(self):
        with mock.patch("hubpro.web.get_json") as get:
            for bad in ("7", 0, True, None):
                self.assertTrue(server.call("github_comments", {"repo": "acme/tool", "number": bad})["isError"], bad)
            get.assert_not_called()

    def test_repo_shows_topics(self):
        data = {**REPO, "language": "Python", "forks_count": 0, "open_issues_count": 0,
                "pushed_at": "2026-12-01T00:00:00Z", "html_url": "u", "topics": ["mcp", "claude"]}
        with mock.patch("hubpro.web.get_json", return_value=data):
            self.assertIn("Topics: mcp, claude", server.call("github_repo", {"repo": "acme/tool"})["content"][0]["text"])

    def test_rejects_bad_names(self):
        with mock.patch("hubpro.web.get_json") as get:
            for bad in ("../x", "a/..", "a/b?x=1", "a"):
                self.assertTrue(server.call("github_repo", {"repo": bad})["isError"], bad)
            get.assert_not_called()


if __name__ == "__main__":
    unittest.main()
