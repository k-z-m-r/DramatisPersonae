"""Tests for the boxes to fill in."""

from typing import Any
from uuid import UUID, uuid7

import pytest
import ttkbootstrap as ttk
from pydantic import BaseModel, Field

from dramatispersonae.app import App
from dramatispersonae.schema import FieldSchema
from dramatispersonae.widgets.boxes import DropdownBox, PickerBox, make_box
from tests.helpers import find, press, read_labels


class Dummy(BaseModel):
    """An item to choose, which only needs an id."""

    id: UUID = Field(default_factory=uuid7)


FIRST, SECOND = Dummy(), Dummy()

# Names can repeat.
CHOICES = {FIRST.id: "Dune", SECOND.id: "Dune"}


def make_field(kind: str, max_length: int | None) -> FieldSchema:
    """Make the schema of a field.

    Args:
        kind: The type of the field.
        max_length: How many characters it can hold.

    Returns:
        The schema.
    """
    return FieldSchema("Title", "", kind, False, max_length)


@pytest.mark.parametrize(
    ("max_length", "value", "expected"),
    [
        (63, " Dune \n Messiah ", "Dune Messiah"),  # One line.
        (511, " Dune \n Messiah ", "Dune \n Messiah"),  # Several lines.
        (None, 1.5, "1.5"),
    ],
)
def test_text(app: App, max_length: int | None, value: Any, expected: str) -> None:
    """A text box drops the space around its text, and may join its lines."""
    box = make_box(app, make_field("string", max_length), value, None)
    assert box.read() == expected


@pytest.mark.parametrize(
    ("value", "expected"), [("", ""), (FIRST, FIRST.id), (SECOND, SECOND.id)]
)
def test_dropdown(app: App, value: Dummy | str, expected: UUID | str) -> None:
    """A dropdown gives back the id it starts with, even after the mouse wheel."""
    box = make_box(app, make_field("string", None), value, CHOICES)
    box.pack()
    app.update()

    for delta in (120, -120):
        box.event_generate("<MouseWheel>", delta=delta)

    assert box.read() == expected


def test_picker(app: App) -> None:
    """A picker adds what is chosen to its list, and its buttons remove it."""
    box = make_box(app, make_field("array", None), [SECOND], CHOICES)
    assert isinstance(box, PickerBox)
    (dropdown,) = find(box, DropdownBox)

    dropdown.current(0)
    dropdown.event_generate("<<ComboboxSelected>>")
    assert box.read() == [FIRST.id, SECOND.id]

    # What was chosen is now in the list, so there is nothing left to choose.
    assert dropdown.get() == ""
    assert dropdown["values"] == ""

    # The buttons have no text, and the first one belongs to the first book.
    press(box, "")
    assert box.read() == [SECOND.id]
    assert read_labels(box) == ["Dune"]


def test_picker_wraps(app: App) -> None:
    """Books that don't fit beside each other go on the next line."""
    items = [Dummy() for _ in range(4)]
    choices = {item.id: "A book with quite a long name" for item in items}

    box = make_box(app, make_field("array", None), items, choices)
    box.pack()
    app.update()

    # Each label is in a frame with its button, so look where the frames are.
    tops = {label.master.winfo_y() for label in find(box, ttk.Label)}
    assert len(tops) > 1
