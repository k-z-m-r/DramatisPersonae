"""Tests for the table of items."""

from tkinter.font import nametofont
from uuid import UUID, uuid7

import pytest
import ttkbootstrap as ttk

from dramatispersonae.app import App
from dramatispersonae.schema import FieldSchema
from dramatispersonae.widgets.page import Page
from dramatispersonae.widgets.table import Table
from tests.constants import DUNE
from tests.helpers import open_first, point

FIRST, SECOND = uuid7(), uuid7()

# Too long for a cell.
LONG_TEXT = "The desert planet Arrakis is the only source of the spice. " * 5


@pytest.fixture
def opened() -> list[UUID]:
    """Collect the rows that the table opens.

    Returns:
        Their ids.
    """
    return []


@pytest.fixture
def table(app: App, opened: list[UUID]) -> Table:
    """Show a table with two rows, the first with text that is too long.

    Args:
        app: The app.
        opened: Collects the rows that are opened.

    Returns:
        The table.
    """
    fields = {
        key: FieldSchema(key.title(), "", "string", False, None)
        for key in ("name", "description")
    }
    rows = {
        FIRST: {"name": DUNE, "description": LONG_TEXT},
        SECOND: {"name": "Other"},
    }

    # The cells are filled in once the table has its size.
    table = Table(Page(app), fields, rows, opened.append)
    app.update()

    return table


def test_fit(table: Table) -> None:
    """Text is cut to fit its cell, and an empty cell stays empty."""
    description = table.set(str(FIRST), "description")
    width = nametofont("TkDefaultFont").measure(description)

    assert width <= table.column("description", "width")
    assert description.endswith("…")
    assert LONG_TEXT.startswith(description.removesuffix("…"))

    # Text that fits stays as it is.
    assert table.set(str(FIRST), "name") == DUNE
    assert table.set(str(SECOND), "description") == ""


@pytest.mark.usefixtures("table")
def test_open_row(app: App, opened: list[UUID]) -> None:
    """A click opens the row."""
    open_first(app)

    assert opened == [FIRST]


def test_open_row_missed(table: Table, opened: list[UUID]) -> None:
    """A click that ends on another row opens neither."""
    point(table, "<Button-1>", str(FIRST), "name")
    point(table, "<ButtonRelease-1>", str(SECOND), "name")

    assert opened == []


@pytest.mark.parametrize(
    ("column", "tips"), [("name", []), ("description", [LONG_TEXT])]
)
def test_hover(
    table: Table, monkeypatch: pytest.MonkeyPatch, column: str, tips: list[str]
) -> None:
    """Only text that was cut is shown in full under the mouse."""
    # A tip is a window of its own, which would be seen.
    shown = []
    monkeypatch.setattr(ttk.ToolTip, "schedule", lambda _: None)
    monkeypatch.setattr(ttk.ToolTip, "configure", lambda _, text: shown.append(text))

    point(table, "<Motion>", str(FIRST), column)

    assert shown == tips


def test_column_edges(table: Table) -> None:
    """Columns can't be resized by dragging their edges."""
    width = table.column("name", "width")

    # Drag the edge 50 pixels to the right.
    for event, x in (
        ("<Button-1>", width),
        ("<B1-Motion>", width + 50),
        ("<ButtonRelease-1>", width + 50),
    ):
        table.event_generate(event, x=x, y=5)

    assert table.column("name", "width") == width


def test_destroyed(app: App, table: Table) -> None:
    """A table that is gone before it is filled in does no harm."""
    table.event_generate("<Configure>")
    table.destroy()

    app.update()
