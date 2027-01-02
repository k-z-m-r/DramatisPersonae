"""Tests for the preferences and their page."""

import pytest
import ttkbootstrap as ttk

from dramatispersonae.app import App
from dramatispersonae.frames import preferences
from dramatispersonae.frames.preferences import Preferences, load_preferences
from dramatispersonae.style import Mode
from tests.helpers import find, press


def test_switch(app: App) -> None:
    """Picking dark mode switches to it, and remembers it."""
    # The cog on the landing page has no text.
    press(app, "")
    _, dark = find(app, ttk.Radiobutton)

    dark.invoke()

    assert app.style.theme_mode == Mode.DARK
    assert load_preferences().mode == Mode.DARK


@pytest.mark.parametrize("text", [None, "", '{"mode": "blue"}'])
def test_load_preferences_defaults(text: str | None) -> None:
    """A file that is missing or broken gives the defaults."""
    if text is not None:
        preferences.PATH.write_text(text, "utf-8")

    assert load_preferences() == Preferences()
