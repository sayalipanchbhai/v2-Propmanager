"""Vercel entrypoint for the PropManager Flask API.

Vercel routes /api/* to this WSGI app. The static Vite build is served from
dist/ on the same domain, so session cookies stay same-origin.
"""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# In production DATABASE_URL (Neon Postgres) must be set. SQLite is only for
# local development where the filesystem is writable.
if not os.environ.get("DATABASE_URL"):
    os.environ.setdefault("DATABASE_PATH", str(ROOT / "backend" / "instance" / "propmanager.sqlite3"))

from backend.app import app  # noqa: E402

__all__ = ["app"]
