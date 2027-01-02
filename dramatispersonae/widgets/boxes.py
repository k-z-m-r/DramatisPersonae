"""The boxes to fill in."""

import tkinter as tk
from collections.abc import Collection, Mapping
from functools import partial
from typing import Any
from uuid import UUID

import ttkbootstrap as ttk

from dramatispersonae.schema import FieldSchema
from dramatispersonae.style import PAGE, SMALL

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
    """A box to choose one thing from a list."""

    def show(self, value: Any, choices: Mapping[Any, str]) -> None:
        """Fill in the box.

        Args:
            value: The id to start with.
            choices: The names to choose from, by id.
        """
        self._ids = [*choices]
        self.configure(values=[*choices.values()], state="readonly")

        # A picker passes nothing, since what it holds is listed below it.
        if value in self._ids:
            self.current(self._ids.index(value))

        # Without its usual bindings for scrolling, the mouse wheel can't change the
        # choice by accident.
        for sequence in ("<MouseWheel>", "<TouchpadScroll>"):
            self.unbind_class("TCombobox", sequence)

    def read(self) -> Any:
        """Read what was chosen.

        Returns:
            Its id, or nothing.
        """
        # Names can repeat, so go by position, which is -1 if nothing was chosen.
        index = self.current()
        return self._ids[index] if index >= 0 else ""


class PickerBox(ttk.Frame):
    """A dropdown that adds to a list, with a button to remove each thing in it."""

    def show(self, value: Collection[UUID], choices: Mapping[UUID, str]) -> None:
        """Lay out the dropdown and the list.

        Args:
            value: The ids to start with.
            choices: The names to choose from, by id.
        """
        self._choices = choices
        self._chosen = {*value}

        self._dropdown = DropdownBox(self, width=WIDTH)
        self._dropdown.bind("<<ComboboxSelected>>", self._add)
        self._dropdown.pack(fill="x", pady=(0, SMALL))

        self._list = ttk.Frame(self)
        self._list.pack(fill="x")
        self._show_list()

    def read(self) -> list[UUID]:
        """Read what is in the list.

        Returns:
            The ids, in the order of the dropdown.
        """
        return [item_id for item_id in self._choices if item_id in self._chosen]

    def _add(self, _: tk.Event) -> None:
        """Add what was chosen in the dropdown, and clear the dropdown."""
        self._chosen.add(self._dropdown.read())
        self._dropdown.set("")
        self._show_list()

    def _remove(self, item_id: UUID) -> None:
        """Take something off the list.

        Args:
            item_id: Its id.
        """
        self._chosen.remove(item_id)
        self._show_list()

    def _show_list(self) -> None:
        """Lay out the list side by side, and leave the rest in the dropdown."""
        rest = {
            key: name for key, name in self._choices.items() if key not in self._chosen
        }
        self._dropdown.show("", rest)

        for chip in self._list.winfo_children():
            chip.destroy()

        edge = self._dropdown.winfo_reqwidth()
        gap = self.winfo_pixels(SMALL)
        x = y = bottom = 0
        for item_id in self.read():
            chip = ttk.Frame(self._list, bootstyle=PAGE)
            remove = partial(self._remove, item_id)
            button = ttk.Button(chip, command=remove, bootstyle=f"ghost {PAGE}")
            ttk.apply_icon(button, "x-lg", size=10, icon_only=True)
            button.pack(side="right")
            room = edge - button.winfo_reqwidth() - gap
            label = ttk.Label(
                chip, text=self._choices[item_id], wraplength=room, bootstyle=PAGE
            )
            label.pack(side="left", padx=(gap, 0), pady="3p")

            # Work out its size now, to see if it still fits on this line.
            chip.update_idletasks()
            if x and x + chip.winfo_reqwidth() > edge:
                x, y = 0, bottom + gap
            chip.place(x=x, y=y)
            x += chip.winfo_reqwidth() + gap
            bottom = max(bottom, y + chip.winfo_reqheight())

        # Tk ignores a height of 0.
        self._list.configure(height=max(bottom, 1))


def make_box(
    parent: tk.Misc,
    field: FieldSchema,
    value: Any,
    choices: Mapping[UUID, str] | None,
) -> TextBox | TextareaBox | DropdownBox | PickerBox:
    """Make the kind of box that suits a field, and fill it in.

    Args:
        parent: The widget to put it in.
        field: The schema of the field.
        value: The value to start with.
        choices: The names to choose from, by id, if the field refers to others.

    Returns:
        The box.
    """
    if choices is not None and field.type == "array":
        picker = PickerBox(parent)
        picker.show(value, choices)
        return picker

    if choices is not None:
        dropdown = DropdownBox(parent, width=WIDTH)
        dropdown.show(value, {"": "", **choices})
        return dropdown

    kind = TextareaBox if (field.max_length or 0) > WIDTH else TextBox
    box = kind(parent, width=WIDTH)
    box.show(str(value))
    return box
