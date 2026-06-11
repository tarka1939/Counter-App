# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

---

## [1.0.0] — 2026-06-11

### Added

- Multiple counter cards displayed in a responsive scrollable grid
- Each counter has a configurable **name**, **increment step** (supports decimals), **accent color**, and **start/reset value**
- **Increment (+)** and **Decrement (−)** buttons per card
- **⟳ Reset** button — resets counter to its configured start value
- **↩ Undo** button — reverts the last increment/decrement operation (per-counter undo stack, up to 50 entries)
- **⚙ Settings** dialog — edit name, step, start value, accent color; delete counter
- Dynamic **Add Counter** button in the top bar
- Automatic **JSON persistence** — counter state saved on every change and restored on next launch
- Auto-reflow card grid on window resize
- Smart text contrast on card headers (dark text on light colors, light text on dark colors)
- First-launch defaults: "Eggs in fridge" and "CVs sent" sample counters
