"""What the user can change about the app, kept in a file."""

from pathlib import Path

from pydantic import BaseModel, ValidationError

from dramatispersonae.style import Mode

# In the project folder, where Git ignores it.
PATH = Path(__file__).parents[1] / "preferences.json"


class Preferences(BaseModel):
    """Every preference, with what it is until the user changes it."""

    mode: Mode = Mode.LIGHT


def load_preferences() -> Preferences:
    """Read the preferences from their file.

    Returns:
        The preferences, or the defaults if the file is missing or broken.
    """
    try:
        return Preferences.model_validate_json(PATH.read_bytes())
    except OSError, ValidationError:
        return Preferences()


def save_preferences(preferences: Preferences) -> None:
    """Write the preferences to their file.

    Args:
        preferences: The preferences.
    """
    PATH.write_text(preferences.model_dump_json(indent=4), "utf-8")
