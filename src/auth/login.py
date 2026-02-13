"""
BentoCloud authentication via API token.

Authenticates the local BentoML CLI against a BentoCloud endpoint,
stores credentials for subsequent operations, and verifies connectivity.

Usage:
    from src.auth.login import login_with_token
    login_with_token(api_token="your-token")
"""

from __future__ import annotations

import logging
import os
import subprocess
import sys
from typing import Optional

logger = logging.getLogger(__name__)


def login(
    endpoint: str = "https://cloud.bentoml.com",
    api_token: Optional[str] = None,
) -> None:
    """Authenticate with BentoCloud interactively or via token.

    If ``api_token`` is not provided the function falls back to the
    ``BENTOML_API_TOKEN`` / ``BENTO_CLOUD_API_KEY`` environment variables,
    and finally to the interactive ``bentoml cloud login`` prompt.

    Args:
        endpoint: BentoCloud API endpoint URL.
        api_token: API token string.  When *None* the environment is checked.

    Raises:
        RuntimeError: If authentication fails.
    """
    token = api_token or os.environ.get("BENTOML_API_TOKEN") or os.environ.get("BENTO_CLOUD_API_KEY")

    if token:
        login_with_token(api_token=token, endpoint=endpoint)
    else:
        logger.info("No API token provided; launching interactive login...")
        _run_cli_login(endpoint)


def login_with_token(
    api_token: str,
    endpoint: str = "https://cloud.bentoml.com",
) -> None:
    """Authenticate with BentoCloud using an explicit API token.

    This is the non-interactive path suitable for CI/CD pipelines.

    Args:
        api_token: BentoCloud API token.
        endpoint: BentoCloud API endpoint URL.

    Raises:
        RuntimeError: If the login command fails.
    """
    logger.info("Logging in to BentoCloud at %s ...", endpoint)
    result = subprocess.run(
        [
            sys.executable, "-m", "bentoml", "cloud", "login",
            "--endpoint", endpoint,
            "--api-token", api_token,
        ],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(
            f"BentoCloud login failed (exit {result.returncode}):\n{result.stderr}"
        )
    logger.info("Successfully authenticated with BentoCloud.")


def verify_credentials() -> dict:
    """Verify that stored BentoCloud credentials are valid.

    Returns:
        dict with keys ``endpoint``, ``email``, ``context_name``.

    Raises:
        RuntimeError: If no valid credentials are found.
    """
    try:
        import bentoml  # noqa: F401
        from bentoml._internal.cloud.config import CloudClientConfig

        config = CloudClientConfig.get_config()
        ctx = config.get_context()
        client = ctx.get_rest_api_client()
        user = client.v1.get_current_user()
        if user is None:
            raise RuntimeError("Could not retrieve current user; credentials may be invalid.")

        info = {
            "endpoint": ctx.endpoint,
            "email": user.email,
            "context_name": ctx.name,
        }
        logger.info("Credentials valid: %s at %s", info["email"], info["endpoint"])
        return info
    except ImportError:
        raise RuntimeError("bentoml is not installed. Run: pip install bentoml")
    except Exception as exc:
        raise RuntimeError(f"Credential verification failed: {exc}") from exc


def _run_cli_login(endpoint: str) -> None:
    """Launch the interactive ``bentoml cloud login`` command."""
    result = subprocess.run(
        [sys.executable, "-m", "bentoml", "cloud", "login", "--endpoint", endpoint],
    )
    if result.returncode != 0:
        raise RuntimeError(f"Interactive login failed (exit {result.returncode}).")
