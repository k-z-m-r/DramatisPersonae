"""Tests for the page that every screen starts from."""

import ttkbootstrap as ttk

from dramatispersonae.app import App
from dramatispersonae.widgets.page import Page
from tests.helpers import find, press, read_labels


def test_page(app: App) -> None:
    """A page takes the place of the one before it, and its buttons work."""
    pressed = []
    page = Page(app)
    page.add_header(
        "Title",
        ("Back", "arrow-left", lambda: pressed.append("back")),
        ("New", "plus-lg", lambda: pressed.append("new"), "primary"),
    )

    press(app, "Back")
    press(app, "New")

    assert app.pack_slaves() == [page]
    assert read_labels(app) == ["Title"]
    assert pressed == ["back", "new"]


def test_page_without_title(app: App) -> None:
    """A page can do without a title."""
    Page(app).add_header("", ("Back", "arrow-left", app.update))

    assert find(app, ttk.Label) == []
