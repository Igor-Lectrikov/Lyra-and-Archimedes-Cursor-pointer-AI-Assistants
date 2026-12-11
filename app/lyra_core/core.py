"""Headless, deterministic assistant behavior for Linux adapters."""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Callable, Iterable

from .characters import DEFAULT_CHARACTERS, CharacterDefinition
from .events import CoreEvent


@dataclass(slots=True)
class AssistantState:
    character: CharacterDefinition
    mood: str
    mood_elapsed: float = 0.0
    mood_duration: float = 30.0
    idle_elapsed: float = 0.0
    idle_announced: bool = False
    cursor_x: float | None = None
    cursor_y: float | None = None


class HeadlessAssistantCore:
    """Own assistant behavior without requiring a window system or artwork.

    The core accepts cursor observations and elapsed-time steps. It emits plain
    ``CoreEvent`` values that a GTK, Godot, Wayland, X11, speech, or test adapter
    can consume later.
    """

    def __init__(
        self,
        characters: Iterable[CharacterDefinition] = DEFAULT_CHARACTERS,
        *,
        seed: int = 0,
        idle_after: float = 15.0,
        mood_duration: tuple[float, float] = (20.0, 60.0),
    ) -> None:
        self._characters = tuple(characters)
        if not self._characters:
            raise ValueError("at least one character is required")
        if idle_after < 0:
            raise ValueError("idle_after must be non-negative")
        if mood_duration[0] <= 0 or mood_duration[1] < mood_duration[0]:
            raise ValueError("mood_duration must be a positive ascending range")

        self._rng = random.Random(seed)
        self._clock = 0.0
        self._idle_after = idle_after
        self._mood_duration = mood_duration
        self._listeners: list[Callable[[CoreEvent], None]] = []
        self._states = {
            character.name: AssistantState(
                character=character,
                mood=character.default_mood,
                mood_duration=self._next_mood_duration(),
            )
            for character in self._characters
        }
        self._event_history: list[CoreEvent] = []

    @property
    def clock(self) -> float:
        return self._clock

    @property
    def states(self) -> tuple[AssistantState, ...]:
        return tuple(self._states.values())

    def subscribe(self, listener: Callable[[CoreEvent], None]) -> Callable[[], None]:
        """Subscribe to events and return an unsubscribe function."""
        self._listeners.append(listener)

        def unsubscribe() -> None:
            if listener in self._listeners:
                self._listeners.remove(listener)

        return unsubscribe

    def on_cursor_move(self, x: float, y: float, *, timestamp: float | None = None) -> tuple[CoreEvent, ...]:
        """Record a cursor position from a platform adapter."""
        if timestamp is not None and timestamp < self._clock:
            raise ValueError("timestamp cannot move backwards")
        if timestamp is not None:
            self._clock = timestamp

        emitted: list[CoreEvent] = []
        for state in self._states.values():
            state.cursor_x = float(x)
            state.cursor_y = float(y)
            state.idle_elapsed = 0.0
            state.idle_announced = False
            emitted.append(self._emit("cursor_moved", state.character.name, {"x": x, "y": y}))
        return tuple(emitted)

    def advance(self, seconds: float) -> tuple[CoreEvent, ...]:
        """Advance time and emit mood/idle events without sleeping."""
        if seconds < 0:
            raise ValueError("seconds must be non-negative")
        self._clock += seconds
        emitted: list[CoreEvent] = []

        for state in self._states.values():
            state.mood_elapsed += seconds
            state.idle_elapsed += seconds

            if not state.idle_announced and state.idle_elapsed >= self._idle_after:
                state.idle_announced = True
                emitted.append(self._emit("assistant_idle", state.character.name, {"after": self._idle_after}))

            if state.mood_elapsed >= state.mood_duration:
                previous = state.mood
                state.mood = self._next_mood(state.character, previous)
                state.mood_elapsed = 0.0
                state.mood_duration = self._next_mood_duration()
                emitted.append(
                    self._emit(
                        "mood_changed",
                        state.character.name,
                        {"from": previous, "to": state.mood},
                    )
                )
        return tuple(emitted)

    def speak(self, character_name: str) -> CoreEvent:
        """Create a speech intent; an audio adapter decides whether to synthesize it."""
        state = self._states.get(character_name)
        if state is None:
            raise KeyError(f"unknown character: {character_name}")
        return self._emit(
            "assistant_speaks",
            character_name,
            {"mood": state.mood, "text": state.character.line_for(state.mood)},
        )

    def recent_events(self, *, limit: int = 100) -> tuple[CoreEvent, ...]:
        if limit < 0:
            raise ValueError("limit must be non-negative")
        return tuple(self._event_history[-limit:]) if limit else ()

    def _next_mood_duration(self) -> float:
        return self._rng.uniform(*self._mood_duration)

    def _next_mood(self, character: CharacterDefinition, previous: str) -> str:
        choices = tuple(mood for mood in character.banter if mood != previous)
        return self._rng.choice(choices or (previous,))

    def _emit(self, event_type: str, character: str | None, payload: dict) -> CoreEvent:
        event = CoreEvent(event_type, self._clock, character, payload)
        self._event_history.append(event)
        for listener in tuple(self._listeners):
            listener(event)
        return event
