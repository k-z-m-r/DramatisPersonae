# Contributing to DramatisPersonae

## Workflow

Branch from `dev`, and open your pull request into `dev`. `main` only takes merges from `dev`, for releases.

Before opening it, run `make project-prek`, which lints, formats, type checks and spell checks everything, and `make python-test`. CI runs the same checks on every pull request.

The [README](README.md#docs) lists where each topic is documented.

## Spell checking

The repository is spell checked with [Typos](https://github.com/crate-ci/typos). It only flags known misspellings, not words it doesn't recognize, so names and jargon need no special handling.

Run it with `make project-typos`. It also runs as a prek hook, so `make project-prek` checks spelling too. It reports typos but never fixes them.

If Typos flags a word that is spelled that way on purpose, allow it in `[tool.typos.default.extend-words]` in `pyproject.toml` by mapping the word to itself, as in `word = "word"`.

## Docstrings

Write docstrings in [Google style](https://google.github.io/styleguide/pyguide.html#38-comments-and-docstrings), without types. The type hints already give them.

- Always omit `Raises:` sections.
- Omit `Returns:` when the function returns `None`.

```python
def full_name(first: str, last: str) -> str:
    """Join a character's names.

    Args:
        first: The character's first name.
        last: The character's last name.

    Returns:
        The full name.
    """
```

## Pull requests

- Keep each pull request focused on a single change.
- Describe what changed and why.
