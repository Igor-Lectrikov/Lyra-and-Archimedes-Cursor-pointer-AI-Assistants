"""Read-only Linux cursor adapters.

X11 permits a client to query the pointer location through libX11. Standard
Wayland deliberately does not expose a global pointer-position protocol to
arbitrary clients, so this module reports that limitation instead of using
unsafe scraping or pretending support exists.
"""

from __future__ import annotations

import ctypes
import ctypes.util
import os
from dataclasses import dataclass
from enum import Enum
from typing import Any


class CursorUnavailable(RuntimeError):
    """Raised when the current desktop cannot provide read-only cursor data."""


class CursorSession(str, Enum):
    X11 = "x11"
    WAYLAND = "wayland"
    UNKNOWN = "unknown"


@dataclass(frozen=True, slots=True)
class CursorPosition:
    x: int
    y: int


@dataclass(frozen=True, slots=True)
class CursorCapability:
    session: CursorSession
    available: bool
    reason: str


def detect_cursor_session(environ: dict[str, str] | None = None) -> CursorSession:
    """Detect the session type from environment variables without opening anything."""
    env = os.environ if environ is None else environ
    session_type = env.get("XDG_SESSION_TYPE", "").lower()
    if session_type == "wayland" or env.get("WAYLAND_DISPLAY"):
        return CursorSession.WAYLAND
    if session_type == "x11" or env.get("DISPLAY"):
        return CursorSession.X11
    return CursorSession.UNKNOWN


def _x11_capability(environ: dict[str, str] | None = None) -> CursorCapability:
    env = os.environ if environ is None else environ
    if not env.get("DISPLAY"):
        return CursorCapability(CursorSession.X11, False, "DISPLAY is not set")
    if not ctypes.util.find_library("X11"):
        return CursorCapability(CursorSession.X11, False, "libX11 was not found")
    return CursorCapability(CursorSession.X11, True, "libX11 can query the pointer position")


def cursor_capability(environ: dict[str, str] | None = None) -> CursorCapability:
    """Return capability information without creating a display connection."""
    session = detect_cursor_session(environ)
    if session is CursorSession.X11:
        return _x11_capability(environ)
    if session is CursorSession.WAYLAND:
        return CursorCapability(
            session,
            False,
            "standard Wayland does not expose global pointer position to clients",
        )
    return CursorCapability(session, False, "no X11 or Wayland session was detected")


class X11CursorAdapter:
    """Read the current pointer position through the X11 core protocol."""

    def __init__(self, display_name: str | None = None, *, bindings: Any | None = None) -> None:
        self._display_name = display_name or os.environ.get("DISPLAY")
        if not self._display_name:
            raise CursorUnavailable("X11 cursor adapter requires DISPLAY")
        self._x11 = bindings or _load_x11()
        encoded = self._display_name.encode()
        self._display = self._x11.XOpenDisplay(encoded)
        if not self._display:
            raise CursorUnavailable(f"could not open X11 display {self._display_name!r}")
        self._closed = False

    def position(self) -> CursorPosition:
        """Return the root-window pointer position without moving or altering it."""
        if self._closed:
            raise CursorUnavailable("X11 cursor adapter is closed")
        root = self._x11.XDefaultRootWindow(self._display)
        root_return = ctypes.c_ulong()
        child_return = ctypes.c_ulong()
        root_x = ctypes.c_int()
        root_y = ctypes.c_int()
        win_x = ctypes.c_int()
        win_y = ctypes.c_int()
        mask = ctypes.c_uint()
        result = self._x11.XQueryPointer(
            self._display,
            root,
            ctypes.byref(root_return),
            ctypes.byref(child_return),
            ctypes.byref(root_x),
            ctypes.byref(root_y),
            ctypes.byref(win_x),
            ctypes.byref(win_y),
            ctypes.byref(mask),
        )
        if not result:
            raise CursorUnavailable("X11 could not query the root pointer")
        return CursorPosition(root_x.value, root_y.value)

    def close(self) -> None:
        if not self._closed:
            self._x11.XCloseDisplay(self._display)
            self._closed = True

    def __enter__(self) -> "X11CursorAdapter":
        return self

    def __exit__(self, *_: object) -> None:
        self.close()


class WaylandCursorAdapter:
    """Explicitly unsupported standard Wayland global cursor adapter."""

    reason = "standard Wayland does not expose global pointer position to clients"

    def __init__(self) -> None:
        raise CursorUnavailable(self.reason)


def create_cursor_adapter(
    preferred: str = "auto", environ: dict[str, str] | None = None
) -> X11CursorAdapter | WaylandCursorAdapter:
    """Create the safest available adapter, or raise with an actionable reason."""
    choice = preferred.lower()
    if choice not in {"auto", "x11", "wayland"}:
        raise ValueError("preferred must be 'auto', 'x11', or 'wayland'")
    session = detect_cursor_session(environ)
    if choice == "wayland" or (choice == "auto" and session is CursorSession.WAYLAND):
        return WaylandCursorAdapter()
    if choice == "x11" or (choice == "auto" and session is CursorSession.X11):
        return X11CursorAdapter()
    raise CursorUnavailable("no supported cursor adapter is available for this session")


def _load_x11() -> Any:
    library = ctypes.util.find_library("X11")
    if not library:
        raise CursorUnavailable("libX11 was not found")
    x11 = ctypes.CDLL(library)
    x11.XOpenDisplay.argtypes = [ctypes.c_char_p]
    x11.XOpenDisplay.restype = ctypes.c_void_p
    x11.XDefaultRootWindow.argtypes = [ctypes.c_void_p]
    x11.XDefaultRootWindow.restype = ctypes.c_ulong
    x11.XQueryPointer.argtypes = [
        ctypes.c_void_p,
        ctypes.c_ulong,
        ctypes.POINTER(ctypes.c_ulong),
        ctypes.POINTER(ctypes.c_ulong),
        ctypes.POINTER(ctypes.c_int),
        ctypes.POINTER(ctypes.c_int),
        ctypes.POINTER(ctypes.c_int),
        ctypes.POINTER(ctypes.c_int),
        ctypes.POINTER(ctypes.c_uint),
    ]
    x11.XQueryPointer.restype = ctypes.c_int
    x11.XCloseDisplay.argtypes = [ctypes.c_void_p]
    x11.XCloseDisplay.restype = ctypes.c_int
    return x11
