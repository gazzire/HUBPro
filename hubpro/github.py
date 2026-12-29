"""Public GitHub data, no key needed (GitHub allows about 60 requests an hour)."""
import re
import urllib.parse

from hubpro import web
from hubpro.tooling import tool

API = "https://api.github.com/"


def api(path, accept="application/vnd.github+json"):
    return web.get(API + path, {"Accept": accept})


def api_json(path):
    return web.get_json(API + path, {"Accept": "application/vnd.github+json"})


def repo_name(value):
    if not re.fullmatch(r"[\w-][\w.-]*/[\w-][\w.-]*|[\w-][\w.-]*/\.github", value):
        raise RuntimeError("Use owner/name.")
    return value


def line(r):
    return "%s (%d stars): %s" % (r["full_name"], r["stargazers_count"], r["description"] or "")


def search(args):
    found = api_json("search/repositories?per_page=10&q=" + urllib.parse.quote(args["query"]))["items"]
    return "\n".join(map(line, found)) or "Nothing found."


def repo(args):
    r = api_json("repos/" + repo_name(args["repo"]))
    return "%s\nLanguage: %s | Forks: %d | Open issues and PRs: %d | Updated: %s\n%s" % (
        line(r), r["language"], r["forks_count"], r["open_issues_count"], r["pushed_at"][:10], r["html_url"])


def readme(args):
    return api("repos/%s/readme" % repo_name(args["repo"]), "application/vnd.github.raw+json")[:30_000]


def issues(args):
    state = args.get("state") if args.get("state") in ("open", "closed", "all") else "open"
    found = api_json("repos/%s/issues?per_page=30&state=%s" % (repo_name(args["repo"]), state))
    return "\n".join("#%d [%s] %s: %s" % (i["number"], "PR" if "pull_request" in i else "issue", i["state"], i["title"])
                     for i in found) or "None."


def user(args):
    name = args["user"]
    if not re.fullmatch(r"[\w-]+", name):
        raise RuntimeError("Invalid user name.")
    u = api_json("users/" + name)
    top = api_json("users/%s/repos?per_page=10&sort=pushed" % name)
    about = [("Type", "type"), ("Name", "name"), ("Company", "company"),
             ("Location", "location"), ("Website", "blog")]
    facts = "".join("%s: %s\n" % (label, u[key]) for label, key in about if u.get(key))
    best = api_json("search/repositories?q=user:%s&sort=stars&per_page=5" % name)["items"]
    return "%s: %s\n%sPublic repositories: %d | Followers: %d\nMost starred:\n%s\nRecently updated:\n%s" % (
        u["login"], u["bio"] or "", facts, u["public_repos"], u["followers"],
        "\n".join(map(line, best)) or "None.", "\n".join(map(line, top)) or "None.")


def releases(args):
    found = api_json("repos/%s/releases?per_page=10" % repo_name(args["repo"]))
    return "\n".join("%s (%s) %s" % (r["tag_name"], (r["published_at"] or "")[:10], r["html_url"])
                     for r in found) or "No releases."


def commits(args):
    found = api_json("repos/%s/commits?per_page=20" % repo_name(args["repo"]))
    out = []
    for item in found:
        c = item["commit"]
        marks = [mark for mark, yes in (("merge", len(item.get("parents") or []) > 1),
                                        ("signed", (c.get("verification") or {}).get("verified"))) if yes]
        out.append("%s %s %s: %s%s" % (item["sha"][:7], c["author"]["date"][:10], c["author"]["name"],
                                       (c["message"].splitlines() or [""])[0][:200],
                                       " [%s]" % ", ".join(marks) if marks else ""))
    return "\n".join(out) or "No commits."


REPO = {"repo": ("string", "owner/name")}
TOOLS = [
    tool("github_search", "Search GitHub repositories.", search, {"query": ("string", "Words")}, ["query"]),
    tool("github_repo", "Facts about a repository.", repo, REPO, ["repo"]),
    tool("github_readme", "Read a repository README (third-party text).", readme, REPO, ["repo"]),
    tool("github_issues", "List issues and pull requests.", issues,
         {**REPO, "state": ("string", "open, closed or all")}, ["repo"]),
    tool("github_user", "A user or organization profile, most starred and recent repositories.", user, {"user": ("string", "Login")}, ["user"]),
    tool("github_commits", "Latest commits of a repository.", commits, REPO, ["repo"]),
    tool("github_releases", "Latest releases of a repository.", releases, REPO, ["repo"]),
]
