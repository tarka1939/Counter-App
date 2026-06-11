"""CounterCard — a self-contained widget representing one counter."""

from __future__ import annotations

from typing import Any, Callable

import customtkinter as ctk


def _fmt(value: float) -> str:
    """Format a float: show as int when it has no fractional part."""
    return str(int(value)) if value == int(value) else f"{value:g}"


class CounterCard(ctk.CTkFrame):
    """A card widget that displays and controls a single counter."""

    def __init__(
        self,
        master: Any,
        data: dict[str, Any],
        on_change: Callable[[dict[str, Any]], None],
        on_settings: Callable[[str], None],
        **kwargs: Any,
    ) -> None:
        super().__init__(master, corner_radius=16, **kwargs)

        self._data = data
        self._on_change = on_change
        self._on_settings = on_settings
        self._undo_stack: list[float] = []  # previous values

        self._build_ui()
        self._apply_color(data["color"])

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------

    def _build_ui(self) -> None:
        self.grid_columnconfigure(0, weight=1)

        # ── Header ──────────────────────────────────────────────
        self._header = ctk.CTkFrame(self, corner_radius=12, fg_color="transparent")
        self._header.grid(row=0, column=0, sticky="ew", padx=0, pady=0)
        self._header.grid_columnconfigure(0, weight=1)

        self._name_label = ctk.CTkLabel(
            self._header,
            text=self._data["name"],
            font=ctk.CTkFont(family="Segoe UI", size=15, weight="bold"),
            anchor="w",
        )
        self._name_label.grid(row=0, column=0, sticky="ew", padx=16, pady=(14, 2))

        self._step_label = ctk.CTkLabel(
            self._header,
            text=f"step: {_fmt(self._data['step'])}",
            font=ctk.CTkFont(family="Segoe UI", size=11),
            anchor="w",
            text_color=("gray50", "gray70"),
        )
        self._step_label.grid(row=1, column=0, sticky="ew", padx=16, pady=(0, 10))

        self._settings_btn = ctk.CTkButton(
            self._header,
            text="⚙",
            width=36,
            height=36,
            corner_radius=10,
            fg_color="transparent",
            hover_color=("gray80", "gray30"),
            font=ctk.CTkFont(size=18),
            command=self._open_settings,
        )
        self._settings_btn.grid(row=0, column=1, rowspan=2, padx=(4, 12), pady=10)

        # ── Value display ────────────────────────────────────────
        self._value_label = ctk.CTkLabel(
            self,
            text=_fmt(self._data["value"]),
            font=ctk.CTkFont(family="Segoe UI", size=52, weight="bold"),
        )
        self._value_label.grid(row=1, column=0, pady=(8, 8))

        # ── Control buttons ──────────────────────────────────────
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.grid(row=2, column=0, pady=(0, 4))

        btn_cfg = dict(width=56, height=44, corner_radius=12,
                       font=ctk.CTkFont(size=22, weight="bold"))

        self._dec_btn = ctk.CTkButton(
            btn_frame, text="−", command=self._decrement, **btn_cfg
        )
        self._dec_btn.grid(row=0, column=0, padx=6)

        self._inc_btn = ctk.CTkButton(
            btn_frame, text="+", command=self._increment, **btn_cfg
        )
        self._inc_btn.grid(row=0, column=1, padx=6)

        # ── Secondary controls ───────────────────────────────────
        sec_frame = ctk.CTkFrame(self, fg_color="transparent")
        sec_frame.grid(row=3, column=0, pady=(2, 14))

        small_cfg = dict(
            height=30,
            corner_radius=8,
            font=ctk.CTkFont(size=12),
            fg_color=("gray85", "gray25"),
            hover_color=("gray75", "gray35"),
            text_color=("gray20", "gray80"),
        )

        self._undo_btn = ctk.CTkButton(
            sec_frame, text="↩ Undo", width=72, command=self._undo, **small_cfg
        )
        self._undo_btn.grid(row=0, column=0, padx=5)

        self._reset_btn = ctk.CTkButton(
            sec_frame, text="⟳ Reset", width=72, command=self._reset, **small_cfg
        )
        self._reset_btn.grid(row=0, column=1, padx=5)

        self._refresh_undo_state()

    # ------------------------------------------------------------------
    # Public update API (called by App when settings change)
    # ------------------------------------------------------------------

    def refresh(self, data: dict[str, Any]) -> None:
        """Refresh the card to reflect updated data dict."""
        self._data = data
        self._name_label.configure(text=data["name"])
        self._step_label.configure(text=f"step: {_fmt(data['step'])}")
        self._value_label.configure(text=_fmt(data["value"]))
        self._apply_color(data["color"])
        self._refresh_undo_state()

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _apply_color(self, hex_color: str) -> None:
        """Tint the card header with the accent color."""
        self._header.configure(fg_color=hex_color)
        # Decide text brightness based on luminance
        r, g, b = int(hex_color[1:3], 16), int(hex_color[3:5], 16), int(hex_color[5:7], 16)
        luminance = 0.299 * r + 0.587 * g + 0.114 * b
        text_color = "#111111" if luminance > 140 else "#f5f5f5"
        self._name_label.configure(text_color=text_color)
        self._step_label.configure(text_color=text_color)
        self._settings_btn.configure(text_color=text_color)

    def _push_undo(self) -> None:
        self._undo_stack.append(self._data["value"])
        if len(self._undo_stack) > 50:
            self._undo_stack.pop(0)
        self._refresh_undo_state()

    def _refresh_undo_state(self) -> None:
        state = "normal" if self._undo_stack else "disabled"
        self._undo_btn.configure(state=state)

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
