"""The app's font, sizes and colors."""

from io import BytesIO

import ttkbootstrap as ttk
from PIL import Image, ImageFilter

# Spacing is in points, so it grows with the display's scaling.
SMALL, MEDIUM, LARGE = "6p", "12p", "24p"

# The page behind the cards. Widgets on it name it in their `bootstyle`.
PAGE = "@#e9eee8"

# How far the shadow of a card reaches.
SHADOW = "9p"

# Titles have a font of their own, and everything else shares one.
FONT, TITLE_FAMILY = "Segoe UI", "Palatino Linotype"

# Tk has a font for each of these, which `apply_style` gives our sizes.
TITLE_FONT, LABEL_FONT = "TkCaptionFont", "TkHeadingFont"


def apply_style(window: ttk.App) -> None:
    """Set the look of every widget, including ones added later.

    Args:
        window: The app's main window.
    """
    ttk.Fonts.set_global_family(FONT)
    for name in ("TkDefaultFont", "TkTextFont", "TkMenuFont"):
        ttk.Fonts.configure(name, size=11)
    ttk.Fonts.configure(LABEL_FONT, family=f"{FONT} Semibold", size=10)
    ttk.Fonts.configure(TITLE_FONT, family=TITLE_FAMILY, size=30, weight="bold")

    # The rest of the palette is worked out from these colors.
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

    _style_tables(window)
    _style_cards(window)
    _style_scrollbars(window)


def _style_cards(window: ttk.App) -> None:
    """Give cards a soft shadow, and take the borders off what is on them.

    Args:
        window: The app's main window.
    """
    # Tk can't draw shadows, so this is a picture of one. Tk keeps its edges as they are
    # and repeats the middle to fill the card.
    edge = window.winfo_pixels(SHADOW)
    size = 512
    picture = Image.new("RGB", (size, size), PAGE[1:])
    picture.paste("#9fb0a3", (edge, edge + 2, size - edge, size - edge + 2))
    picture = picture.filter(ImageFilter.GaussianBlur(edge / 3))
    picture.paste(window.style.colors.bg, (edge, edge, size - edge, size - edge))

    data = BytesIO()
    picture.save(data, "png")
    window.tk.call("image", "create", "photo", "shadow", "-data", data.getvalue())
    window.style.element_create("Card.shadow", "image", "shadow", border=2 * edge)
    window.style.layout("Card.TFrame", [("Card.shadow", {"sticky": "nswe"})])

    # ttkbootstrap ignores a style of ours until it has an option.
    window.style.configure("Card.TFrame", background=window.style.colors.bg)

    window.style.layout("Treeview", [("Treeview.treearea", {"sticky": "nswe"})])
    window.style.layout("Highlight.TFrame", [])


def _style_scrollbars(window: ttk.App) -> None:
    """Make scrollbars slim and pale, and hide them when everything fits.

    Args:
        window: The app's main window.
    """
    # The bar is a picture, which Tk repeats to make it longer but never makes shorter.
    width, height = window.winfo_pixels("4.5p"), window.winfo_pixels(LARGE)
    for name, color in (
        ("bar", "#c5d0c8"),
        ("bar-hover", "#9fb0a3"),
        ("bar-hidden", window.style.colors.bg),
    ):
        window.tk.call("image", "create", "photo", name)
        window.tk.call(name, "put", color, "-to", 0, 0, width, height)

    # Tk disables a scrollbar when there is nothing to scroll.
    window.style.element_create(
        "Bar.thumb",
        "image",
        "bar",
        ("disabled", "bar-hidden"),
        ("active", "bar-hover"),
        ("pressed", "bar-hover"),
    )
    window.style.layout(
        "Vertical.TScrollbar",
        [
            (
                "Vertical.Scrollbar.trough",
                {"sticky": "ns", "children": [("Bar.thumb", {"sticky": "nswe"})]},
            )
        ],
    )


def _style_tables(window: ttk.App) -> None:
    """Give tables taller rows with a line between them.

    Args:
        window: The app's main window.
    """
    window.style.configure("Treeview", rowheight=window.winfo_pixels("30p"))

    # The space beside the text. It is the same for both, so that they line up.
    side = window.winfo_pixels(SMALL)
    window.style.configure("Treeview.Cell", padding=(side, 0))
    window.style.configure(
        "Treeview.Heading",
        font=(f"{FONT} Semibold", 11),
        background=PAGE[1:],
        borderwidth=0,
        padding=(side, window.winfo_pixels("5p")),
    )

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
