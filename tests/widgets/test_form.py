"""Tests for the form for entering values."""

from typing import Any, Self

import pytest
from pydantic import BaseModel, Field, model_validator

from dramatispersonae.app import App
from dramatispersonae.widgets.boxes import LineBox
from dramatispersonae.widgets.form import Form
from tests.helpers import find, press, read_labels


class Dummy(BaseModel):
    """A model with a required field, and a rule about both fields."""

    name: str = Field(title="Name", description="A name.", max_length=9)
    other: str = Field(default="", title="Other", max_length=9)

    @model_validator(mode="after")
    def _check_names(self) -> Self:
        """Refuse two names that are the same.

        Returns:
            The model.
        """
        if self.name == self.other:
            raise ValueError("Use two names.")

        return self


@pytest.fixture
def calls() -> list[Any]:
    """Collect what the form calls.

    Returns:
        What was saved, and "close" each time the form closes.
    """
    return []


@pytest.fixture
def form(app: App, calls: list[Any]) -> Form:
    """Show an empty form.

    Args:
        app: The app.
        calls: Collects what the form calls.

    Returns:
        The form.
    """

    def save(entered: dict[str, Any]) -> None:
        Dummy.model_validate(entered)
        calls.append(entered)

    form = Form(app, Dummy, {}, {}, save, lambda: calls.append("close"))
    form.pack()

    return form


def test_captions(form: Form) -> None:
    """A required field has a star."""
    assert read_labels(form) == ["Name", "*", "Other"]


def test_save(form: Form, calls: list[Any]) -> None:
    """Save hands over what was filled in, then closes the form."""
    find(form, LineBox)[0].insert(0, "Paul")

    press(form, "Save")

    assert calls == [{"name": "Paul"}, "close"]


def test_cancel(form: Form, calls: list[Any]) -> None:
    """Cancel closes the form without saving."""
    press(form, "Cancel")

    assert calls == ["close"]


@pytest.mark.parametrize(
    ("names", "errors"),
    [
        (("", ""), ["This is required.", "Check the fields above."]),
        (("Paul", "Paul"), ["Use two names."]),  # About no single field.
    ],
)
def test_save_refused(
    form: Form, calls: list[Any], names: tuple[str, str], errors: list[str]
) -> None:
    """A refused form stays open, and says why."""
    captions = read_labels(form)

    for box, name in zip(find(form, LineBox), names, strict=True):
        box.insert(0, name)

    press(form, "Save")

    # The captions are still there, and the rest are errors.
    assert [label for label in read_labels(form) if label not in captions] == errors
    assert calls == []


def test_check(form: Form) -> None:
    """Leaving a box checks it, and clears its error once it is right."""
    name = find(form, LineBox)[0]

    name.event_generate("<FocusOut>")
    assert "This is required." in read_labels(form)

    name.insert(0, "Paul")
    name.event_generate("<FocusOut>")
    assert "This is required." not in read_labels(form)
