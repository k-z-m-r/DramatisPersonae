"""Tests for the full text of one item."""

import ttkbootstrap as ttk

from dramatispersonae.app import App
from dramatispersonae.schema import FieldSchema
from dramatispersonae.widgets.info import add_info
from tests.constants import DUNE, HERBERT
from tests.helpers import find


def test_add_info(app: App) -> None:
    """The first field is the title, and an empty one says so."""
    fields = {
        key: FieldSchema(key.title(), "", "string", False, None)
        for key in ("name", "author", "series")
    }

    # This leaves out the series.
    add_info(ttk.Frame(app), fields, {"name": DUNE, "author": HERBERT})

    (text,) = find(app, ttk.Text)
    assert text.get("1.0", "end").splitlines() == [
        DUNE,
        "Author",
        HERBERT,
        "Series",
        "No series.",
    ]
