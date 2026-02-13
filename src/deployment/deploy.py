"""
Service deployment to BentoCloud.

Wraps ``bentoml.deployment.create()`` and ``bentoml deploy`` CLI to
provide a streamlined Python interface for deploying services.

Usage:
    from src.deployment.deploy import deploy_service
    deployment = deploy_service(name="my-svc", scaling_min=1, scaling_max=3)
"""

from __future__ import annotations

import logging
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


def deploy_service(
    name: Optional[str] = None,
    bento: Optional[str] = None,
    cluster: Optional[str] = None,
    access_authorization: Optional[bool] = None,
    scaling_min: Optional[int] = None,
    scaling_max: Optional[int] = None,
    instance_type: Optional[str] = None,
    strategy: Optional[str] = None,
    envs: Optional[List[Dict[str, Any]]] = None,
    secrets: Optional[List[str]] = None,
    config_file: Optional[str] = None,
    config_dict: Optional[Dict[str, Any]] = None,
    path_context: Optional[str] = None,
) -> Any:
    """Deploy a BentoML service to BentoCloud using the Python API.

    This function calls ``bentoml.deployment.create()`` which handles
    building the Bento, pushing it to the cloud registry, and starting
    the deployment in one step.

    Args:
        name: Deployment name.  Auto-generated if not provided.
        bento: Bento tag or service reference to deploy.
        cluster: Target BentoCloud cluster.
        access_authorization: Require API token for endpoint access.
        scaling_min: Minimum replica count (0 enables scale-to-zero).
        scaling_max: Maximum replica count.
        instance_type: Compute instance type (e.g. ``"gpu.l4.1"``, ``"cpu.4"``).
        strategy: Deployment strategy.
        envs: Environment variables as ``[{"name": "KEY", "value": "VAL"}]``.
        secrets: Secret names to mount into the deployment.
        config_file: Path to a YAML config file (mutually exclusive with
            ``config_dict`` and inline parameters).
        config_dict: Config as a Python dict.
        path_context: Working directory for resolving the service module.

    Returns:
        A ``Deployment`` object with ``name``, ``admin_console``, and
        methods for status / client access.

    Raises:
        RuntimeError: If ``bentoml`` is not installed or the deployment fails.
    """
    try:
        import bentoml.deployment as bd
    except ImportError:
        raise RuntimeError("bentoml is not installed. Run: pip install bentoml")

    kwargs: Dict[str, Any] = {}
    if name is not None:
        kwargs["name"] = name
    if bento is not None:
        kwargs["bento"] = bento
    if cluster is not None:
        kwargs["cluster"] = cluster
    if access_authorization is not None:
        kwargs["access_authorization"] = access_authorization
    if scaling_min is not None:
        kwargs["scaling_min"] = scaling_min
    if scaling_max is not None:
        kwargs["scaling_max"] = scaling_max
    if instance_type is not None:
        kwargs["instance_type"] = instance_type
    if strategy is not None:
        kwargs["strategy"] = strategy
    if envs is not None:
        kwargs["envs"] = envs
    if secrets is not None:
        kwargs["secrets"] = secrets
    if config_file is not None:
        kwargs["config_file"] = config_file
    if config_dict is not None:
        kwargs["config_dict"] = config_dict
    if path_context is not None:
        kwargs["path_context"] = path_context

    logger.info("Creating BentoCloud deployment with params: %s", kwargs)
    deployment = bd.create(**kwargs)
    logger.info("Deployment created: %s", deployment.name)
    return deployment


def deploy_from_config(config_path: str | Path) -> Any:
    """Deploy a service using a YAML configuration file.

    Equivalent to ``bentoml deploy -f <config_path>``.

    Args:
        config_path: Path to the deployment YAML configuration.

    Returns:
        A ``Deployment`` object.
    """
    config_path = Path(config_path)
    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")

    return deploy_service(config_file=str(config_path))


def deploy_via_cli(
    project_dir: str = ".",
    name: Optional[str] = None,
    config_file: Optional[str] = None,
) -> None:
    """Deploy using the ``bentoml deploy`` CLI command.

    This is useful when you want a single command that builds, pushes,
    and deploys in one shot from a project directory.

    Args:
        project_dir: Project directory containing the BentoML service.
        name: Optional deployment name.
        config_file: Optional YAML config file path.

    Raises:
        RuntimeError: If the deploy command fails.
    """
    cmd = [sys.executable, "-m", "bentoml", "deploy"]
    if name:
        cmd.extend(["-n", name])
    if config_file:
        cmd.extend(["-f", config_file])

    logger.info("Running: %s (in %s)", " ".join(cmd), project_dir)
    result = subprocess.run(cmd, cwd=project_dir, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(
            f"bentoml deploy failed (exit {result.returncode}):\n{result.stderr}"
        )
    logger.info("Deploy output:\n%s", result.stdout)
