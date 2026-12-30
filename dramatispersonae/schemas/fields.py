"""The fields, and the info built from them."""

import tkinter as tk
from collections.abc import Mapping, Sequence
from tkinter import font as tkfont
from typing import Any, NamedTuple, override

import ttkbootstrap as ttk


class Field(NamedTuple):
    """One value to ask for in a form and show in a table or info."""

    key: str
    label: str
    required: bool = False
    multiline: bool = False


class Info(ttk.Frame):
    """The full text of each field, which scrolls if it is long."""

    @override
    def __init__(
        self,
        master: tk.Misc | None = None,
        *,
        fields: Sequence[Field] = (),
        **kwargs: Any,
    ) -> None:
        """Lay out the text and its scrollbar.

        Args:
            master: The widget that holds the info.
            fields: The fields to show, from top to bottom.
            **kwargs: Options passed on to `ttk.Frame`.
        """
        super().__init__(master, **kwargs)

        self._fields = fields

        self._label_font = tkfont.Font(self, font="TkTextFont")
        self._label_font.configure(weight="bold")

        scrollbar = ttk.Scrollbar(self)
        scrollbar.pack(side="right", fill="y")

        self._text = tk.Text(
            self,
            font="TkTextFont",
            padx=16,
            pady=16,
            relief="flat",
            state="disabled",
            wrap="word",
            yscrollcommand=scrollbar.set,
        )
        self._text.tag_configure("label", font=self._label_font, spacing3=4)
        self._text.tag_configure("empty", foreground="gray40")
        self._text.pack(expand=True, fill="both")
        scrollbar.configure(command=self._text.yview)

    def show(self, values: Mapping[str, str]) -> None:
        """Replace the text.

        Args:
            values: The text of each field, by its key.
        """
        self._text.configure(state="normal")
        self._text.delete("1.0", "end")

        for index, field in enumerate(self._fields):
            gap = "\n\n" if index else ""
            self._text.insert("end", f"{gap}{field.label}\n", "label")

            if values[field.key]:
                self._text.insert("end", values[field.key])
            else:
                self._text.insert("end", f"No {field.label.lower()}.", "empty")

        self._text.configure(state="disabled")
