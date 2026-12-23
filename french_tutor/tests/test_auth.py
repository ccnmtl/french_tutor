import base64
import json
import unittest
from unittest import mock

from french_tutor import create_app
from french_tutor.auth import faculty_required
from french_tutor.auth.roles import FACULTY, STUDENT

UID = '11111111-1111-1111-1111-111111111111'


def keycloak_token(*roles):
    claims = json.dumps({'realm_access': {'roles': roles}}).encode()
    payload = base64.urlsafe_b64encode(claims).decode().rstrip('=')
    return {
        'access_token': f'header.{payload}.signature',
        'id_token': 'id-token',
        'userinfo': {'sub': 'keycloak-sub', 'preferred_username': 'someone'},
    }


class AuthTest(unittest.TestCase):

    def setUp(self):
        app = create_app()
        app.add_url_rule('/api/faculty-only', view_func=faculty_required(
            lambda: 'ok'), endpoint='faculty_only')
        self.client = app.test_client()
        self.oidc = mock.Mock()
        self.oidc.load_server_metadata.return_value = {
            'end_session_endpoint': 'http://keycloak.test/logout'}
        patches = [
            mock.patch('french_tutor.auth.oidc.client',
                       return_value=self.oidc),
            mock.patch('french_tutor.auth.routes.upsert_user',
                       return_value=UID),
        ]
        for patch in patches:
            self.upsert = patch.start()
            self.addCleanup(patch.stop)

    def sign_in(self, *roles):
        self.oidc.authorize_access_token.return_value = keycloak_token(*roles)
        return self.client.get('/api/auth/callback')

    def test_pages_need_sign_in_and_return_to_the_page(self):
        response = self.client.get('/grammar.html?a=1')
        self.assertEqual(response.location, '/api/auth/login')
        response = self.sign_in(STUDENT)
        self.assertEqual(
            response.location, 'http://localhost/grammar.html?a=1')

    def test_signed_out_api_is_401(self):
        self.assertEqual(self.client.get('/api/me').status_code, 401)
        response = self.client.get('/api/faculty-only')
        self.assertEqual(response.status_code, 401)

    def test_student(self):
        self.sign_in(STUDENT)
        self.upsert.assert_called_with('keycloak-sub', 'student')
        self.assertEqual(self.client.get('/api/me').get_json(), {
            'username': 'someone', 'role': 'student', 'is_faculty': False})
        response = self.client.get('/api/faculty-only')
        self.assertEqual(response.status_code, 403)

    def test_faculty(self):
        self.sign_in(FACULTY, STUDENT)
        self.assertTrue(self.client.get('/api/me').get_json()['is_faculty'])
        response = self.client.get('/api/faculty-only')
        self.assertEqual(response.status_code, 200)

    def test_no_role_is_refused(self):
        response = self.sign_in('some_other_app')
        self.assertEqual(response.status_code, 403)
        self.upsert.assert_not_called()
        self.assertEqual(self.client.get('/api/me').status_code, 401)

    def test_session_id_changes_on_sign_in(self):
        self.client.get('/')
        before = self.client.get_cookie('french_tutor_session').value
        self.sign_in(STUDENT)
        after = self.client.get_cookie('french_tutor_session').value
        self.assertNotEqual(before, after)

    def test_logout_is_post_and_ends_both_sessions(self):
        self.sign_in(STUDENT)
        self.client.get('/api/auth/logout')
        self.assertEqual(self.client.get('/api/me').status_code, 200)
        response = self.client.post('/api/auth/logout')
        self.assertTrue(
            response.location.startswith('http://keycloak.test/logout?'))
        self.assertIn('id_token_hint=id-token', response.location)
        self.assertEqual(self.client.get('/api/me').status_code, 401)

    def test_failed_exchange_shows_an_error(self):
        self.oidc.authorize_access_token.side_effect = ValueError('bad state')
        response = self.client.get('/api/auth/callback')
        self.assertEqual(response.status_code, 400)
