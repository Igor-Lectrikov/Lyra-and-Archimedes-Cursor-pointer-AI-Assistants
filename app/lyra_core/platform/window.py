"""Read-only active-window metadata adapters for Linux desktops.

X11 exposes active-window metadata through EWMH properties. This adapter reads
those properties with the read-only ``xprop`` utility. Standard Wayland does
not expose global active-window metadata to arbitrary clients, so it reports
that limitation rather than bypassing the compositor.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
from dataclasses import dataclass
from enum import Enum
from typing import Callable, Mapping


class WindowInfoUnavailable(RuntimeError):
    """Raised when active-window metadata cannot be read safely."""


class WindowSession(str, Enum):
    X11 = "x11"
    WAYLAND = "wayland"
    UNKNOWN = "unknown"


@dataclass(frozen=True, slots=True)
class WindowInfo:
    window_id: str
    title: str | None = None
    pid: int | None = None
    class_name: str | None = None
    instance_name: str | None = None


@dataclass(frozen=True, slots=True)
class WindowCapability:
    session: WindowSession
    available: bool
    reason: str


def detect_window_session(environ: Mapping[str, str] | None = None) -> WindowSession:
    env = os.environ if environ is None else environ
    session_type = env.get("XDG_SESSION_TYPE", "").lower()
    if session_type == "wayland" or env.get("WAYLAND_DISPLAY"):
        return WindowSession.WAYLAND
    if session_type == "x11" or env.get("DISPLAY"):
        return WindowSession.X11
    return WindowSession.UNKNOWN


def window_capability(environ: Mapping[str, str] | None = None) -> WindowCapability:
    env = os.environ if environ is None else environ
    session = detect_window_session(env)
    if session is WindowSession.WAYLAND:
        return WindowCapability(
            session,
            False,
            "standard Wayland does not expose global active-window metadata to clients",
        )
    if session is WindowSession.X11:
        if not env.get("DISPLAY"):
            return WindowCapability(session, False, "DISPLAY is not set")
        if shutil.which("xprop") is None:
            return WindowCapability(session, False, "xprop was not found")
        return WindowCapability(session, True, "xprop can read X11 window properties")
    return WindowCapability(session, False, "no X11 or Wayland session was detected")


Runner = Callable[..., subprocess.CompletedProcess[str]]


class X11ActiveWindowAdapter:
    """Read the active X11 window and selected EWMH metadata."""

    def __init__(
        self,
        display_name: str | None = None,
        *,
        runner: Runner | None = None,
        xprop_path: str | None = None,
    ) -> None:
        self._display_name = display_name or os.environ.get("DISPLAY")
        if not self._display_name:
            raise WindowInfoUnavailable("X11 window adapter requires DISPLAY")
        self._runner = runner or subprocess.run
        self._xprop = xprop_path or shutil.which("xprop")
        if not self._xprop:
            raise WindowInfoUnavailable("xprop was not found")

    def active_window(self) -> WindowInfo:
        """Read the active window without focusing, changing, or launching anything."""
        root_output = self._run("-root", "_NET_ACTIVE_WINDOW")
        window_id = _parse_active_window_id(root_output)
        properties = self._run("-id", window_id, "_NET_WM_NAME", "WM_NAME", "_NET_WM_PID", "WM_CLASS")
        return WindowInfo(
            window_id=window_id,
            title=_first_property(properties, "_NET_WM_NAME", "WM_NAME"),
            pid=_parse_pid(properties),
            instance_name=_parse_class_pair(properties)[0],
            class_name=_parse_class_pair(properties)[1],
        )

    def _run(self, *arguments: str) -> str:
        try:
            result = self._runner(
                [self._xprop, "-display", self._display_name, *arguments],
                check=True,
                capture_output=True,
                text=True,
                timeout=2.0,
            )
        except (OSError, subprocess.SubprocessError) as exc:
            raise WindowInfoUnavailable(f"could not read X11 window properties: {exc}") from exc
        return result.stdout


class WaylandActiveWindowAdapter:
    """Explicitly unsupported standard Wayland active-window adapter."""

    reason = "standard Wayland does not expose global active-window metadata to clients"

    def __init__(self) -> None:
        raise WindowInfoUnavailable(self.reason)


def create_window_adapter(
    preferred: str = "auto", environ: Mapping[str, str] | None = None
) -> X11ActiveWindowAdapter | WaylandActiveWindowAdapter:
    choice = preferred.lower()
    if choice not in {"auto", "x11", "wayland"}:
        raise ValueError("preferred must be 'auto', 'x11', or 'wayland'")
    session = detect_window_session(environ)
    if choice == "wayland" or (choice == "auto" and session is WindowSession.WAYLAND):
        return WaylandActiveWindowAdapter()
    if choice == "x11" or (choice == "auto" and session is WindowSession.X11):
        return X11ActiveWindowAdapter()
    raise WindowInfoUnavailable("no supported active-window adapter is available for this session")


def _parse_active_window_id(output: str) -> str:
    match = re.search(r"0x[0-9a-fA-F]+", output)
    if not match or match.group(0).lower() == "0x0":
        raise WindowInfoUnavailable("X11 did not report an active window")
    return match.group(0)


def _property_value(output: str, property_name: str) -> str | None:
    pattern = re.compile(
        rf"^{re.escape(property_name)}(?:\([^)]*\))?\s*=\s*(.*)$",
        re.MULTILINE,
    )
    match = pattern.search(output)
    return match.group(1).strip() if match else None


def _unquote(value: str | None) -> str | None:
    if value is None:
        return None
    value = value.strip()
    if value.startswith('"') and value.endswith('"'):
        return value[1:-1].replace('\\"', '"')
    return value or None


def _first_property(output: str, *names: str) -> str | None:
    for name in names:
        value = _unquote(_property_value(output, name))
        if value:
            return value
    return None


def _parse_pid(output: str) -> int | None:
    value = _property_value(output, "_NET_WM_PID")
    if not value:
        return None
    try:
        return int(value.split()[0])
    except ValueError:
        return None


def _parse_class_pair(output: str) -> tuple[str | None, str | None]:
    value = _property_value(output, "WM_CLASS")
    if not value:
        return None, None
    quoted = re.findall(r'"((?:\\"|[^"])*)"', value)
    if len(quoted) >= 2:
        return quoted[0].replace('\\"', '"'), quoted[1].replace('\\"', '"')
    parts = [part.strip() for part in value.split(",", 1)]
    return (parts + [None, None])[:2]
