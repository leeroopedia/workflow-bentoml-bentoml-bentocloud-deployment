#!/usr/bin/env python3
"""
Deploy a BentoML service to BentoCloud.

Handles the full pipeline: authentication verification, deployment
creation, and status polling.

Usage:
    python scripts/deploy.py --name my-service
    python scripts/deploy.py --config config/deployment.yaml
    python scripts/deploy.py --name my-svc --instance-type gpu.l4.1 --scaling-min 1 --scaling-max 3
    python scripts/deploy.py --help
"""

import argparse
import logging
import sys
from pathlib import Path

# Allow imports from project root
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.auth.login import verify_credentials
from src.config.deployment_config import load_config
from src.deployment.deploy import deploy_service, deploy_from_config
from src.management.status import wait_until_ready

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "-n", "--name",
        help="Deployment name (auto-generated if omitted).",
    )
    parser.add_argument(
        "-b", "--bento",
        help="Bento tag or service module to deploy.",
    )
    parser.add_argument(
        "-f", "--config",
        help="Path to a YAML deployment configuration file.",
    )
    parser.add_argument(
        "--cluster",
        help="Target BentoCloud cluster.",
    )
    parser.add_argument(
        "--instance-type",
        help="Compute instance type (e.g. gpu.l4.1, cpu.4).",
    )
    parser.add_argument(
        "--scaling-min",
        type=int,
        help="Minimum replica count (0 for scale-to-zero).",
    )
    parser.add_argument(
        "--scaling-max",
        type=int,
        help="Maximum replica count.",
    )
    parser.add_argument(
        "--wait",
        action="store_true",
        default=True,
        help="Wait for deployment to become ready (default: True).",
    )
    parser.add_argument(
        "--no-wait",
        action="store_true",
        help="Do not wait for deployment readiness.",
    )
    parser.add_argument(
        "--skip-auth-check",
        action="store_true",
        help="Skip credential verification before deploying.",
    )
    args = parser.parse_args()

    # Step 1: Verify credentials
    if not args.skip_auth_check:
        logger.info("Verifying BentoCloud credentials...")
        try:
            creds = verify_credentials()
            logger.info(
                "Authenticated as %s at %s", creds["email"], creds["endpoint"]
            )
        except RuntimeError as exc:
            logger.error("Authentication failed: %s", exc)
            logger.error(
                "Run 'python scripts/login.py' first or set BENTOML_API_TOKEN."
            )
            sys.exit(1)

    # Step 2: Deploy
    if args.config:
        logger.info("Deploying from config: %s", args.config)
        deployment = deploy_from_config(args.config)
    else:
        deployment = deploy_service(
            name=args.name,
            bento=args.bento,
            cluster=args.cluster,
            instance_type=args.instance_type,
            scaling_min=args.scaling_min,
            scaling_max=args.scaling_max,
        )

    logger.info("Deployment '%s' created.", deployment.name)

    # Step 3: Wait for readiness
    if args.wait and not args.no_wait:
        try:
            status = wait_until_ready(deployment.name, cluster=args.cluster)
            logger.info("Deployment is ready: %s", status)
        except (TimeoutError, RuntimeError) as exc:
            logger.error("Deployment did not become ready: %s", exc)
            sys.exit(1)

    logger.info("Done.")


if __name__ == "__main__":
    main()
