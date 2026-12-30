"""The boxes to type in."""

import tkinter as tk
from collections.abc import Callable

import ttkbootstrap as ttk
from pydantic.json_schema import JsonSchemaValue

# How many characters fit on a line. A field that can hold more gets several lines.
WIDTH = 64


class TextBox(ttk.Entry):
    """A box for one line of text."""

    def show(self, value: str, accept: Callable[[str], bool]) -> None:
        """Fill in the box, and refuse changes that aren't accepted.

        Args:
            value: The text to start with.
            accept: Called with the text after a change, to say whether to keep it.
        """
        self.insert("end", value)
        rule = ttk.validator(lambda event: accept(event.postchangetext))
        ttk.Validation.add(self, rule, when="key")

    def read(self) -> str:
        """Read what was entered.

        Returns:
            The text, on one line even if several were pasted.
        """
        return " ".join(self.get().split())


class TextareaBox(ttk.Text):
    """A box for several lines of text."""

    def show(self, value: str, accept: Callable[[str], bool]) -> None:
        """Fill in the box, and take back changes that aren't accepted.

        Args:
            value: The text to start with.
            accept: Called with the text after a change, to say whether to keep it.
        """
        self._accept = accept
        self.insert("end", value)
        self.configure(height=6, wrap="word", undo=True)

        # Filling in the box doesn't count as a change.
        self.edit_modified(False)

        # Tk can't refuse a change here, so check right after it: this puts our
        # bindings behind the ones that make the change.
        own, kind, *rest = self.bindtags()
        self.bindtags((kind, own, *rest))
        for sequence in ("<Key>", "<<Paste>>"):
            self.bind(sequence, self._check_change)

    def read(self) -> str:
        """Read what was entered.

        Returns:
            The text.
        """
        return self.get("1.0", "end-1c")

    def _check_change(self, _: tk.Event) -> None:
        """Take back the last change if it isn't accepted."""
        # Keys that only move the cursor end up here too.
        if not self.edit_modified():
            return

        if self._accept(self.read()):
            self.edit_separator()
        else:
            self.edit_undo()

        self.edit_modified(False)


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
