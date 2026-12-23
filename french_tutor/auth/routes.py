import logging
from urllib.parse import urlencode

from flask import (
    Blueprint, jsonify, redirect, render_template, request, session)

from . import oidc
from . import session as user_session
from .guard import login_required
from .roles import app_role
from .users import upsert_user

logger = logging.getLogger(__name__)

bp = Blueprint('auth', __name__)


def error_page(reason: str, status: int):
    return render_template('sign_in_error.html', reason=reason), status


def require_sign_in_for_pages():
    """Send signed-out visitors to Keycloak, then back to the page."""
    path = request.path.lower()
    if path != '/' and not path.endswith('.html'):
        return None
    if user_session.current_uid():
        return None
    session['next'] = request.full_path.rstrip('?')
    return redirect('/api/auth/login')


@bp.get('/api/auth/login')
def login():
    try:
        return oidc.client().authorize_redirect(
            f'{oidc.base_url()}/api/auth/callback')
    except Exception:
        logger.exception('Could not reach Keycloak')
        return error_page('unavailable', 503)


@bp.get('/api/auth/callback')
def callback():
    try:
        token = oidc.client().authorize_access_token()
        sub = token['userinfo']['sub']
        role = app_role(oidc.realm_roles(token['access_token']))
    except Exception as exc:
        logger.warning('Sign-in failed: %s: %s', type(exc).__name__, exc)
        return error_page('failed', 400)

    if role is None:
        session.clear()
        # Kept so the error page can sign out of Keycloak too.
        session['id_token'] = token.get('id_token')
        return error_page('forbidden', 403)

    next_path = session.get('next', '/')
    user_session.start(
        uid=upsert_user(sub, role),
        username=token['userinfo'].get('preferred_username', ''),
        role=role,
        id_token=token.get('id_token'))
    return redirect(oidc.base_url() + next_path)


@bp.post('/api/auth/logout')
def logout():
    id_token = user_session.end()
    params = {
        'client_id': oidc.client().client_id,
        'post_logout_redirect_uri': oidc.base_url() + '/',
    }
    if id_token:
        params['id_token_hint'] = id_token
    try:
        metadata = oidc.client().load_server_metadata()
    except Exception:
        logger.exception('Could not reach Keycloak')
        return error_page('unavailable', 503)
    return redirect(f"{metadata['end_session_endpoint']}?{urlencode(params)}")


@bp.get('/api/me')
@login_required
def me():
    return jsonify({
        'username': session['username'],
        'role': session['role'],
        'is_faculty': user_session.is_faculty(),
    })


def init_app(app) -> None:
    oidc.init_app(app)
    app.register_blueprint(bp)
    app.before_request(require_sign_in_for_pages)
