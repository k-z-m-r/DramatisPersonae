# Contributing to DramatisPersonae

## Workflow

Branch from `dev`, and open your pull request into `dev`. `main` only takes merges from `dev`, for releases.

Before opening it, run `make project-prek`, which lints, formats, type checks and spell checks everything. CI runs the same checks on every pull request.

Run `make help` to list the project's commands. To also run the checks on each commit, install the hooks once with `uv run --group dev prek install`.

How dependencies are pinned and updated is in [`docs/dependencies.md`](docs/dependencies.md).

## Spell checking

The repository is spell checked with [Typos](https://github.com/crate-ci/typos). It only flags known misspellings, not words it doesn't recognize, so names and jargon need no special handling.

Run it with `make project-typos`. It also runs as a prek hook, so `make project-prek` checks spelling too. It reports typos but never fixes them.

If Typos flags a word that is spelled that way on purpose, allow it in `[tool.typos.default.extend-words]` in `pyproject.toml` by mapping the word to itself, as in `word = "word"`.

## Pull requests

- Keep each pull request focused on a single change.
- Describe what changed and why.
