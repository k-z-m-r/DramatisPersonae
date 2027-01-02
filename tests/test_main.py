"""Tests for the app's entry point."""

import pytest

from dramatispersonae.app import App
from dramatispersonae.main import main


def test_main(monkeypatch: pytest.MonkeyPatch) -> None:
    """The app opens, and runs until its window is closed."""
    # Close the window before it is ever shown.
    monkeypatch.setattr(App, "mainloop", App.destroy)

    main()
