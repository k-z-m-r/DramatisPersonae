"""The wording of validation errors."""

from pydantic_core import ErrorDetails

# Any other type of error keeps Pydantic's own wording.
MESSAGES = {
    "missing": "This is required.",
    "string_too_short": "Use at least {min_length} characters.",
    "string_too_long": "Use at most {max_length} characters.",
    "value_error": "{error}",
}


def explain(error: ErrorDetails) -> str:
    """Put one of Pydantic's errors in friendlier words.

    Args:
        error: The error.

    Returns:
        The message to show.
    """
    message = MESSAGES.get(error["type"], "{msg}")
    return message.format(msg=error["msg"], **error.get("ctx", {}))
