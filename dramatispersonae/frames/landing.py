"""The landing page."""

import tkinter as tk
from collections.abc import Callable
from typing import Any, override

import ttkbootstrap as ttk

from dramatispersonae.logo import load_logo
from dramatispersonae.style import LARGE, MEDIUM, SMALL


class Landing(ttk.Frame):
    """The first page, showing what the app is."""

    @override
    def __init__(self, master: tk.Misc | None = None, **kwargs: Any) -> None:
        """Lay out the logo, name and tagline.

        Args:
            master: The widget that holds the page.
            **kwargs: Options passed on to `ttk.Frame`.
        """
        super().__init__(master, **kwargs)

        self._content = ttk.Frame(self)
        self._content.pack(expand=True)

        # Tkinter doesn't keep images alive, so the page has to.
        self._logo = load_logo(self.winfo_pixels("48p"))
        ttk.Label(self._content, image=self._logo).pack()

        ttk.Label(self._content, text="DramatisPersonae", font="TkCaptionFont").pack(
            pady=(MEDIUM, 0)
        )
        ttk.Label(
            self._content,
            text="Track the characters, families and factions"
            " in your favorite book series.",
            bootstyle="secondary",
        ).pack(pady=(SMALL, LARGE))

    def add_button(self, text: str, command: Callable[[], None]) -> None:
        """Add a button that opens a page.

        Args:
            text: The button's text.
            command: Called when it is pressed.
        """
        button = ttk.Button(
            self._content, text=text, command=command, bootstyle="primary", width=16
        )
        button.pack(pady=(0, SMALL))
