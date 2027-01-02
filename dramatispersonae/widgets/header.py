"""The top of a page."""

from collections.abc import Callable

import ttkbootstrap as ttk

from dramatispersonae.style import MEDIUM, PAGE, SHADOW, SMALL, TITLE, TITLE_FONT


class Header(ttk.Frame):
    """A way back on the left, buttons on the right, and a title below."""

    def show(
        self,
        title: str,
        back: tuple[str, str, Callable[[], None]],
        *buttons: tuple[str, str, Callable[[], None], str],
    ) -> None:
        """Lay out the buttons and title.

        Args:
            title: The title, or nothing to leave it out.
            back: The text, icon and command of the button that goes back.
            *buttons: The text, icon, command and style of each other button.
        """
        self.configure(bootstyle=PAGE, padding=(self.winfo_pixels(SHADOW), 0))
        bar = ttk.Frame(self, bootstyle=PAGE)
        bar.pack(fill="x", pady=(0, MEDIUM))

        # The space before each text keeps it off the icon.
        text, icon, command = back
        button = ttk.Button(
            bar, text=f" {text}", command=command, bootstyle=f"neutral {PAGE}"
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
                self, text=title, font=TITLE_FONT, bootstyle=f"{TITLE} {PAGE}"
            )
            label.pack(anchor="w", pady=(0, MEDIUM))
