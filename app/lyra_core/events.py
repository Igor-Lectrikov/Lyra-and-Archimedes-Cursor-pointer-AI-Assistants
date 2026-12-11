"""Events emitted by the headless assistant core."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping


@dataclass(frozen=True, slots=True)
class CoreEvent:
    """A small, serializable event boundary for future UI and platform adapters."""

    type: str
    timestamp: float
    character: str | None = None
    payload: Mapping[str, Any] | None = None
