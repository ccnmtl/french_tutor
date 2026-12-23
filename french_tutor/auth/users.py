from french_tutor import db


def upsert_user(keycloak_sub: str, role: str) -> str:
    """Trade the Keycloak sub for this app's opaque user id."""
    with db.pool().connection() as conn:
        row = conn.execute(
            'INSERT INTO app_user (keycloak_sub, role) VALUES (%s, %s) '
            'ON CONFLICT (keycloak_sub) DO UPDATE '
            'SET role = EXCLUDED.role, last_login_at = NOW() RETURNING id',
            (keycloak_sub, role)).fetchone()
    return str(row[0])
