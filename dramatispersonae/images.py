"""The app's pictures."""

import tkinter as tk
from importlib.resources import files

from dramatispersonae.style import Mode


def load_logo(size: int) -> tk.PhotoImage:
    """Load the logo from its SVG file.

    Args:
        size: The width and height, in pixels.

    Returns:
        The logo. Keep a reference to it for as long as a widget shows it.
    """
    logo = files("dramatispersonae") / "assets" / "logo.svg"

    return tk.PhotoImage(data=logo.read_bytes(), format=f"svg -scaletoheight {size}")


def load_preview(mode: Mode, height: int) -> tk.PhotoImage:
    """Load the small picture of the app in one mode.

    Args:
        mode: The mode, which is also the name of its SVG file.
        height: How tall to make the picture, in pixels.

    Returns:
        The picture. Keep a reference to it for as long as a widget shows it.
    """
    svg = files("dramatispersonae") / "assets" / f"{mode}.svg"

    return tk.PhotoImage(data=svg.read_bytes(), format=f"svg -scaletoheight {height}")
