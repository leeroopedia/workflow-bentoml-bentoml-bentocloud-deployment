#!/usr/bin/env python3
"""
Invoke a deployed BentoCloud service endpoint.

Usage:
    python scripts/invoke.py --url https://my-svc-abc.region.bentoml.ai --method predict --input '{"text": "Hello"}'
    python scripts/invoke.py --deployment my-service --method classify --input '{"data": [1,2,3]}'
    python scripts/invoke.py --help
"""

import argparse
import json
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.client.invoker import create_client, invoke_endpoint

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
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--url",
        help="Direct deployment endpoint URL.",
    )
    group.add_argument(
        "--deployment",
        help="Deployment name (looks up the URL automatically).",
    )
    parser.add_argument(
        "--method",
        required=True,
        help="API method name to call (e.g. 'predict').",
    )
    parser.add_argument(
        "--input",
        help="JSON input to pass to the method (as keyword arguments).",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=300.0,
        help="Request timeout in seconds (default: 300).",
    )
    parser.add_argument(
        "--cluster",
        help="BentoCloud cluster (used with --deployment).",
    )
    args = parser.parse_args()

    # Resolve URL
    if args.url:
        url = args.url
    else:
        import bentoml.deployment as bd
        dep = bd.get(name=args.deployment, cluster=args.cluster)
        url = getattr(dep, "endpoint_url", None)
        if not url:
            logger.error("Could not determine endpoint URL for deployment '%s'.", args.deployment)
            sys.exit(1)
        logger.info("Resolved deployment '%s' to URL: %s", args.deployment, url)

    # Parse input
    kwargs = {}
    if args.input:
        try:
            kwargs = json.loads(args.input)
        except json.JSONDecodeError as exc:
            logger.error("Invalid JSON input: %s", exc)
            sys.exit(1)

    # Invoke
    result = invoke_endpoint(
        server_url=url,
        method_name=args.method,
        timeout=args.timeout,
        **kwargs,
    )
    print(json.dumps(result, indent=2, default=str))


if __name__ == "__main__":
    main()
