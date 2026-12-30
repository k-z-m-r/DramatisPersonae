"""The full text of one item."""

import tkinter as tk
from collections.abc import Mapping, Sequence
from typing import Any, override

import ttkbootstrap as ttk

from dramatispersonae.schemas.fields import Field
from dramatispersonae.style import SMALL


class Info(ttk.ScrolledText):
    """The full text of each field, which scrolls if it is long."""

    @override
    def __init__(self, master: tk.Misc | None = None, **kwargs: Any) -> None:
        """Set up the text and its styles.

        Args:
            master: The widget that holds the info.
            **kwargs: Options passed on to `ttk.ScrolledText`.
        """
        super().__init__(master, wrap="word", **kwargs)

        muted = ttk.Style.get_instance().colors.secondary
        self.text.tag_configure("title", font="TkCaptionFont", spacing1=SMALL)
        self.text.tag_configure(
            "label",
            font="TkHeadingFont",
            foreground=muted,
            spacing1="18p",
            spacing3="3p",
        )
        self.text.tag_configure("empty", foreground=muted)

    def show(self, fields: Sequence[Field], values: Mapping[str, str]) -> None:
        """Show an item, with its first field as the title.

        Args:
            fields: The fields to show, from top to bottom.
            values: The text of each field, by its key.
        """
        title, *rest = fields
        self.text.insert("end", values[title.key], "title")

        for field in rest:
            self.text.insert("end", f"\n{field.label}\n", "label")
            if values[field.key]:
                self.text.insert("end", values[field.key])
            else:
                self.text.insert("end", f"No {field.label.lower()}.", "empty")

        self.text.configure(state="disabled")
