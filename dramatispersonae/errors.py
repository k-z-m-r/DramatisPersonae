"""The wording of validation errors."""

from pydantic import ValidationError

# Any other type of error keeps Pydantic's own wording.
MESSAGES = {
    "missing": "This is required.",
    "string_too_short": "Use at least {min_length} characters.",
    "string_too_long": "Use at most {max_length} characters.",
    "float_parsing": "Enter a number.",
    "multiple_of": "Use a multiple of {multiple_of}.",
    "value_error": "{error}",
}


def explain(invalid: ValidationError) -> dict[str, str]:
    """Put what Pydantic found wrong in friendlier words.

    Args:
        invalid: What Pydantic raised.

    Returns:
        A message for each field, by its name, or by "" if it is about no single field.
    """
    messages = {}
    for error in invalid.errors():
        key = str(error["loc"][0]) if error["loc"] else ""
        message = MESSAGES.get(error["type"], "{msg}")
        messages[key] = message.format(msg=error["msg"], **error.get("ctx", {}))

    return messages
