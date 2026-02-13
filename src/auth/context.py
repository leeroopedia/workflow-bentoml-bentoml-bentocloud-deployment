"""
Cloud context management.

Manages multiple BentoCloud contexts (organizations / clusters) so users
can switch between environments without re-authenticating each time.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


def get_current_context() -> Dict[str, Any]:
    """Return the currently active BentoCloud context.

    Returns:
        Dict with ``name``, ``endpoint``, and ``email`` keys.

    Raises:
        RuntimeError: If BentoML is not installed or no context is configured.
    """
    try:
        from bentoml._internal.cloud.config import CloudClientConfig

        config = CloudClientConfig.get_config()
        ctx = config.get_context()
        return {
            "name": ctx.name,
            "endpoint": ctx.endpoint,
        }
    except ImportError:
        raise RuntimeError("bentoml is not installed. Run: pip install bentoml")
    except Exception as exc:
        raise RuntimeError(f"Failed to get current context: {exc}") from exc


def list_contexts() -> List[Dict[str, str]]:
    """List all configured BentoCloud contexts.

    Returns:
        List of dicts, each with ``name`` and ``endpoint``.
    """
    try:
        from bentoml._internal.cloud.config import CloudClientConfig

        config = CloudClientConfig.get_config()
        return [
            {"name": ctx.name, "endpoint": ctx.endpoint}
            for ctx in config.contexts
        ]
    except ImportError:
        raise RuntimeError("bentoml is not installed. Run: pip install bentoml")


def switch_context(context_name: str) -> Dict[str, str]:
    """Switch the active BentoCloud context.

    Args:
        context_name: Name of the context to activate.

    Returns:
        Dict describing the newly active context.

    Raises:
        RuntimeError: If the context does not exist.
    """
    try:
        from bentoml._internal.cloud.config import CloudClientConfig

        config = CloudClientConfig.get_config()
        ctx = config.set_current_context(context_name)
        logger.info("Switched to context: %s (%s)", ctx.name, ctx.endpoint)
        return {"name": ctx.name, "endpoint": ctx.endpoint}
    except ImportError:
        raise RuntimeError("bentoml is not installed. Run: pip install bentoml")
    except Exception as exc:
        raise RuntimeError(f"Failed to switch context: {exc}") from exc
