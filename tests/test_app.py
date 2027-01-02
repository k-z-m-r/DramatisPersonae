"""Tests for the main window."""

import pytest

from dramatispersonae.app import App
from dramatispersonae.frames import preferences
from dramatispersonae.style import Mode
from tests.helpers import press, read_labels


@pytest.mark.parametrize("title", ["Series", "Books", "Characters"])
def test_pages(app: App, title: str) -> None:
    """Each button on the landing page opens its page, and Home goes back."""
    press(app, title)
    assert title in read_labels(app)

    press(app, "Home")
    assert "DramatisPersonae" in read_labels(app)


def test_saved_mode() -> None:
    """The app starts in the mode that was saved."""
    preferences.PATH.write_text('{"mode": "dark"}', "utf-8")

    # This window closes before it is ever shown.
    app = App()
    mode = app.style.theme_mode
    app.destroy()

    assert mode == Mode.DARK
