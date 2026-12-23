"""Postgres access, from DATABASE_* environment variables."""
import os
import threading

from psycopg.conninfo import make_conninfo
from psycopg_pool import ConnectionPool

from french_tutor.config import require

_lock = threading.Lock()
_pool = None


def conninfo() -> str:
    ssl = os.getenv('DATABASE_SSL', '').lower() == 'true'
    return make_conninfo(
        host=require('DATABASE_HOST'),
        port=os.getenv('DATABASE_PORT', '5432'),
        dbname=os.getenv('DATABASE_NAME', 'frenchtutordb'),
        user=require('DATABASE_USER'),
        password=require('DATABASE_PASSWORD'),
        sslmode='require' if ssl else 'prefer',
        connect_timeout=10,
        # Idle connections to RDS are dropped silently without these.
        keepalives_idle=30,
        keepalives_interval=10,
        keepalives_count=5,
    )


def pool() -> ConnectionPool:
    """Opened on first use, so each gunicorn worker has its own."""
    global _pool
    with _lock:
        if _pool is None:
            _pool = ConnectionPool(
                conninfo(), min_size=1, max_size=8, timeout=10, open=True,
                check=ConnectionPool.check_connection)
        return _pool
