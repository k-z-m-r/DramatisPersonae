"""The main window."""

from functools import partial
from typing import Any, override

import ttkbootstrap as ttk

from dramatispersonae.database import start_database
from dramatispersonae.frames.items import Items
from dramatispersonae.frames.landing import Landing
from dramatispersonae.frames.preferences import PreferencesPage
from dramatispersonae.images import load_image
from dramatispersonae.menu import add_text_menu
from dramatispersonae.models.book import Book
from dramatispersonae.models.character import Character
from dramatispersonae.models.item import Item
from dramatispersonae.models.series import Series
from dramatispersonae.preferences import load_preferences
from dramatispersonae.style import apply_style

# Each gets a button on the landing page, from top to bottom, and a page with the same
# title. The first field that a model shows is what its items are called.
MODELS: dict[str, type[Item]] = {
    "Series": Series,
    "Books": Book,
    "Characters": Character,
}


class App(ttk.App):
    """The main window, which shows one page at a time."""

    @override
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        """Set up the window and show the landing page.

        Args:
            *args: Positional arguments passed on to `ttk.App`.
            **kwargs: Keyword arguments passed on to `ttk.App`.
        """
        # Setting our icon over ttkbootstrap's own leaves Windows with none.
        super().__init__(*args, iconphoto=None, **kwargs)

        self.title("DramatisPersonae")
        self.geometry(f"{self.winfo_pixels('675p')}x{self.winfo_pixels('480p')}")

        # Tk on Windows only uses the 16 and 32 pixel icons.
        self.iconphoto(True, load_image("logo", 32), load_image("logo", 16))

        apply_style(self, load_preferences().mode)
        add_text_menu(self)

        # The pages connect to it only while they read or write.
        self._engine = start_database()

        self._show_landing()

    def _show_landing(self) -> None:
        """Show the landing page, whose buttons open the others."""
        buttons = {
            title: partial(Items, self, title, model, self._engine, self._show_landing)
            for title, model in MODELS.items()
        }
        open_preferences = partial(PreferencesPage, self, self._show_landing)

        Landing(self, buttons, open_preferences)
