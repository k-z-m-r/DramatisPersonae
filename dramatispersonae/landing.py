"""The landing page."""

import tkinter as tk
from importlib.resources import files
from tkinter import ttk
from typing import Any, override


class Landing(ttk.Frame):
    """The first screen, showing what the app is."""

    @override
    def __init__(self, master: tk.Misc | None = None, **kwargs: Any) -> None:
        """Lay out the logo, name and tagline.

        Args:
            master: The widget that holds the screen.
            **kwargs: Options passed on to `ttk.Frame`.
        """
        super().__init__(master, **kwargs)

        logo = files("dramatispersonae") / "assets" / "logo.svg"
        # Tkinter doesn't keep images alive, so the frame has to.
        self._logo = tk.PhotoImage(
            data=logo.read_bytes(), format="svg -scaletoheight 200"
        )
        ttk.Label(self, image=self._logo).pack(pady=(0, 16))

        ttk.Label(self, text="DramatisPersonae", font=("Georgia", 32)).pack()

        ttk.Label(
            self,
            text="Track the characters, families and factions"
            " in your favorite book series.",
        ).pack(pady=(8, 0))
