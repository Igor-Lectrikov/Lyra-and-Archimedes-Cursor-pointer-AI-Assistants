# Lyra and Archimedes

## Animated cursor assistants for Linux and Ubuntu

Lyra and Archimedes are an experimental pair of animated desktop companions: a magical tree sprite and a cyborg owl designed to live near the mouse cursor, react to computer activity, and support expressive voice and visual interaction.

The project is being shaped into a privacy-respecting, Linux-first assistant experience with an emphasis on playfulness, accessibility, animation, and user control.

> **Status:** Early prototype. Interfaces and implementation details are changing quickly. Contributions, testing, design feedback, and technical review are welcome.

## Goals

- Create lightweight animated assistants that can follow or respond to cursor activity.
- Support Ubuntu and other Linux desktops before expanding elsewhere.
- Keep user control, transparency, and local-first operation central to the design.
- Make the project approachable for contributors in Python, Godot, GTK, accessibility, animation, audio, and packaging.
- Build a welcoming open-source community around expressive desktop software.

## Current areas of work

- Animated character behavior and idle movement.
- Cursor and desktop overlay experiments.
- Voice and speech integrations.
- Godot character scripts for Lyra and Archimedes.
- A cleaner Linux/Ubuntu packaging and installation path.
- Accessibility review and privacy documentation.

## Linux cursor adapter

The optional cursor adapter is read-only. On X11 it queries the pointer location through `libX11` and never moves the pointer, synthesizes input, changes windows, or writes desktop state. On standard Wayland sessions it reports that global pointer position is unavailable to arbitrary clients, which is an intentional protocol boundary.

Inspect capability without opening a display connection:

```python
from app.lyra_core.platform import cursor_capability

print(cursor_capability())
```

## Character concept

![Lyra and Archimedes concept art](assets/lyra-archimedes-concept.png)

This concept establishes the visual direction: Lyra is the expressive magical tree sprite, while Archimedes is the precise cyborg owl systems companion.

## Headless core

The first stable foundation is a dependency-light Python core that runs without a display server, artwork, external API keys, or audio services. It models cursor activity, idle state, moods, and speech intents as testable events. See [docs/architecture.md](docs/architecture.md) for the adapter boundary.

Run the tests and a small virtual-time demo from the repository root:

```bash
python3 -m unittest discover -s tests -v
PYTHONPATH=. python3 app/main.py --seconds 16
```

On a local X11 desktop, the opt-in live mode polls the cursor without moving it:

```bash
PYTHONPATH=. python3 app/main.py --live --adapter auto --duration 30
```

On standard Wayland, live mode stops with a capability message because global cursor position is not exposed to arbitrary clients.

## Getting involved

The most useful early contributions are:

- Ubuntu testing across different desktop environments.
- Godot, Python, GTK, Wayland, and X11 engineering.
- Character animation, sound design, and visual assets.
- Accessibility and human-computer-interaction feedback.
- Documentation, packaging, and reproducible installation instructions.

Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request. For security-sensitive reports, use [SECURITY.md](SECURITY.md) instead of a public issue.

## Project principles

- No hidden system changes.
- No forced operating-system migration.
- No collection of biometric data by default.
- No secrets, personal data, or proprietary archives in the repository.
- Features should be understandable, opt-in where appropriate, and removable by the user.

## Funding and support

A formal funding platform is not set up yet. For now, voluntary project support may be sent by Interac e-Transfer to **doestmichael@gmail.com**. Please include no sensitive information in the transfer memo. Contributions are support for an independent open-source project; they are not an investment, purchase, ownership share, or promise of services. When an official funding page is available, it will be published in this README and in `.github/FUNDING.yml`.

## Contact

For project collaboration and general questions: **doestmichael@gmail.com**

Please do not send passwords, banking details, API keys, or other sensitive information by email.

## License

This project is released under the [MIT License](LICENSE).
