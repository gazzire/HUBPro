"""Do the DOIs, arXiv ids and links of a text exist? Only those identifiers are sent.

    python conferir.py <file>
"""
import ipaddress
import pathlib
import re
import socket
import sys
import urllib.error
import urllib.parse
import urllib.request

LIMIT = 100
FIND = re.compile(r"""(?ix)(?P<url>https?://[^\s<>()\[\]"'`]+)
    | (?<![\w/])(?P<doi>10\.\d{4,9}/[^\s<>"'`\]]+) | arxiv:\s*(?P<arxiv>\d{4}\.\d{4,5}(?:v\d+)?)""")


def sources(text):
    """[(line, kind, value)] without repeating."""
    found, seen = [], set()
    for number, line in enumerate(text.splitlines(), 1):
        for match in FIND.finditer(line):
            kind = match.lastgroup
            value = match.group(kind).rstrip(".,;:!?)}*_")
            if value not in seen:
                seen.add(value)
                found.append((number, kind, value))
    return found


def address(kind, value):
    if kind == "doi":
        return "https://doi.org/api/handles/" + urllib.parse.quote(value)
    return "https://arxiv.org/abs/" + value if kind == "arxiv" else value


def public(url):
    """A link of the text must not reach this computer or the local network."""
    host = urllib.parse.urlsplit(url).hostname
    if not host:
        return False
    try:
        return all(ipaddress.ip_address(i[4][0].split("%")[0]).is_global for i in socket.getaddrinfo(host, None))
    except (OSError, ValueError):
        return True  # a name that does not resolve is reported by the request itself


class Guarded(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not public(newurl):
            raise urllib.error.URLError("redirect to a local address")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch(url):
    """HTTP status, or 0 when there is no answer."""
    if not public(url):
        return -1
    request = urllib.request.Request(url, headers={"User-Agent": "conferir-fontes"})
    try:
        with urllib.request.build_opener(Guarded).open(request, timeout=20) as answer:
            return answer.status
    except urllib.error.HTTPError as error:
        return error.code
    except (OSError, ValueError):
        return 0


def verdict(status):
    if 200 <= status < 300:
        return "existe"
    if status in (404, 410):
        return "NÃO EXISTE"
    return "endereço local, não aberto" if status == -1 else "não conferido"


def report(text, get=fetch):
    found = sources(text)
    if not found:
        return "Nenhum DOI, artigo do arXiv ou link no texto."
    rows = [(verdict(get(address(kind, value))), number, value) for number, kind, value in found[:LIMIT]]
    missing = sum(r[0] == "NÃO EXISTE" for r in rows)
    out = [f"Fontes: {len(rows)}, {missing} não existe(m)."]
    out += [f"  linha {number}: {state}  {value}" for state, number, value in sorted(rows, key=lambda r: (r[0] == "existe", r[1]))]
    if len(found) > LIMIT:
        out.append(f"  só as primeiras {LIMIT} de {len(found)} foram conferidas.")
    return "\n".join(out)


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 1:
        print(__doc__)
        return 1
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    try:
        text = pathlib.Path(args[0]).read_text(encoding="utf-8-sig", errors="replace")
    except OSError as error:
        print(f"Não deu para ler: {error}")
        return 1
    print(report(text))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
