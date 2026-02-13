"""
Deployment status monitoring.

Provides helpers for querying deployment health and waiting for
readiness after creation or update.
"""

from __future__ import annotations

import logging
import time
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)


def get_status(name: str, cluster: Optional[str] = None) -> Dict[str, Any]:
    """Retrieve the current status of a deployment.

    Args:
        name: Deployment name.
        cluster: Target cluster.

    Returns:
        Dict with ``name``, ``status``, ``created_at``, and ``url`` keys.
    """
    import bentoml.deployment as bd

    deployment = bd.get(name=name, cluster=cluster)
    status_info = deployment.get_status(refetch=True)
    return {
        "name": deployment.name,
        "status": status_info.status,
        "created_at": str(getattr(status_info, "created_at", "N/A")),
        "url": getattr(deployment, "endpoint_url", None)
            or getattr(deployment, "admin_console", None),
    }


def wait_until_ready(
    name: str,
    cluster: Optional[str] = None,
    poll_interval: float = 10.0,
    max_wait: float = 600.0,
) -> Dict[str, Any]:
    """Block until a deployment reaches 'Running' status.

    Args:
        name: Deployment name.
        cluster: Target cluster.
        poll_interval: Seconds between status checks.
        max_wait: Maximum seconds to wait before raising a timeout error.

    Returns:
        Status dict (same as ``get_status``).

    Raises:
        TimeoutError: If the deployment does not become ready within
            *max_wait* seconds.
        RuntimeError: If the deployment enters a failed state.
    """
    import bentoml.deployment as bd

    start = time.monotonic()
    logger.info("Waiting for deployment '%s' to become ready...", name)

    while True:
        deployment = bd.get(name=name, cluster=cluster)
        status_info = deployment.get_status(refetch=True)
        status = status_info.status

        logger.info("Deployment '%s' status: %s", name, status)

        if status == "Running":
            logger.info("Deployment '%s' is ready.", name)
            return get_status(name, cluster)

        if status in ("Failed", "ImageBuildFailed", "Unhealthy"):
            raise RuntimeError(
                f"Deployment '{name}' entered a failed state: {status}"
            )

        elapsed = time.monotonic() - start
        if elapsed > max_wait:
            raise TimeoutError(
                f"Deployment '{name}' did not become ready within {max_wait}s "
                f"(last status: {status})"
            )

        time.sleep(poll_interval)
