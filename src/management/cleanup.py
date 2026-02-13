"""
Deployment cleanup and teardown.

Provides functions for terminating, deleting, and batch-cleaning
BentoCloud deployments.
"""

from __future__ import annotations

import logging
from typing import List, Optional

logger = logging.getLogger(__name__)


def terminate_and_delete(
    name: str,
    cluster: Optional[str] = None,
    wait: bool = True,
) -> None:
    """Terminate and then delete a deployment.

    Terminates the running deployment first, then permanently removes
    the deployment record from BentoCloud.

    Args:
        name: Deployment name.
        cluster: Target cluster.
        wait: Wait for termination to complete before deleting.
    """
    import bentoml.deployment as bd

    logger.info("Terminating deployment '%s' ...", name)
    bd.terminate(name=name, cluster=cluster, wait=wait)
    logger.info("Deleting deployment '%s' ...", name)
    bd.delete(name=name, cluster=cluster)
    logger.info("Deployment '%s' has been terminated and deleted.", name)


def cleanup_all(
    cluster: Optional[str] = None,
    name_prefix: Optional[str] = None,
    dry_run: bool = True,
) -> List[str]:
    """Terminate and delete all deployments matching a name prefix.

    Args:
        cluster: Target cluster.
        name_prefix: Only clean up deployments whose name starts with
            this prefix.  If *None*, **all** deployments are targeted.
        dry_run: If *True*, only log what would be deleted without
            actually doing it.

    Returns:
        List of deployment names that were (or would be) deleted.
    """
    import bentoml.deployment as bd

    deployments = bd.list(cluster=cluster)
    targets = []

    for dep in deployments:
        if name_prefix and not dep.name.startswith(name_prefix):
            continue
        targets.append(dep.name)

    if dry_run:
        logger.info(
            "[DRY RUN] Would terminate and delete %d deployment(s): %s",
            len(targets),
            targets,
        )
    else:
        for dep_name in targets:
            try:
                terminate_and_delete(dep_name, cluster=cluster, wait=True)
            except Exception:
                logger.exception("Failed to clean up deployment '%s'", dep_name)

    return targets
