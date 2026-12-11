"""Runtime glue between a cursor adapter and the headless assistant core."""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Callable, Protocol

from .core import HeadlessAssistantCore
from .events import CoreEvent
from .platform.cursor import CursorPosition


class CursorSource(Protocol):
    def position(self) -> CursorPosition:
        """Return the current cursor position without changing desktop state."""


@dataclass(frozen=True, slots=True)
class RuntimeConfig:
    poll_interval: float = 0.25

    def __post_init__(self) -> None:
        if self.poll_interval <= 0:
            raise ValueError("poll_interval must be positive")


class LinuxAssistantRuntime:
    """Poll a cursor source and drive the assistant core.

    The runtime has no rendering or audio responsibilities. Adapters subscribe
    to the core's events and decide how to present them.
    """

    def __init__(
        self,
        core: HeadlessAssistantCore,
        cursor: CursorSource,
        config: RuntimeConfig | None = None,
    ) -> None:
        self.core = core
        self.cursor = cursor
        self.config = config or RuntimeConfig()
        self._last_position: CursorPosition | None = None

    @property
    def last_position(self) -> CursorPosition | None:
        return self._last_position

    def poll_once(self, elapsed: float | None = None) -> tuple[CoreEvent, ...]:
        """Poll once; ``elapsed`` is injectable for deterministic tests."""
        seconds = self.config.poll_interval if elapsed is None else elapsed
        if seconds < 0:
            raise ValueError("elapsed must be non-negative")

        emitted = list(self.core.advance(seconds))
        position = self.cursor.position()
        if position != self._last_position:
            emitted.extend(self.core.on_cursor_move(position.x, position.y))
            self._last_position = position
        return tuple(emitted)

    def run(
        self,
        *,
        duration: float | None = None,
        sleep: Callable[[float], None] = time.sleep,
        monotonic: Callable[[], float] = time.monotonic,
    ) -> None:
        """Run until interrupted or until an optional duration elapses."""
        if duration is not None and duration < 0:
            raise ValueError("duration must be non-negative")
        started = monotonic()
        previous = started
        while duration is None or monotonic() - started < duration:
            now = monotonic()
            elapsed = max(0.0, now - previous)
            previous = now
            self.poll_once(elapsed or self.config.poll_interval)
            sleep(self.config.poll_interval)
