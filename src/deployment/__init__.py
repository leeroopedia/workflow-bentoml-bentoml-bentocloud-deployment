"""Deployment creation and management."""

from .deploy import deploy_service, deploy_from_config
from .lifecycle import (
    get_deployment,
    list_deployments,
    update_deployment,
    terminate_deployment,
    delete_deployment,
)

__all__ = [
    "deploy_service",
    "deploy_from_config",
    "get_deployment",
    "list_deployments",
    "update_deployment",
    "terminate_deployment",
    "delete_deployment",
]
