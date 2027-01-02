"""The landing page."""

import tkinter as tk
from collections.abc import Callable, Mapping

import ttkbootstrap as ttk

from dramatispersonae.style import (
    BACKDROP,
    LARGE,
    MEDIUM,
    SMALL,
    TITLE,
    TITLE_FONT,
    load_image,
)
from dramatispersonae.widgets.page import Page


class LandingPage(Page):
    """The first page, showing what the app is."""

    def __init__(
        self,
        window: tk.Misc,
        buttons: Mapping[str, Callable[[], None]],
        open_preferences: Callable[[], None],
    ) -> None:
        """Lay out the logo, name, tagline and buttons, with a cog in the corner.

        Args:
            window: The app's main window.
            buttons: What each button does, by its text, from top to bottom.
            open_preferences: Called by the cog.
        """
        super().__init__(window)

        # In a small window, the card can use all of it.
        self.configure(padding=0)

        cog = ttk.Button(
            self, command=open_preferences, bootstyle=f"neutral {BACKDROP}"
        )
        ttk.apply_icon(cog, "gear-fill", size=20, icon_only=True)
        ttk.ToolTip(cog, text="Preferences", bootstyle="@secondary")

        # It floats over the page, so that the card stays in the middle.
        edge = self.winfo_pixels(LARGE)
        cog.place(relx=1, x=-edge, y=edge, anchor="ne")

        content = ttk.Frame(self, style="Card.TFrame", padding=self.winfo_pixels("45p"))
        content.pack(expand=True)

        # Tkinter doesn't keep images alive, so the page has to.
        self._logo = load_image("logo", self.winfo_pixels("48p"))
        ttk.Label(content, image=self._logo).pack()

        name = ttk.Label(
            content, text="DramatisPersonae", font=TITLE_FONT, bootstyle=TITLE
        )
        name.pack(pady=(MEDIUM, 0))

        tagline = ttk.Label(
            content,
            text="Track the characters, families and factions"
            " in your favorite book series.",
            bootstyle="secondary",
        )
        tagline.pack(pady=(SMALL, LARGE))

        for text, command in buttons.items():
            button = ttk.Button(
                content, text=text, command=command, bootstyle="primary", width=16
            )
            button.pack(pady=(0, SMALL))
