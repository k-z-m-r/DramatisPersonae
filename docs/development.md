# Development

## Running the app

- `make project-run` runs the app until you close its window.
- `make project-run-dev` also restarts it whenever a Python file is saved. It keeps watching after you close the window, and the next save opens it again. Press Ctrl+C in the terminal to stop it.

## Makefile targets

The Makefile is the one place project commands live. Any command run more than once gets a target, and CI and these docs call the target instead of repeating the command. Run `make help` to list them.

Name targets `<area>-<action>`, with `-dev` on the end for the development version of another target:

| Part | Use it for | Example |
|---|---|---|
| `python-` | Acting on the code | `python-lint` |
| `project-` | Acting on the whole repository | `project-typos` |
| `-dev` | Development versions, which use uv's `dev` dependency group where applicable | `project-run-dev` |
