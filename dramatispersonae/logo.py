"""The app's logo."""

import tkinter as tk
from importlib.resources import files


def load_logo(size: int) -> tk.PhotoImage:
    """Load the logo from its SVG file.

    Args:
        size: The width and height, in pixels.

    Returns:
        The logo. Keep a reference to it for as long as a widget shows it.
    """
    logo = files("dramatispersonae") / "assets" / "logo.svg"

    return tk.PhotoImage(data=logo.read_bytes(), format=f"svg -scaletoheight {size}")
