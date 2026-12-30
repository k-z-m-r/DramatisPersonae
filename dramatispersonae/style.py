"""The app's font, sizes and colors."""

import ttkbootstrap as ttk

# Spacing is in points, so it grows with the display's scaling.
SMALL, MEDIUM, LARGE = "6p", "12p", "24p"

# Tk has a font for each of these, which `_set_fonts` gives our sizes.
TITLE_FONT, LABEL_FONT = "TkCaptionFont", "TkHeadingFont"


def apply_style(window: ttk.App) -> None:
    """Set the look of every widget, including ones added later.

    Args:
        window: The app's main window.
    """
    _set_fonts()
    _set_theme(window)
    _style_tables(window)


def _set_fonts() -> None:
    """Use one font everywhere, in three sizes."""
    ttk.Fonts.set_global_family("Segoe UI")
    for name in ("TkDefaultFont", "TkTextFont", "TkMenuFont"):
        ttk.Fonts.configure(name, size=11)
    ttk.Fonts.configure(LABEL_FONT, size=10, weight="normal")
    ttk.Fonts.configure(TITLE_FONT, size=24, weight="bold")


def _set_theme(window: ttk.App) -> None:
    """Set the colors.

    Args:
        window: The app's main window.
    """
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


def _style_tables(window: ttk.App) -> None:
    """Give tables taller rows with a line between them.

    Args:
        window: The app's main window.
    """
    window.style.configure("Treeview", rowheight=window.winfo_pixels("30p"))

    # Treeview has no option for lines between rows, so draw one under each. Tk repeats
    # the image to fill the row, which is slow if the image is narrow.
    color = window.style.colors.border
    window.tk.call("image", "create", "photo", "divider")
    window.tk.call("divider", "put", color, "-to", 0, 0, 1000, 1)
    window.style.element_create("Row.divider", "image", "divider")
    window.style.layout(
        "Treeview.Row",
        [
            ("Treeitem.row", {"sticky": "nswe"}),
            ("Row.divider", {"side": "bottom", "sticky": "we"}),
        ],
    )
