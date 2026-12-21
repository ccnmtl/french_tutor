"""Gunicorn configuration.

Keeps successful ALB health checks out of the access log. The ALB probes
/api/health every 30 seconds, so without this a real error scrolls out of the
log window within days. Set LOG_HEALTHCHECKS=true to see them again, which is
the quickest way to confirm the ALB is reaching the container at all.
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
