"""The right-click menu for text."""

import tkinter as tk
from functools import partial

import ttkbootstrap as ttk


def add_text_menu(window: tk.Tk) -> None:
    """Give all text in the app a right-click menu, including text added later.

    Args:
        window: The app's main window.
    """
    menu = ttk.Menu(window, tearoff=False, font="TkMenuFont")

    def open_menu(event: tk.Event) -> None:
        """Fill the menu for the text under the mouse, and open it there."""
        text = event.widget
        text.focus_set()

        items = {"Copy": "<<Copy>>", "Select all": "<<SelectAll>>"}
        if str(text.cget("state")) == "normal":
            items = {
                "Cut": "<<Cut>>",
                "Copy": "<<Copy>>",
                "Paste": "<<Paste>>",
                "Select all": "<<SelectAll>>",
            }

        menu.delete(0, "end")
        for label, action in items.items():
            menu.add_command(label=label, command=partial(text.event_generate, action))
        menu.tk_popup(event.x_root, event.y_root)

    # Every widget of these two kinds shares the binding.
    for kind in ("TEntry", "Text"):
        window.bind_class(kind, "<<ContextMenu>>", open_menu)
