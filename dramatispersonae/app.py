"""The main window."""

import tkinter as tk
from typing import Any, override

from dramatispersonae.landing import Landing
from dramatispersonae.logo import load_logo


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

        Landing(self).pack(expand=True)
