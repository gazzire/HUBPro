"""Hacker News through its public search API."""
import urllib.parse

from hubpro import web
from hubpro.tooling import tool

API = "https://hn.algolia.com/api/v1/search"


def show(hits):
    return "\n".join("%s points | %s\n  %s" % (h.get("points") or 0, h.get("title"),
                     h.get("url") or "https://news.ycombinator.com/item?id=%s" % h["objectID"])
                     for h in hits) or "Nothing found."


def top(args):
    return show(web.get_json(API + "?tags=front_page&hitsPerPage=20")["hits"])


def search(args):
    return show(web.get_json(API + "?tags=story&hitsPerPage=10&query=" + urllib.parse.quote(args["query"]))["hits"])


TOOLS = [
    tool("hn_front_page", "Stories now on the Hacker News front page.", top),
    tool("hn_search", "Search Hacker News stories.", search, {"query": ("string", "Words")}, ["query"]),
]
