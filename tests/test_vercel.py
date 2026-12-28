import io
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from main import app


def panggil_wsgi(path, metode="GET", body=b"", headers=None):
    environ = {
        "REQUEST_METHOD": metode,
        "PATH_INFO": path,
        "QUERY_STRING": "",
        "CONTENT_LENGTH": str(len(body)),
        "CONTENT_TYPE": "application/json",
        "wsgi.input": io.BytesIO(body),
    }
    for nama, nilai in (headers or {}).items():
        environ["HTTP_" + nama.upper().replace("-", "_")] = nilai
    hasil = {}

    def start_response(status, header_respons):
        hasil["status"] = status
        hasil["headers"] = dict(header_respons)

    isi = b"".join(app(environ, start_response))
    return hasil["status"], hasil["headers"], isi


class TesEntrypointVercel(unittest.TestCase):
    def test_healthz(self):
        status, _, isi = panggil_wsgi("/healthz")
        self.assertEqual(status, "200 OK")
        self.assertEqual(json.loads(isi), {"status": "ok"})

    def test_root_redirect_ke_login_user(self):
        status, headers, _ = panggil_wsgi("/")
        self.assertEqual(status, "302 Found")
        self.assertEqual(headers["Location"], "/login")

    def test_halaman_admin_tersedia(self):
        status, _, isi = panggil_wsgi("/admin")
        self.assertEqual(status, "200 OK")
        self.assertIn(b"admin", isi.lower())


if __name__ == "__main__":
    unittest.main()
