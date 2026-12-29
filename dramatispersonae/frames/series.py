"""The series page."""

import tkinter as tk
from tkinter import ttk
from typing import Any, override


class Series(ttk.Frame):
    """The page for browsing and managing series."""

    @override
    def __init__(self, master: tk.Misc | None = None, **kwargs: Any) -> None:
        """Lay out the Home button and heading.

        Args:
            master: The widget that holds the page.
            **kwargs: Options passed on to `ttk.Frame`.
        """
        super().__init__(master, **kwargs)

        ttk.Button(
            self, text="Home", command=lambda: self.event_generate("<<GoHome>>")
        ).pack(anchor="w")

        ttk.Label(self, text="Series", font=("Georgia", 24)).pack(pady=(16, 0))
