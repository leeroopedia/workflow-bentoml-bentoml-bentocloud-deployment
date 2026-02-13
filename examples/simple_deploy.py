#!/usr/bin/env python3
"""
Example: Simple end-to-end BentoCloud deployment.

Demonstrates the complete workflow from authentication through
deployment, invocation, and cleanup using the Python API.

Prerequisites:
    pip install bentoml
    export BENTOML_API_TOKEN="your-token"
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.auth.login import login, verify_credentials
from src.deployment.deploy import deploy_service
from src.client.invoker import create_client
from src.management.status import wait_until_ready
from src.management.cleanup import terminate_and_delete


def main():
    # ── Step 1: Authenticate ─────────────────────────────────────────
    print("Step 1: Authenticating with BentoCloud...")
    login()  # Uses BENTOML_API_TOKEN env var
    creds = verify_credentials()
    print(f"  Logged in as {creds['email']} at {creds['endpoint']}")

    # ── Step 2: Deploy ───────────────────────────────────────────────
    print("\nStep 2: Deploying service...")
    deployment = deploy_service(
        name="example-text-classifier",
        instance_type="cpu.1",
        scaling_min=0,    # Scale to zero when idle
        scaling_max=2,
    )
    print(f"  Deployment created: {deployment.name}")

    # ── Step 3: Wait for readiness ───────────────────────────────────
    print("\nStep 3: Waiting for deployment to become ready...")
    status = wait_until_ready(deployment.name)
    print(f"  Status: {status['status']}")
    print(f"  URL: {status.get('url', 'N/A')}")

    # ── Step 4: Invoke endpoint ──────────────────────────────────────
    print("\nStep 4: Invoking the service endpoint...")
    client = create_client(status["url"])
    # Replace 'predict' and the input with your service's actual API
    # result = client.predict(text="Hello, world!")
    # print(f"  Result: {result}")
    print("  (Skipped — replace with your service's API method)")

    # ── Step 5: Clean up ─────────────────────────────────────────────
    print("\nStep 5: Cleaning up...")
    terminate_and_delete(deployment.name)
    print("  Deployment terminated and deleted.")

    print("\nDone!")


if __name__ == "__main__":
    main()
