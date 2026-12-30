"""The boxes to type in."""

import tkinter as tk
from collections.abc import Mapping

import ttkbootstrap as ttk
from pydantic.json_schema import JsonSchemaValue

# How many characters fit on a line. A field that can hold more gets several lines.
WIDTH = 64


class TextBox(ttk.Entry):
    """A box for one line of text."""

    def show(self, value: str) -> None:
        """Fill in the box.

        Args:
            value: The text to start with.
        """
        self.insert("end", value)

    def read(self) -> str:
        """Read what was entered.

        Returns:
            The text, on one line even if several were pasted.
        """
        return " ".join(self.get().split())


class TextareaBox(ttk.Text):
    """A box for several lines of text."""

    def show(self, value: str) -> None:
        """Fill in the box.

        Args:
            value: The text to start with.
        """
        self.insert("end", value)
        # Turn on undo last, so that it can't take back the text to start with.
        self.configure(height=6, wrap="word", undo=True)

    def read(self) -> str:
        """Read what was entered.

        Returns:
            The text, without any space around it.
        """
        return self.get("1.0", "end").strip()


class DropdownBox(ttk.Combobox):
    """A box to choose another item from, or none."""

    def show(self, value: str, choices: Mapping[int, str]) -> None:
        """Fill in the box.

        Args:
            value: The id of the item to start with, or nothing.
            choices: The names to choose from, by id.
        """
        self._ids = ["", *map(str, choices)]
        self.configure(values=["", *choices.values()], state="readonly")

        # What it refers to may have been deleted.
        self.current(self._ids.index(value) if value in self._ids else 0)

        # Without its usual bindings for scrolling, the mouse wheel can't change the
        # choice by accident.
        for sequence in ("<MouseWheel>", "<TouchpadScroll>"):
            self.unbind_class("TCombobox", sequence)

    def read(self) -> str:
        """Read what was chosen.

        Returns:
            The item's id, or nothing.
        """
        # Names can repeat, so go by position.
        return self._ids[self.current()]


def make_box(
    parent: tk.Misc,
    field: JsonSchemaValue,
    value: str,
    choices: Mapping[int, str] | None,
) -> TextBox | TextareaBox | DropdownBox:
    """Make the kind of box that suits a field, and fill it in.

    Args:
        parent: The widget to put it in.
        field: The JSON schema of the field.
        value: The value to start with.
        choices: The names to choose from, by id, if the field refers to an item.

    Returns:
        The box.
    """
    if choices is not None:
        dropdown = DropdownBox(parent, width=WIDTH)
        dropdown.show(value, choices)
        return dropdown

    kind = TextareaBox if field.get("maxLength", 0) > WIDTH else TextBox
    box = kind(parent, width=WIDTH)
    box.show(value)
    return box
