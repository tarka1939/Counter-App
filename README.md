# Counter App

A modern graphical desktop application for tracking multiple named counters — perfect for things like, *CVs sent*, *books read*, *coffee cups*, or whatever you need to count.

![Counter App](docs/Screenshot.png)

## Features

- **Multiple counters** — add as many as you need, scrollable grid layout
- **Custom names** — give each counter a meaningful label
- **Custom increment step** — each counter can increment/decrement by its own step value (supports decimals, e.g. `0.5`)
- **Custom accent color** — pick a unique color for each counter card
- **Reset** — reset any counter back to zero (or a custom starting value) at any time
- **Undo** — undo the last increment/decrement operation per counter
- **Persistent** — all counters are automatically saved to `counters.json` and restored on next launch

## Requirements

- Python 3.10 or newer
- `customtkinter` library

## Installation

### Using `uv` (recommended)

```bash
uv venv
uv pip install -r requirements.txt
```

### Using standard `pip`

```bash
python -m venv .venv
.venv\Scripts\activate       # Windows
pip install -r requirements.txt
```

## Running

```bash
python -m counter_app.main
```

Or if you installed via `uv`/`pip install -e .`:

```bash
counter-app
```

## Usage

| Action | How |
|---|---|
| Add a counter | Click **+ Add Counter** in the top bar |
| Increment | Click the **+** button on a card |
| Decrement | Click the **−** button on a card |
| Undo last change | Click the **↩ Undo** button on a card |
| Reset to zero | Click **⟳ Reset** on a card |
| Edit settings | Click **⚙** on a card to open the settings dialog |
| Delete a counter | Open settings → click **Delete Counter** |

## Project Structure

```
counter_app/
├── main.py             # Entry point
├── app.py              # Main application window & scrollable grid
├── counter_card.py     # Individual counter card widget
├── settings_dialog.py  # Per-counter settings popup (name, step, color)
└── persistence.py      # JSON load/save helpers
```

## Data Storage

Counters are saved automatically to `counters.json` in the project directory every time a value or setting changes. The file is excluded from version control (see `.gitignore`).

Example `counters.json`:

```json
[
  {
    "id": "a1b2c3",
    "name": "Eggs in fridge",
    "value": 12,
    "step": 1,
    "color": "#4CAF50",
    "start_value": 0
  },
  {
    "id": "d4e5f6",
    "name": "CVs sent",
    "value": 7,
    "step": 1,
    "color": "#2196F3",
    "start_value": 0
  }
]
```

## Changelog

See [CHANGELOG.md](CHANGELOG.md).

## License

MIT
