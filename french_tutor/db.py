"""Postgres connection settings, from DATABASE_* environment variables."""
import os

from psycopg.conninfo import make_conninfo


def require(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f'{name} is not set')
    return value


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
    )
