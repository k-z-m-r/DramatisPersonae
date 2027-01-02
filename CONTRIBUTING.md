# Contributing to DramatisPersonae

## Workflow

Branch from `dev`, and open your pull request into `dev`. `main` only takes merges from `dev`, for releases.

Before opening it, run `make project-prek`, which lints, formats, type checks and spell checks everything. CI runs the same checks on every pull request. Also run `make python-test`, which runs the tests.

To also run the checks on each commit, install the hooks once with `uv run --group dev prek install`.

## Where things are documented

| Topic | Where |
|---|---|
| Make targets | [`docs/development.md`](docs/development.md) |
| Pinning and updating dependencies | [`docs/dependencies.md`](docs/dependencies.md) |
| Writing tests | [`docs/testing.md`](docs/testing.md) |

## Spell checking

The repository is spell checked with [Typos](https://github.com/crate-ci/typos). It only flags known misspellings, not words it doesn't recognize, so names and jargon need no special handling.

Run it with `make project-typos`. It also runs as a prek hook, so `make project-prek` checks spelling too. It reports typos but never fixes them.

If Typos flags a word that is spelled that way on purpose, allow it in `[tool.typos.default.extend-words]` in `pyproject.toml` by mapping the word to itself, as in `word = "word"`.

## Docstrings

Write docstrings in [Google style](https://google.github.io/styleguide/pyguide.html#38-comments-and-docstrings), without types. The type hints already give them.

- Always omit `Raises:` sections.
- Omit `Returns:` when the function returns `None`.

```python
def add(a: int, b: int) -> int:
    """Add two numbers.

    Args:
        a: The first number.
        b: The second number.

    Returns:
        The sum.
    """
```

## Pull requests

- Keep each pull request focused on a single change.
- Describe what changed and why.
