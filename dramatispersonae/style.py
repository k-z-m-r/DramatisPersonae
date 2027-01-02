"""The app's font, sizes and colors."""

from enum import StrEnum
from functools import partial
from io import BytesIO

import ttkbootstrap as ttk
from PIL import Image, ImageFilter


class Mode(StrEnum):
    """The ways the whole app can look."""

    LIGHT = "light"
    DARK = "dark"


# Spacing is in points, so it grows with the display's scaling.
SMALL, MEDIUM, LARGE = "6p", "12p", "24p"

# What widgets put in their `bootstyle` for the page behind the cards, titles and
# errors. ttkbootstrap has these names in every theme, and `COLORS` gives them ours.
PAGE, TITLE, ERROR = "@light", "success", "warning"

# The colors of each mode that ttkbootstrap shouldn't work out by itself.
COLORS = {
    Mode.LIGHT: {"light": "#e9eee8", "success": "#306448", "warning": "#8f1e18"},
    Mode.DARK: {
        "light": "#141a17",
        "success": "#a9c7b6",
        "warning": "#e08a80",
        "primary": "#2f5a45",
        "danger": "#7d3531",
        "inputbg": "#1f2823",
        "selectbg": "#46524b",
        "selectfg": "#ffffff",
    },
}

# The color of scrollbars, and the one they turn under the mouse.
BARS = {Mode.LIGHT: ("#c5d0c8", "#9fb0a3"), Mode.DARK: ("#46524b", "#6a7a70")}

# How far the shadow of a card reaches.
SHADOW = "9p"

# Titles have a font of their own, and everything else shares one.
FONT, TITLE_FAMILY = "Segoe UI", "Palatino Linotype"

# Tk has a font for each of these, which `apply_style` gives our sizes.
TITLE_FONT, LABEL_FONT = "TkCaptionFont", "TkHeadingFont"


def apply_style(window: ttk.App, mode: Mode) -> None:
    """Set the look of every widget, including ones added later.

    Args:
        window: The app's main window.
        mode: The mode to start in.
    """
    ttk.Fonts.set_global_family(FONT)
    for name in ("TkDefaultFont", "TkTextFont", "TkMenuFont"):
        ttk.Fonts.configure(name, size=11)
    ttk.Fonts.configure(LABEL_FONT, family=f"{FONT} Semibold", size=10)
    ttk.Fonts.configure(TITLE_FONT, family=TITLE_FAMILY, size=30, weight="bold")

    # The rest of each palette is worked out from these colors.
    theme = ttk.Theme(
        name="book",
        primary="#3c7d5a",
        success="#3c7d5a",
        info="#3b7ea1",
        warning="#e8b04a",
        danger="#b3261e",
        light={"background": "#ffffff", "foreground": "#17211c"},
        dark={"background": "#1f2823", "foreground": "#e3e9e5"},
    )
    for definition in theme.to_definitions():
        for name, color in COLORS[Mode(definition.mode)].items():
            definition.colors.set(name, color)
        window.style.register_theme(definition)

    # Flat buttons with room around the text. Unlike the styles below, this one stays
    # after a switch.
    window.style.configure(
        "TButton",
        font=LABEL_FONT,
        relief="flat",
        padding=(window.winfo_pixels(MEDIUM), window.winfo_pixels("5p")),
    )

    # Each theme has its own styles, so set ours again after every switch.
    for restyle in (_style_tables, _style_cards, _style_scrollbars):
        window.style.on_theme_change(partial(restyle, window), call_now=False)

    window.style.theme_use(f"book-{mode}")


def _style_cards(window: ttk.App, style: ttk.Style) -> None:
    """Give cards a soft shadow, and take the borders off what is on them.

    Args:
        window: The app's main window.
        style: Its style, in the new theme.
    """
    # Tk can't draw shadows, so this is a picture of one. Tk keeps its edges as they are
    # and repeats the middle to fill the card.
    edge = window.winfo_pixels(SHADOW)
    size = 512
    page = style.colors.light
    picture = Image.new("RGB", (size, size), page)
    picture.paste(page[650], (edge, edge + 2, size - edge, size - edge + 2))
    picture = picture.filter(ImageFilter.GaussianBlur(edge / 3))
    picture.paste(style.colors.bg, (edge, edge, size - edge, size - edge))

    data = BytesIO()
    picture.save(data, "png")
    window.tk.call("image", "create", "photo", "shadow", "-data", data.getvalue())
    if "Card.shadow" not in style.element_names():
        style.element_create("Card.shadow", "image", "shadow", border=2 * edge)
    style.layout("Card.TFrame", [("Card.shadow", {"sticky": "nswe"})])

    # ttkbootstrap ignores a style of ours until it has an option.
    style.configure("Card.TFrame", background=style.colors.bg)

    style.layout("Treeview", [("Treeview.treearea", {"sticky": "nswe"})])
    style.layout("Highlight.TFrame", [])


def _style_scrollbars(window: ttk.App, style: ttk.Style) -> None:
    """Make scrollbars slim and pale, and hide them when everything fits.

    Args:
        window: The app's main window.
        style: Its style, in the new theme.
    """
    # The bar is a picture, which Tk repeats to make it longer but never makes shorter.
    width, height = window.winfo_pixels("4.5p"), window.winfo_pixels(LARGE)
    bar, hover = BARS[Mode(style.theme_mode)]
    for name, color in (
        ("bar", bar),
        ("bar-hover", hover),
        ("bar-hidden", style.colors.bg),
    ):
        window.tk.call("image", "create", "photo", name)
        window.tk.call(name, "put", color, "-to", 0, 0, width, height)

    # Tk disables a scrollbar when there is nothing to scroll.
    if "Bar.thumb" not in style.element_names():
        style.element_create(
            "Bar.thumb",
            "image",
            "bar",
            ("disabled", "bar-hidden"),
            ("active", "bar-hover"),
            ("pressed", "bar-hover"),
        )
    style.layout(
        "Vertical.TScrollbar",
        [
            (
                "Vertical.Scrollbar.trough",
                {"sticky": "ns", "children": [("Bar.thumb", {"sticky": "nswe"})]},
            )
        ],
    )


def _style_tables(window: ttk.App, style: ttk.Style) -> None:
    """Give tables taller rows with a line between them.

    Args:
        window: The app's main window.
        style: Its style, in the new theme.
    """
    style.configure("Treeview", rowheight=window.winfo_pixels("30p"))

    # The space beside the text. It is the same for both, so that they line up.
    side = window.winfo_pixels(SMALL)
    style.configure("Treeview.Cell", padding=(side, 0))
    style.configure(
        "Treeview.Heading",
        font=(f"{FONT} Semibold", 11),
        background=style.colors.light,
        borderwidth=0,
        padding=(side, window.winfo_pixels("5p")),
    )

    # Treeview has no option for lines between rows, so draw one under each. Tk repeats
    # the image to fill the row, which is slow if the image is narrow.
    window.tk.call("image", "create", "photo", "divider")
    window.tk.call("divider", "put", style.colors.border, "-to", 0, 0, 1000, 1)
    if "Row.divider" not in style.element_names():
        style.element_create("Row.divider", "image", "divider")
    style.layout(
        "Treeview.Row",
        [
            ("Treeitem.row", {"sticky": "nswe"}),
            ("Row.divider", {"side": "bottom", "sticky": "we"}),
        ],
    )
