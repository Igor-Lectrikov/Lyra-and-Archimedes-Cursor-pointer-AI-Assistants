from __future__ import annotations

import unittest

from app.lyra_core import HeadlessAssistantCore, LinuxAssistantRuntime, RuntimeConfig
from app.lyra_core.platform.cursor import CursorPosition


class FakeCursor:
    def __init__(self, *positions: CursorPosition) -> None:
        self.positions = list(positions)
        self.calls = 0

    def position(self) -> CursorPosition:
        self.calls += 1
        return self.positions[min(self.calls - 1, len(self.positions) - 1)]


class RuntimeTests(unittest.TestCase):
    def test_first_poll_forwards_position_for_each_character(self) -> None:
        cursor = FakeCursor(CursorPosition(10, 20))
        runtime = LinuxAssistantRuntime(HeadlessAssistantCore(seed=1), cursor)
        events = runtime.poll_once(elapsed=0)
        self.assertEqual([event.type for event in events], ["cursor_moved", "cursor_moved"])
        self.assertEqual(runtime.last_position, CursorPosition(10, 20))

    def test_unchanged_position_is_not_repeated(self) -> None:
        cursor = FakeCursor(CursorPosition(10, 20), CursorPosition(10, 20))
        runtime = LinuxAssistantRuntime(HeadlessAssistantCore(seed=1), cursor)
        runtime.poll_once(elapsed=0)
        self.assertEqual(runtime.poll_once(elapsed=1), ())

    def test_position_change_is_forwarded(self) -> None:
        cursor = FakeCursor(CursorPosition(10, 20), CursorPosition(30, 40))
        runtime = LinuxAssistantRuntime(HeadlessAssistantCore(seed=1), cursor)
        runtime.poll_once(elapsed=0)
        events = runtime.poll_once(elapsed=0)
        self.assertEqual([event.type for event in events], ["cursor_moved", "cursor_moved"])
        self.assertEqual(runtime.last_position, CursorPosition(30, 40))

    def test_runtime_config_rejects_nonpositive_interval(self) -> None:
        with self.assertRaises(ValueError):
            RuntimeConfig(poll_interval=0)
        with self.assertRaises(ValueError):
            RuntimeConfig(poll_interval=-1)

    def test_poll_rejects_negative_elapsed(self) -> None:
        runtime = LinuxAssistantRuntime(
            HeadlessAssistantCore(seed=1), FakeCursor(CursorPosition(0, 0))
        )
        with self.assertRaises(ValueError):
            runtime.poll_once(elapsed=-0.1)


if __name__ == "__main__":
    unittest.main()
