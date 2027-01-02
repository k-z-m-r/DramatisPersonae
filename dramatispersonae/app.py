"""The main window."""

from functools import partial
from typing import Any, override

import ttkbootstrap as ttk

from dramatispersonae.database import open_database
from dramatispersonae.frames.items import Item, Items
from dramatispersonae.frames.landing import Landing
from dramatispersonae.frames.preferences import PreferencesPage
from dramatispersonae.images import load_logo
from dramatispersonae.menu import add_text_menu
from dramatispersonae.models.book import Book
from dramatispersonae.models.character import Character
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
        self.iconphoto(True, load_logo(32), load_logo(16))

        apply_style(self, load_preferences().mode)
        add_text_menu(self)

        # Every page reads and writes through the same session.
        self._session = open_database()

        # Stands in until the landing page replaces it.
        self._page = ttk.Frame(self)
        self._show_landing()

    def _show_landing(self) -> None:
        """Show the landing page."""
        landing = Landing(self)
        landing.show(
            {title: partial(self._show_items, title) for title in MODELS},
            open_preferences=self._show_preferences,
        )
        self._switch_to(landing)

    def _show_preferences(self) -> None:
        """Show the preferences."""
        page = PreferencesPage(self)
        page.show(go_home=self._show_landing)
        self._switch_to(page)

    def _show_items(self, title: str) -> None:
        """Show the page for one kind of item.

        Args:
            title: The title of the page, from `MODELS`.
        """
        page = Items(self)
        page.show(title, MODELS[title], self._session, go_home=self._show_landing)
        self._switch_to(page)

    def _switch_to(self, page: ttk.Frame) -> None:
        """Replace the page in the window.

        Args:
            page: The page to show instead.
        """
        self._page.destroy()
        self._page = page
        page.pack(expand=True, fill="both")
