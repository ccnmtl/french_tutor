"""/smoketest/ in django-smoketest's format, polled by chimney for Hound."""
import time

from flask import Blueprint, jsonify, request

bp = Blueprint('smoketest', __name__)

CHECKS = []


class SmokeTestFailure(AssertionError):
    pass


def smoke_test(func):
    CHECKS.append(func)
    return func


def require(condition, message):
    if not condition:
        raise SmokeTestFailure(message)


def run_checks(checks):
    start = time.time()
    failed, errored = [], []
    for check in checks:
        try:
            check()
        except AssertionError as e:
            failed.append(f'{check.__name__}: {e}')
        except Exception as e:
            errored.append(f'{check.__name__}: {e}')
    run = len(checks)
    return {
        'status': 'FAIL' if failed or errored else 'PASS',
        'test_classes': 1,
        'tests_run': run,
        'tests_passed': run - len(failed) - len(errored),
        'tests_failed': len(failed),
        'tests_errored': len(errored),
        'failed_tests': failed,
        'errored_tests': errored,
        'time': (time.time() - start) * 1000,
    }


def plaintext(result):
    return (
        f"{result['status']}\n"
        f"test classes: {result['test_classes']}\n"
        f"tests run: {result['tests_run']}\n"
        f"tests passed: {result['tests_passed']}\n"
        f"tests failed: {result['tests_failed']}\n"
        f"tests errored: {result['tests_errored']}\n"
        f"time: {result['time']:f}ms\n"
        f"\n{chr(10).join(result['failed_tests'])}\n"
        f"\n{chr(10).join(result['errored_tests'])}"
    )


@bp.get('/smoketest/', strict_slashes=False)
def index():
    result = run_checks(CHECKS)
    http_status = 200 if result['status'] == 'PASS' else 500
    if 'application/json' in request.headers.get('Accept', ''):
        return jsonify(result), http_status
    return plaintext(result), http_status, {
        'Content-Type': 'text/plain; charset=utf-8'}
