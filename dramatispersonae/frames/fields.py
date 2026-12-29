"""Forms, tables and info built from a list of fields."""

import tkinter as tk
from bisect import bisect_right
from collections.abc import Mapping, Sequence
from tkinter import font as tkfont
from tkinter import ttk
from typing import Any, NamedTuple, override


class Field(NamedTuple):
    """One value to ask for in a form and show in a table or info."""

    key: str
    label: str
    width: int
    required: bool = False
    multiline: bool = False


class Form(ttk.Frame):
    """A label, input and error for each field."""

    @override
    def __init__(
        self,
        master: tk.Misc | None = None,
        *,
        fields: Sequence[Field] = (),
        **kwargs: Any,
    ) -> None:
        """Lay out the fields.

        Args:
            master: The widget that holds the form.
            fields: The fields to ask for, from top to bottom.
            **kwargs: Options passed on to `ttk.Frame`.
        """
        super().__init__(master, **kwargs)

        self._fields = fields
        self._inputs: dict[str, ttk.Entry | tk.Text] = {}
        self._errors: dict[str, ttk.Label] = {}

        self.columnconfigure(1, weight=1)

        for index, field in enumerate(fields):
            row = index * 2

            label = ttk.Label(self, text=field.label)
            label.grid(row=row, column=0, sticky="nw", padx=(0, 16))

            if field.multiline:
                entry = tk.Text(self, height=6, wrap="word", font="TkTextFont")
            else:
                entry = ttk.Entry(self)
            entry.grid(row=row, column=1, sticky="ew")
            self._inputs[field.key] = entry

            error = ttk.Label(self, foreground="red")
            error.grid(row=row + 1, column=1, sticky="w", pady=(0, 8))
            self._errors[field.key] = error

    def read(self) -> dict[str, str] | None:
        """Read the inputs, showing an error beside each missing value.

        Returns:
            The text of each field by its key, or None if a required one is missing.
        """
        values = {}
        valid = True

        for field in self._fields:
            entry = self._inputs[field.key]
            text = (
                entry.get("1.0", "end") if isinstance(entry, tk.Text) else entry.get()
            )
            values[field.key] = text.strip()

            missing = field.required and not values[field.key]
            error = f"{field.label} is required." if missing else ""
            self._errors[field.key].configure(text=error)
            valid = valid and not missing

        return values if valid else None

    def fill(self, values: Mapping[str, str]) -> None:
        """Replace what is in the inputs.

        Args:
            values: The text of each field, by its key.
        """
        self.clear()

        for key, entry in self._inputs.items():
            entry.insert("end", values[key])

    def clear(self) -> None:
        """Empty the inputs and errors."""
        for entry in self._inputs.values():
            entry.delete("1.0" if isinstance(entry, tk.Text) else 0, "end")

        for error in self._errors.values():
            error.configure(text="")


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


