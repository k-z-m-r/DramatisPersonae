# Development

## Makefile targets

The Makefile is the one place project commands live. Any command run more than once gets a target, and CI and these docs call the target instead of repeating the command. Run `make help` to list them.

Name targets `<area>-<action>`: `python-` targets act on the code, such as `python-lint`, and `project-` targets on the whole repository, such as `project-typos`.

End a target's name in `-dev` when it is the development version of another, such as `project-run-dev`. `-dev` targets use uv's `dev` dependency group where applicable.
