"""The app's pictures."""

import tkinter as tk
from importlib.resources import files


def load_image(name: str, height: int) -> tk.PhotoImage:
    """Load one of the app's pictures from its SVG file.

    Args:
        name: The name of the file, without its extension.
        height: How tall to make the picture, in pixels.

    Returns:
        The picture. Keep a reference to it for as long as a widget shows it.
    """
    svg = files("dramatispersonae") / "assets" / f"{name}.svg"

    return tk.PhotoImage(data=svg.read_bytes(), format=f"svg -scaletoheight {height}")
