"""The main window."""

from functools import partial
from typing import Any, override

import ttkbootstrap as ttk

from dramatispersonae.frames.landing import Landing
from dramatispersonae.logo import load_logo
from dramatispersonae.menu import add_text_menu
from dramatispersonae.models.book import Book
from dramatispersonae.models.series import Series
from dramatispersonae.store import Store
from dramatispersonae.style import apply_style
from dramatispersonae.widgets.page import Page

# Each gets a button on the landing page, from top to bottom. The button shows the
# model's title, which is its class name unless `model_config` sets one. The first field
# of a model names its items.
MODELS = (Series, Book)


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

        apply_style(self)
        add_text_menu(self)

        self._stores = {
            model.model_json_schema()["title"]: Store(model) for model in MODELS
        }

        # Stands in until the landing page replaces it.
        self._page = ttk.Frame(self)
        self._show_landing()

    def _show_landing(self) -> None:
        """Show the landing page."""
        landing = Landing(self)
        landing.show(
            {
                title: partial(self._show_page, store)
                for title, store in self._stores.items()
            }
        )
        self._switch_to(landing)

    def _show_page(self, store: Store) -> None:
        """Show the page for one kind of item.

        Args:
            store: Where the items are kept.
        """
        page = Page(self)
        page.show(store, go_home=self._show_landing)
        self._switch_to(page)

    def _switch_to(self, page: ttk.Frame) -> None:
        """Replace the page in the window.

        Args:
            page: The page to show instead.
        """
        self._page.destroy()
        self._page = page
        page.pack(expand=True, fill="both")
