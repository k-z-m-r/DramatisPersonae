"""The page that every screen starts from."""

import tkinter as tk
from collections.abc import Callable

import ttkbootstrap as ttk

from dramatispersonae.style import (
    BACKDROP,
    LARGE,
    MEDIUM,
    SHADOW,
    SMALL,
    TITLE,
    TITLE_FONT,
)


class Page(ttk.Frame):
    """A page, which takes the place of the one before it."""

    def __init__(self, window: tk.Misc) -> None:
        """Clear the window and fill it with an empty page.

        Args:
            window: The app's main window.
        """
        for page in window.pack_slaves():
            page.destroy()

        super().__init__(window, padding=window.winfo_pixels(LARGE), bootstyle=BACKDROP)
        self.pack(expand=True, fill="both")

    def add_header(
        self,
        title: str,
        back: tuple[str, str, Callable[[], None]],
        *buttons: tuple[str, str, Callable[[], None], str],
    ) -> None:
        """Add a way back on the left, buttons on the right, and a title below.

        Args:
            title: The title, or nothing to leave it out.
            back: The text, icon and command of the button that goes back.
            *buttons: The text, icon, command and style of each other button.
        """
        # The sides line up with the card below, which has a shadow around it.
        edge = self.winfo_pixels(SHADOW)
        bar = ttk.Frame(self, bootstyle=BACKDROP)
        bar.pack(fill="x", padx=edge, pady=(0, MEDIUM))

        # The space before each text keeps it off the icon.
        text, icon, command = back
        button = ttk.Button(
            bar, text=f" {text}", command=command, bootstyle=f"neutral {BACKDROP}"
        )
        ttk.apply_icon(button, icon)
        button.pack(side="left")

        # The first one packed ends up furthest right.
        for text, icon, command, style in reversed(buttons):
            button = ttk.Button(bar, text=f" {text}", command=command, bootstyle=style)
            ttk.apply_icon(button, icon)
            button.pack(side="right", padx=(SMALL, 0))

        if title:
            label = ttk.Label(
                self, text=title, font=TITLE_FONT, bootstyle=f"{TITLE} {BACKDROP}"
            )
            label.pack(anchor="w", padx=edge, pady=(0, MEDIUM))
