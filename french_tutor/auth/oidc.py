"""Keycloak client: Authorization Code + PKCE, confidential."""
import base64
import json
import os

from authlib.integrations.flask_client import OAuth

from french_tutor.config import require

oauth = OAuth()


def init_app(app) -> None:
    issuer = require('OIDC_ISSUER').rstrip('/')
    # Only docker compose needs this: there, the container can't reach
    # Keycloak at the address the browser uses.
    internal = os.getenv('OIDC_INTERNAL_URL', issuer)
    oauth.init_app(app)
    oauth.register(
        name='keycloak',
        overwrite=True,
        client_id=require('OIDC_CLIENT_ID'),
        client_secret=require('OIDC_CLIENT_SECRET'),
        issuer=issuer,
        server_metadata_url=f'{internal}/.well-known/openid-configuration',
        client_kwargs={
            'scope': 'openid profile',
            'code_challenge_method': 'S256',
            'timeout': 10,
        },
    )


def client():
    return oauth.keycloak


def base_url() -> str:
    """Public origin. Behind the ALB the request's own Host is internal."""
    return os.environ['APP_BASE_URL'].rstrip('/')


def realm_roles(access_token: str) -> list:
    """Unverified decode: the token came directly from Keycloak."""
    payload = access_token.split('.')[1]
    payload += '=' * (-len(payload) % 4)
    claims = json.loads(base64.urlsafe_b64decode(payload))
    return claims.get('realm_access', {}).get('roles', [])
