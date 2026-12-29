"""Small HTTP helper shared by the tools. Read only (GET)."""
import json
import os
import ssl
import urllib.error
import urllib.request

LIMIT = 8_000_000


def windows_roots():
    """Trusted root certificates only, without the intermediate store."""
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    for der, encoding, trust in ssl.enum_certificates("ROOT"):
        if encoding == "x509_asn" and (trust is True or ssl.Purpose.SERVER_AUTH.oid in trust):
            try:
                context.load_verify_locations(cadata=der)
            except ssl.SSLError:
                pass
    return context


def open_url(request, *handlers):
    try:
        return urllib.request.build_opener(*handlers).open(request, timeout=30)
    except urllib.error.URLError as e:
        if os.name != "nt" or not isinstance(e.reason, ssl.SSLCertVerificationError):
            raise
        # An expired intermediate left in the Windows store can break an otherwise valid chain.
        # Verify again, still strictly, using only the trusted roots.
        https = urllib.request.HTTPSHandler(context=windows_roots())
        return urllib.request.build_opener(https, *handlers).open(request, timeout=30)


def get(url, headers=None):
    request = urllib.request.Request(url, headers={"User-Agent": "HUBPro", **(headers or {})})
    try:
        with open_url(request) as r:
            return r.read(LIMIT).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        if e.code in (403, 429):
            raise RuntimeError("Request limit reached at the source. Try again later.") from None
        raise RuntimeError("The source answered HTTP %d." % e.code) from None


def get_json(url, headers=None):
    return json.loads(get(url, headers))