class Table(ttk.Treeview):
    """A column of fixed width for each field.

    Clicking a row selects it and generates `<<RowClick>>`.
    """

    @override
    def __init__(
        self,
        master: tk.Misc | None = None,
        *,
        fields: Sequence[Field] = (),
        **kwargs: Any,
    ) -> None:
        """Set up the columns.

        Args:
            master: The widget that holds the table.
            fields: The fields to show, from left to right.
            **kwargs: Options passed on to `ttk.Treeview`.
        """
        columns = [field.key for field in fields]
        super().__init__(
            master, columns=columns, show="headings", selectmode="browse", **kwargs
        )

        self._fields = fields
        self._text_font = tkfont.Font(
            self, font=ttk.Style(self).lookup("Treeview", "font")
        )

        # The full text of each cell that is cut off, by its row and column.
        self._cut_off: dict[tuple[str, str], str] = {}
        self._hovered = ("", "")
        self._tip_timer: str | None = None
        self._tip: tk.Toplevel | None = None

        for field in fields:
            self.heading(field.key, text=field.label, anchor="w")
            self.column(field.key, width=field.width, stretch=False)

        self.bind("<Motion>", self._hover)
        for event in ("<Leave>", "<Button>", "<MouseWheel>", "<TouchpadScroll>"):
            self.bind(event, self._hide_tip)
        # The window also hears about its pages and tabs being swapped.
        for event in ("<Key>", "<Unmap>"):
            self.winfo_toplevel().bind(event, self._hide_tip, add="+")

        # Tk has no option to stop columns being resized by dragging their edges.
        self.bind("<Motion>", self._ignore_edges, add="+")
        self.bind("<Button-1>", self._hide_tip)
        self.bind("<Button-1>", self._ignore_edges, add="+")

        self.bind("<ButtonRelease-1>", self._click)

    def fill(self, rows: Mapping[int, Mapping[str, str]]) -> None:
        """Replace the rows.

        Args:
            rows: The full text of each row's fields, by the row's id.
        """
        self._hide_tip()
        self._cut_off.clear()
        self.delete(*self.get_children())

        for row_id, values in rows.items():
            row = self.insert("", "end", iid=str(row_id))

            for number, field in enumerate(self._fields, start=1):
                line = " ".join(values[field.key].split())
                shown = self._shorten(line, field.width)
                self.set(row, field.key, shown)

                if shown != line:
                    self._cut_off[row, f"#{number}"] = values[field.key]

    def _click(self, event: tk.Event) -> None:
        """Announce a click that started and ended on the same row."""
        on_row = self.identify_region(event.x, event.y) == "cell"

        if on_row and self.identify_row(event.y) in self.selection():
            self.event_generate("<<RowClick>>")

    def _hover(self, event: tk.Event) -> None:
        """Show the full text of a cut-off cell once the mouse rests on it."""
        cell = (self.identify_row(event.y), self.identify_column(event.x))

        if cell == self._hovered:
            return

        self._hide_tip()
        self._hovered = cell

        if cell in self._cut_off:
            self._tip_timer = self.after(500, self._show_tip, self._cut_off[cell])

    def _show_tip(self, text: str) -> None:
        """Show text in a small window beside the mouse."""
        self._tip = tk.Toplevel(self)
        self._tip.overrideredirect(True)

        label = tk.Label(
            self._tip,
            text=text,
            wraplength=480,
            justify="left",
            background="lightyellow",
            foreground="black",
            relief="solid",
            borderwidth=1,
            padx=6,
            pady=4,
        )
        label.pack()

        # Stay on screen: move left at the right edge, and above at the bottom.
        x, y = self.winfo_pointerxy()
        right = self.winfo_vrootx() + self.winfo_vrootwidth()
        bottom = self.winfo_vrooty() + self.winfo_vrootheight()
        left = min(x + 12, right - label.winfo_reqwidth())
        top = y + 20
        if top + label.winfo_reqheight() > bottom:
            top = y - 8 - label.winfo_reqheight()

        self._tip.geometry(f"+{left}+{top}")

    def _hide_tip(self, _event: tk.Event | None = None) -> None:
        """Hide the full text, or stop it from appearing."""
        self._hovered = ("", "")

        if self._tip_timer:
            self.after_cancel(self._tip_timer)
            self._tip_timer = None

        if self._tip:
            self._tip.destroy()
            self._tip = None

    def _ignore_edges(self, event: tk.Event) -> str | None:
        """Keep Tk from handling the mouse on the edge of a column."""
        on_edge = self.identify_region(event.x, event.y) == "separator"
        return "break" if on_edge else None

    def _shorten(self, text: str, width: int) -> str:
        """Fit a line of text in a column, ending it in dots if it is too long."""
        # Tk pads each side of a cell by 3 points.
        width -= self.winfo_pixels("6p")

        if self._text_font.measure(text) <= width:
            return text

        length = bisect_right(
            range(1, len(text)),
            width,
            key=lambda end: self._text_font.measure(f"{text[:end]}…"),
        )
        return f"{text[:length].rstrip()}…"
