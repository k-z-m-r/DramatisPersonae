"""The boxes to fill in."""

import tkinter as tk
from collections.abc import Collection, Mapping
from typing import Any

import ttkbootstrap as ttk

from dramatispersonae.schema import FieldSchema
from dramatispersonae.style import SMALL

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


class ChecklistBox(ttk.Frame):
    """A box to tick for each item."""

    def show(self, value: Collection[int], choices: Mapping[int, str]) -> None:
        """Lay out the boxes, and tick some.

        Args:
            value: The ids of the items to tick.
            choices: The names to choose from, by id.
        """
        self._ticks = {}
        for item_id, name in choices.items():
            self._ticks[item_id] = tick = tk.BooleanVar(self, item_id in value)
            box = ttk.Checkbutton(self, text=name, variable=tick)
            box.pack(anchor="w", pady=(0, SMALL))

    def read(self) -> list[str]:
        """Read what was ticked.

        Returns:
            The ids of the items.
        """
        return [str(item_id) for item_id, tick in self._ticks.items() if tick.get()]


def make_box(
    parent: tk.Misc,
    field: FieldSchema,
    value: Any,
    choices: Mapping[int, str] | None,
) -> TextBox | TextareaBox | DropdownBox | ChecklistBox:
    """Make the kind of box that suits a field, and fill it in.

    Args:
        parent: The widget to put it in.
        field: The schema of the field.
        value: The value to start with.
        choices: The names to choose from, by id, if the field refers to an item.

    Returns:
        The box.
    """
    if choices is not None and field.type == "array":
        checklist = ChecklistBox(parent)
        checklist.show(value or [], choices)
        return checklist

    if choices is not None:
        dropdown = DropdownBox(parent, width=WIDTH)
        dropdown.show(str(value), choices)
        return dropdown

    kind = TextareaBox if (field.max_length or 0) > WIDTH else TextBox
    box = kind(parent, width=WIDTH)
    box.show(str(value))
    return box
