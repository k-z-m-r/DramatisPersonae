"""The app's pictures, fonts, sizes and colors."""

import tkinter as tk
from enum import StrEnum
from importlib.resources import files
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
BACKDROP, TITLE, ERROR = "@light", "success", "warning"

# The colors of each mode that ttkbootstrap shouldn't work out by itself.
COLORS = {
    Mode.LIGHT: {"light": "#e9eee8", "bar": "#c5d0c8", "bar_hover": "#9fb0a3"},
    Mode.DARK: {
        "light": "#141a17",
        "success": "#a9c7b6",
        "warning": "#e08a80",
        "primary": "#2f5a45",
        "danger": "#7d3531",
        "inputbg": "#1f2823",
        "selectbg": "#46524b",
        "selectfg": "#ffffff",
        "bar": "#46524b",
        "bar_hover": "#6a7a70",
    },
}

# How far the shadow of a card reaches.
SHADOW = "9p"

# Titles have a font of their own, and everything else shares one.
FAMILY, TITLE_FAMILY = "Segoe UI", "Palatino Linotype"

# Tk has a font for each of these, which `apply_style` gives our sizes.
TITLE_FONT, LABEL_FONT = "TkCaptionFont", "TkHeadingFont"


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


def apply_style(window: ttk.App, mode: Mode) -> None:
    """Set the look of every widget, including ones added later.

    Args:
        window: The app's main window.
        mode: The mode to start in.
    """
    ttk.Fonts.set_global_family(FAMILY)

    for name in ("TkDefaultFont", "TkTextFont", "TkMenuFont"):
        ttk.Fonts.configure(name, size=11)

    ttk.Fonts.configure(LABEL_FONT, family=f"{FAMILY} Semibold", size=10)
    ttk.Fonts.configure(TITLE_FONT, family=TITLE_FAMILY, size=30, weight="bold")

    # The rest of each palette is worked out from these colors.
    theme = ttk.Theme(
        name="book",
        primary="#3c7d5a",
        success="#3c7d5a",
        info="#3b7ea1",
        warning="#8f1e18",
        danger="#b3261e",
        light={"background": "#ffffff", "foreground": "#17211c"},
        dark={"background": "#1f2823", "foreground": "#e3e9e5"},
    )

    # There is one definition for each mode.
    for definition in theme.to_definitions():
        for name, color in COLORS[definition.mode].items():
            definition.colors.set(name, color)

        window.style.register_theme(definition)

    window.style.theme_use(f"book-{mode}")

    # Flat buttons with room around the text. Unlike the styles below, this one stays
    # after a switch.
    window.style.configure(
        "TButton",
        font=LABEL_FONT,
        relief="flat",
        padding=(MEDIUM, "5p"),
    )

    # Each theme has its own styles, so set ours again after every switch.
    for restyle in (_style_tables, _style_cards, _style_scrollbars):
        window.style.on_theme_change(restyle)


def _style_cards(style: ttk.Style) -> None:
    """Give cards a soft shadow, and take the borders off what is on them.

    Args:
        style: The app's style, in the new theme.
    """
    # Tk can't draw shadows, so this is a picture of one. Tk keeps its edges as they are
    # and repeats the middle to fill the card.
    edge = style.master.winfo_pixels(SHADOW)
    size = 512
    backdrop = style.colors.light

    # First comes a darker shape, just below where the card goes, which is then blurred.
    picture = Image.new("RGB", (size, size), backdrop)
    picture.paste(backdrop[650], (edge, edge + 2, size - edge, size - edge + 2))
    picture = picture.filter(ImageFilter.GaussianBlur(edge / 3))

    # The card itself goes on top, and stays sharp.
    picture.paste(style.colors.bg, (edge, edge, size - edge, size - edge))

    # Tk needs the picture as a file, so make one in memory.
    data = BytesIO()
    picture.save(data, "png")
    style.tk.call("image", "create", "photo", "shadow", "-data", data.getvalue())

    ttk.image_element(style, "Card.shadow", default="shadow", border=2 * edge)
    ttk.layout(style, "Card.TFrame", ttk.El("Card.shadow", sticky="nswe"))

    # Without a border of its own, a table ends at the edge of its card.
    ttk.layout(style, "Treeview", ttk.El("Treeview.treearea", sticky="nswe"))

    # This is the border that ttkbootstrap puts around text with a scrollbar.
    ttk.layout(style, "Highlight.TFrame", [])


def _style_scrollbars(style: ttk.Style) -> None:
    """Make scrollbars slim and pale, and hide them when everything fits.

    Args:
        style: The app's style, in the new theme.
    """
    # The bar is a picture, which Tk repeats to make it longer but never makes shorter.
    assets, size = ttk.Assets(style), (6, 32)
    hover = assets.rect(style.colors.get("bar_hover"), size)

    # Tk disables a scrollbar when there is nothing to scroll.
    ttk.image_element(
        style,
        "Bar.thumb",
        default=assets.rect(style.colors.get("bar"), size),
        states={
            "disabled": assets.rect(style.colors.bg, size),
            "active": hover,
            "pressed": hover,
        },
    )

    # Without arrows, only the bar is left.
    thumb = ttk.El("Bar.thumb", sticky="nswe")
    trough = ttk.El("Vertical.Scrollbar.trough", sticky="ns", children=[thumb])
    ttk.layout(style, "Vertical.TScrollbar", trough)


def _style_tables(style: ttk.Style) -> None:
    """Give tables taller rows with a line between them.

    Args:
        style: The app's style, in the new theme.
    """
    style.configure("Treeview", rowheight="30p")

    # The space beside the text is the same for both, so that they line up.
    style.configure("Treeview.Cell", padding=(SMALL, 0))
    style.configure(
        "Treeview.Heading",
        font=(f"{FAMILY} Semibold", 11),
        background=style.colors.light,
        borderwidth=0,
        padding=(SMALL, "5p"),
    )

    # Treeview has no option for lines between rows, so draw one under each. Tk repeats
    # the image to fill the row, which is slow if the image is narrow. Its height rounds
    # up to one pixel on every display.
    line = ttk.Assets(style).rect(style.colors.border, (1000, 0.1))
    ttk.image_element(style, "Row.divider", default=line)

    row = ttk.El("Treeitem.row", sticky="nswe")
    divider = ttk.El("Row.divider", side="bottom", sticky="we")
    ttk.layout(style, "Treeview.Row", [row, divider])
