"""The boxes to fill in."""

import tkinter as tk
from collections.abc import Collection, Mapping
from typing import Any

import ttkbootstrap as ttk

from dramatispersonae.schema import FieldSchema
from dramatispersonae.style import SMALL

# How many characters fit on a line. A field that can hold more gets several lines.
WIDTH = 64


# The names of the items to choose from, by id, in groups such as the books of a series.
type Groups = Mapping[str, Mapping[int, str]]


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

    def show(self, value: str, choices: Mapping[Any, str]) -> None:
        """Fill in the box.

        Args:
            value: The id to start with.
            choices: The names to choose from, by id.
        """
        self._ids = [*map(str, choices)]
        self.configure(values=[*choices.values()], state="readonly")

        # What it refers to may have been deleted.
        if value in self._ids:
            self.current(self._ids.index(value))

        # Without its usual bindings for scrolling, the mouse wheel can't change the
        # choice by accident.
        for sequence in ("<MouseWheel>", "<TouchpadScroll>"):
            self.unbind_class("TCombobox", sequence)

    def read(self) -> str:
        """Read what was chosen.

        Returns:
            Its id, or nothing.
        """
        # Names can repeat, so go by position, which is -1 if nothing was chosen.
        index = self.current()
        return self._ids[index] if index >= 0 else ""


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


class GroupedBox(ttk.Frame):
    """A dropdown of groups, with the items of the chosen group below."""

    def show(self, value: Collection[Any], groups: Groups) -> None:
        """Lay out the groups and items.

        Args:
            value: The ids of the items to start with, or "" to start with no group.
            groups: The items to choose from. The first group is for items without one.
        """
        self._value = value or []
        self._groups = groups

        # Start with the group that holds the items, or else the first. A new item has
        # none yet, so that one has to be chosen.
        holding = [name for name in groups if groups[name].keys() & value]
        start = "" if value == "" else [*holding, *groups][0]

        self._group = DropdownBox(self, width=WIDTH)
        self._group.show(start, {name: name for name in groups})
        self._group.bind("<<ComboboxSelected>>", self._show_items)
        self._group.pack(fill="x", pady=(0, SMALL))

        # The items of every group chosen so far, by its name.
        self._items: dict[str, ChecklistBox | DropdownBox] = {}
        if self._group.read():
            self._show_items()

    def read(self) -> str | list[str]:
        """Read which items were chosen.

        Returns:
            The ids of the items, all from one group, or "" if no group was chosen.
        """
        items = self._items.get(self._group.read())
        if items is None:
            return ""

        chosen = items.read()
        if isinstance(chosen, list):
            return chosen
        return [chosen] if chosen else []

    def _show_items(self, _: tk.Event | None = None) -> None:
        """Show the items of the chosen group."""
        # Hide the others instead of removing them, so that they keep what was chosen.
        for items in self._items.values():
            items.pack_forget()

        group = self._group.read()
        names = self._groups[group]

        if group not in self._items:
            if self._group.current() == 0:
                # Items without a group have nothing in common, so only one can be
                # chosen.
                self._items[group] = dropdown = DropdownBox(self, width=WIDTH)
                dropdown.show(str(next(iter(self._value), "")), {"": "", **names})
            else:
                self._items[group] = checklist = ChecklistBox(self)
                checklist.show(self._value, names)

        self._items[group].pack(fill="x")

        # Tell the input that something was chosen, so that it checks again.
        self.event_generate("<<ComboboxSelected>>")


def make_box(
    parent: tk.Misc,
    field: FieldSchema,
    value: Any,
    groups: Groups | None,
) -> TextBox | TextareaBox | DropdownBox | GroupedBox:
    """Make the kind of box that suits a field, and fill it in.

    Args:
        parent: The widget to put it in.
        field: The schema of the field.
        value: The value to start with.
        groups: The items to choose from, if the field refers to any.

    Returns:
        The box.
    """
    if groups is not None and field.type == "array":
        grouped = GroupedBox(parent)
        grouped.show(value, groups)
        return grouped

    if groups is not None:
        dropdown = DropdownBox(parent, width=WIDTH)
        names = {key: name for group in groups.values() for key, name in group.items()}
        dropdown.show(str(value), {"": "", **names})
        return dropdown

    kind = TextareaBox if (field.max_length or 0) > WIDTH else TextBox
    box = kind(parent, width=WIDTH)
    box.show(str(value))
    return box
