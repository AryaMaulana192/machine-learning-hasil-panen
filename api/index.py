"""Entrypoint Vercel untuk aplikasi web prediksi hasil panen.

Vercel menjalankan file ini sebagai Python serverless function.
Handler-nya sama persis dengan server lokal di web/app.py, jadi
halaman, API, login, Supabase, dan dashboard admin tidak perlu
dibuat dua versi.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "web"))

from app import PenanganWeb as handler  # noqa: E402,F401
