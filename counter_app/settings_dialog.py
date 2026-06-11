"""SettingsDialog — modal dialog for editing a counter's configuration."""

from __future__ import annotations

import tkinter as tk
import tkinter.colorchooser as colorchooser
from typing import Any, Callable

import customtkinter as ctk


class SettingsDialog(ctk.CTkToplevel):
    """Modal dialog to edit name, step, color, start value; and delete."""

    def __init__(
        self,
        master: Any,
        data: dict[str, Any],
        on_save: Callable[[dict[str, Any]], None],
        on_delete: Callable[[str], None],
    ) -> None:
        super().__init__(master)

        self._original = data
        self._working = dict(data)  # local copy
        self._on_save = on_save
        self._on_delete = on_delete

        self.title("Counter Settings")
        self.resizable(False, False)
        self.grab_set()  # modal

        self._build_ui()
        self._center()

    # ------------------------------------------------------------------

    def _build_ui(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        pad = {"padx": 24, "pady": 6}

        # ── Title ────────────────────────────────────────────────
        ctk.CTkLabel(
            self,
            text="Counter Settings",
            font=ctk.CTkFont(size=18, weight="bold"),
        ).grid(row=0, column=0, columnspan=2, pady=(20, 4), padx=24, sticky="w")

        # ── Name ─────────────────────────────────────────────────
        ctk.CTkLabel(self, text="Name", anchor="w").grid(
            row=1, column=0, columnspan=2, sticky="w", **pad
        )
        self._name_var = tk.StringVar(value=self._working["name"])
        self._name_entry = ctk.CTkEntry(
            self, textvariable=self._name_var, width=260, height=36
        )
        self._name_entry.grid(row=2, column=0, columnspan=2, sticky="ew", **pad)

        # ── Step ─────────────────────────────────────────────────
        ctk.CTkLabel(self, text="Increment Step", anchor="w").grid(
            row=3, column=0, columnspan=2, sticky="w", **pad
        )
        self._step_var = tk.StringVar(value=str(self._working["step"]))
        self._step_entry = ctk.CTkEntry(
            self, textvariable=self._step_var, width=260, height=36
        )
        self._step_entry.grid(row=4, column=0, columnspan=2, sticky="ew", **pad)

        # ── Start value ──────────────────────────────────────────
        ctk.CTkLabel(self, text="Start / Reset Value", anchor="w").grid(
            row=5, column=0, columnspan=2, sticky="w", **pad
        )
        self._start_var = tk.StringVar(value=str(self._working["start_value"]))
        self._start_entry = ctk.CTkEntry(
            self, textvariable=self._start_var, width=260, height=36
        )
        self._start_entry.grid(row=6, column=0, columnspan=2, sticky="ew", **pad)

        # ── Color ─────────────────────────────────────────────────
        ctk.CTkLabel(self, text="Accent Color", anchor="w").grid(
            row=7, column=0, columnspan=2, sticky="w", **pad
        )
        color_frame = ctk.CTkFrame(self, fg_color="transparent")
        color_frame.grid(row=8, column=0, columnspan=2, sticky="ew", **pad)

        self._color_preview = ctk.CTkFrame(
            color_frame,
            width=36,
            height=36,
            corner_radius=8,
            fg_color=self._working["color"],
            border_width=2,
            border_color=("gray70", "gray40"),
        )
        self._color_preview.grid(row=0, column=0, padx=(0, 10))

        self._color_label = ctk.CTkLabel(
            color_frame, text=self._working["color"], anchor="w", width=140
        )
        self._color_label.grid(row=0, column=1, padx=(0, 10))

        ctk.CTkButton(
            color_frame,
            text="Choose…",
            width=90,
            height=36,
            corner_radius=8,
            command=self._pick_color,
        ).grid(row=0, column=2)

        # ── Error label ──────────────────────────────────────────
        self._error_var = tk.StringVar(value="")
        self._error_label = ctk.CTkLabel(
            self,
            textvariable=self._error_var,
            text_color="#ef4444",
            font=ctk.CTkFont(size=12),
            anchor="w",
        )
        self._error_label.grid(row=9, column=0, columnspan=2, sticky="w", padx=24, pady=(4, 0))

        # ── Action buttons ───────────────────────────────────────
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.grid(row=10, column=0, columnspan=2, pady=(12, 20), padx=24, sticky="ew")
        btn_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkButton(
            btn_frame,
            text="Delete Counter",
            width=130,
            height=38,
            corner_radius=10,
            fg_color="#ef4444",
            hover_color="#dc2626",
            command=self._delete,
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkButton(
            btn_frame,
            text="Cancel",
            width=90,
            height=38,
            corner_radius=10,
            fg_color=("gray85", "gray25"),
            hover_color=("gray75", "gray35"),
            text_color=("gray20", "gray80"),
            command=self.destroy,
        ).grid(row=0, column=2, padx=(6, 0))

        ctk.CTkButton(
            btn_frame,
            text="Save",
            width=90,
            height=38,
            corner_radius=10,
            command=self._save,
        ).grid(row=0, column=3, padx=(6, 0))

    # ------------------------------------------------------------------

    def _pick_color(self) -> None:
        color = colorchooser.askcolor(
            color=self._working["color"],
            title="Choose accent color",
            parent=self,
        )
        if color and color[1]:
            hex_color = color[1].lower()
            self._working["color"] = hex_color
            self._color_preview.configure(fg_color=hex_color)
            self._color_label.configure(text=hex_color)

    def _validate(self) -> bool:
        name = self._name_var.get().strip()
        if not name:
            self._error_var.set("Name cannot be empty.")
            return False
        try:
            step = float(self._step_var.get())
            if step == 0:
                raise ValueError
        except ValueError:
            self._error_var.set("Step must be a non-zero number.")
            return False
        try:
            float(self._start_var.get())
        except ValueError:
            self._error_var.set("Start value must be a number.")
            return False
        self._error_var.set("")
        return True

    def _save(self) -> None:
        if not self._validate():
            return
        self._working["name"] = self._name_var.get().strip()
        self._working["step"] = float(self._step_var.get())
        self._working["start_value"] = float(self._start_var.get())
        self._on_save(self._working)
        self.destroy()

    def _delete(self) -> None:
        self._on_delete(self._working["id"])
        self.destroy()

    def _center(self) -> None:
        self.update_idletasks()
        w, h = self.winfo_width(), self.winfo_height()
        x = self.master.winfo_rootx() + (self.master.winfo_width() - w) // 2
        y = self.master.winfo_rooty() + (self.master.winfo_height() - h) // 2
        self.geometry(f"+{x}+{y}")
