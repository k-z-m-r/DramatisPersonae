"""Tests for the look of the app."""

import pytest

from dramatispersonae.app import App
from dramatispersonae.style import COLORS, Mode, load_image


def test_modes(app: App) -> None:
    """Each mode has its own colors, and the styles survive a switch there and back."""
    for mode in (Mode.DARK, Mode.LIGHT):
        app.style.theme_mode = mode

        assert app.style.colors.light == COLORS[mode]["light"]
        assert "Card.shadow" in str(app.style.layout("Card.TFrame"))
        assert "Bar.thumb" in str(app.style.layout("Vertical.TScrollbar"))
        assert "Row.divider" in str(app.style.layout("Treeview.Row"))


@pytest.mark.usefixtures("app")
@pytest.mark.parametrize("name", ["logo", "light", "dark"])
def test_load_image(name: str) -> None:
    """Each picture is as tall as asked."""
    assert load_image(name, 40).height() == 40
