#!/usr/bin/env python3
"""
Authenticate with BentoCloud.

Usage:
    python scripts/login.py
    python scripts/login.py --api-token YOUR_TOKEN
    BENTOML_API_TOKEN=YOUR_TOKEN python scripts/login.py
    python scripts/login.py --help
"""

import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.auth.login import login, verify_credentials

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
        "--endpoint",
        default="https://cloud.bentoml.com",
        help="BentoCloud API endpoint (default: %(default)s).",
    )
    parser.add_argument(
        "--api-token",
        help="API token. Can also be set via BENTOML_API_TOKEN env var.",
    )
    parser.add_argument(
        "--verify-only",
        action="store_true",
        help="Only verify existing credentials; don't log in.",
    )
    args = parser.parse_args()

    if args.verify_only:
        try:
            info = verify_credentials()
            logger.info("Credentials valid: %s", info)
        except RuntimeError as exc:
            logger.error("Verification failed: %s", exc)
            sys.exit(1)
        return

    try:
        login(endpoint=args.endpoint, api_token=args.api_token)
        logger.info("Login successful.")
        info = verify_credentials()
        logger.info("Logged in as: %s", info)
    except RuntimeError as exc:
        logger.error("Login failed: %s", exc)
        sys.exit(1)


if __name__ == "__main__":
    main()
