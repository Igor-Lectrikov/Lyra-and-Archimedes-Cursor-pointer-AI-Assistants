"""Character configuration for the headless assistant core."""

from __future__ import annotations

from dataclasses import dataclass
from types import MappingProxyType
from typing import Mapping


@dataclass(frozen=True, slots=True)
class CharacterDefinition:
    name: str
    role: str
    default_mood: str
    banter: Mapping[str, tuple[str, ...]]

    def line_for(self, mood: str) -> str:
        """Return the first line for a mood; rendering/audio chooses how to present it."""
        lines = self.banter.get(mood) or self.banter[self.default_mood]
        return lines[0]


def _profile(name: str, role: str, lines: Mapping[str, tuple[str, ...]]) -> CharacterDefinition:
    return CharacterDefinition(
        name=name,
        role=role,
        default_mood="cheerful",
        banter=MappingProxyType(dict(lines)),
    )


LYRA = _profile(
    "lyra",
    "magical tree sprite",
    {
        "cheerful": ("Sparkles make everything better!", "Oh! Let’s play a game!"),
        "grumpy": ("Watch it, owl!", "Not in the mood for clanks."),
        "mischievous": ("Oops, did I bump you?", "Catch me if you can!"),
        "sleepy": ("Mmm… nap time…", "Too… tired… to sparkle…"),
        "excited": ("Whee! Look at me go!", "Magic overload!"),
        "flustered": ("Oh! I wasn’t ready!", "Give me a second to sparkle."),
    },
)

ARCHIMEDES = _profile(
    "archimedes",
    "cyborg owl companion",
    {
        "cheerful": ("Affirmative. Systems optimal.", "Nice flying, Lyra."),
        "grumpy": ("Your trajectory is inefficient.", "Clank off."),
        "mischievous": ("Target acquired.", "Dive-bomb successful."),
        "sleepy": ("Low power mode…", "Wake me later…"),
        "excited": ("Boosting thrusters!", "Overclock engaged!"),
        "flustered": ("Servo… jammed…", "Not looking at you."),
    },
)

DEFAULT_CHARACTERS: tuple[CharacterDefinition, ...] = (LYRA, ARCHIMEDES)
