"""The main window."""

import tkinter as tk
from typing import Any, override

from dramatispersonae.frames.landing import Landing
from dramatispersonae.frames.series import Series
from dramatispersonae.logo import load_logo
from dramatispersonae.menu import add_text_menu


class App(tk.Tk):
    """The main window."""

    @override
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        """Set up the window and show the landing page.

        Args:
            *args: Positional arguments passed on to `tk.Tk`.
            **kwargs: Keyword arguments passed on to `tk.Tk`.
        """
        super().__init__(*args, **kwargs)

        self.title("DramatisPersonae")
        self.geometry("800x600")

        # Tk on Windows only uses the 16 and 32 pixel icons.
        self.iconphoto(True, load_logo(32), load_logo(16))

        add_text_menu(self)

        self._landing = Landing(self)
        self._landing.bind("<<OpenSeries>>", self._show_series)
        self._landing.pack(expand=True)

        self._series = Series(self)
        self._series.bind("<<GoHome>>", self._show_landing)

    def _show_landing(self, _event: tk.Event) -> None:
        """Swap the series page for the landing page."""
        self._series.pack_forget()
        self._landing.pack(expand=True)

    def _show_series(self, _event: tk.Event) -> None:
        """Swap the landing page for the series page."""
        self._landing.pack_forget()
        self._series.pack(expand=True, fill="both", padx=16, pady=16)
