import os
import tempfile

os.environ.update(
    SECRET_KEY='test',
    APP_BASE_URL='http://localhost',
    OIDC_ISSUER='http://keycloak.test/realms/CTL',
    OIDC_CLIENT_ID='ctl-french-tutor',
    OIDC_CLIENT_SECRET='test',
    SESSION_DIR=tempfile.mkdtemp(),
)
