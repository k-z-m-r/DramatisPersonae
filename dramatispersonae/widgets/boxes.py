"""The boxes to fill in."""

import tkinter as tk
from collections.abc import Iterable, Mapping
from functools import partial
from typing import Any
from uuid import UUID

import ttkbootstrap as ttk

from dramatispersonae.schema import FieldSchema
from dramatispersonae.style import BACKDROP, SMALL

# How many characters fit on a line. A field that can hold more gets several lines.
WIDTH = 64


class LineBox(ttk.Entry):
    """A box for one line of text."""

    def read(self) -> str:
        """Read what was entered.

        Returns:
            The text, on one line even if several were pasted.
        """
        return " ".join(self.get().split())


class ParagraphBox(ttk.Text):
    """A box for several lines of text."""

    def read(self) -> str:
        """Read what was entered.

        Returns:
            The text, without any space around it.
        """
        return self.get("1.0", "end").strip()


class DropdownBox(ttk.Combobox):
    """A box to choose one thing from a list."""

    def fill(self, value: Any, labels: Mapping[Any, str]) -> None:
        """Set what can be chosen.

        Args:
            value: The id to start with.
            labels: The labels to choose from, by id.
        """
        self._ids = [*labels]
        self.configure(values=[*labels.values()], state="readonly")

        # A picker passes nothing, since what it holds is listed below it.
        self.set("")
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

    def __init__(
        self, parent: tk.Misc, value: Iterable[Any], labels: Mapping[UUID, str]
    ) -> None:
        """Lay out the dropdown and the list.

        Args:
            parent: The widget to put it in.
            value: The items to start with.
            labels: The labels to choose from, by id.
        """
        super().__init__(parent)
        self._labels = labels

        # The labels have the order to show them in, so this needs none.
        self._chosen = {item.id for item in value}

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
        return [item_id for item_id in self._labels if item_id in self._chosen]

    def _add(self, _: tk.Event) -> None:
        """Add what was chosen in the dropdown to the list."""
        self._chosen.add(self._dropdown.read())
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
            key: name for key, name in self._labels.items() if key not in self._chosen
        }
        self._dropdown.fill("", rest)

        for chip in self._list.winfo_children():
            chip.destroy()

        # Lines are as wide as the dropdown.
        width = self._dropdown.winfo_reqwidth()
        gap = self.winfo_pixels(SMALL)
        x = y = bottom = 0
        for item_id in self.read():
            chip = ttk.Frame(self._list, bootstyle=BACKDROP)

            remove = partial(self._remove, item_id)
            button = ttk.Button(chip, command=remove, bootstyle=f"ghost {BACKDROP}")
            ttk.apply_icon(button, "x-lg", size=10, icon_only=True)
            button.pack(side="right")

            # A name that is too long for one line wraps.
            room = width - button.winfo_reqwidth() - gap
            label = ttk.Label(
                chip, text=self._labels[item_id], wraplength=room, bootstyle=BACKDROP
            )
            label.pack(side="left", padx=(gap, 0), pady="3p")

            # Work out its size now, to see if it still fits on this line.
            chip.update_idletasks()
            if x and x + chip.winfo_reqwidth() > width:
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
    labels: Mapping[UUID, str] | None,
) -> LineBox | ParagraphBox | DropdownBox | PickerBox:
    """Make the kind of box that suits a field, and fill it in.

    Args:
        parent: The widget to put it in.
        field: The schema of the field.
        value: The value to start with, or the items if the field refers to others.
        labels: The labels to choose from, by id, if the field refers to others.

    Returns:
        The box.
    """
    # A field that refers to others holds a list of them, or just one.
    if labels is not None and field.type == "array":
        return PickerBox(parent, value, labels)

    if labels is not None:
        dropdown = DropdownBox(parent, width=WIDTH)

        # The empty choice is for taking back another one.
        dropdown.fill(value.id if value else "", {"": "", **labels})
        return dropdown

    # A field without a limit, such as a number, gets one line too.
    if (field.max_length or 0) <= WIDTH:
        line = LineBox(parent, width=WIDTH)
        line.insert("end", str(value))
        return line

    area = ParagraphBox(parent, width=WIDTH, height=6, wrap="word")
    area.insert("end", str(value))

    # Turn on undo last, so that it can't take back the text to start with.
    area.configure(undo=True)
    return area
