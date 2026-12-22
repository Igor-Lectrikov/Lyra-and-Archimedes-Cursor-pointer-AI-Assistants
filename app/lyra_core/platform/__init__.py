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
from .window import (
    WindowCapability,
    WindowInfo,
    WindowInfoUnavailable,
    WindowSession,
    WaylandActiveWindowAdapter,
    X11ActiveWindowAdapter,
    create_window_adapter,
    detect_window_session,
    window_capability,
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
    "WindowCapability",
    "WindowInfo",
    "WindowInfoUnavailable",
    "WindowSession",
    "WaylandActiveWindowAdapter",
    "X11ActiveWindowAdapter",
    "create_window_adapter",
    "detect_window_session",
    "window_capability",
]
