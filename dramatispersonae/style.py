"""The app's font, sizes and colors."""

import ttkbootstrap as ttk


def apply_style(window: ttk.App) -> None:
    """Set the look of every widget, including ones added later.

    Args:
        window: The app's main window.
    """
    ttk.Fonts.set_global_family("Segoe UI")
    for name in ("TkDefaultFont", "TkTextFont", "TkMenuFont", "TkHeadingFont"):
        ttk.Fonts.configure(name, size=11, weight="normal")
    ttk.Fonts.configure("TkCaptionFont", size=24, weight="bold")

    ttk.Theme(
        name="book",
        primary="#3c7d5a",
        success="#3c7d5a",
        info="#3b7ea1",
        warning="#e8b04a",
        danger="#b3261e",
        light={"background": "#ffffff", "foreground": "#17211c"},
    ).register()
    window.style.theme_use("book-light")

    window.style.configure("Treeview", rowheight=window.winfo_pixels("30p"))
