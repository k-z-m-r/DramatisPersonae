# Logging

- In each module that logs, put `logger = logging.getLogger(__name__)` after the imports, so every line names the module it came from.
- Pass values as arguments, as in `logger.info("Deleted %s", name)`, not with an f-string.
- Put the context in the message, such as the character and series, so the line makes sense on its own.
- Use the level that fits:
  - `DEBUG` for detail while investigating.
  - `INFO` for what the app did, once per event, such as a character added.
  - `WARNING` when something failed or is misconfigured but the app carried on.
  - `ERROR` for a failure someone should look at, with `logger.exception` when there's a traceback.
- Don't log people's own mistakes, such as a form field left empty: the form already says what was wrong.

`print` is not allowed: Ruff's `T201` flags it.
