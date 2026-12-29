# Development

## Layout

The app is one Python package, `dramatis_personae/`, with its tests in `tests/`. Neither exists yet: the tooling is set up for those two names.

## Makefile targets

The Makefile is the one place project commands live. Any command run more than once gets a target, and CI and these docs call the target instead of repeating the command. Run `make help` to list them.

Name targets `<area>-<action>`: `python-` targets act on the code, such as `python-lint`, and `project-` targets on the whole repository, such as `project-typos`.

## Pre-commit hooks

`make project-prek` runs every hook in `.pre-commit-config.yaml` on every file, as CI does. To also run them on each commit, install them once with `uv run --group dev prek install`.
