import unittest
from unittest import mock

from french_tutor import create_app, smoketest
from french_tutor.smoketest import require


def passing():
    pass


def failing():
    require(False, 'not configured')


def erroring():
    raise RuntimeError('unreachable')


class SmokeTestViewTest(unittest.TestCase):
    def setUp(self):
        self.client = create_app().test_client()

    def test_pass_plaintext(self):
        response = self.client.get('/smoketest/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, 'text/plain')
        lines = response.get_data(as_text=True).splitlines()
        self.assertEqual(lines[0], 'PASS')
        self.assertIn('tests failed: 0', lines)
        self.assertIn('tests errored: 0', lines)

    def test_pass_json(self):
        response = self.client.get(
            '/smoketest/', headers={'Accept': 'application/json'})
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data['status'], 'PASS')
        self.assertEqual(data['tests_run'], data['tests_passed'])
        for key in ['test_classes', 'tests_failed', 'tests_errored',
                    'failed_tests', 'errored_tests', 'time']:
            self.assertIn(key, data)

    def test_no_trailing_slash_is_not_redirected(self):
        response = self.client.get('/smoketest')
        self.assertEqual(response.status_code, 200)

    def test_failed_and_errored_checks(self):
        checks = [passing, failing, erroring]
        with mock.patch.object(smoketest, 'CHECKS', checks):
            response = self.client.get(
                '/smoketest/', headers={'Accept': 'application/json'})
        self.assertEqual(response.status_code, 500)
        data = response.get_json()
        self.assertEqual(data['status'], 'FAIL')
        self.assertEqual(data['tests_run'], 3)
        self.assertEqual(data['tests_passed'], 1)
        self.assertEqual(data['failed_tests'], ['failing: not configured'])
        self.assertEqual(data['errored_tests'], ['erroring: unreachable'])

    def test_fail_plaintext_first_line(self):
        with mock.patch.object(smoketest, 'CHECKS', [failing]):
            response = self.client.get('/smoketest/')
        self.assertEqual(response.status_code, 500)
        text = response.get_data(as_text=True)
        self.assertEqual(text.splitlines()[0], 'FAIL')
        self.assertIn('failing: not configured', text)
