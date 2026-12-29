"""The landing page."""

import tkinter as tk
from tkinter import ttk
from typing import Any, override


class Landing(ttk.Frame):
    """The first screen, showing what the app is."""

    @override
    def __init__(self, master: tk.Misc | None = None, **kwargs: Any) -> None:
        """Lay out the name and tagline.

        Args:
            master: The widget that holds the screen.
            **kwargs: Options passed on to `ttk.Frame`.
        """
        super().__init__(master, **kwargs)

        ttk.Label(self, text="DramatisPersonae", font=("Georgia", 32)).pack()

        ttk.Label(
            self,
            text="Track the characters, families and factions"
            " in your favorite book series.",
        ).pack(pady=(8, 0))
