"""Tests for the landing page."""

from dramatispersonae.app import App
from dramatispersonae.frames.landing import LandingPage
from tests.helpers import press


def test_landing(app: App) -> None:
    """Every button, and the cog, does what it was given."""
    pressed = []
    landing = LandingPage(
        app,
        {"Books": lambda: pressed.append("books")},
        lambda: pressed.append("preferences"),
    )

    press(landing, "Books")
    # The cog has no text.
    press(landing, "")

    assert pressed == ["books", "preferences"]
