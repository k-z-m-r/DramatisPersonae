# Dependencies

Pin dependencies in `pyproject.toml` with the compatible release operator (`~=`) and a full version, for example `ruff~=0.17.2`. This allows patch updates (`>=0.17.2, <0.18`) while blocking upgrades that may break things.

The exception is `requires-python`, which stays a lower bound (`>=`). The Python version uv picks is set in `.python-version`.

Dependency groups, such as `dev`, are opt-in: `pyproject.toml` sets `default-groups = []`, so uv installs none unless a command asks for one. Make targets that need dev tools, such as the tests, linters and type checks, pass `--group dev`.

## Bumping versions

Every pin is bumped by hand. Take releases at least 7 days old, so a broken one has time to be pulled, and bump each pin together with its lock file, in the style it's pinned in.

uv keeps to the 7 days itself: `exclude-newer = "7 days"` in `pyproject.toml` stops it locking, or listing as out of date, anything newer. A pin on a newer release fails to lock until that release is 7 days old.

### Python packages

Pinned with `~=` in `pyproject.toml`, and locked in `uv.lock`.

- See what's out of date: `uv tree --outdated --all-groups --depth 1`.
- Within a pin's range, such as `ruff~=0.17.2` to 0.17.8: `uv lock --upgrade-package ruff`.
- Every package within its range, including the ones pulled in by others: `uv lock --upgrade`.
- Past it: raise the pin, such as to `ruff~=0.18.0`, then `uv lock`. Keep the raised pin only if the checks below pass.
- Check: `make project-prek` and `make python-test`.

### GitHub Actions

Pinned by commit, with the version in a comment, such as `actions/checkout@3d3c… # v7.0.1`.

- See what's out of date: `gh release view --repo <owner>/<action>`.
- Bump: the release's commit, from `gh api repos/<owner>/<action>/commits/<tag> --jq .sha`, with its version in the comment, in every step that uses the action.
- Check: `make project-zizmor`.

### prek hooks

Pinned by commit, with the version in a `# frozen:` comment, in `.pre-commit-config.yaml`.

- Bump: `uv run --group dev prek update --freeze --cooldown-days 7`.
- Check: `make project-prek`.

### Python and uv

- Python's version is in `.python-version` and in `requires-python` in `pyproject.toml`. Change both in the same pull request.
- uv's is in `required-version` in `pyproject.toml`, which the workflows' setup-uv step also reads.
