#!/usr/bin/env python3
"""
Clean up BentoCloud deployments.

Terminates and deletes deployments, either individually or in batch.

Usage:
    python scripts/cleanup.py my-service
    python scripts/cleanup.py --prefix staging- --dry-run
    python scripts/cleanup.py --prefix staging-
    python scripts/cleanup.py --help
"""

import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.management.cleanup import terminate_and_delete, cleanup_all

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
        "name",
        nargs="?",
        help="Specific deployment name to terminate and delete.",
    )
    parser.add_argument(
        "--prefix",
        help="Delete all deployments matching this name prefix.",
    )
    parser.add_argument(
        "--cluster",
        help="Target BentoCloud cluster.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Only show what would be deleted.",
    )
    args = parser.parse_args()

    if args.name:
        if args.dry_run:
            logger.info("[DRY RUN] Would terminate and delete: %s", args.name)
        else:
            terminate_and_delete(args.name, cluster=args.cluster)
            logger.info("Done.")
    elif args.prefix:
        targets = cleanup_all(
            cluster=args.cluster,
            name_prefix=args.prefix,
            dry_run=args.dry_run,
        )
        if not args.dry_run:
            logger.info("Cleaned up %d deployment(s).", len(targets))
    else:
        parser.error("Provide either a deployment name or --prefix.")


if __name__ == "__main__":
    main()
