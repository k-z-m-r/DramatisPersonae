"""The preferences page."""

import tkinter as tk
from collections.abc import Callable

import ttkbootstrap as ttk

from dramatispersonae.images import load_image
from dramatispersonae.preferences import load_preferences, save_preferences
from dramatispersonae.style import LABEL_FONT, MEDIUM, Mode
from dramatispersonae.widgets.page import Page


class PreferencesPage(Page):
    """What the user can change about the app."""

    def __init__(self, window: tk.Misc, go_home: Callable[[], None]) -> None:
        """Lay out the preferences.

        Args:
            window: The app's main window.
            go_home: Called by the Home button.
        """
        super().__init__(window)
        self.add_header("Preferences", ("Home", "house-door-fill", go_home))

        card = ttk.Frame(self, style="Card.TFrame", padding=self.winfo_pixels("24p"))
        card.pack(fill="x")

        ttk.Label(card, text="Appearance", font=LABEL_FONT).pack(anchor="w")
        hint = ttk.Label(
            card, text="Choose how the whole app looks.", bootstyle="secondary"
        )
        hint.pack(anchor="w", pady=(0, MEDIUM))

        self._preferences = load_preferences()
        self._mode = ttk.StringVar(self, self._preferences.mode)

        # Tkinter doesn't keep images alive, so the page has to.
        height = self.winfo_pixels("96p")
        self._previews = {mode: load_image(mode, height) for mode in Mode}

        for mode, preview in self._previews.items():
            choice = ttk.Radiobutton(
                card,
                text=mode.title(),
                image=preview,
                compound="top",
                value=mode,
                variable=self._mode,
                command=self._switch,
                bootstyle="primary toolbutton",
            )
            choice.pack(side="left", padx=(0, MEDIUM))

    def _switch(self) -> None:
        """Switch to the mode that was picked, and remember it."""
        ttk.Style.get_instance().theme_mode = self._mode.get()
        self._preferences.mode = Mode(self._mode.get())
        save_preferences(self._preferences)
