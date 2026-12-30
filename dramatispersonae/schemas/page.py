"""The page that manages one kind of item."""

from collections.abc import Callable, Sequence

import ttkbootstrap as ttk

from dramatispersonae.confirm import confirm_delete
from dramatispersonae.schemas.fields import Field
from dramatispersonae.schemas.form import Form
from dramatispersonae.schemas.info import Info
from dramatispersonae.schemas.table import Table
from dramatispersonae.store import Store
from dramatispersonae.style import LARGE, MEDIUM, SMALL


class Page(ttk.Frame):
    """A table, info and form for one kind of item, which a subclass names."""

    title: str
    fields: Sequence[Field]
    store: Store

    def show(self, go_home: Callable[[], None]) -> None:
        """Show the table.

        Args:
            go_home: Called by the Home button.
        """
        self._go_home = go_home
        self.configure(padding=self.winfo_pixels(LARGE))
        self._show_all()

    def _show_all(self) -> None:
        """Show every item in a table."""
        self._start(self.title, ("Home", self._go_home), ("New", self._show_new))

        table = Table(self)
        table.show(self.fields, self.store.list(), on_open=self._show_info)
        table.pack(expand=True, fill="both")

    def _show_info(self, item_id: int) -> None:
        """Show one item in full."""
        self._start(
            "",
            ("Back", self._show_all),
            ("Delete", lambda: self._delete(item_id)),
            ("Edit", lambda: self._show_edit(item_id)),
        )

        info = Info(self)
        info.show(self.fields, self.store.get(item_id))
        info.pack(expand=True, fill="both")

    def _show_new(self) -> None:
        """Show an empty form that adds an item."""

        def save(values: dict[str, str]) -> None:
            self.store.create(values)
            self._show_all()

        self._show_form("New", {}, save, self._show_all)

    def _show_edit(self, item_id: int) -> None:
        """Show a form that changes an item."""

        def go_back() -> None:
            self._show_info(item_id)

        def save(values: dict[str, str]) -> None:
            self.store.update(item_id, values)
            go_back()

        self._show_form("Edit", self.store.get(item_id), save, go_back)

    def _show_form(
        self,
        title: str,
        values: dict[str, str],
        save: Callable[[dict[str, str]], None],
        go_back: Callable[[], None],
    ) -> None:
        """Show the form."""
        self._start(title, ("Back", go_back))

        form = Form(self)
        form.show(self.fields, values, on_save=save, on_cancel=go_back)
        form.pack(anchor="w")

    def _delete(self, item_id: int) -> None:
        """Delete an item if the user confirms it, then show the rest."""
        if confirm_delete(self, self.store.get(item_id)["name"]):
            self.store.delete(item_id)
            self._show_all()

    def _start(
        self,
        title: str,
        back: tuple[str, Callable[[], None]],
        *buttons: tuple[str, Callable[[], None]],
    ) -> None:
        """Clear the page, then add its way back, title and buttons, main one last."""
        for widget in self.winfo_children():
            widget.destroy()

        bar = ttk.Frame(self)
        bar.pack(fill="x", pady=(0, MEDIUM))
        text, command = back
        ttk.Button(bar, text=f"‹  {text}", command=command, bootstyle="link").pack(
            side="left"
        )

        style = "primary"
        for text, command in reversed(buttons):
            button = ttk.Button(bar, text=text, command=command, bootstyle=style)
            button.pack(side="right", padx=(SMALL, 0))
            style = "neutral outline"

        if title:
            label = ttk.Label(self, text=title, font="TkCaptionFont")
            label.pack(anchor="w", pady=(0, MEDIUM))
