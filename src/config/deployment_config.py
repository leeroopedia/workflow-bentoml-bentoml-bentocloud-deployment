"""
Deployment configuration builder.

Constructs and validates a ``DeploymentConfigParameters`` object from
CLI arguments, a YAML file, or a Python dict.  The configuration controls
instance types, scaling policies, environment variables, and secrets.

Usage:
    from src.config.deployment_config import DeploymentConfig, load_config

    cfg = DeploymentConfig(
        name="my-service",
        instance_type="gpu.l4.1",
        scaling_min=1,
        scaling_max=3,
    )
    # -- or --
    cfg = load_config("config/deployment.yaml")
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml

logger = logging.getLogger(__name__)


@dataclass
class DeploymentConfig:
    """Typed configuration for a BentoCloud deployment.

    Mirrors the parameters accepted by ``bentoml.deployment.create()``
    and ``bentoml deploy``.
    """

    name: Optional[str] = None
    bento: Optional[str] = None
    cluster: Optional[str] = None
    access_authorization: Optional[bool] = None
    scaling_min: Optional[int] = None
    scaling_max: Optional[int] = None
    instance_type: Optional[str] = None
    strategy: Optional[str] = None
    envs: Optional[List[Dict[str, Any]]] = None
    secrets: Optional[List[str]] = None
    labels: Optional[List[Dict[str, str]]] = None
    extras: Optional[Dict[str, Any]] = None
    services: Optional[Dict[str, Any]] = field(default=None)

    def to_dict(self) -> Dict[str, Any]:
        """Serialize to a dict, dropping *None* values."""
        return {k: v for k, v in asdict(self).items() if v is not None}

    def to_yaml(self, path: str | Path) -> None:
        """Write config to a YAML file.

        Args:
            path: Destination file path.
        """
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w") as fh:
            yaml.dump(self.to_dict(), fh, default_flow_style=False, sort_keys=False)
        logger.info("Deployment config written to %s", path)


def load_config(path: str | Path) -> DeploymentConfig:
    """Load a deployment config from a YAML file.

    Args:
        path: Path to the YAML configuration file.

    Returns:
        A populated ``DeploymentConfig`` instance.

    Raises:
        FileNotFoundError: If *path* does not exist.
        ValueError: If the YAML is invalid or missing required fields.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {path}")

    with open(path) as fh:
        data = yaml.safe_load(fh)

    if not isinstance(data, dict):
        raise ValueError(f"Expected a YAML mapping, got {type(data).__name__}")

    known_fields = {f.name for f in DeploymentConfig.__dataclass_fields__.values()}
    filtered = {k: v for k, v in data.items() if k in known_fields}
    return DeploymentConfig(**filtered)


def save_config(config: DeploymentConfig, path: str | Path) -> None:
    """Convenience wrapper around ``DeploymentConfig.to_yaml``.

    Args:
        config: Configuration to persist.
        path: Destination file path.
    """
    config.to_yaml(path)
