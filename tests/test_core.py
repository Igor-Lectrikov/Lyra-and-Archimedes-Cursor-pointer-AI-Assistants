from __future__ import annotations

import unittest

from app.lyra_core import HeadlessAssistantCore


class HeadlessAssistantCoreTests(unittest.TestCase):
    def test_default_characters_are_present(self) -> None:
        core = HeadlessAssistantCore(seed=1)
        self.assertEqual([state.character.name for state in core.states], ["lyra", "archimedes"])
        self.assertEqual([state.mood for state in core.states], ["cheerful", "cheerful"])

    def test_cursor_move_updates_all_states_and_resets_idle(self) -> None:
        core = HeadlessAssistantCore(seed=1, idle_after=5)
        core.advance(4)
        events = core.on_cursor_move(12, 34)
        self.assertEqual({event.type for event in events}, {"cursor_moved"})
        self.assertTrue(all(state.cursor_x == 12.0 and state.cursor_y == 34.0 for state in core.states))
        self.assertTrue(all(state.idle_elapsed == 0 for state in core.states))

    def test_idle_event_is_emitted_once_until_cursor_moves(self) -> None:
        core = HeadlessAssistantCore(seed=1, idle_after=5)
        self.assertEqual(core.advance(4), ())
        first = core.advance(1)
        self.assertEqual([event.type for event in first], ["assistant_idle", "assistant_idle"])
        self.assertEqual(core.advance(10), ())
        core.on_cursor_move(1, 1)
        again = core.advance(5)
        self.assertEqual([event.type for event in again], ["assistant_idle", "assistant_idle"])

    def test_mood_change_is_seeded_and_excludes_previous_mood(self) -> None:
        core = HeadlessAssistantCore(seed=4, idle_after=100, mood_duration=(1, 1))
        events = core.advance(1)
        mood_events = [event for event in events if event.type == "mood_changed"]
        self.assertEqual(len(mood_events), 2)
        self.assertTrue(all(event.payload["from"] != event.payload["to"] for event in mood_events))

    def test_speech_is_an_intent_with_no_audio_dependency(self) -> None:
        core = HeadlessAssistantCore(seed=1)
        event = core.speak("lyra")
        self.assertEqual(event.type, "assistant_speaks")
        self.assertEqual(event.character, "lyra")
        self.assertIn("text", event.payload)

    def test_subscriber_can_unsubscribe(self) -> None:
        core = HeadlessAssistantCore(seed=1)
        received = []
        unsubscribe = core.subscribe(received.append)
        core.on_cursor_move(1, 2)
        self.assertEqual(len(received), 2)
        unsubscribe()
        core.on_cursor_move(3, 4)
        self.assertEqual(len(received), 2)

    def test_invalid_inputs_fail_early(self) -> None:
        with self.assertRaises(ValueError):
            HeadlessAssistantCore(idle_after=-1)
        core = HeadlessAssistantCore(seed=1)
        with self.assertRaises(ValueError):
            core.advance(-0.1)
        with self.assertRaises(KeyError):
            core.speak("unknown")


if __name__ == "__main__":
    unittest.main()
