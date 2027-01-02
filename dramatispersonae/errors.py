"""The wording of validation errors and refused duplicates."""

from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError

# Any other type of error keeps Pydantic's own wording.
MESSAGES = {
    "missing": "This is required.",
    "string_too_short": "Use at least {min_length} characters.",
    "string_too_long": "Use at most {max_length} characters.",
    "float_parsing": "Enter a number.",
    "multiple_of": "Use a multiple of {multiple_of}.",
    "value_error": "{error}",
}

# What SQLite says about a duplicate, and what to show on which field instead.
DUPLICATES = {
    "UNIQUE constraint failed: series.name": {
        "name": "Another series already has this name."
    },
    "UNIQUE constraint failed: book.name, book.author": {
        "name": "This author already has a book with this name."
    },
    "UNIQUE constraint failed: book.series_id, book.placement": {
        "placement": "Another book already has this place in the series."
    },
}


def explain(invalid: ValidationError | IntegrityError) -> dict[str, str]:
    """Put what Pydantic or the database found wrong in friendlier words.

    Args:
        invalid: What Pydantic or the database raised.

    Returns:
        A message for each field, by its name, or by "" if it is about no single field.
    """
    # The database only says which rule was broken. Any other rule keeps its wording.
    if isinstance(invalid, IntegrityError):
        refusal = str(invalid.orig)
        return DUPLICATES.get(refusal, {"": refusal})

    messages = {}
    for error in invalid.errors():
        key = str(error["loc"][0]) if error["loc"] else ""
        message = MESSAGES.get(error["type"], "{msg}")
        messages[key] = message.format(msg=error["msg"], **error.get("ctx", {}))

    return messages
