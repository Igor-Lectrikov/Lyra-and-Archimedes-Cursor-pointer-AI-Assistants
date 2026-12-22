from __future__ import annotations

import subprocess
import unittest
from unittest.mock import patch

from app.lyra_core.platform.window import (
    WindowInfoUnavailable,
    WindowSession,
    X11ActiveWindowAdapter,
    create_window_adapter,
    detect_window_session,
    window_capability,
)


class FakeRunner:
    def __init__(self, outputs: list[str]) -> None:
        self.outputs = iter(outputs)
        self.calls: list[tuple[list[str], dict]] = []

    def __call__(self, command, **kwargs):
        self.calls.append((command, kwargs))
        return subprocess.CompletedProcess(command, 0, next(self.outputs), "")


class WindowAdapterTests(unittest.TestCase):
    def test_session_detection(self) -> None:
        self.assertEqual(detect_window_session({"XDG_SESSION_TYPE": "x11"}), WindowSession.X11)
        self.assertEqual(detect_window_session({"WAYLAND_DISPLAY": "wayland-0"}), WindowSession.WAYLAND)
        self.assertEqual(detect_window_session({}), WindowSession.UNKNOWN)

    @patch("app.lyra_core.platform.window.shutil.which", return_value="/usr/bin/xprop")
    def test_x11_capability_requires_display(self, _which) -> None:
        capability = window_capability({"XDG_SESSION_TYPE": "x11"})
        self.assertFalse(capability.available)
        self.assertEqual(capability.reason, "DISPLAY is not set")

    @patch("app.lyra_core.platform.window.shutil.which", return_value="/usr/bin/xprop")
    def test_x11_capability_is_available_with_display(self, _which) -> None:
        capability = window_capability({"XDG_SESSION_TYPE": "x11", "DISPLAY": ":0"})
        self.assertTrue(capability.available)
        self.assertEqual(capability.session, WindowSession.X11)

    def test_wayland_is_explicitly_unavailable(self) -> None:
        capability = window_capability({"XDG_SESSION_TYPE": "wayland", "WAYLAND_DISPLAY": "wayland-0"})
        self.assertFalse(capability.available)
        self.assertIn("does not expose global active-window", capability.reason)
        with self.assertRaisesRegex(WindowInfoUnavailable, "does not expose global active-window"):
            create_window_adapter("wayland")

    def test_x11_reads_active_window_metadata_without_mutation(self) -> None:
        runner = FakeRunner([
            "_NET_ACTIVE_WINDOW(WINDOW): window id # 0x3a00007, 0x3a00007\n",
            '_NET_WM_NAME(UTF-8_STRING) = "Terminal"\n'
            'WM_NAME(STRING) = "Terminal"\n'
            '_NET_WM_PID(CARDINAL) = 4242\n'
            'WM_CLASS(STRING) = "xterm", "XTerm"\n',
        ])
        adapter = X11ActiveWindowAdapter(":0", runner=runner, xprop_path="/usr/bin/xprop")
        info = adapter.active_window()
        self.assertEqual(info.window_id, "0x3a00007")
        self.assertEqual(info.title, "Terminal")
        self.assertEqual(info.pid, 4242)
        self.assertEqual(info.instance_name, "xterm")
        self.assertEqual(info.class_name, "XTerm")
        self.assertEqual(len(runner.calls), 2)
        self.assertTrue(all(call[1]["check"] for call in runner.calls))
        self.assertTrue(all("-id" in call[0] or "-root" in call[0] for call in runner.calls))

    def test_missing_active_window_is_reported(self) -> None:
        runner = FakeRunner(["_NET_ACTIVE_WINDOW(WINDOW): window id # 0x0, 0x0\n"])
        adapter = X11ActiveWindowAdapter(":0", runner=runner, xprop_path="/usr/bin/xprop")
        with self.assertRaisesRegex(WindowInfoUnavailable, "did not report an active window"):
            adapter.active_window()

    def test_xprop_failure_is_reported(self) -> None:
        def fail(*_args, **_kwargs):
            raise subprocess.CalledProcessError(1, "xprop", stderr="permission denied")

        adapter = X11ActiveWindowAdapter(":0", runner=fail, xprop_path="/usr/bin/xprop")
        with self.assertRaisesRegex(WindowInfoUnavailable, "could not read X11 window properties"):
            adapter.active_window()


if __name__ == "__main__":
    unittest.main()
