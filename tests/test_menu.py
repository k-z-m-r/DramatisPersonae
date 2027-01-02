"""Tests for the right-click menu for text."""

import pytest
import ttkbootstrap as ttk

from dramatispersonae.app import App
from tests.helpers import find


@pytest.mark.parametrize(
    ("state", "labels"),
    [
        ("normal", ["Cut", "Copy", "Paste", "Select all"]),
        ("disabled", ["Copy", "Select all"]),
    ],
)
def test_text_menu(
    app: App, monkeypatch: pytest.MonkeyPatch, state: str, labels: list[str]
) -> None:
    """Text that can't be edited has no Cut or Paste."""
    # An open menu waits for a click.
    monkeypatch.setattr(ttk.Menu, "tk_popup", lambda *_: None)

    text = ttk.Text(app, state=state)
    text.pack()
    app.update()

    text.event_generate("<<ContextMenu>>")

    (menu,) = find(app, ttk.Menu)
    assert [menu.entrycget(i, "label") for i in range(len(labels))] == labels
    assert menu.index("end") == len(labels) - 1
