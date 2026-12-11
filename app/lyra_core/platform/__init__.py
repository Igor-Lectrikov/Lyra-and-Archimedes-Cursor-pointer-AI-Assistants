"""Optional Linux platform adapters."""

from .cursor import (
    CursorCapability,
    CursorPosition,
    CursorSession,
    CursorUnavailable,
    WaylandCursorAdapter,
    X11CursorAdapter,
    create_cursor_adapter,
    cursor_capability,
    detect_cursor_session,
)

__all__ = [
    "CursorCapability",
    "CursorPosition",
    "CursorSession",
    "CursorUnavailable",
    "WaylandCursorAdapter",
    "X11CursorAdapter",
    "create_cursor_adapter",
    "cursor_capability",
    "detect_cursor_session",
]
