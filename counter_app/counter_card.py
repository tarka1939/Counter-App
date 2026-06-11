"""CounterCard — horizontal strip widget for one counter."""

from __future__ import annotations

from typing import Any, Callable

import customtkinter as ctk


def _fmt(value: float) -> str:
    """Format a float: show as int when it has no fractional part."""
    return str(int(value)) if value == int(value) else f"{value:g}"


class CounterCard(ctk.CTkFrame):
    """A full-width horizontal card for a single counter."""

    def __init__(
        self,
        master: Any,
        data: dict[str, Any],
        on_change: Callable[[dict[str, Any]], None],
        on_settings: Callable[[str], None],
        **kwargs: Any,
    ) -> None:
        super().__init__(
            master,
            corner_radius=14,
            border_width=2,
            border_color=data["color"],
            **kwargs,
        )

        self._data = data
        self._on_change = on_change
        self._on_settings = on_settings
        self._undo_stack: list[float] = []

        self._build_ui()

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------

    def _build_ui(self) -> None:
        # Columns: accent | name+step | spacer | value | dec | inc | secondary | settings
        self.grid_columnconfigure(2, weight=1)  # spacer stretches with window

        # ── Accent colour bar (left edge) ────────────────────────
        self._accent_bar = ctk.CTkFrame(
            self,
            width=10,
            corner_radius=6,
            fg_color=self._data["color"],
        )
        self._accent_bar.grid(row=0, column=0, rowspan=2, sticky="ns", padx=(10, 0), pady=10)

        # ── Name + step ──────────────────────────────────────────
        self._name_label = ctk.CTkLabel(
            self,
            text=self._data["name"],
            font=ctk.CTkFont(family="Segoe UI", size=15, weight="bold"),
            anchor="w",
        )
        self._name_label.grid(row=0, column=1, sticky="sw", padx=(12, 8), pady=(12, 1))

        self._step_label = ctk.CTkLabel(
            self,
            text=f"step  {_fmt(self._data['step'])}",
            font=ctk.CTkFont(family="Segoe UI", size=11),
            text_color=("gray50", "gray60"),
            anchor="w",
        )
        self._step_label.grid(row=1, column=1, sticky="nw", padx=(12, 8), pady=(1, 12))

        # ── Spacer (column 2 has weight=1, fills remaining space) ─

        # ── Value display ────────────────────────────────────────
        self._value_label = ctk.CTkLabel(
            self,
            text=_fmt(self._data["value"]),
            font=ctk.CTkFont(family="Segoe UI", size=36, weight="bold"),
            anchor="e",
            width=110,
        )
        self._value_label.grid(row=0, column=3, rowspan=2, sticky="e", padx=(0, 16))

        # ── Primary buttons (− and +) ────────────────────────────
        self._dec_btn = ctk.CTkButton(
            self,
            text="−",
            width=44,
            height=44,
            corner_radius=10,
            font=ctk.CTkFont(size=22, weight="bold"),
            fg_color=self._data["color"],
            hover_color=self._dimmed(self._data["color"]),
            text_color=self._text_color(self._data["color"]),
            command=self._decrement,
        )
        self._dec_btn.grid(row=0, column=4, rowspan=2, padx=(0, 4))

        self._inc_btn = ctk.CTkButton(
            self,
            text="+",
            width=44,
            height=44,
            corner_radius=10,
            font=ctk.CTkFont(size=22, weight="bold"),
            fg_color=self._data["color"],
            hover_color=self._dimmed(self._data["color"]),
            text_color=self._text_color(self._data["color"]),
            command=self._increment,
        )
        self._inc_btn.grid(row=0, column=5, rowspan=2, padx=(0, 8))

        # ── Secondary buttons (undo, reset) ──────────────────────
        sec = ctk.CTkFrame(self, fg_color="transparent")
        sec.grid(row=0, column=6, rowspan=2, padx=(0, 6))

        small = dict(
            width=72,
            height=28,
            corner_radius=7,
            font=ctk.CTkFont(size=12),
            fg_color=("gray85", "gray22"),
            hover_color=("gray75", "gray30"),
            text_color=("gray20", "gray80"),
        )

        self._undo_btn = ctk.CTkButton(sec, text="↩ Undo", command=self._undo, **small)
        self._undo_btn.grid(row=0, column=0, pady=(0, 4))

        self._reset_btn = ctk.CTkButton(sec, text="⟳ Reset", command=self._reset, **small)
        self._reset_btn.grid(row=1, column=0)

        # ── Settings ─────────────────────────────────────────────
        self._settings_btn = ctk.CTkButton(
            self,
            text="⚙",
            width=34,
            height=34,
            corner_radius=9,
            font=ctk.CTkFont(size=16),
            fg_color="transparent",
            hover_color=("gray80", "gray28"),
            command=self._open_settings,
        )
        self._settings_btn.grid(row=0, column=7, rowspan=2, padx=(0, 10))

        self._refresh_undo_state()

    # ------------------------------------------------------------------
    # Public refresh API
    # ------------------------------------------------------------------

    def refresh(self, data: dict[str, Any]) -> None:
        self._data = data
        self._name_label.configure(text=data["name"])
        self._step_label.configure(text=f"step  {_fmt(data['step'])}")
        self._value_label.configure(text=_fmt(data["value"]))
        accent = data["color"]
        tc = self._text_color(accent)
        hc = self._dimmed(accent)
        self._accent_bar.configure(fg_color=accent)
        self.configure(border_color=accent)
        for btn in (self._dec_btn, self._inc_btn):
            btn.configure(fg_color=accent, hover_color=hc, text_color=tc)
        self._refresh_undo_state()

    # ------------------------------------------------------------------
    # Color helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _text_color(hex_color: str) -> str:
        r = int(hex_color[1:3], 16)
        g = int(hex_color[3:5], 16)
        b = int(hex_color[5:7], 16)
        return "#111111" if (0.299 * r + 0.587 * g + 0.114 * b) > 140 else "#f0f0f0"

    @staticmethod
    def _dimmed(hex_color: str) -> str:
        """Return a slightly darker shade for hover state."""
        r = max(0, int(hex_color[1:3], 16) - 30)
        g = max(0, int(hex_color[3:5], 16) - 30)
        b = max(0, int(hex_color[5:7], 16) - 30)
        return f"#{r:02x}{g:02x}{b:02x}"

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _push_undo(self) -> None:
        self._undo_stack.append(self._data["value"])
        if len(self._undo_stack) > 50:
            self._undo_stack.pop(0)
        self._refresh_undo_state()

    def _refresh_undo_state(self) -> None:
        self._undo_btn.configure(state="normal" if self._undo_stack else "disabled")

    def _set_value(self, new_value: float) -> None:
        self._data["value"] = new_value
        self._value_label.configure(text=_fmt(new_value))
        self._on_change(self._data)

    # ------------------------------------------------------------------
    # Button callbacks
    # ------------------------------------------------------------------

    def _increment(self) -> None:
        self._push_undo()
        self._set_value(self._data["value"] + self._data["step"])

    def _decrement(self) -> None:
        self._push_undo()
        self._set_value(self._data["value"] - self._data["step"])

    def _reset(self) -> None:
        self._push_undo()
        self._set_value(self._data["start_value"])

    def _undo(self) -> None:
        if self._undo_stack:
            self._data["value"] = self._undo_stack.pop()
            self._value_label.configure(text=_fmt(self._data["value"]))
            self._on_change(self._data)
            self._refresh_undo_state()

    def _open_settings(self) -> None:
        self._on_settings(self._data["id"])
