"""Helpers to use the app's windows like a person would."""

import tkinter as tk

import ttkbootstrap as ttk


def find[Widget: tk.Misc](parent: tk.Misc, kind: type[Widget]) -> list[Widget]:
    """Find every widget of one kind inside another.

    Args:
        parent: The widget to look in.
        kind: The kind of widget.

    Returns:
        The widgets, in the order they were added.
    """
    found = []
    for child in parent.winfo_children():
        if isinstance(child, kind):
            found.append(child)
        found += find(child, kind)

    return found


def press(parent: tk.Misc, text: str) -> None:
    """Press a button, and wait for what it does.

    Args:
        parent: The widget to look in.
        text: The text on the button.
    """
    buttons = find(parent, ttk.Button)
    button = next(button for button in buttons if button["text"].strip() == text)

    button.invoke()
    parent.update()


def read_labels(parent: tk.Misc) -> list[str]:
    """Read the text of every label that has any.

    Args:
        parent: The widget to look in.

    Returns:
        The texts, in the order the labels were added.
    """
    return [label["text"] for label in find(parent, ttk.Label) if label["text"]]


def point(table: ttk.Treeview, event: str, row: str, column: str) -> None:
    """Send a mouse event to a cell of a table.

    Args:
        table: The table.
        event: The event, such as "<Motion>".
        row: The id of the row.
        column: The column.
    """
    box = table.bbox(row, column)

    # It is empty if the cell is out of sight.
    assert box

    x, y, *_ = box
    table.event_generate(event, x=x + 8, y=y + 8)


def open_first(parent: tk.Misc) -> None:
    """Click the first row of a table.

    Args:
        parent: The widget to look in.
    """
    (table,) = find(parent, ttk.Treeview)
    row = table.get_children()[0]

    for event in ("<Button-1>", "<ButtonRelease-1>"):
        point(table, event, row, "#1")
    parent.update()
