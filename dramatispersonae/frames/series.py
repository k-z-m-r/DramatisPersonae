"""The series page."""

import tkinter as tk
from bisect import bisect_right
from tkinter import font as tkfont
from tkinter import ttk
from typing import Any, override

from dramatispersonae import store


class SeriesForm(ttk.Frame):
    """The fields for a series."""

    @override
    def __init__(self, master: tk.Misc | None = None, **kwargs: Any) -> None:
        """Lay out the name and description fields.

        Args:
            master: The widget that holds the form.
            **kwargs: Options passed on to `ttk.Frame`.
        """
        super().__init__(master, **kwargs)

        self.columnconfigure(1, weight=1)

        ttk.Label(self, text="Name").grid(row=0, column=0, sticky="w", padx=(0, 16))
        self._name = ttk.Entry(self)
        self._name.grid(row=0, column=1, sticky="ew")

        self._name_error = ttk.Label(self, foreground="red")
        self._name_error.grid(row=1, column=1, sticky="w", pady=(0, 8))

        ttk.Label(self, text="Description").grid(
            row=2, column=0, sticky="nw", padx=(0, 16)
        )
        self._description = tk.Text(self, height=6, wrap="word", font="TkTextFont")
        self._description.grid(row=2, column=1, sticky="ew")

    def read(self) -> dict[str, str] | None:
        """Read the fields, showing an error if the name is missing.

        Returns:
            The name and description, or None if the name is missing.
        """
        name = self._name.get().strip()
        description = self._description.get("1.0", "end").strip()

        if not name:
            self._name_error.configure(text="Enter a name.")
            return None

        self._name_error.configure(text="")
        return {"name": name, "description": description}

    def clear(self) -> None:
        """Empty the fields."""
        self._name.delete(0, "end")
        self._description.delete("1.0", "end")


class Series(ttk.Frame):
    """The page for browsing and managing series."""

    @override
    def __init__(self, master: tk.Misc | None = None, **kwargs: Any) -> None:
        """Lay out the Home button, heading and tabs.

        Args:
            master: The widget that holds the page.
            **kwargs: Options passed on to `ttk.Frame`.
        """
        super().__init__(master, **kwargs)

        ttk.Button(
            self, text="Home", command=lambda: self.event_generate("<<GoHome>>")
        ).pack(anchor="w")

        ttk.Label(self, text="Series", font=("Georgia", 24)).pack(pady=(16, 0))

        self._tabs = ttk.Notebook(self)
        self._tabs.pack(expand=True, fill="both", pady=(16, 0))

        self._table = ttk.Treeview(
            self._tabs, columns=("name", "description"), show="headings"
        )
        self._table.heading("name", text="Name", anchor="w")
        self._table.heading("description", text="Description", anchor="w")
        self._table.column("name", width=200, stretch=False)
        self._table.column("description", width=500)
        self._table_font = tkfont.Font(
            self, font=ttk.Style(self).lookup("Treeview", "font")
        )
        self._tabs.add(self._table, text="All series")

        # Tk resizes the columns after these events, so wait for it to finish.
        for event in ("<Expose>", "<Configure>", "<B1-Motion>", "<ButtonRelease-1>"):
            self._table.bind(event, lambda _event: self.after_idle(self._fit_table))

        create = ttk.Frame(self._tabs, padding=16)
        self._form = SeriesForm(create)
        self._form.pack(fill="x")
        ttk.Button(create, text="Create", command=self._create).pack(
            anchor="e", pady=(16, 0)
        )
        self._tabs.add(create, text="Create")

        self._fill_table()

    def _create(self) -> None:
        """Add the series in the form, then show it in the table."""
        values = self._form.read()

        if values is None:
            return

        store.create_series(values)
        self._form.clear()
        self._fill_table()
        self._tabs.select(self._table)

    def _fill_table(self) -> None:
        """Show each series in the store as a row in the table."""
        self._table.delete(*self._table.get_children())

        for series_id in store.list_series():
            self._table.insert("", "end", iid=str(series_id))

        self._fit_table()

    def _fit_table(self) -> None:
        """Show as much of each series' text as its column has room for."""
        for series_id, values in store.list_series().items():
            for column in ("name", "description"):
                self._table.set(
                    str(series_id), column, self._shorten(values[column], column)
                )

    def _shorten(self, text: str, column: str) -> str:
        """Shorten text that is too long for a column, ending it in dots.

        Args:
            text: The full text.
            column: The column to fit it in.

        Returns:
            The text on one line, shortened if needed.
        """
        # Rows are one line high, so a line break would hide what follows it.
        text = " ".join(text.split())

        # The table leaves about 3 points of padding on each side of a cell.
        width = self._table.column(column, "width") - self.winfo_pixels("6p")

        if self._table_font.measure(text) <= width:
            return text

        length = bisect_right(
            range(1, len(text)),
            width,
            key=lambda end: self._table_font.measure(f"{text[:end]}…"),
        )
        return f"{text[:length].rstrip()}…"
