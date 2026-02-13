"""
Deployment lifecycle management.

Provides get, list, update, terminate, and delete operations for
BentoCloud deployments.

Usage:
    from src.deployment.lifecycle import get_deployment, terminate_deployment

    dep = get_deployment("my-svc")
    print(dep.name, dep.get_status().status)
    terminate_deployment("my-svc")
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


def get_deployment(name: str, cluster: Optional[str] = None) -> Any:
    """Retrieve details of an existing deployment.

    Args:
        name: Deployment name.
        cluster: Target cluster (uses default if not provided).

    Returns:
        A ``Deployment`` object.
    """
    import bentoml.deployment as bd

    logger.info("Fetching deployment: %s", name)
    return bd.get(name=name, cluster=cluster)


def list_deployments(
    cluster: Optional[str] = None,
    search: Optional[str] = None,
    q: Optional[str] = None,
    labels: Optional[List[Dict[str, str]]] = None,
) -> List[Any]:
    """List deployments, optionally filtered.

    Args:
        cluster: Filter by cluster.
        search: Search string.
        q: Advanced query string.
        labels: Label-based filter (``[{"key": "k", "value": "v"}]``).

    Returns:
        List of ``Deployment`` objects.
    """
    import bentoml.deployment as bd

    logger.info("Listing deployments (cluster=%s, search=%s)", cluster, search)
    return bd.list(cluster=cluster, search=search, q=q, labels=labels)


def update_deployment(
    name: Optional[str] = None,
    bento: Optional[str] = None,
    cluster: Optional[str] = None,
    scaling_min: Optional[int] = None,
    scaling_max: Optional[int] = None,
    instance_type: Optional[str] = None,
    config_file: Optional[str] = None,
    config_dict: Optional[Dict[str, Any]] = None,
    envs: Optional[List[Dict[str, Any]]] = None,
    secrets: Optional[List[str]] = None,
) -> Any:
    """Update an existing deployment's configuration or bento version.

    Args:
        name: Deployment name.
        bento: New bento tag to deploy.
        cluster: Target cluster.
        scaling_min: New minimum replicas.
        scaling_max: New maximum replicas.
        instance_type: New instance type.
        config_file: YAML config file for bulk updates.
        config_dict: Config as a dict for bulk updates.
        envs: Updated environment variables.
        secrets: Updated secret references.

    Returns:
        Updated ``Deployment`` object.
    """
    import bentoml.deployment as bd

    kwargs: Dict[str, Any] = {}
    if name is not None:
        kwargs["name"] = name
    if bento is not None:
        kwargs["bento"] = bento
    if cluster is not None:
        kwargs["cluster"] = cluster
    if scaling_min is not None:
        kwargs["scaling_min"] = scaling_min
    if scaling_max is not None:
        kwargs["scaling_max"] = scaling_max
    if instance_type is not None:
        kwargs["instance_type"] = instance_type
    if config_file is not None:
        kwargs["config_file"] = config_file
    if config_dict is not None:
        kwargs["config_dict"] = config_dict
    if envs is not None:
        kwargs["envs"] = envs
    if secrets is not None:
        kwargs["secrets"] = secrets

    logger.info("Updating deployment: %s", kwargs)
    return bd.update(**kwargs)


def terminate_deployment(
    name: str,
    cluster: Optional[str] = None,
    wait: bool = False,
) -> Any:
    """Terminate a running deployment (preserves its configuration).

    Args:
        name: Deployment name.
        cluster: Target cluster.
        wait: Block until termination completes.

    Returns:
        ``Deployment`` in terminated state.
    """
    import bentoml.deployment as bd

    logger.info("Terminating deployment: %s (wait=%s)", name, wait)
    return bd.terminate(name=name, cluster=cluster, wait=wait)


def delete_deployment(
    name: str,
    cluster: Optional[str] = None,
) -> None:
    """Permanently delete a deployment and its record.

    Args:
        name: Deployment name.
        cluster: Target cluster.
    """
    import bentoml.deployment as bd

    logger.info("Deleting deployment: %s", name)
    bd.delete(name=name, cluster=cluster)
    logger.info("Deployment %s deleted.", name)
