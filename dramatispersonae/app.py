"""The main window."""

from functools import partial
from typing import Any, override

import ttkbootstrap as ttk

from dramatispersonae.database import start_database
from dramatispersonae.frames.catalog import Catalog
from dramatispersonae.frames.landing import LandingPage
from dramatispersonae.frames.preferences import PreferencesPage, load_preferences
from dramatispersonae.menu import add_text_menu
from dramatispersonae.models import (
    Book,
    BookNew,
    Character,
    CharacterNew,
    Item,
    ItemNew,
    Series,
    SeriesNew,
)
from dramatispersonae.style import apply_style, load_image

# Each gets a button on the landing page, from top to bottom, and a page with the same
# title. The first field of each model is its `name`, which titles its info page.
MODELS: dict[str, tuple[type[Item], type[ItemNew]]] = {
    "Series": (Series, SeriesNew),
    "Books": (Book, BookNew),
    "Characters": (Character, CharacterNew),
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
        go_home = self._show_landing
        buttons = {
            title: partial(Catalog, self, title, *models, self._engine, go_home)
            for title, models in MODELS.items()
        }
        open_preferences = partial(PreferencesPage, self, go_home)

        LandingPage(self, buttons, open_preferences)
