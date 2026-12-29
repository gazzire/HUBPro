import ssl
import unittest
import urllib.error
import urllib.request
from unittest import mock

from hubpro import web


class CertificateTest(unittest.TestCase):
    def test_retries_with_trusted_roots(self):
        opener = mock.Mock()
        opener.open.side_effect = [urllib.error.URLError(ssl.SSLCertVerificationError()), "page"]
        with mock.patch("urllib.request.build_opener", return_value=opener) as build, mock.patch("os.name", "nt"), \
                mock.patch("hubpro.web.windows_roots", return_value=ssl.create_default_context()) as roots:
            self.assertEqual(web.open_url(urllib.request.Request("https://example.com/a")), "page")
        roots.assert_called_once()
        self.assertEqual(build.call_count, 2)


if __name__ == "__main__":
    unittest.main()
