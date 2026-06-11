"""Main application window — scrollable grid of counter cards."""

from __future__ import annotations


from typing import Any

import customtkinter as ctk

from .counter_card import CounterCard
from .persistence import load_counters, new_counter, save_counters
from .settings_dialog import SettingsDialog

# Minimum card width in pixels; grid columns are computed from window width
_CARD_MIN_WIDTH = 240
_CARD_PAD = 14


class CounterApp(ctk.CTk):
    """Root application window."""

    def __init__(self) -> None:
        super().__init__()

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.title("Counter App")
        self.geometry("860x640")
        self.minsize(340, 400)

        self._counters: list[dict[str, Any]] = load_counters()
        self._cards: dict[str, CounterCard] = {}
        self._resize_job: str | None = None  # debounce handle
        self._last_state: str = "normal"     # track maximize/restore

        self._build_ui()
        self._render_cards()

        # Re-layout cards when window is resized (debounced)
        self.bind("<Configure>", self._on_resize)

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------

    def _build_ui(self) -> None:
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # ── Top bar ──────────────────────────────────────────────
        topbar = ctk.CTkFrame(self, height=60, corner_radius=0, fg_color=("gray92", "gray14"))
        topbar.grid(row=0, column=0, sticky="ew")
        topbar.grid_columnconfigure(1, weight=1)
        topbar.grid_propagate(False)

        ctk.CTkLabel(
            topbar,
            text="  🔢  Counter App",
            font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold"),
            anchor="w",
        ).grid(row=0, column=0, padx=16, pady=10, sticky="w")

        ctk.CTkButton(
            topbar,
            text="+ Add Counter",
            width=130,
            height=36,
            corner_radius=10,
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self._add_counter,
        ).grid(row=0, column=2, padx=16, pady=10)

        # ── Scrollable canvas ────────────────────────────────────
        self._scroll = ctk.CTkScrollableFrame(self, corner_radius=0, fg_color="transparent")
        self._scroll.grid(row=1, column=0, sticky="nsew", padx=0, pady=0)

    # ------------------------------------------------------------------
    # Card grid management
    # ------------------------------------------------------------------

    def _columns(self) -> int:
        """Compute column count based on current window width."""
        width = self.winfo_width() or 860
        cols = max(1, width // (_CARD_MIN_WIDTH + _CARD_PAD * 2))
        return cols

    def _render_cards(self) -> None:
        """Destroy all card widgets and re-render from _counters list."""
        for widget in self._scroll.winfo_children():
            widget.destroy()
        self._cards.clear()

        cols = self._columns()
        for col in range(cols):
            self._scroll.grid_columnconfigure(col, weight=1)

        for idx, data in enumerate(self._counters):
            card = CounterCard(
                master=self._scroll,
                data=data,
                on_change=self._on_counter_change,
                on_settings=self._open_settings,
            )
            row, col = divmod(idx, cols)
            card.grid(row=row, column=col, padx=_CARD_PAD, pady=_CARD_PAD, sticky="n")
            self._cards[data["id"]] = card

    def _reflow(self) -> None:
        """Reposition existing cards into the correct column layout."""
        self._resize_job = None
        cols = self._columns()

        # Reset ALL column weights first so stale configs don't linger
        for col in range(20):
            self._scroll.grid_columnconfigure(col, weight=0, minsize=0)
        for col in range(cols):
            self._scroll.grid_columnconfigure(col, weight=1)

        for idx, data in enumerate(self._counters):
            card = self._cards.get(data["id"])
            if card:
                row, col = divmod(idx, cols)
                card.grid(row=row, column=col, padx=_CARD_PAD, pady=_CARD_PAD, sticky="n")

    # ------------------------------------------------------------------
    # Event handlers
    # ------------------------------------------------------------------

    def _on_resize(self, event: Any) -> None:
        if event.widget is not self:
            return

        current_state = self.state()  # "normal", "zoomed", "iconic", etc.
        state_changed = current_state != self._last_state
        self._last_state = current_state

        if self._resize_job is not None:
            self.after_cancel(self._resize_job)

        if state_changed:
            # Maximize / restore: window jumps instantly — reflow after a
            # tiny settle delay so geometry is finalised before we read it.
            self._resize_job = self.after(20, self._reflow)
        else:
            # Manual drag: debounce so we don't call grid() 60 times/sec.
            self._resize_job = self.after(60, self._reflow)

    def _on_counter_change(self, data: dict[str, Any]) -> None:
        """Called by a card when its value changes — update state and save."""
        for i, c in enumerate(self._counters):
            if c["id"] == data["id"]:
                self._counters[i] = data
                break
        save_counters(self._counters)

    def _add_counter(self) -> None:
        dialog = ctk.CTkInputDialog(text="Counter name:", title="New Counter")
        name = dialog.get_input()
        if not name or not name.strip():
            return
        data = new_counter(name.strip())
        self._counters.append(data)
        save_counters(self._counters)
        self._append_card(data)

    def _append_card(self, data: dict[str, Any]) -> None:
        """Add a single new card to the grid without touching existing cards."""
        cols = self._columns()
        # Ensure all columns are configured
        for col in range(cols):
            self._scroll.grid_columnconfigure(col, weight=1)
        idx = len(self._counters) - 1
        card = CounterCard(
            master=self._scroll,
            data=data,
            on_change=self._on_counter_change,
            on_settings=self._open_settings,
        )
        row, col = divmod(idx, cols)
        card.grid(row=row, column=col, padx=_CARD_PAD, pady=_CARD_PAD, sticky="n")
        self._cards[data["id"]] = card

    def _open_settings(self, counter_id: str) -> None:
        data = next((c for c in self._counters if c["id"] == counter_id), None)
        if data is None:
            return
        SettingsDialog(
            master=self,
            data=data,
            on_save=self._on_settings_save,
            on_delete=self._on_counter_delete,
        )

    def _on_settings_save(self, data: dict[str, Any]) -> None:
        for i, c in enumerate(self._counters):
            if c["id"] == data["id"]:
                self._counters[i] = data
                break
        save_counters(self._counters)
        # Refresh the affected card
        card = self._cards.get(data["id"])
        if card:
            card.refresh(data)

    def _on_counter_delete(self, counter_id: str) -> None:
        self._counters = [c for c in self._counters if c["id"] != counter_id]
        save_counters(self._counters)
        # Destroy the removed card widget, then reposition survivors
        card = self._cards.pop(counter_id, None)
        if card:
            card.destroy()
        self._reflow()
