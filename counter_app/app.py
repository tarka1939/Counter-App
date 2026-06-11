"""Main application window — vertical scrollable list of counter cards."""

from __future__ import annotations

from typing import Any

import customtkinter as ctk

from .counter_card import CounterCard
from .persistence import load_counters, new_counter, save_counters
from .settings_dialog import SettingsDialog

_CARD_PADX = 16
_CARD_PADY = 7


class CounterApp(ctk.CTk):
    """Root application window."""

    def __init__(self) -> None:
        super().__init__()

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.title("Counter App")
        self.geometry("720x600")
        self.minsize(420, 300)

        self._counters: list[dict[str, Any]] = load_counters()
        self._cards: dict[str, CounterCard] = {}

        self._build_ui()
        self._render_cards()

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

        # ── Scrollable list ──────────────────────────────────────
        self._scroll = ctk.CTkScrollableFrame(
            self, corner_radius=0, fg_color="transparent"
        )
        self._scroll.grid(row=1, column=0, sticky="nsew")
        # Single column that fills full width
        self._scroll.grid_columnconfigure(0, weight=1)

    # ------------------------------------------------------------------
    # Card management  (pack-based — no reflow ever needed)
    # ------------------------------------------------------------------

    def _render_cards(self) -> None:
        """Destroy all card widgets and build fresh from _counters list."""
        for widget in self._scroll.winfo_children():
            widget.destroy()
        self._cards.clear()
        for data in self._counters:
            self._pack_card(data)

    def _pack_card(self, data: dict[str, Any]) -> None:
        """Create one card and pack it at the bottom of the scroll list."""
        card = CounterCard(
            master=self._scroll,
            data=data,
            on_change=self._on_counter_change,
            on_settings=self._open_settings,
        )
        card.pack(fill="x", padx=_CARD_PADX, pady=_CARD_PADY)
        self._cards[data["id"]] = card

    # ------------------------------------------------------------------
    # Event handlers
    # ------------------------------------------------------------------

    def _on_counter_change(self, data: dict[str, Any]) -> None:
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
        self._pack_card(data)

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
        card = self._cards.get(data["id"])
        if card:
            card.refresh(data)

    def _on_counter_delete(self, counter_id: str) -> None:
        self._counters = [c for c in self._counters if c["id"] != counter_id]
        save_counters(self._counters)
        card = self._cards.pop(counter_id, None)
        if card:
            card.destroy()
