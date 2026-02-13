#!/usr/bin/env python3
"""
Manage BentoCloud deployments: list, get status, update, terminate, delete.

Usage:
    python scripts/manage.py list
    python scripts/manage.py status my-service
    python scripts/manage.py update my-service --scaling-max 5
    python scripts/manage.py terminate my-service
    python scripts/manage.py delete my-service
    python scripts/manage.py --help
"""

import argparse
import json
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.deployment.lifecycle import (
    get_deployment,
    list_deployments,
    update_deployment,
    terminate_deployment,
    delete_deployment,
)
from src.management.status import get_status

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def cmd_list(args: argparse.Namespace) -> None:
    deployments = list_deployments(cluster=args.cluster, search=args.search)
    for dep in deployments:
        print(f"  {dep.name}")
    print(f"\nTotal: {len(deployments)} deployment(s)")


def cmd_status(args: argparse.Namespace) -> None:
    status = get_status(args.name, cluster=args.cluster)
    print(json.dumps(status, indent=2, default=str))


def cmd_update(args: argparse.Namespace) -> None:
    dep = update_deployment(
        name=args.name,
        bento=args.bento,
        cluster=args.cluster,
        scaling_min=args.scaling_min,
        scaling_max=args.scaling_max,
        instance_type=args.instance_type,
    )
    logger.info("Updated deployment: %s", dep.name)


def cmd_terminate(args: argparse.Namespace) -> None:
    dep = terminate_deployment(args.name, cluster=args.cluster, wait=args.wait)
    logger.info("Terminated deployment: %s", dep.name)


def cmd_delete(args: argparse.Namespace) -> None:
    delete_deployment(args.name, cluster=args.cluster)
    logger.info("Deleted deployment: %s", args.name)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--cluster", help="Target BentoCloud cluster.")
    sub = parser.add_subparsers(dest="command", required=True)

    # list
    p_list = sub.add_parser("list", help="List all deployments.")
    p_list.add_argument("--search", help="Filter string.")

    # status
    p_status = sub.add_parser("status", help="Get deployment status.")
    p_status.add_argument("name", help="Deployment name.")

    # update
    p_update = sub.add_parser("update", help="Update a deployment.")
    p_update.add_argument("name", help="Deployment name.")
    p_update.add_argument("--bento", help="New bento tag.")
    p_update.add_argument("--scaling-min", type=int, help="Min replicas.")
    p_update.add_argument("--scaling-max", type=int, help="Max replicas.")
    p_update.add_argument("--instance-type", help="Instance type.")

    # terminate
    p_term = sub.add_parser("terminate", help="Terminate a deployment.")
    p_term.add_argument("name", help="Deployment name.")
    p_term.add_argument("--wait", action="store_true", help="Wait for completion.")

    # delete
    p_del = sub.add_parser("delete", help="Delete a deployment permanently.")
    p_del.add_argument("name", help="Deployment name.")

    args = parser.parse_args()

    dispatch = {
        "list": cmd_list,
        "status": cmd_status,
        "update": cmd_update,
        "terminate": cmd_terminate,
        "delete": cmd_delete,
    }
    dispatch[args.command](args)


if __name__ == "__main__":
    main()
