"""What the user can change about the app, kept in a file."""

from pathlib import Path

from pydantic import BaseModel, ValidationError

from dramatispersonae.style import Mode

# In the project folder, where Git ignores it.
PATH = Path(__file__).parents[1] / "settings.json"


class Settings(BaseModel):
    """Every setting, with what it is until the user changes it."""

    mode: Mode = Mode.LIGHT


def load_settings() -> Settings:
    """Read the settings from their file.

    Returns:
        The settings, or the defaults if the file is missing or broken.
    """
    try:
        return Settings.model_validate_json(PATH.read_bytes())
    except OSError, ValidationError:
        return Settings()


def save_settings(settings: Settings) -> None:
    """Write the settings to their file.

    Args:
        settings: The settings.
    """
    PATH.write_text(settings.model_dump_json(indent=4), "utf-8")
