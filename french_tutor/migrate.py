"""Apply migrations/*.sql once each. Local development only, not RDS."""
import psycopg

from french_tutor import BASE_DIR
from french_tutor.db import conninfo

MIGRATIONS_DIR = BASE_DIR / 'migrations'
LOCK_ID = 4_071_201

BOOTSTRAP = """
CREATE TABLE IF NOT EXISTS schema_migrations (
  filename   TEXT PRIMARY KEY,
  applied_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
)
"""


def pending_files(applied: set) -> list:
    files = sorted(MIGRATIONS_DIR.glob('*.sql'))
    return [f for f in files if f.name not in applied]


def apply(conn, path) -> None:
    print(f'applying {path.name}', flush=True)
    with conn.transaction():
        conn.execute(path.read_text())
        conn.execute(
            'INSERT INTO schema_migrations (filename) VALUES (%s)',
            (path.name,))


def main() -> None:
    with psycopg.connect(conninfo(), autocommit=True) as conn:
        conn.execute('SELECT pg_advisory_lock(%s)', (LOCK_ID,))
        conn.execute(BOOTSTRAP)
        rows = conn.execute('SELECT filename FROM schema_migrations')
        for path in pending_files({row[0] for row in rows}):
            apply(conn, path)
    print('migrations up to date')


if __name__ == '__main__':
    main()
