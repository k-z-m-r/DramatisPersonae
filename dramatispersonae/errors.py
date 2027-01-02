"""The wording of validation and database errors."""

import re

from pydantic import ValidationError
from sqlalchemy.exc import DBAPIError

# Any other type of error keeps Pydantic's own wording.
MESSAGES = {
    "missing": "This is required.",
    "string_too_short": "Use at least {min_length} characters.",
    "string_too_long": "Use at most {max_length} characters.",
    "float_parsing": "Enter a number.",
    "multiple_of": "Use a multiple of {multiple_of}.",
    "value_error": "{error}",
}


def explain(invalid: ValidationError | DBAPIError) -> dict[str, str]:
    """Put what Pydantic or the database found wrong in friendlier words.

    Args:
        invalid: What Pydantic or the database raised.

    Returns:
        A message for each field, by its name, or by "" if it is about no single field.
    """
    if isinstance(invalid, DBAPIError):
        problem = str(invalid.orig)

        # Anything but a duplicate keeps the database's own wording.
        if not problem.startswith("UNIQUE"):
            return {"": problem}

        # SQLite only names the columns, such as "book.name, book.author".
        columns = re.findall(r"(\w+)\.(\w+)", problem)
        table, key = columns[0]
        names = " and ".join(column.removesuffix("_id") for _, column in columns)
        return {key: f"Another {table} already has this {names}."}

    messages = {}
    for error in invalid.errors():
        key = str(error["loc"][0]) if error["loc"] else ""
        message = MESSAGES.get(error["type"], "{msg}")
        messages[key] = message.format(msg=error["msg"], **error.get("ctx", {}))

    return messages
