"""Run a small headless demonstration of the assistant core."""

from __future__ import annotations

import argparse

from lyra_core import HeadlessAssistantCore


def main() -> None:
    parser = argparse.ArgumentParser(description="Headless Lyra and Archimedes assistant demo")
    parser.add_argument("--seconds", type=float, default=16.0, help="virtual seconds to advance")
    args = parser.parse_args()

    core = HeadlessAssistantCore(seed=7)
    core.subscribe(lambda event: print(event))
    core.on_cursor_move(640, 360)
    core.advance(args.seconds)
    for state in core.states:
        core.speak(state.character.name)


if __name__ == "__main__":
    main()
