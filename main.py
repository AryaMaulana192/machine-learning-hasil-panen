"""Entrypoint Vercel untuk aplikasi web prediksi hasil panen.

Preset Python di Vercel mencari variabel WSGI bernama ``app`` di
``main.py``. Adapter kecil ini meneruskan request WSGI ke handler
yang sama dengan server lokal di ``web/app.py``, jadi halaman user,
dashboard admin, login, prediksi, dan Supabase tetap satu versi.
"""

import email.message
import io
import os
import sys
from http import HTTPStatus

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "web"))

from app import PenanganWeb  # noqa: E402


def _headers_dari_environ(environ):
    headers = email.message.Message()
    for kunci, nilai in environ.items():
        if kunci.startswith("HTTP_"):
            nama = kunci[5:].replace("_", "-").title()
            headers[nama] = nilai
    if environ.get("CONTENT_TYPE"):
        headers["Content-Type"] = environ["CONTENT_TYPE"]
    if environ.get("CONTENT_LENGTH"):
        headers["Content-Length"] = environ["CONTENT_LENGTH"]
    return headers


def app(environ, start_response):
    """Jalankan PenanganWeb sebagai aplikasi WSGI untuk Vercel."""
    metode = environ.get("REQUEST_METHOD", "GET").upper()
    path = environ.get("PATH_INFO") or "/"
    query = environ.get("QUERY_STRING", "")
    if query:
        path = f"{path}?{query}"

    try:
        panjang = int(environ.get("CONTENT_LENGTH") or 0)
    except (TypeError, ValueError):
        panjang = 0
    body = environ["wsgi.input"].read(panjang) if panjang > 0 else b""

    penangan = object.__new__(PenanganWeb)
    penangan.path = path
    penangan.command = metode
    penangan.headers = _headers_dari_environ(environ)
    penangan.rfile = io.BytesIO(body)
    penangan.wfile = io.BytesIO()

    status = {"kode": 500}
    header_respons = []

    def send_response(kode, pesan=None):
        status["kode"] = kode

    def send_header(nama, nilai):
        header_respons.append((nama, nilai))

    def end_headers():
        pass

    penangan.send_response = send_response
    penangan.send_header = send_header
    penangan.end_headers = end_headers

    fungsi = getattr(penangan, f"do_{metode}", None)
    if fungsi is None:
        isi = b'{"error": "metode tidak didukung"}'
        start_response(
            "405 Method Not Allowed",
            [("Content-Type", "application/json"), ("Content-Length", str(len(isi)))],
        )
        return [isi]

    fungsi()
    kode = status["kode"]
    try:
        frasa = HTTPStatus(kode).phrase
    except ValueError:
        frasa = "Unknown"
    start_response(f"{kode} {frasa}", header_respons)
    return [penangan.wfile.getvalue()]
