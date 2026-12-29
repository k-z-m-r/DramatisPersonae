"""Prompts that ask before doing something."""

import tkinter as tk
from tkinter import messagebox


def confirm_delete(parent: tk.Misc, name: str) -> bool:
    """Ask whether to delete something, with No as the default.

    Args:
        parent: A widget in the window that asks.
        name: The name of what would be deleted.

    Returns:
        Whether the answer was Yes.
    """
    if len(name) > 100:
        name = f"{name[:100].rstrip()}…"

    return messagebox.askyesno(
        "Delete",
        f"Are you sure you want to delete {name}?",
        default="no",
        icon="warning",
        parent=parent,
    )
