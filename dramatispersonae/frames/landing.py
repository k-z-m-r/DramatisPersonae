"""The landing page."""

import tkinter as tk
from typing import Any, override

import ttkbootstrap as ttk

from dramatispersonae.logo import load_logo


class Landing(ttk.Frame):
    """The first screen, showing what the app is."""

    @override
    def __init__(self, master: tk.Misc | None = None, **kwargs: Any) -> None:
        """Lay out the logo, name, tagline and Series button.

        Args:
            master: The widget that holds the screen.
            **kwargs: Options passed on to `ttk.Frame`.
        """
        super().__init__(master, **kwargs)

        # Tkinter doesn't keep images alive, so the frame has to.
        self._logo = load_logo(self.winfo_pixels("48p"))
        ttk.Label(self, image=self._logo).pack(pady=(0, 16))

        ttk.Label(self, text="DramatisPersonae", font="TkCaptionFont").pack()

        ttk.Label(
            self,
            text="Track the characters, families and factions"
            " in your favorite book series.",
        ).pack(pady=(8, 0))

        ttk.Button(
            self,
            text="Series",
            bootstyle="primary",
            command=lambda: self.event_generate("<<OpenSeries>>"),
        ).pack(pady=(24, 0))
