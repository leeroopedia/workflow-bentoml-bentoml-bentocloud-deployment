"""
Endpoint invocation client.

Creates BentoML HTTP clients that connect to deployed BentoCloud
services and call their API methods.

Usage:
    from src.client.invoker import create_client

    client = create_client("https://my-svc-abc123.us-east-1.bentoml.ai")
    result = client.predict(input_data="Hello!")
"""

from __future__ import annotations

import logging
from typing import Any, Optional

logger = logging.getLogger(__name__)


def create_client(
    server_url: str,
    timeout: float = 300.0,
) -> Any:
    """Create a synchronous HTTP client for a BentoCloud deployment.

    The returned client has dynamically-generated methods matching the
    service's API endpoints.

    Args:
        server_url: Deployment endpoint URL (e.g.
            ``https://my-svc-abc.region.bentoml.ai``).
        timeout: Request timeout in seconds.

    Returns:
        A ``SyncHTTPClient`` instance.
    """
    try:
        from bentoml.client import SyncHTTPClient
    except ImportError:
        raise RuntimeError("bentoml is not installed. Run: pip install bentoml")

    logger.info("Connecting to %s (timeout=%.1fs)", server_url, timeout)
    return SyncHTTPClient(server_url, timeout=timeout)


def create_async_client(
    server_url: str,
    timeout: float = 300.0,
) -> Any:
    """Create an asynchronous HTTP client for a BentoCloud deployment.

    Args:
        server_url: Deployment endpoint URL.
        timeout: Request timeout in seconds.

    Returns:
        An ``AsyncHTTPClient`` instance.
    """
    try:
        from bentoml.client import AsyncHTTPClient
    except ImportError:
        raise RuntimeError("bentoml is not installed. Run: pip install bentoml")

    logger.info("Connecting (async) to %s (timeout=%.1fs)", server_url, timeout)
    return AsyncHTTPClient(server_url, timeout=timeout)


def invoke_endpoint(
    server_url: str,
    method_name: str,
    timeout: float = 300.0,
    **kwargs: Any,
) -> Any:
    """One-shot invocation of a deployment endpoint.

    Convenience function that creates a client, calls the named method,
    and returns the result.

    Args:
        server_url: Deployment endpoint URL.
        method_name: Name of the API method to call (e.g. ``"predict"``).
        timeout: Request timeout in seconds.
        **kwargs: Arguments forwarded to the API method.

    Returns:
        The deserialized response from the service.

    Raises:
        AttributeError: If the method does not exist on the service.
    """
    client = create_client(server_url, timeout=timeout)
    fn = getattr(client, method_name, None)
    if fn is None:
        raise AttributeError(
            f"Service at {server_url} has no API method '{method_name}'. "
            f"Available methods: {[m for m in dir(client) if not m.startswith('_')]}"
        )
    logger.info("Invoking %s.%s with %s", server_url, method_name, kwargs)
    return fn(**kwargs)
