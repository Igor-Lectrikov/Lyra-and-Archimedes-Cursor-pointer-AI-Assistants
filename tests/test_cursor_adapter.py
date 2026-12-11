from __future__ import annotations

import unittest
from unittest.mock import patch

from app.lyra_core.platform.cursor import (
    CursorSession,
    CursorUnavailable,
    X11CursorAdapter,
    create_cursor_adapter,
    cursor_capability,
    detect_cursor_session,
)


class FakeX11:
    def __init__(self) -> None:
        self.closed = False

    def XOpenDisplay(self, _name: bytes):
        return object()

    def XDefaultRootWindow(self, _display):
        return 99

    def XQueryPointer(self, _display, _root, root_return, child_return, root_x, root_y, win_x, win_y, mask):
        root_x._obj.value = 321
        root_y._obj.value = 654
        return 1

    def XCloseDisplay(self, _display):
        self.closed = True
        return 0


class CursorAdapterTests(unittest.TestCase):
    def test_session_detection(self) -> None:
        self.assertEqual(detect_cursor_session({"XDG_SESSION_TYPE": "x11"}), CursorSession.X11)
        self.assertEqual(detect_cursor_session({"WAYLAND_DISPLAY": "wayland-0"}), CursorSession.WAYLAND)
        self.assertEqual(detect_cursor_session({}), CursorSession.UNKNOWN)

    @patch("app.lyra_core.platform.cursor.ctypes.util.find_library", return_value="libX11.so.6")
    def test_x11_capability_requires_display(self, _find_library) -> None:
        capability = cursor_capability({"XDG_SESSION_TYPE": "x11"})
        self.assertFalse(capability.available)
        self.assertEqual(capability.reason, "DISPLAY is not set")

    def test_wayland_is_explicitly_unavailable(self) -> None:
        capability = cursor_capability({"XDG_SESSION_TYPE": "wayland", "WAYLAND_DISPLAY": "wayland-0"})
        self.assertFalse(capability.available)
        self.assertIn("does not expose global pointer position", capability.reason)
        with self.assertRaisesRegex(CursorUnavailable, "does not expose global pointer position"):
            create_cursor_adapter("wayland")

    def test_x11_position_is_read_only_and_closes(self) -> None:
        fake = FakeX11()
        with X11CursorAdapter(":99", bindings=fake) as adapter:
            self.assertEqual(adapter.position().x, 321)
            self.assertEqual(adapter.position().y, 654)
        self.assertTrue(fake.closed)

    def test_x11_query_failure_is_reported(self) -> None:
        fake = FakeX11()
        fake.XQueryPointer = lambda *args: 0
        adapter = X11CursorAdapter(":99", bindings=fake)
        with self.assertRaisesRegex(CursorUnavailable, "could not query"):
            adapter.position()
        adapter.close()

    def test_auto_without_supported_session_fails_clearly(self) -> None:
        with patch.dict("os.environ", {}, clear=True):
            with self.assertRaisesRegex(CursorUnavailable, "no supported cursor adapter"):
                create_cursor_adapter("auto", {})


if __name__ == "__main__":
    unittest.main()
