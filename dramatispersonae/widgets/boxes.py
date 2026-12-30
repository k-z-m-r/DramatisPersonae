"""The boxes to type in."""

import tkinter as tk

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


def make_box(parent: tk.Misc, field: JsonSchemaValue) -> TextBox | TextareaBox:
    """Make the kind of box that suits a field.

    Args:
        parent: The widget to put it in.
        field: The JSON schema of the field.

    Returns:
        The box, which still has to be filled in.
    """
    kind = TextareaBox if field.get("maxLength", 0) > WIDTH else TextBox
    return kind(parent, width=WIDTH)
