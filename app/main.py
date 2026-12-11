"""Run the headless core or its optional live Linux cursor runtime."""

from __future__ import annotations

import argparse
import sys

from lyra_core import HeadlessAssistantCore, LinuxAssistantRuntime, RuntimeConfig
from lyra_core.platform import CursorUnavailable, create_cursor_adapter, cursor_capability


def _print_event(event) -> None:
    print(event, flush=True)


def run_demo(seconds: float) -> None:
    core = HeadlessAssistantCore(seed=7)
    core.subscribe(_print_event)
    core.on_cursor_move(640, 360)
    core.advance(seconds)
    for state in core.states:
        core.speak(state.character.name)


def run_live(adapter_name: str, interval: float, duration: float | None) -> int:
    capability = cursor_capability()
    print(f"Cursor capability: {capability}", flush=True)
    try:
        adapter = create_cursor_adapter(adapter_name)
    except CursorUnavailable as exc:
        print(f"Cursor adapter unavailable: {exc}", file=sys.stderr)
        return 2

    core = HeadlessAssistantCore(seed=7)
    core.subscribe(_print_event)
    runtime = LinuxAssistantRuntime(core, adapter, RuntimeConfig(interval))
    try:
        runtime.run(duration=duration)
    except KeyboardInterrupt:
        print("Stopping assistant runtime.", flush=True)
    finally:
        adapter.close()
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Lyra and Archimedes Linux assistant")
    parser.add_argument("--seconds", type=float, default=16.0, help="virtual seconds for offline demo")
    parser.add_argument("--live", action="store_true", help="poll the local Linux cursor")
    parser.add_argument("--adapter", choices=("auto", "x11", "wayland"), default="auto")
    parser.add_argument("--interval", type=float, default=0.25, help="live polling interval in seconds")
    parser.add_argument("--duration", type=float, default=None, help="stop live mode after this many seconds")
    args = parser.parse_args()

    if args.live:
        return run_live(args.adapter, args.interval, args.duration)
    run_demo(args.seconds)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
