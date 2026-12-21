"""Gunicorn configuration.

Keeps successful ALB health checks out of the access log.
"""
import logging
import os

# Must match the ALB target group's health check path.
HEALTH_PATH = os.getenv("HEALTH_CHECK_PATH", "/api/health")

_SHOW = os.getenv("LOG_HEALTHCHECKS", "").lower() == "true"


class _DropHealthChecks(logging.Filter):
    """Drop access-log records for successful health checks."""

    def filter(self, record: logging.LogRecord) -> bool:
        atoms = record.args
        if not isinstance(atoms, dict):
            return True
        if atoms.get("U") != HEALTH_PATH:
            return True
        return not str(atoms.get("s", "")).startswith("2")


def post_fork(server, worker):
    """Install the filter in each worker."""
    if _SHOW:
        server.log.info("LOG_HEALTHCHECKS=true: health checks will be logged")
        return
    logging.getLogger("gunicorn.access").addFilter(_DropHealthChecks())
