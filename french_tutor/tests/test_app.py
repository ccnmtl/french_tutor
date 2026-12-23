import unittest

from french_tutor import create_app


class BasicTest(unittest.TestCase):
    def setUp(self):
        self.client = create_app().test_client()

    def test_root(self):
        with self.client.session_transaction() as session:
            session['uid'] = 'someone'
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'French AI Tutor', response.data)
        response.close()

    def test_health(self):
        response = self.client.get('/api/health')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {'status': 'ok'})

    def test_static_assets(self):
        for path in ['/css/style.css', '/js/chapters.js']:
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)
                response.close()

    def test_project_files_not_served(self):
        for path in ['/.env', '/requirements.txt', '/entrypoint.sh',
                     '/french_tutor/__init__.py']:
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 404)
