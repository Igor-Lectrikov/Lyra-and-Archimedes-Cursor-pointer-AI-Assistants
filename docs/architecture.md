# Architecture

## Root principle

The assistant behavior lives in a headless Python core. It does not open windows, read the desktop, call a language model, synthesize audio, or require artwork. Those capabilities belong to adapters.

```text
Linux cursor/platform adapter
            |
            v
    HeadlessAssistantCore
       |      |      |
       v      v      v
    overlay  speech  tests
```

## Core boundary

`HeadlessAssistantCore` accepts two kinds of input:

- `on_cursor_move(x, y)`, supplied by a future X11, Wayland, GTK, or desktop adapter.
- `advance(seconds)`, supplied by an application loop or a test clock.

It emits `CoreEvent` values such as `cursor_moved`, `assistant_idle`, `mood_changed`, and `assistant_speaks`. A renderer, TTS adapter, logger, or plugin can subscribe without changing the behavior model.

## Design constraints

The core uses only the Python standard library. It is deterministic when initialized with a seed, and it can be tested without a display server. It does not make hidden system changes or collect biometric data.

## Runtime glue

`LinuxAssistantRuntime` is the small loop between a cursor source and the headless core. It polls at a configurable interval, advances virtual assistant time, forwards only changed cursor positions, and leaves event presentation to subscribers. The CLI keeps this live mode opt-in; the default command remains display-independent.

## Cursor adapter status

The read-only cursor adapter currently supports X11 by querying `libX11` with `XQueryPointer`. It never moves the pointer, synthesizes input, changes windows, or writes desktop state.

On standard Wayland sessions, the adapter reports an explicit capability error because global pointer position is intentionally not available to arbitrary clients. A future compositor-specific or portal-based integration must be added as a separate, reviewed adapter; the core must not bypass that boundary.

The next adapters should be added in this order:

1. A small Linux application loop and configuration file.
2. A read-only cursor-position adapter with explicit X11/Wayland capability reporting.
3. A minimal overlay renderer.
4. Optional speech output.
5. Artwork and richer animation states.

Godot, TTS, network services, and AI integrations should remain optional boundaries rather than requirements of the core.
