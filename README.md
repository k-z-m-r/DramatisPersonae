# DramatisPersonae

Track the characters, families and factions in your favorite book series, and explore how they connect in an interactive generational tree.

It is a desktop app, built with Tkinter, that will keep everything in a local SQLite file. So far you can add, view, edit and delete series, books and characters, but nothing is saved yet: they are gone when the app closes or restarts.

The cog on the first page opens the settings, where you can turn on dark mode. Your choice is kept in `preferences.json`, in the project folder.

## Prerequisites

- [uv](https://docs.astral.sh/uv/) 0.14, which installs Python and the dependencies.
- `make`. On Windows, `make help` needs `awk`, which Git Bash has and PowerShell doesn't. The other targets run in either.

## Running the app

Run `make project-run`. While working on the code, run `make project-run-dev` instead, which restarts the app whenever a Python file is saved.

See [`CONTRIBUTING.md`](CONTRIBUTING.md) to work on the project.
