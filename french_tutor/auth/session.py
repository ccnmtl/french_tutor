"""The signed-in user, held in the server-side session.

The Keycloak sub never goes in here, only the app_user UUID.
"""
from flask import current_app, session


def start(uid: str, username: str, role: str, id_token: str | None) -> None:
    # New session id on sign-in, so an id planted beforehand is useless.
    # Must come before clear(): regenerate() skips an empty session.
    current_app.session_interface.regenerate(session)
    session.clear()
    session.update(uid=uid, username=username, role=role, id_token=id_token)


def end() -> str | None:
    """Clear everything; return the id_token for Keycloak's logout."""
    id_token = session.get('id_token')
    session.clear()
    return id_token


def current_uid() -> str | None:
    return session.get('uid')


def is_faculty() -> bool:
    return session.get('role') == 'faculty'
