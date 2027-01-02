"""Tests for the pages that manage one kind of item."""

from typing import Any

import pytest
import ttkbootstrap as ttk
from sqlalchemy import Engine, text
from sqlmodel import Session, select
from ttkbootstrap.dialogs import Messagebox

from dramatispersonae.app import App
from dramatispersonae.models import Book, Character, Series
from dramatispersonae.widgets.boxes import LineBox
from tests.constants import DUNE
from tests.helpers import find, open_first, press, read_labels


def test_add(app: App, session: Session) -> None:
    """A new item is saved, and then in the table."""
    press(app, "Series")
    press(app, "New")
    assert "New Series" in read_labels(app)

    find(app, LineBox)[0].insert(0, DUNE)
    press(app, "Save")

    series = session.exec(select(Series)).one()
    (table,) = find(app, ttk.Treeview)
    assert table.get_children() == (str(series.id),)


def test_add_linked(app: App, session: Session, book: Book) -> None:
    """A new character is saved with the books that were chosen."""
    press(app, "Characters")
    press(app, "New")

    find(app, LineBox)[0].insert(0, "Paul")
    (picker,) = find(app, ttk.Combobox)
    picker.current(0)
    picker.event_generate("<<ComboboxSelected>>")
    press(app, "Save")

    (character,) = Character.load(session)
    assert [each.id for each in character.books] == [book.id]


@pytest.mark.usefixtures("character")
@pytest.mark.parametrize(
    ("page", "name"), [("Books", "Dune"), ("Characters", "Dune (Dune #1)")]
)
def test_references(app: App, page: str, name: str) -> None:
    """A field that refers to another item shows its name."""
    press(app, page)

    (table,) = find(app, ttk.Treeview)
    (row,) = table.get_children()
    assert name in table.item(row, "values")[1:]


@pytest.mark.usefixtures("book")
def test_edit(app: App, session: Session) -> None:
    """A changed item is saved with what it referred to, and then shown in full."""
    session.add(Series(name="Arrakis"))
    session.commit()

    press(app, "Books")
    open_first(app)
    press(app, "Edit")
    assert "Edit Book" in read_labels(app)

    name = find(app, LineBox)[0]
    name.delete(0, "end")
    name.insert(0, "Dune Messiah")
    press(app, "Save")

    # Its series wasn't touched, so it is still the same.
    (book,) = Book.load(session)
    assert book.label == "Dune Messiah (Dune #1)"
    (info,) = find(app, ttk.Text)
    assert info.get("1.0", "1.end") == "Dune Messiah"


@pytest.mark.usefixtures("book")
@pytest.mark.parametrize("model", [Book, Series])
def test_edit_deleted(app: App, session: Session, model: type[Book | Series]) -> None:
    """A form says so if its item, or one it refers to, was deleted elsewhere."""
    press(app, "Books")
    open_first(app)
    press(app, "Edit")

    # Delete it from outside the app, while the form is open.
    (item,) = model.load(session)
    item.delete(session)
    session.commit()
    press(app, "Save")

    assert "This item, or one chosen above, was deleted." in read_labels(app)


@pytest.mark.usefixtures("series")
@pytest.mark.parametrize(("answer", "left"), [("No", 1), (None, 1), ("Yes", 0)])
def test_delete(
    app: App,
    session: Session,
    monkeypatch: pytest.MonkeyPatch,
    answer: str | None,
    left: int,
) -> None:
    """An item is only deleted after a Yes, and not when the question is closed."""

    def ask(*_: str, **options: Any) -> str | None:
        # Translated, the answer would never be "Yes" on some computers.
        assert options["localize"] is False
        return answer

    monkeypatch.setattr(Messagebox, "yesno", ask)

    press(app, "Series")
    open_first(app)

    press(app, "Delete")

    assert len(session.exec(select(Series)).all()) == left


@pytest.mark.usefixtures("series")
def test_delete_fails(
    app: App, engine: Engine, monkeypatch: pytest.MonkeyPatch
) -> None:
    """If the database refuses, the item stays open and the reason is shown."""
    with engine.begin() as connection:
        refuse = "BEGIN SELECT RAISE(ABORT, 'Not today.'); END"
        connection.execute(text(f"CREATE TRIGGER t BEFORE DELETE ON series {refuse}"))

    shown = []
    monkeypatch.setattr(Messagebox, "yesno", lambda *_, **__: "Yes")
    monkeypatch.setattr(Messagebox, "show_error", lambda *text, **_: shown.append(text))

    press(app, "Series")
    open_first(app)

    press(app, "Delete")

    assert shown == [("Not today.", "Delete")]

    # This only works if the item is still open.
    press(app, "Edit")
