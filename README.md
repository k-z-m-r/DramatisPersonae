# DramatisPersonae

Track the characters, families and factions in your favorite book series, and explore how they connect in an interactive generational tree.

It is a desktop app, built with Tkinter, that keeps everything in a local SQLite file. So far it only has a landing page and an empty table of series.

## Prerequisites

- [uv](https://docs.astral.sh/uv/) 0.14, which installs Python and the dependencies.
- `make`. On Windows, `make help` needs `awk`, which Git Bash has and PowerShell doesn't. The other targets run in either.

## Running the app

Run `make project-run`. While working on the code, run `make project-run-dev` instead, which restarts the app whenever a Python file is saved.

See [`CONTRIBUTING.md`](CONTRIBUTING.md) to work on the project.
