"""The right-click menu for text."""

import tkinter as tk
from tkinter import ttk


def add_text_menu(window: tk.Tk) -> None:
    """Give all text in the app a right-click menu, including text added later.

    Args:
        window: The app's main window.
    """
    menu = tk.Menu(window, tearoff=False)

    def open_menu(event: tk.Event) -> None:
        """Fill the menu for the text under the mouse, and open it there."""
        text = event.widget

        if isinstance(text, tk.Text):
            has_text = text.compare("1.0", "<", "end-1c")
            has_selection = bool(text.tag_ranges("sel"))
        elif isinstance(text, ttk.Entry):
            has_text = bool(text.get())
            has_selection = text.selection_present()
        else:
            return

        text.focus_set()

        items = [("Copy", "<<Copy>>", has_selection)]
        if str(text.cget("state")) == "normal":
            items.insert(0, ("Cut", "<<Cut>>", has_selection))
            items.append(("Paste", "<<Paste>>", _can_paste(window)))
        items.append(("Select all", "<<SelectAll>>", has_text))

        menu.delete(0, "end")
        for label, action, enabled in items:
            menu.add_command(
                label=label,
                command=lambda action=action: text.event_generate(action),
                state="normal" if enabled else "disabled",
            )
        menu.tk_popup(event.x_root, event.y_root)

    # Every widget of these two kinds shares the binding.
    for kind in ("TEntry", "Text"):
        window.bind_class(kind, "<<ContextMenu>>", open_menu)


def _can_paste(window: tk.Tk) -> bool:
    """Check whether there is text on the clipboard."""
    try:
        return bool(window.clipboard_get())
    except tk.TclError:
        return False
