"""Overmind tracing integration for TradingAgents.

Uses the Overmind Python SDK when installed (``pip install -e ".[overmind]"``).
Without the SDK or ``OVERMIND_API_KEY``, every helper degrades to a no-op so CI
and local runs keep working unchanged.
"""

from __future__ import annotations

import logging
import os
from collections.abc import Iterator, Mapping
from contextlib import contextmanager
from typing import Any

logger = logging.getLogger(__name__)

_OVERMIND_AVAILABLE = False

try:
    import overmind
    from overmind.integrations import langgraph as overmind_langgraph

    _OVERMIND_AVAILABLE = True
except ImportError:
    overmind = None  # type: ignore[assignment]
    overmind_langgraph = None  # type: ignore[assignment]


class _NullRunHandle:
    def deliver(self, payload: Any, **kwargs) -> None:
        return


def overmind_installed() -> bool:
    return _OVERMIND_AVAILABLE


def init_overmind(*, debug: bool | None = None) -> bool:
    """Initialise Overmind once per process. Safe to call repeatedly."""
    if not _OVERMIND_AVAILABLE:
        return False
    if debug is None:
        debug = os.getenv("OVERMIND_DEBUG", "").lower() in ("true", "1", "yes", "on")
    return overmind.init(
        service_name=os.getenv("OVERMIND_SERVICE_NAME", "tradingagents"),
        providers="auto",
        debug=debug,
    )


def bind_langgraph(
    workflow,
    *,
    behaviours: Mapping[str, str | None],
    deliver: str = "Portfolio Manager",
):
    """Bind Overmind turn units onto an uncompiled LangGraph workflow."""
    if not _OVERMIND_AVAILABLE:
        return workflow
    return overmind_langgraph.bind(workflow, behaviours=dict(behaviours), deliver=deliver)


def conversation_id(ticker: str, trade_date: str, run_signature: str) -> str:
    return f"{ticker}:{trade_date}:{run_signature}"


@contextmanager
def overmind_run(
    *,
    name: str,
    intent: str,
    conversation_id: str,
    tags: Mapping[str, Any] | None = None,
) -> Iterator[Any]:
    """Run boundary for one TradingAgents analysis."""
    if not _OVERMIND_AVAILABLE:
        yield _NullRunHandle()
        return
    with overmind.run(
        name,
        intent=intent,
        conversation_id=conversation_id,
        tags=tags,
    ) as handle:
        yield handle
