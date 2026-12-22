# Lyra & Archimedes

## A friendly way to switch to Linux

A local-first Linux desktop context and assistant layer by the **Forgotten Tribe**. Lyra brings the artistic energy. Archimedes handles the hard and boring work. Together, they help people explore Linux without feeling overwhelmed.

![Forgotten Tribe emblem](./assets/forgotten-tribe-emblem.svg)

![Lyra and Archimedes concept art](./assets/lyra-archimedes-concept.png)

> **Brought to you by the Forgotten Tribe — all are welcome.**

## What it does: v0.1 scope

- **Read-only context adapters:** Inspect cursor coordinates and active-window metadata when the desktop exposes them. X11 active-window reads use `xprop`; standard Wayland reports the capability as unavailable rather than bypassing compositor boundaries.
- **Headless assistant core:** Lyra and Archimedes emit deterministic events for cursor movement, idle state, moods, and speech intents.
- **Agent hooks:** Expose bounded context to local or headless assistants without granting unrestricted shell or GUI control.
- **Dry-run workflows:** File cleanup, mail triage, and desktop actions are future opt-in adapters. They must begin in preview and confirmation mode.
- **Linux-first runtime:** X11 cursor inspection is supported through `libX11`. Standard Wayland global cursor position is reported as unavailable rather than bypassed.

## Safety boundaries

- No silent destructive actions. Trashing files, sending messages, or modifying system configuration requires explicit allowlists and confirmation.
- No unrestricted shell or GUI control through the assistant core.
- No hidden system changes, biometric collection, or undisclosed telemetry.
- No cloud lock-in. External model calls are strictly opt-in.
- Character personality never overrides a user's permission decision.
- The default core runs without artwork, a display server, external API keys, or audio services.

## Quickstart

Clone the repository and run the read-only context inspection:

```bash
git clone <your-repo-url>
cd <your-repo-name>
./scripts/inspect-context.sh --dry-run
```

The script reports the detected Linux session and, when supported, the current cursor coordinates. The active-window adapter is a separately exported read-only API covered by display-independent mock tests; it is not a control channel. No adapter moves the cursor, changes windows, writes system state, or deletes files. The extra `--dry-run` argument is accepted for clarity and is ignored by this read-only inspection command.

Run the tests and offline demo from the repository root:

```bash
python3 -m unittest discover -s tests -v
PYTHONPATH=. python3 app/main.py --seconds 16
```

On an X11 desktop, opt-in live polling can be run for a limited duration:

```bash
PYTHONPATH=. python3 app/main.py --live --adapter auto --duration 30
```

## Repository layout

- `app/lyra_core/` — headless behavior, events, runtime, and Linux adapters.
- `scripts/inspect-context.sh` — read-only context inspection entry point.
- `tests/` — standard-library tests for the core, cursor and active-window adapters, and runtime.
- `GOVERNANCE.md` — project covenant, community rights, and Forge Council principles.
- `CONTRIBUTING.md` — how to propose adapters, tests, and safety fixes.
- `SECURITY.md` — private security and privacy reporting guidance.
- `assets/` — Forgotten Tribe brand artwork and Lyra/Archimedes concept art.
- `tts_service/` — optional speech service boundary; not required by the core.

## Contributing

Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request. Read [GOVERNANCE.md](GOVERNANCE.md) for the project's founding covenant and community rules. For security-sensitive reports, use [SECURITY.md](SECURITY.md) instead of a public issue.

## Funding & support

This project is not a registered charity or qualified donee and cannot issue tax-deductible donation receipts. Any tips, sponsorships, or voluntary contributions go toward development and infrastructure as non-charitable support—not as tax-deductible charitable gifts—and do not imply ownership, equity, or guaranteed deliverables.

For voluntary project support or collaboration questions: **doestmichael@gmail.com**

Please do not send passwords, banking details, API keys, or other sensitive information by email.

## License

The software is released under the [MIT License](LICENSE). Brand artwork, character names, logos, and third-party assets may have separate terms; see the asset files and notices before redistributing them.
