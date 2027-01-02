"""The right-click menu for text."""

import tkinter as tk
from functools import partial

import ttkbootstrap as ttk


def add_text_menu(window: tk.Tk) -> None:
    """Give all text in the app a right-click menu, including text added later.

    Args:
        window: The app's main window.
    """
    menu = ttk.Menu(window, font="TkMenuFont")

    # Every widget of these two kinds shares the binding.
    for kind in ("TEntry", "Text"):
        window.bind_class(kind, "<<ContextMenu>>", partial(_open_menu, menu))


def _open_menu(menu: ttk.Menu, event: tk.Event) -> None:
    """Fill the menu for the text under the mouse, and open it there.

    Args:
        menu: The menu.
        event: The right click.
    """
    text = event.widget

    # A right click doesn't move the focus by itself.
    text.focus_set()

    # A field that can only be read has nothing to cut, and can't be pasted into.
    editable = str(text.cget("state")) == "normal"

    menu.delete(0, "end")
    for label, action, edits in (
        ("Cut", "<<Cut>>", True),
        ("Copy", "<<Copy>>", False),
        ("Paste", "<<Paste>>", True),
        ("Select all", "<<SelectAll>>", False),
    ):
        if editable or not edits:
            send = partial(text.event_generate, action)
            menu.add_command(label=label, command=send)

    menu.tk_popup(event.x_root, event.y_root)
