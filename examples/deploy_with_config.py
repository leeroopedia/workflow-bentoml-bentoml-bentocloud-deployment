#!/usr/bin/env python3
"""
Example: Deploy using a YAML configuration file.

Useful for reproducible deployments where the full configuration
(instance type, scaling, secrets, env vars) is version-controlled.

Prerequisites:
    pip install bentoml
    export BENTOML_API_TOKEN="your-token"
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.auth.login import login
from src.config.deployment_config import DeploymentConfig, save_config
from src.deployment.deploy import deploy_from_config
from src.management.status import wait_until_ready


def main():
    # ── Step 1: Authenticate ─────────────────────────────────────────
    login()

    # ── Step 2: Generate a config file programmatically ──────────────
    config = DeploymentConfig(
        name="gpu-inference-svc",
        instance_type="gpu.l4.1",
        scaling_min=1,
        scaling_max=4,
        envs=[
            {"name": "MODEL_ID", "value": "meta-llama/Llama-2-7b"},
            {"name": "MAX_BATCH_SIZE", "value": "32"},
        ],
        secrets=["hf-token"],
    )
    config_path = Path("/tmp/my_deployment_config.yaml")
    save_config(config, config_path)
    print(f"Config written to {config_path}")

    # ── Step 3: Deploy from the config file ──────────────────────────
    deployment = deploy_from_config(config_path)
    print(f"Deployment created: {deployment.name}")

    # ── Step 4: Wait for readiness ───────────────────────────────────
    status = wait_until_ready(deployment.name)
    print(f"Ready! Status: {status}")


if __name__ == "__main__":
    main()
