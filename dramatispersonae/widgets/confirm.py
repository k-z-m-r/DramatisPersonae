"""Prompts that ask before doing something."""

import tkinter as tk

from ttkbootstrap.dialogs import Messagebox


def confirm_delete(parent: tk.Misc, name: str) -> bool:
    """Ask whether to delete something, with No as the default.

    Args:
        parent: A widget in the window that asks.
        name: The name of what would be deleted.

    Returns:
        Whether the answer was Yes.
    """
    # A long name would bury the question.
    if len(name) > 100:
        name = f"{name[:100].rstrip()}…"

    answer = Messagebox.yesno(
        f"Are you sure you want to delete {name}?",
        "Delete",
        parent=parent,
        buttons=["No", "Yes"],
        default="No",
        icon="exclamation-triangle",
    )
    return answer == "Yes"
